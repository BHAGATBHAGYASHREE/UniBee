import React, { useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { api, pct } from "../services/api";
import { useData } from "../hooks/useData";
export function Stats({ items }: { items: Record<string, any> }) {
  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 my-5">
      {Object.entries(items).map(([label, value]) => (
        <article key={label}>
          <small>{label}</small>
          <h3>{value ?? "—"}</h3>
        </article>
      ))}
    </div>
  );
}
export function Bars({
  items,
  scale = 1,
}: {
  items: Record<string, number>;
  scale?: number;
}) {
  return (
    <>
      {Object.entries(items)
        .sort((a, b) => b[1] - a[1])
        .map(([key, v]) => (
          <div key={key} className="my-3">
            <div className="row">
              {key}
              <b>{scale === 1 ? pct(v) : v}</b>
            </div>
            <div className="h-2 rounded bg-stone-200">
              <div
                className="h-2 rounded bg-amber-400"
                style={{ width: pct(v / scale) }}
              />
            </div>
          </div>
        ))}
    </>
  );
}
export function Table({ rows }: { rows: any[] }) {
  return rows.length ? (
    <div className="overflow-auto">
      <table>
        <thead>
          <tr>
            {Object.keys(rows[0]).map((x) => (
              <th key={x}>{x}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {Object.values(r).map((x: any, j) => (
                <td key={j}>
                  {typeof x === "number" ? Number(x.toFixed(4)) : String(x)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  ) : (
    <p>No records yet.</p>
  );
}
export default function Lab() {
  const m = useData("model"),
    [result, set] = useState<any>(),
    [question, type] = useState("");
  if (!m) return <div className="skel" />;
  if (!m.selected) return <h2>Model not trained yet</h2>;
  const h = m.history,
    b = m.selected,
    r = m.report,
    a = r["macro avg"],
    i = b.best_epoch - 1;
  return (
    <div className="stack">
      <small>Model version · Trained {m.version}</small>
      <h2>AI Model Lab</h2>
      <Stats
        items={{
          "Selected model": b.name,
          Parameters: m.parameters,
          Questions: m.size,
          Intents: m.labels.length,
          "Test accuracy": pct(r.accuracy),
          "Macro precision": pct(a.precision),
          "Macro recall": pct(a.recall),
          "Macro F1": pct(a["f1-score"]),
          "Training accuracy": pct(h.accuracy[i]),
          "Validation accuracy": pct(h.val_accuracy[i]),
          "Training loss": h.loss[i].toFixed(4),
          "Validation loss": h.val_loss[i].toFixed(4),
        }}
      />
      <article>
        <h3>Intent playground</h3>
        <form
          className="row"
          onSubmit={async (e) => {
            e.preventDefault();
            set(await api("predict", { question }));
          }}
        >
          <input
            required
            placeholder="Enter a campus question"
            value={question}
            onChange={(e) => type(e.target.value)}
          />
          <button className="primary">Classify</button>
        </form>
        {result && (
          <>
            <h3>
              {result.intent} · {pct(result.confidence)} · {result.ms} ms
            </h3>
            {!result.accepted && "Low confidence · global retrieval"}
            <Bars items={result.probabilities} />
          </>
        )}
      </article>
      <article>
        <h3>Network architecture</h3>
        <p>
          TextVectorization → Embedding → {b.name} → Dropout → Dense (ReLU) →
          Softmax
        </p>
        <details>
          <summary>Keras model summary</summary>
          <pre className="overflow-auto">{m.summary}</pre>
        </details>
      </article>
      <div className="grid md:grid-cols-2 gap-4">
        {["accuracy", "loss"].map((k) => (
          <article key={k} className="min-w-0">
            <h3 className="capitalize">{k} by epoch</h3>
            <ResponsiveContainer width="100%" height={250}>
              <LineChart
                data={h[k].map((v: number, i: number) => ({
                  epoch: i + 1,
                  train: v,
                  validation: h["val_" + k][i],
                }))}
              >
                <XAxis dataKey="epoch" />
                <YAxis width={40} />
                <Tooltip />
                <Legend />
                <Line dataKey="train" stroke="#d58100" />
                <Line dataKey="validation" stroke="#389795" />
              </LineChart>
            </ResponsiveContainer>
          </article>
        ))}
      </div>
      <article>
        <h3>Hyperparameters and validation macro F1</h3>
        <Table rows={m.runs} />
      </article>
      <article>
        <h3>Classification report</h3>
        <Table
          rows={m.labels.map((label: string, i: number) => ({
            id: i + 1,
            label,
            ...r[label],
          }))}
        />
      </article>
      <article>
        <h3>Confusion matrix</h3>
        <p>Actual rows vs predicted columns, numbered as above.</p>
        <div className="overflow-auto">
          <table>
            <thead>
              <tr>
                <th>↓ / →</th>
                {m.labels.map((l: string, i: number) => (
                  <th key={l}>{i + 1}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {m.matrix.map((row: number[], i: number) => (
                <tr key={i}>
                  <th>{i + 1}</th>
                  {row.map((n, j) => (
                    <td
                      key={j}
                      style={{ background: "rgba(255,188,20," + n / 18 + ")" }}
                    >
                      {n}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </article>
    </div>
  );
}
