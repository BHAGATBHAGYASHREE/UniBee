import React, { useState, useEffect, useRef } from "react";
import Markdown from "react-markdown";
import {
  PanelLeft,
  Plus,
  Bookmark,
  Compass,
  Settings,
  Trash2,
  Copy,
  ThumbsUp,
  ThumbsDown,
  RotateCw,
  ArrowUp,
  Square,
  X,
} from "lucide-react";
import { api, pct, demo } from "../services/api";
import { useData } from "../hooks/useData";
import { logo } from "../main";
import { Bee } from "../components/Bee";
import { Topics, questions } from "../components/Topics";
export default function Chat({
  initial,
  reset,
  theme,
  notify,
}: {
  initial: string;
  reset: () => void;
  theme: React.ReactNode;
  notify: (s: string) => void;
}) {
  const [open, toggle] = useState(innerWidth > 850),
    [id, choose] = useState(0),
    [rows, set] = useState<any[]>([]),
    [version, reload] = useState(0),
    [filter, search] = useState(""),
    [busy, wait] = useState(""),
    [input, type] = useState(""),
    [settings, show] = useState(false);
  const chats = useData("conversations?v=" + version),
    health = useData("health"),
    control = useRef<AbortController | null>(null),
    end = useRef<HTMLDivElement>(null);
  function close() {
    if (innerWidth <= 850) toggle(false);
  }
  async function load(n: number) {
    control.current?.abort();
    const c = (control.current = new AbortController());
    wait("");
    choose(n);
    set([]);
    close();
    if (n)
      set(
        await api(
          n < 0 ? "saved" : "conversations/" + n,
          undefined,
          "GET",
          c.signal,
        ),
      );
  }
  async function send(q: string) {
    if (!q.trim() || busy) return;
    control.current?.abort();
    const c = (control.current = new AbortController());
    close();
    wait(q);
    type("");
    try {
      const result = await api(
        "chat",
        { question: q, conversation: id > 0 ? id : null },
        "POST",
        c.signal,
      );
      set(id < 0 ? [result] : [...rows, result]);
      choose(result.conversation);
      reload((v) => v + 1);
    } catch (e: any) {
      if (!c.signal.aborted) {
        type(q);
        notify(e.message);
      }
    } finally {
      if (control.current === c) wait("");
    }
  }
  useEffect(() => {
    if (initial) {
      send(initial);
      reset();
    }
    return () => control.current?.abort();
  }, []);
  useEffect(() => {
    end.current?.scrollIntoView({ block: "end" });
  }, [busy, rows.length]);
  async function react(r: any, change: any) {
    await api("messages/" + r.id, change, "PATCH");
    set(
      rows
        .map((x) => (x.id === r.id ? { ...x, ...change } : x))
        .filter((x) => id !== -1 || x.saved),
    );
  }
  return (
    <div className="chat">
      {open && (
        <aside>
          <div className="row">
            {logo}
            <button aria-label="Close sidebar" onClick={() => toggle(false)}>
              <PanelLeft />
            </button>
          </div>
          <button className="primary" onClick={() => load(0)}>
            <Plus /> New chat
          </button>
          <a href="#explore">
            <Compass />
            Campus Explorer
          </a>
          <button onClick={() => load(-1)}>
            <Bookmark />
            Saved answers
          </button>
          <input
            placeholder="Search conversations"
            onChange={(e) => search(e.target.value)}
          />
          <small>Recent chats</small>
          <div className="grow overflow-auto">
            {!chats ? (
              <div className="skel" />
            ) : !chats.length ? (
              "No conversations yet"
            ) : (
              chats
                .filter((c: any) =>
                  c.title.toLowerCase().includes(filter.toLowerCase()),
                )
                .map((c: any) => (
                  <div
                    className={"row history " + (id === c.id ? "selected" : "")}
                    key={c.id}
                  >
                    <button className="truncate" onClick={() => load(c.id)}>
                      {c.title}
                    </button>
                    <button
                      aria-label="Delete conversation"
                      onClick={async () => {
                        if (
                          confirm(
                            "Delete this conversation and its saved answers?",
                          )
                        ) {
                          await api(
                            "conversations/" + c.id,
                            undefined,
                            "DELETE",
                          );
                          if (id === c.id) load(0);
                          reload(version + 1);
                        }
                      }}
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                ))
            )}
          </div>
          <button onClick={() => show(true)}>
            <Settings />
            Settings
          </button>
        </aside>
      )}
      <div className="flex flex-col flex-1 min-w-0">
        <div className="row p-4">
          {!open ? (
            <button aria-label="Open sidebar" onClick={() => toggle(true)}>
              <PanelLeft />
            </button>
          ) : (
            <a href="#home">UniBee</a>
          )}
          <div className="flex items-center flex-wrap justify-center gap-2">
            {health?.campus && (
              <select aria-label="Information source" className="text-sm max-w-[45vw]"
                disabled={!!busy} value={demo ? "sample" : "itm"}
                onChange={e => {
                  sessionStorage.unibeeSource = e.target.value;
                  location.reload();
                }}>
                <option value="itm">ITM School of FutureTech</option>
                <option value="sample">Sample campus (fictional)</option>
              </select>
            )}
            <small>{health?.mode}</small>
          </div>
          {theme}
        </div>
        <div className="grow overflow-auto">
          <div className="stream">
            {id === -1 && <h2>Saved answers</h2>}
            {id === -1 && !rows.length && (
              <p>Bookmark an answer to see it here.</p>
            )}
            {!id && !busy && (
              <div className="welcome">
                <Bee size={110} />
                <h2>Hey there! I'm UniBee 🐝</h2>
                <p>
                  {demo || health?.synthetic ? "Fictional records only. Search CS-05, attendance, faculty or deadlines." : health?.campus
                    ? "Ask about ITM School of FutureTech in Kharghar, Navi Mumbai."
                    : "Need to know something about your campus? Just ask!"}
                </p>
                <Topics itm={!!health?.campus} choose={send} />
              </div>
            )}
            {rows.map((r: any, i) => (
              <div key={r.id} className="mb-8">
                <div className="bubble">{r.question}</div>
                <div className="flex gap-3">
                  <Bee size={45} />
                  <div className="min-w-0 flex-1 leading-7">
                    <Markdown
                      disallowedElements={["img", "a"]}
                      unwrapDisallowed
                    >
                      {r.answer}
                    </Markdown>
                    {r.sources.map((s: any, j: number) => (
                      <details key={j}>
                        <summary>
                          [{j + 1}] {s.title} ·{" "}
                          {s.url ? "ITM website" : "p. " + s.page}
                        </summary>
                        {s.text}
                        <br />
                        {s.url ? (
                          <>
                            <a
                              className="underline"
                              href={s.url}
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              ITM School of FutureTech · {s.section} ↗
                            </a>{" "}
                            · Checked {s.checked}
                          </>
                        ) : (
                          <>
                            {s.category} · {s.date}
                          </>
                        )}
                      </details>
                    ))}
                    <details>
                      <summary>How UniBee answered · {r.ms} ms</summary>
                      {r.prediction.intent || "Unclassified"} ·{" "}
                      {pct(r.prediction.confidence)} · {r.status} ·{" "}
                      {r.sources.length} passages
                    </details>
                    <div className="actions">
                      {[Copy, RotateCw, Bookmark, ThumbsUp, ThumbsDown].map(
                        (Icon, k) => (
                          <button
                            key={k}
                            title={
                              [
                                "Copy",
                                "Regenerate",
                                "Save",
                                "Helpful",
                                "Unhelpful",
                              ][k]
                            }
                            className={
                              (k === 2 && r.saved) ||
                              (k === 3 && r.score === 1) ||
                              (k === 4 && r.score === -1)
                                ? "selected"
                                : ""
                            }
                            onClick={() =>
                              [
                                async () => {
                                  await navigator.clipboard.writeText(r.answer);
                                  notify("Copied");
                                },
                                () => send(r.question),
                                () => react(r, { saved: !r.saved }),
                                () => react(r, { score: 1 }),
                                () => react(r, { score: -1 }),
                              ][k]()
                            }
                          >
                            <Icon size={17} />
                          </button>
                        ),
                      )}
                    </div>
                    {!busy && i === rows.length - 1 && id > 0 && (
                      <div className="flex flex-wrap gap-2">
                        {(demo ? ["What is the minimum attendance?", "Who teaches Deep Learning?"] : r.sources[0]
                          ? [
                              [
                                "Fees",
                                "Scholarship",
                                "Courses",
                                "Admission",
                              ].includes(r.sources[0].category)
                                ? "What scholarships are available?"
                                : health?.campus
                                  ? "What internships are included?"
                                  : questions[6],
                              health?.campus
                                ? "What is the admissions office email?"
                                : "How can I contact the college office?",
                            ]
                          : questions.slice(0, 2)
                        ).map((q) => (
                          <button
                            className="chip"
                            key={q}
                            onClick={() => send(q)}
                          >
                            {q}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
            {busy && (
              <>
                <div className="bubble">{busy}</div>
                <div className="typing" role="status">
                  ● ● ●
                </div>
              </>
            )}
            <div ref={end} />
          </div>
        </div>
        <div className="composer">
          <form
            className="row"
            onSubmit={(e) => {
              e.preventDefault();
              send(input);
            }}
          >
            <input
              maxLength={800}
              placeholder="Ask UniBee anything about campus…"
              value={input}
              onChange={(e) => type(e.target.value)}
            />
            {busy ? (
              <button
                type="button"
                aria-label="Stop waiting"
                onClick={() => control.current?.abort()}
              >
                <Square />
              </button>
            ) : (
              <button
                className="primary"
                aria-label="Send"
                disabled={!input.trim()}
              >
                <ArrowUp />
              </button>
            )}
          </form>
          <small>
            Verify important answers. Admins can review questions. Avoid
            personal details.
          </small>
        </div>
      </div>
      {settings && (
        <div className="overlay">
          <article>
            <div className="row">
              <h2>Settings</h2>
              <button aria-label="Close" onClick={() => show(false)}>
                <X />
              </button>
            </div>
            <div className="row">Switch theme {theme}</div>
            <p>
              Guest history is linked to this browser. Use the trash icon to
              delete a conversation. Stopping a request ends the wait here.
              Server processing may finish.
            </p>
            <a className="plain" href="#lab">
              Visit AI Lab
            </a>
          </article>
        </div>
      )}
    </div>
  );
}
