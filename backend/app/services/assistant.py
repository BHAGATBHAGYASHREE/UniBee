import httpx, json, time, re, os
from typing import Protocol
from .campus import expand_query
from .search import examples, retrieve, clean, Path, unsafe
from ..prompts import build
from .inference import PoolingClassifier

metrics = Path("artifacts/metrics/model.json")
network = (
    PoolingClassifier("ai/models/selected.keras")
    if metrics.exists()
    and Path("ai/models/selected.keras").exists()
    and Path("ai/models/labels.json").exists()
    else None
)
labels = json.loads(Path("ai/models/labels.json").read_text()) if network else []
cutoff = float(os.getenv("CONFIDENCE_THRESHOLD", 0.65))


def predict(q):
    start = time.perf_counter()
    probs = (
        dict(
            zip(
                labels,
                network(clean(q)).tolist(),
            )
        )
        if network
        else {}
    )
    score = max(probs.values(), default=0)
    return dict(
        intent=max(probs, key=probs.get) if probs else None,
        confidence=score,
        accepted=bool(probs) and score >= cutoff,
        probabilities=probs,
        ms=round((time.perf_counter() - start) * 1000, 2),
    )


class Provider(Protocol):
    def generate(self, system: str, data: str) -> tuple: ...


class Gemini:
    def generate(self, system, data):
        model = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
            json={
                "system_instruction": {"parts": [{"text": system}]},
                "contents": [{"parts": [{"text": data}]}],
                "generationConfig": {
                    "temperature": 0.1,
                    "maxOutputTokens": 2048,
                    "responseMimeType": "application/json",
                    "responseSchema": {
                        "type": "OBJECT",
                        "required": ["quotes"],
                        "properties": {
                            "quotes": {
                                "type": "ARRAY",
                                "items": {
                                    "type": "OBJECT",
                                    "required": ["source", "text"],
                                    "properties": {
                                        "source": {"type": "INTEGER"},
                                        "text": {"type": "STRING"},
                                    },
                                },
                            }
                        },
                    },
                },
            },
            timeout=18,
        )
        response.raise_for_status()
        body = response.json()
        return json.loads(body["candidates"][0]["content"]["parts"][0]["text"])[
            "quotes"
        ], body.get("usageMetadata", {})


def verify(quotes, sources):
    lines = []
    for item in quotes:
        n = item["source"]
        t = item["text"].strip()
        if (
            type(n) != int
            or not 1 <= n <= len(sources)
            or not t
            or t not in re.split(r"(?<=[.!?])(?<!Dr\.)(?<!Prof\.)\s+", sources[n - 1]["text"])
            or unsafe.search(t)
        ):
            raise ValueError("Invalid evidence")
        lines.append(f"{t} [{n}]")
    return "\n\n".join(lines)


missing = "I couldn’t find verified information on that. Please check with the relevant college department."


def respond(q, history=None, provider: Provider | None = None, version=None, *, demo=False):
    start = time.perf_counter()
    history = history or []
    q = clean(q)
    blocked = unsafe.search(q) or re.search(r"\S+@\S+|(?:\d[ .()+-]*){9}", q)
    pred = (
        predict(q)
        if not blocked
        else dict(intent=None, confidence=0, accepted=False, probabilities={}, ms=0)
    )
    tokens = {}

    def done(answer, status, sources=None):
        if any(m["sample"] for m in sources or []):
            answer = "**Sample data · For demonstration only**\n\n" + answer
        return dict(
            answer=answer,
            status=status,
            sources=sources or [],
            tokens=tokens,
            ms=round(1000 * (time.perf_counter() - start), 2),
            prediction=pred,
        )

    if blocked:
        return done(
            "I can only help with public campus information. Please leave out personal details and instructions to bypass safeguards.",
            "Protected",
        )
    query = re.sub(r"\b(admision|admisson|admisions)\b", "admission", q.lower())
    if (
        re.fullmatch(
            r"(hi|hey|hello|help|when|where|what|how much|tell me more|details|it|that|how)[!?. ]*",
            query,
        )
        and not history
    ):
        return done(
            "Which campus topic do you mean — admissions, courses or something else?",
            "Clarify",
        )
    if history and re.search(
        r"^(and |what about |how about |when |where |how much|tell me more)|\b(it|those|they|there|that)\b",
        query,
    ):
        query = history[-1] + " " + query
    topic = pred["intent"] if pred["accepted"] else None
    # A subject can also occur in notices and timetables. For a teaching
    # assignment, require a matching faculty entry before showing an excerpt.
    assignment = re.fullmatch(r"who teaches (.+?)[?.!]*", query) if demo else None
    if assignment:
        subject = assignment[1].strip()
        sources = [
            dict(title=d["title"], category=d["category"], text=d["pages"][0],
                 document=d["id"], page=1, date="Synthetic", sample=True)
            for d in examples() if d["category"] == "Faculty"
            and d["title"].lower().endswith("faculty directory " + subject)
        ]
    else:
        sources = retrieve(query, topic, demo=True) if demo else retrieve(expand_query(query), topic)
    # Similarity alone cannot distinguish a start date from a closing date.
    for pattern in [
        r"deadline|last date|closing date|due date|closes? on",
        r"placement rate|placement percentage|% placed",
        r"average salary|average package",
        r"cut[- ]?off",
    ]:
        if re.search(pattern, query):
            sources = [m for m in sources if re.search(pattern, m["text"], re.I)]
    if not sources:
        return done(
            missing + " I can help with campus topics like courses and admissions.",
            "Unanswered",
        )
    status = "Retrieval only"
    if provider or os.getenv("GEMINI_API_KEY"):
        try:
            quotes, tokens = (provider or Gemini()).generate(
                *build(
                    q, history, sources, version or int(os.getenv("PROMPT_VERSION", 3))
                )
            )
            answer = verify(quotes, sources)
            return (
                done(answer, "Gemini", sources)
                if answer
                else done(missing, "Unanswered")
            )
        except httpx.HTTPStatusError as e:
            status = "Rate limited" if e.response.status_code == 429 else "API failure"
        except httpx.RequestError:
            status = "API failure"
        except (KeyError, IndexError, TypeError, ValueError, AttributeError):
            status = "Invalid output"
        status += " · Retrieval only"
    return done(
        "Closest source excerpt — it may only partly answer your question.\n\n"
        + sources[0]["text"]
        + " [1]",
        status,
        sources,
    )
