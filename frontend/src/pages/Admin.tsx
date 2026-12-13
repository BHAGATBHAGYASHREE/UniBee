import React, { useState } from "react";
import { Stats, Bars, Table } from "./Lab";
import { api, pct } from "../services/api";
import { useData } from "../hooks/useData";
import { categories } from "../components/Topics";
export default function Admin() {
  const [auth, set] = useState(!!sessionStorage.admin),
    [v, refresh] = useState(0),
    [q, search] = useState(""),
    [busy, wait] = useState(false);
  const a = useData(auth ? "analytics?v=" + v : ""),
    docs = useData(auth ? "documents?v=" + v : ""),
    model = useData("model"),
    evaluation = useData(auth ? "evaluation" : "");
  if (!auth)
    return (
      <article className="max-w-md mx-auto">
        <h2>Administrator sign in</h2>
        <form
          className="stack mt-5"
          onSubmit={async (e) => {
            e.preventDefault();
            sessionStorage.admin = (
              await api(
                "login",
                Object.fromEntries(new FormData(e.currentTarget)),
              )
            ).token;
            set(true);
          }}
        >
          <input name="username" placeholder="Username" required />
          <input
            name="password"
            type="password"
            placeholder="Password"
            required
          />
          <button className="primary">Sign in</button>
        </form>
      </article>
    );
  const select = (category = categories[0]) => (
    <select aria-label="Category" name="category" defaultValue={category}>
      {categories.map((c) => (
        <option key={c}>{c}</option>
      ))}
    </select>
  );
  async function change(path: string, data?: any, method = "POST") {
    wait(true);
    try {
      await api(path, data, method);
      refresh((n) => n + 1);
    } finally {
      wait(false);
    }
  }
  return (
    <div className="stack">
      <div className="row">
        <h2>Admin dashboard</h2>
        <button
          onClick={async () => {
            set(false);
            if (sessionStorage.admin) await api("logout", {});
            delete sessionStorage.admin;
          }}
        >
          Sign out
        </button>
      </div>
      {a ? (
        <>
          <Stats
            items={{
              Conversations: a.conversations,
              Questions: a.questions,
              Documents: a.documents,
              Unanswered: a.unanswered.length,
              "Avg. response (ms)": a.latency,
              ["Satisfaction · " + a.votes + " votes"]:
                a.satisfaction === null ? "—" : a.satisfaction + "%",
              "API failures": a.failures,
              "Test macro F1": model?.report
                ? pct(model.report["macro avg"]["f1-score"])
                : "—",
            }}
          />
          <div className="grid md:grid-cols-2 gap-4">
            <article>
              <h3>Popular predicted intents</h3>
              <Bars items={a.intents} scale={Math.max(2, a.questions)} />
            </article>
            <article>
              <h3>Frequent questions</h3>
              <Table
                rows={a.frequent.map(([question, count]: any) => ({
                  question,
                  count,
                }))}
              />
            </article>
          </div>
          <article>
            <h3>Recent activity</h3>
            <Table rows={a.recent} />
            <details>
              <summary>Unanswered questions ({a.unanswered.length})</summary>
              {a.unanswered.map((s: string, i: number) => (
                <p key={i}>{s}</p>
              ))}
            </details>
            <details>
              <summary>Evaluation results</summary>
              {evaluation?.comparison && (
                <>
                  <h3>Live Gemini comparison</h3>
                  <p>
                    {evaluation.comparison[0].model} · {evaluation.run} · {evaluation.run.endsWith("-itm") ? "ITM School of FutureTech" : "Sample campus questions"}
                  </p>
                  <Table
                    rows={evaluation.comparison.map((r: any) => ({
                      Prompt: ["Zero-shot", "Few-shot", "Conversation-aware"][
                        +r.prompt - 1
                      ],
                      "Verified correct":
                        r.verified_correct + " / " + r.eligible_cases,
                      "Gemini answers": r.gemini_answers,
                      "Median seconds": r.provider_median_ms
                        ? (+r.provider_median_ms / 1000).toFixed(2)
                        : "—",
                      Tokens: r.reported_tokens || "—",
                    }))}
                  />
                  <p>
                    Verified answers must match the expected fact and cite the
                    source. Retrieval fallbacks receive no Gemini credit.
                  </p>
                </>
              )}
              <h3>Retrieval baseline</h3>
              <pre className="overflow-auto">
                {JSON.stringify(
                  evaluation?.metrics || "No evaluation yet",
                  null,
                  2,
                )}
              </pre>
            </details>
            <a href="#lab">View model lab →</a>
          </article>
        </>
      ) : (
        <div className="skel" />
      )}
      <h2>Knowledge base</h2>
      <p>
        Only add reviewed, public information. All indexed text is visible to
        guests. For multipage edits keep the page separators.
      </p>
      <fieldset disabled={busy} className="stack min-w-0">
        <div className="grid md:grid-cols-2 gap-4">
          {["upload", "faqs"].map((path, i) => (
            <article key={path}>
              <h3>{i ? "Add an FAQ" : "Upload a document"}</h3>
              <form
                className="stack"
                onSubmit={async (e) => {
                  e.preventDefault();
                  const f = e.currentTarget,
                    d = new FormData(f);
                  await change(path, i ? Object.fromEntries(d) : d);
                  f.reset();
                }}
              >
                {select()}
                {i ? (
                  <>
                    <input name="title" placeholder="Question" required />
                    <textarea required name="body" placeholder="Answer" />
                  </>
                ) : (
                  <input
                    name="file"
                    type="file"
                    accept=".pdf,.txt,.csv"
                    required
                  />
                )}
                <button className="primary">
                  {busy ? "Processing…" : "Add and index"}
                </button>
              </form>
            </article>
          ))}
        </div>
        <input
          placeholder="Search knowledge base"
          onChange={(e) => search(e.target.value)}
        />
        {docs?.length === 0 && "No documents yet."}
        {docs
          ?.filter(({ document: d }: any) =>
            JSON.stringify(d).toLowerCase().includes(q.toLowerCase()),
          )
          .map(({ document: d, metadata: m }: any) => (
            <article key={d.id}>
              <details>
                <summary>
                  {d.sample ? "Sample · " : ""}
                  {d.title} · {d.status} · {d.category}
                </summary>
                <p>
                  {m.filename} · {m.size} bytes · {d.pages.length} pages ·{" "}
                  {m.chunks} chunks · {d.updated}
                </p>
                <form
                  className="stack"
                  onSubmit={(e) => {
                    e.preventDefault();
                    const form = Object.fromEntries(
                      new FormData(e.currentTarget),
                    );
                    change(
                      "documents/" + d.id,
                      {
                        ...form,
                        body: String(form.body)
                          .split("\n---PAGE---\n")
                          .join("\f"),
                      },
                      "PUT",
                    );
                  }}
                >
                  <input
                    aria-label="Title"
                    name="title"
                    required
                    defaultValue={d.title}
                  />
                  {select(d.category)}
                  <textarea
                    aria-label="Extracted content"
                    name="body"
                    rows={5}
                    required
                    defaultValue={d.pages.join("\n---PAGE---\n")}
                  />
                  <div className="row">
                    <button className="primary">Save edits</button>
                    <button
                      type="button"
                      onClick={() => change("documents/" + d.id + "/index", {})}
                    >
                      Re-index
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        confirm("Delete this source?") &&
                        change("documents/" + d.id, undefined, "DELETE")
                      }
                    >
                      Delete
                    </button>
                  </div>
                </form>
              </details>
            </article>
          ))}
      </fieldset>
    </div>
  );
}
