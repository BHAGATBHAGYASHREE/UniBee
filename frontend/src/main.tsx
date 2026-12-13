import React, { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import { motion } from "framer-motion";
import {
  ArrowRight,
  Moon,
  Sun,
  Sparkles,
  ShieldCheck,
  Menu,
  Search,
  MessagesSquare,
  BookMarked,
} from "lucide-react";
import "@fontsource-variable/plus-jakarta-sans";
import "./style.css";
import { Bee, Campus } from "./components/Bee";
import { Topics, categories } from "./components/Topics";
import { useData } from "./hooks/useData";
import { demo } from "./services/api";
const Chat = React.lazy(() => import("./pages/Chat"));
const Lab = React.lazy(() => import("./pages/Lab"));
const Admin = React.lazy(() => import("./pages/Admin"));
export const logo = (
  <a href="#home" className="logo">
    <Bee />
    UniBee
  </a>
);
function Home({ ask }: { ask: (s: string) => void }) {
  const health = useData("health");
  return (
    <>
      <section className="hero">
        <div>
          <div className="pill">
            <Sparkles size={16} /> Your Campus. One Buzz.
          </div>
          <h1>
            Big Campus.
            <br />
            Little Bee.
            <br />
            <span>
              Endless Answers.
              <svg viewBox="0 0 400 18">
                <path
                  d="M4 15Q150 -5 396 12"
                  stroke="#ffc83d"
                  strokeWidth="7"
                  strokeLinecap="round"
                  fill="none"
                />
              </svg>
            </span>
          </h1>
          <p>
            {!demo && health?.campus
              ? "Explore ITM School of FutureTech in Kharghar. Ask about B.Tech admissions, fees, scholarships and campus life."
              : "Meet UniBee, your AI campus companion. Ask about admissions, fees and campus life."}
          </p>
          <div className="flex gap-5 items-center flex-wrap">
            <a href="#chat" className="primary">
              Start Chatting <ArrowRight size={20} />
            </a>
            <a href="#explore" className="plain">
              Explore campus <ArrowRight size={17} />
            </a>
          </div>
        </div>
        <Campus />
      </section>
      <section className="popular">
        <div className="row">
          <h2>Popular topics</h2>
          <a className="plain" href="#explore">
            View all <ArrowRight size={16} />
          </a>
        </div>
        <Topics itm={!!!demo && health?.campus} choose={ask} />
      </section>
      <section id="how">
        <h2>How UniBee works</h2>
        <div className="grid md:grid-cols-3 gap-4">
          {[MessagesSquare, Search, BookMarked].map((Icon, i) => (
            <article key={i}>
              <Icon />
              <h3>
                {
                  [
                    "Ask in your own words",
                    "Search campus sources",
                    "Check and save",
                  ][i]
                }
              </h3>
              <p>
                {
                  [
                    "Start a guest chat. A trained classifier suggests the topic of your question.",
                    "UniBee searches indexed documents and FAQs for relevant passages. Gemini can select quotes when connected.",
                    "Open the source excerpts, ask a follow-up or bookmark an answer for later.",
                  ][i]
                }
              </p>
            </article>
          ))}
        </div>
        <article className="mt-5">
          <h3>
            <ShieldCheck className="inline mr-2" />
            Responsible AI
          </h3>
          <p>
            {!demo && health?.campus
              ? "UniBee is an independent student project using public ITM information."
              : "Sample data is for demonstrations."}{" "}
            Always confirm important dates and costs with the college. Answers
            can be incomplete or incorrect. Admins can review questions, so
            leave out personal details.
          </p>
        </article>
      </section>
      <footer className="row">
        {logo}
        <a href="#chat">Chat</a>
        <a href="#explore">Explorer</a>
        <a href="#lab">AI Lab</a>
        <a href="#admin">Admin</a>
      </footer>
    </>
  );
}
function Explorer({ ask }: { ask: (q: string) => void }) {
  const data = useData("explore"),
    [query, set] = useState(""),
    [cat, filter] = useState("");
  const docs = data?.filter(
    (d: any) =>
      (!cat || cat === d.category) &&
      [d.title, d.pages, d.category]
        .join(" ")
        .toLowerCase()
        .includes(query.toLowerCase()),
  );
  return (
    <>
      <h2>Campus Explorer</h2>
      <p>
        {demo ? "Sample campus · Fictional records for demonstration only" : data?.some((d: any) => d.url)
          ? "ITM School of FutureTech · Kharghar, Navi Mumbai"
          : "Browse campus documents and answers by topic."}
      </p>
      <div className="row my-6">
        <input
          placeholder="Search campus information"
          value={query}
          onChange={(e) => set(e.target.value)}
        />
        <select
          aria-label="Category"
          value={cat}
          onChange={(e) => filter(e.target.value)}
        >
          <option value="">All categories</option>
          {Array.from(
            new Set<string>([
              ...(data ? [] : categories),
              ...(data || []).map((d: any) => d.category),
            ]),
          ).map((c) => (
            <option key={c} value={c}>
              {c === "General Campus Queries" ? "Campus overview" : c}
            </option>
          ))}
        </select>
      </div>
      <div className="grid md:grid-cols-2 gap-4">
        {!docs ? (
          <div className="skel" />
        ) : !docs.length ? (
          "No matching sources."
        ) : (
          docs.map((d: any) => (
            <article key={d.id}>
              <small>
                {d.sample ? "Sample data · " : ""}
                {d.category}
              </small>
              <h3>{d.title}</h3>
              {d.url && (
                <small>
                  <a
                    href={d.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="underline"
                  >
                    ITM · {d.section} ↗
                  </a>{" "}
                  · Checked {d.checked}
                </small>
              )}
              <p className="max-h-48 overflow-auto">{d.pages.join(" ")}</p>
              <button
                className="plain"
                onClick={() => ask("Tell me about " + d.title)}
              >
                Ask UniBee <ArrowRight size={16} />
              </button>
            </article>
          ))
        )}
      </div>
    </>
  );
}
function App() {
  const [page, go] = useState(location.hash.slice(1) || "home"),
    [dark, toggle] = useState(localStorage.theme === "dark"),
    [q, set] = useState(""),
    [notice, show] = useState(""),
    [menu, open] = useState(false);
  useEffect(() => {
    window.onhashchange = () => {
      go(location.hash.slice(1) || "home");
      open(false);
      window.scrollTo(0, 0);
    };
    window.onunhandledrejection = (e) => {
      if (e.reason?.name !== "AbortError") show(e.reason.message);
    };
    window.addEventListener("notice", (e: any) => show(e.detail));
  }, []);
  useEffect(() => {
    if (page === "how")
      document.getElementById("how")?.scrollIntoView({ behavior: "smooth" });
  }, [page]);
  useEffect(() => {
    if (notice) {
      const t = setTimeout(() => show(""), 5000);
      return () => clearTimeout(t);
    }
  }, [notice]);
  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.theme = dark ? "dark" : "light";
  }, [dark]);
  const theme = (
    <button
      aria-label="Switch theme"
      className="icon"
      onClick={() => toggle(!dark)}
    >
      {dark ? <Sun /> : <Moon />}
    </button>
  );
  const ask = (x: string) => {
    set(x);
    location.hash = "chat";
  };
  return (
    <>
      {notice && (
        <button role="alert" className="notice" onClick={() => show("")}>
          {notice} ×
        </button>
      )}
      {page === "chat" ? (
        <Chat initial={q} reset={() => set("")} theme={theme} notify={show} />
      ) : (
        <>
          <header>
            <div className="wrap row">
              {logo}
              <nav className={menu ? "open" : ""}>
                {["home", "explore", "how", "lab", "admin"].map((x, i) => (
                  <a
                    key={x}
                    className={page === x ? "active" : ""}
                    href={"#" + x}
                    onClick={() => open(false)}
                  >
                    {
                      [
                        "Home",
                        "Campus Explorer",
                        "How it works",
                        "AI Lab",
                        "Admin",
                      ][i]
                    }
                  </a>
                ))}
              </nav>
              <div className="flex items-center gap-3">
                {theme}
                <a className="black" href="#chat">
                  Open Chat <ArrowRight size={17} />
                </a>
                <button
                  aria-label="Navigation"
                  className="mobile"
                  onClick={() => open(!menu)}
                >
                  <Menu />
                </button>
              </div>
            </div>
          </header>
          <motion.main
            key={page}
            className="wrap"
            initial={{ opacity: 0, y: 5 }}
            animate={{ opacity: 1, y: 0 }}
          >
            {page === "explore" ? (
              <Explorer ask={ask} />
            ) : page === "lab" ? (
              <Lab />
            ) : page === "admin" ? (
              <Admin />
            ) : (
              <Home ask={ask} />
            )}
          </motion.main>
        </>
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(
  <React.Suspense fallback={<div className="skel" />}>
    <App />
  </React.Suspense>,
);
