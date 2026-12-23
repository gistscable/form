#!/usr/bin/env python3
"""
Backend for the ESCORTS SERVICE TEAM form.

Serves the static page (index.html + assets/) and receives form submissions
at POST /api/submit, forwarding every answer to Telegram via a bot.

Configuration (environment variables, or a local .env file — see .env.example):
    TELEGRAM_BOT_TOKEN   Token from @BotFather, e.g. "123456:ABC-DEF..."
    TELEGRAM_CHAT_ID     Chat/group/channel id to send to.
                         Comma-separated list is allowed for several recipients.
    PORT                 Port to listen on (default 8001)
    SUBMISSIONS_LOG      Optional path for the local JSONL backup log
                         (default: submissions.jsonl next to this file)

No third-party packages are required (Python 3.9+ standard library only).

Run:
    python3 server.py
"""

import html
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_dotenv(path: Path) -> None:
    """Load KEY=VALUE lines from .env into os.environ (without overriding
    variables that are already set in the real environment)."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].strip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


load_dotenv(ROOT / ".env")

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_IDS = [c.strip() for c in os.environ.get("TELEGRAM_CHAT_ID", "").split(",") if c.strip()]
PORT = int(os.environ.get("PORT", "8001") or "8001")
LOG_PATH = Path(os.environ.get("SUBMISSIONS_LOG", str(ROOT / "submissions.jsonl")))

# (payload key, Telegram label)
FIELDS = [
    ("name", "NAME"),
    ("phone", "PHONE NUMBER OR EMAIL"),
    ("address", "CLIENT'S ADDRESS"),
    ("age", "AGE"),
    ("modeOfVisit", "MODE OF VISIT"),
    ("serviceNeeded", "SERVICE NEEDED"),
    ("bookingFee", "BOOKING FEE"),
    ("paymentMethod", "PAYMENT METHOD"),
]

# Very small in-memory rate limiter: max 10 submissions / minute / IP.
_rate_hits = {}


def rate_limited(ip: str) -> bool:
    now = time.time()
    hits = [t for t in _rate_hits.get(ip, []) if now - t < 60]
    hits.append(now)
    _rate_hits[ip] = hits
    return len(hits) > 10


def clean(value) -> str:
    if value is None:
        return ""
    return str(value).replace("\r", " ").replace("\n", " ").strip()[:500]


def validate(payload):
    """Return (cleaned_dict, ten error_message_or_None)."""
    if not isinstance(payload, dict):
        return None, "Request body must be a JSON object."
    cleaned = {}
    for key, label in FIELDS:
        value = clean(payload.get(key))
        if not value:
            return None, f"Missing required field: {label}"
        cleaned[key] = value
    return cleaned, None


def format_telegram_message(cleaned) -> str:
    when = datetime.now().astimezone().strftime("%d %b %Y, %H:%M")
    lines = [
        "<b>New Appointment Booking</b>",
        "<b>ESCORTS SERVICE TEAM</b>",
        "",
    ]
    for key, label in FIELDS:
        lines.append(f"<b>{html.escape(label)}:</b> {html.escape(cleaned[key])}")
    lines += ["", f"<i>Submitted: {html.escape(when)}</i>"]
    return "\n".join(lines)


def send_telegram(cleaned):
    """Send to every configured chat id. Returns (ok, detail)."""
    if not BOT_TOKEN:
        return False, "TELEGRAM_BOT_TOKEN is not configured on the server."
    if not CHAT_IDS:
        return False, "TELEGRAM_CHAT_ID is not configured on the server."
    text = format_telegram_message(cleaned)
    results = []
    for chat_id in CHAT_IDS:
        data = json.dumps(
            {
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                body = json.loads(resp.read().decode("utf-8", "replace"))
            if body.get("ok"):
                results.append(f"{chat_id}: ok")
            else:
                results.append(f"{chat_id}: {body.get('description', 'Telegram error')}")
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = json.loads(e.read().decode("utf-8", "replace")).get("description", "")
            except Exception:
                pass
            results.append(f"{chat_id}: HTTP {e.code} {detail}".strip())
        except Exception as e:  # network errors, timeouts, DNS, ...
            results.append(f"{chat_id}: {e}")
    ok = all(r.endswith(": ok") for r in results)
    return ok, "; ".join(results)


def append_log(cleaned, telegram_ok, telegram_detail):
    entry = {
        "received_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "fields": cleaned,
        "telegram_ok": telegram_ok,
        "telegram_detail": telegram_detail,
    }
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass  # the log is a backup aid only; never fail a submission over it


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    # --- helpers ---------------------------------------------------------
    def send_json(self, status, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):  # keep console quiet-ish
        pass

    # --- routes ----------------------------------------------------------
    def do_GET(self):
        if self.path.split("?")[0] == "/api/health":
            self.send_json(200, {
                "ok": True,
                "telegramConfigured": bool(BOT_TOKEN and CHAT_IDS),
                "chats": len(CHAT_IDS),
            })
            return
        if self.path.split("?")[0] == "/api/submit":
            self.send_json(405, {"ok": False, "error": "Use POST to submit the form."})
            return
        super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/submit":
            self.send_json(404, {"ok": False, "error": "Not found."})
            return

        client_ip = self.client_address[0] if self.client_address else "unknown"
        if rate_limited(client_ip):
            self.send_json(429, {"ok": False, "error": "Too many submissions. Please wait a minute and try again."})
            return

        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > 64 * 1024:
            self.send_json(400, {"ok": False, "error": "Invalid request body."})
            return

        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self.send_json(400, {"ok": False, "error": "Request body must be valid JSON."})
            return

        # Honeypot: real visitors never fill this hidden field.
        if clean(payload.get("website")):
            self.send_json(200, {"ok": True})
            return

        cleaned, error = validate(payload)
        if error:
            self.send_json(400, {"ok": False, "error": error})
            return

        ok, detail = send_telegram(cleaned)
        append_log(cleaned, ok, detail)

        if ok:
            self.send_json(200, {"ok": True, "telegram": detail})
        elif not BOT_TOKEN or not CHAT_IDS:
            self.send_json(503, {
                "ok": False,
                "error": "Telegram delivery is not configured on the server yet. "
                         "Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID (see README). "
                         "Your answers were saved in the server log.",
            })
        else:
            self.send_json(502, {
                "ok": False,
                "error": "The booking was saved, but Telegram delivery failed. Please try again.",
                "detail": detail,
            })


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    configured = "yes" if (BOT_TOKEN and CHAT_IDS) else "NO — set TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID in .env"
    print(f"ESCORTS SERVICE TEAM form listening on 0.0.0.0:{PORT}", flush=True)
    print(f"Telegram configured: {configured}", flush=True)
    print(f"Local backup log: {LOG_PATH}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
