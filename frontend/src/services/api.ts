localStorage.guest ||= crypto.randomUUID();
export const demo = sessionStorage.unibeeSource === "sample";
export async function api(
  path: string,
  data?: unknown,
  method = data ? "POST" : "GET",
  signal?: AbortSignal,
) {
  const form = data instanceof FormData;
  const r = await fetch("/api/" + path, {
    method,
    signal,
    headers: {
      "X-Guest": localStorage.guest,
      ...(demo ? {"X-UniBee-Demo": "true"} : {}),
      Authorization: "Bearer " + (sessionStorage.admin || ""),
      ...(!form ? { "Content-Type": "application/json" } : {}),
    },
    body: form ? data : JSON.stringify(data),
  });
  const j = await r.json().catch(() => null);
  if (!r.ok) {
    if (r.status === 401) delete sessionStorage.admin;
    throw Error(
      typeof j?.detail === "string"
        ? j.detail
        : "Request failed. Check the input and server.",
    );
  }
  return j;
}
export const pct = (x: number) => (100 * x).toFixed(1) + "%";
