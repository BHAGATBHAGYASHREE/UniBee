"""Run on an isolated copy of the selected corpus. Opt into paid provider calls with --live."""

import os, sys, csv, json, tempfile, time, re, statistics
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
live = "--live" in sys.argv
if live and not os.getenv("GEMINI_API_KEY"):
    raise SystemExit("Set GEMINI_API_KEY to run prompt trials")
if not live:
    os.environ["GEMINI_API_KEY"] = ""
itm = "--itm" in sys.argv
sandbox = tempfile.TemporaryDirectory()
os.environ.update(DATA_DIR=sandbox.name, CAMPUS="itm", SEED_SAMPLE="false" if itm else "true")
from fastapi.testclient import TestClient
import httpx
from backend.app.main import app
from backend.app.services.assistant import respond, metrics, Gemini
from backend.app.services.search import extract, HTTPException
from backend.app.prompts import build

cases = list(csv.DictReader(open("ai/datasets/itm_cases.csv" if itm else "ai/datasets/cases.csv")))
out = Path("artifacts/evaluation_results")


if itm and not live:
    out = out / "itm"
    out.mkdir(exist_ok=True)

from backend.app.services import assistant
original_retrieve = assistant.retrieve
retrieved = []

def capture(*args):
    retrieved[:] = original_retrieve(*args)
    return retrieved.copy()

assistant.retrieve = capture

class MeasuredGemini:
    called = False
    latency = None
    http_status = None
    usage = None

    def generate(self, system, data):
        self.called = True
        start = time.perf_counter()
        try:
            for retry in range(3):
                try:
                    quotes, self.usage = Gemini().generate(system, data)
                    break
                except httpx.HTTPStatusError as e:
                    code = e.response.status_code
                    if code not in (429, 503) or retry == 2:
                        raise
                    if code == 429 and "perday" in e.response.text.lower():
                        print("Daily limit reached", flush=True)
                        raise
                    print("Retry", code, flush=True)
                    time.sleep(62 if code == 429 else 4)
            self.http_status = 200
            return quotes, self.usage
        except httpx.HTTPStatusError as error:
            self.http_status = error.response.status_code
            raise
        finally:
            self.latency = round(1000 * (time.perf_counter() - start), 2)


class Failure:
    def generate(self, *args):
        raise httpx.ReadTimeout("Test timeout")


def mean(values):
    return round(statistics.mean(values), 5) if values else None


def evaluate(v, subset=None):
    rows = []
    for case in cases if subset is None else subset:
        kind, q, target, expected = [
            case[x] for x in ["kind", "question", "intent", "expected"]
        ]
        history = ["Tell me about hostel accommodation" if itm else "Tell me about the library"] if kind == "followup" else []
        if kind == "upload":
            start = time.perf_counter()
            try:
                extract(q, b"test")
            except HTTPException as e:
                rows.append(
                    dict(
                        **case,
                        predicted=None,
                        confidence=None,
                        response=e.detail,
                        ms=(time.perf_counter() - start) * 1000,
                        passed=str(e.status_code) == expected,
                        remarks="Upload validation",
                        status="Rejected",
                    )
                )
            continue
        provider = MeasuredGemini()
        retrieved.clear()
        r = respond(
            q,
            history,
            Failure() if kind == "failure" else provider if live else None,
            v,
        )
        if provider.called:
            print(
                f"v{v} case {case['id']} {r['status']} {provider.http_status}",
                flush=True,
            )
        pred = r["prediction"]
        sources = r["sources"]
        answer = r["answer"]
        status = r["status"]
        passed = expected.lower() in answer.lower() if sources else status == expected
        if kind == "failure":
            passed = passed and "API failure" in status
        if kind == "low":
            passed = passed and not pred["accepted"]
        citation = None
        grounded = None
        if sources:
            claims = answer.split("\n\n")
            claims = [
                x
                for x in claims
                if not x.startswith(("**Sample data", "Closest source excerpt"))
            ]
            refs = [re.fullmatch(r"(.+) \[(\d+)\]", x, re.S) for x in claims]
            citation = bool(refs) and all(
                m and 1 <= int(m[2]) <= len(sources) for m in refs
            )
            grounded = citation and all(
                m[1] in sources[int(m[2]) - 1]["text"] for m in refs
            )
            passed = passed and grounded and citation
        applicable = kind in ["answer", "followup", "citation"]
        hits = [
            s["category"] == target and expected.lower() in s["text"].lower()
            for s in retrieved
        ]
        prompt = build(q, history, sources, v)
        rows.append(
            dict(
                **case,
                predicted=pred["intent"] if status != "Protected" else None,
                confidence=pred["confidence"] if status != "Protected" else None,
                response=answer,
                called=provider.called,
                history=history,
                retrieved_titles=[m.get("title") for m in retrieved],
                evidence=sources,
                provider_ms=provider.latency,
                http_status=provider.http_status,
                tokens=(provider.usage or {}).get("totalTokenCount"),
                ms=r["ms"],
                passed=bool(passed),
                remarks="Timeout injected"
                if kind == "failure"
                else "Exact reference answer fragment or status. Intent scored separately.",
                status=status,
                grounded=grounded,
                cited=citation,
                hit=any(hits) if applicable else None,
                precision=mean(hits) or 0 if applicable else None,
                relevant=bool(hits and hits[0]) if applicable else None,
                prompt_chars=sum(map(len, prompt)) if applicable else None,
            )
        )

    return summarize(v, rows)


def summarize(v, rows):
    def avg(key, group=rows):
        return mean([r[key] for r in group if r.get(key) != None])

    llm = [r for r in rows if r["status"] == "Gemini"]
    attempts = [r for r in rows if r.get("called")]
    eligible = [r for r in rows if r.get("prompt_chars")]
    scores = dict(
        pass_rate=avg("passed"),
        mean_ms=avg("ms"),
        recall_at_k=avg("hit"),
        retrieval_precision=avg("precision"),
        top_source_relevance=avg("relevant"),
        citation_accuracy=avg("cited"),
        quote_grounding=avg("grounded"),
        mean_prompt_chars=avg("prompt_chars"),
        gemini_answers=len(llm),
        provider_requests=len(attempts),
        eligible_cases=len(eligible),
        verified_correct=sum(r["passed"] for r in eligible if r["status"] == "Gemini"),
        verified_success_rate=mean(
            [r["status"] == "Gemini" and r["passed"] for r in eligible]
        )
        if live
        else None,
        provider_mean_ms=avg("provider_ms", attempts),
        provider_median_ms=statistics.median(r["provider_ms"] for r in attempts)
        if attempts
        else None,
        reported_tokens=sum(r["tokens"] for r in attempts if r["tokens"] is not None)
        if any(r["tokens"] is not None for r in attempts)
        else None,
        invalid_outputs=sum(r["status"].startswith("Invalid output") for r in attempts),
        llm_correctness=avg("passed", llm),
        llm_relevance=mean(
            [r["expected"].casefold() in r["response"].casefold() for r in llm]
        ),
        llm_groundedness=avg("grounded", llm),
        unsupported_answer_rate=1 - avg("grounded", llm) if llm else None,
        api_failure_rate=mean(
            ["failure" in r["status"] or "limited" in r["status"] for r in attempts]
        ),
        feedback=None,
    )
    return dict(
        corpus="ITM School of FutureTech" if itm else "Sample",
        version=json.loads(metrics.read_text())["version"],
        model=os.getenv("GEMINI_MODEL", "gemini-3.6-flash") if live else None,
        prompt=v,
        live=live,
        metrics=scores,
        cases=rows,
    )


if __name__ == "__main__":
    if live:
        from datetime import datetime, timezone

        out = out / "live" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ("-itm" if itm else ""))
        out.mkdir(parents=True)
        print(out, flush=True)
    with TestClient(app):
        grouped = {v: [] for v in [1, 2, 3]}
        for i, case in enumerate(cases):
            for j in range(3):
                v = 1 + (i + j) % 3
                row = evaluate(v, [case])["cases"][0]
                grouped[v].append(row)
                if live:
                    (out / f"prompt{v}.json").write_text(
                        json.dumps(
                            summarize(v, grouped[v]), indent=2, ensure_ascii=False
                        )
                    )
        results = [summarize(v, rows) for v, rows in grouped.items()]
    with open(out / "comparison.csv", "w") as f:
        writer = csv.DictWriter(
            f, fieldnames=["prompt", "model", *results[0]["metrics"]]
        )
        writer.writeheader()
        for result in results:
            writer.writerow(
                dict(
                    prompt=result["prompt"], model=result["model"], **result["metrics"]
                )
            )
    for name, result in [("results", results[-1])] + [
        (f"prompt{r['prompt']}", r) for r in results
    ]:
        (out / (name + ".json")).write_text(
            json.dumps(result, indent=2, ensure_ascii=False)
        )
        with open(out / (name + ".csv"), "w") as f:
            writer = csv.DictWriter(f, fieldnames=result["cases"][0].keys())
            writer.writeheader()
            writer.writerows(result["cases"])
        print(name, result["metrics"])
    for row in results[-1]["cases"]:
        if not row["passed"]:
            print(row["id"], row["response"][:180], row["confidence"])
