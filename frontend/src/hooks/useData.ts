import { useState, useEffect } from "react";
import { api } from "../services/api";
export function useData(path: string) {
  const [data, set] = useState<any>(null);
  useEffect(() => {
    let active = true;
    set(null);
    if (path)
      api(path)
        .then((d) => active && set(d))
        .catch((e) =>
          window.dispatchEvent(
            new CustomEvent("notice", { detail: e.message }),
          ),
        );
    return () => {
      active = false;
    };
  }, [path]);
  return data;
}
