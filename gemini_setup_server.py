"""Temporary localhost key verifier. Never record the key or raw provider errors."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
from dotenv import dotenv_values, set_key
import os, time, secrets, httpx, re

os.umask(0o077)
csrf = secrets.token_urlsafe()
model = dotenv_values(".env")["GEMINI_MODEL"]
origin = "http://127.0.0.1:8769"


def clean_key(raw):
    value = raw.strip().replace("\u200b", "").replace("\ufeff", "")
    value = re.sub(
        r"^(?:export\s+)?(?:GEMINI_API_KEY|GOOGLE_API_KEY|x-goog-api-key)\s*[:=]\s*",
        "",
        value,
        flags=re.I,
    )
    return value.strip(" \t\r\n`'\"“”‘’")


class Page(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def show(self, message):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'",
        )
        self.end_headers()
        html = f"""<title>UniBee | Gemini</title><style>body{{font:17px system-ui;max-width:480px;margin:12vh auto;background:#fffdf5;color:#202020}}input,button{{box-sizing:border-box;width:100%;padding:15px;font:inherit;margin:10px auto;border:1px solid #ccc;border-radius:12px}}button{{background:#ffc83d;font-weight:bold}}</style><h1>🐝 UniBee</h1><h2>Connect Gemini</h2><p>{message}</p>"""
        if not self.server.done:
            html += f"""<form method="post" autocomplete="off"><input type="hidden" name="csrf" value="{csrf}"><input name="key" type="password" placeholder="Paste a new Google AI Studio key" autocomplete="off" required><button>Check model access and save locally</button></form><p>This sends a model list request to Google. The key stays in the local .env file after verification.</p>"""
        self.wfile.write(html.encode())

    def do_GET(self):
        if self.headers.get("Host") != "127.0.0.1:8769":
            return self.send_error(403)
        self.show("Use the copy button beside a new key in Google AI Studio.")

    def do_POST(self):
        if (
            self.headers.get("Origin") != origin
            or self.headers.get("Host") != "127.0.0.1:8769"
        ):
            return self.send_error(403)
        fields = parse_qs(
            self.rfile.read(
                min(4096, int(self.headers.get("Content-Length", "0")))
            ).decode()
        )
        if fields.get("csrf") != [csrf]:
            return self.show("This form expired. Use the new form below.")
        key = clean_key(fields.get("key", [""])[0])
        if not key or len(key) < 20 or any(c in key for c in "*•…"):
            print("Short or masked entry", flush=True)
            return self.show(
                "The pasted value appears incomplete or masked. Use the copy icon next to the key in Google AI Studio."
            )
        if (
            not key.isascii()
            or not key.isprintable()
            or len(key) > 512
            or " " in key
            or "://" in key
        ):
            print("Unexpected formatting", flush=True)
            return self.show(
                "The clipboard appears to contain extra text. Use the copy icon on the API Keys page."
            )
        try:
            r = httpx.get(
                "https://generativelanguage.googleapis.com/v1beta/models",
                headers={"x-goog-api-key": key},
                timeout=15,
            )
            if r.status_code != 200:
                err = r.json().get("error", {})
                reason = next(
                    (x["reason"] for x in err.get("details", []) if "reason" in x),
                    err.get("status", "ERROR"),
                )
                if not re.fullmatch("[A-Z_]{1,65}", reason):
                    reason = "ERROR"
                print(r.status_code, reason, flush=True)
                return self.show(
                    f"Google response {r.status_code} · {reason}. Key not saved."
                )
            if not r.json().get("models"):
                return self.show("Google returned no answer.")
            set_key(".env", "GEMINI_API_KEY", key)
            self.server.done = True
            print("Verified and saved", flush=True)
            self.show("Verified and saved. You can close this page.")
        except Exception as exc:
            print(type(exc).__name__, flush=True)
            self.show("Could not finish verification. Please check the connection.")


server = ThreadingHTTPServer(("127.0.0.1", 8769), Page)
server.done = False
server.timeout = 1
end = time.time() + 1200
while not server.done and time.time() < end:
    server.handle_request()
