"""Local web server for website/ - static files + ONE dynamic feature (W06).

Dynamic feature: contact form. POST /api/contact (JSON) -> validated -> appended to
data/submissions.jsonl. Also GET /api/stats (local page-view/submission counters, W07)
and GET /api/health. Stdlib only. Data dir overridable via FLYRANKIO_DATA_DIR (tests).

Run: uv run python website/server.py [port]   (default 8765, loopback only)
"""
from __future__ import annotations

import json
import os
import re
import sys
import threading
import uuid
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("FLYRANKIO_DATA_DIR", ROOT / "data"))
LOCK = threading.Lock()
MAX_BODY = 16384
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _load_counts() -> dict:
    f = DATA / "analytics.json"
    if f.exists():
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            return {"page_views": 0, "submissions": 0}
    return {"page_views": 0, "submissions": 0}


def _save_counts(c: dict) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "analytics.json").write_text(json.dumps(c), encoding="utf-8")


def _recent_duplicate(email: str, message: str) -> bool:
    f = DATA / "submissions.jsonl"
    if not f.exists():
        return False
    now = datetime.now(timezone.utc)
    for line in f.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]:
        try:
            rec = json.loads(line)
            ts = datetime.fromisoformat(rec["received_at"])
            if (now - ts).total_seconds() <= 5 and rec.get("email", "").lower() == email.lower() \
                    and rec.get("message") == message:
                return True
        except Exception:
            continue
    return False


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

    def _json(self, code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self._json(200, {"ok": True})
        if path == "/api/stats":
            with LOCK:
                return self._json(200, {"ok": True, "counts": _load_counts()})
        if path == "/api/contact":
            return self._json(405, {"ok": False, "error": "method not allowed - use POST"})
        if path in ("/", "/index.html"):
            with LOCK:
                c = _load_counts(); c["page_views"] = int(c.get("page_views", 0)) + 1; _save_counts(c)
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/contact":
            return self._json(404, {"ok": False, "error": "not found"})
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if ctype != "application/json":
            return self._json(415, {"ok": False, "error": "Content-Type must be application/json"})
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return self._json(400, {"ok": False, "error": "invalid Content-Length"})
        if length > MAX_BODY:
            return self._json(413, {"ok": False, "error": "body too large (16KB max)"})
        raw = self.rfile.read(length) if length else b""
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            return self._json(400, {"ok": False, "error": "body must be valid JSON"})
        fields = {}
        for key in ("name", "email", "message"):
            v = data.get(key)
            if not isinstance(v, str) or not v.strip():
                return self._json(400, {"ok": False, "error": f"{key} is required", "field": key})
            fields[key] = v.strip()
        if len(fields["name"]) > 80:
            return self._json(400, {"ok": False, "error": "name too long (80 max)", "field": "name"})
        if len(fields["email"]) > 254 or not EMAIL_RE.match(fields["email"]):
            return self._json(400, {"ok": False, "error": "invalid email address", "field": "email"})
        if len(fields["message"]) > 2000:
            return self._json(400, {"ok": False, "error": "message too long (2000 max)", "field": "message"})
        with LOCK:
            if _recent_duplicate(fields["email"], fields["message"]):
                return self._json(409, {"ok": False, "error": "duplicate submission (same message just received)"})
            DATA.mkdir(parents=True, exist_ok=True)
            rec = {"id": uuid.uuid4().hex[:8], "received_at": datetime.now(timezone.utc).isoformat(), **fields}
            with open(DATA / "submissions.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            c = _load_counts(); c["submissions"] = int(c.get("submissions", 0)) + 1; _save_counts(c)
        return self._json(201, {"ok": True, "id": rec["id"]})

    def _method_not_allowed(self):
        return self._json(405, {"ok": False, "error": "method not allowed"})

    do_PUT = _method_not_allowed
    do_DELETE = _method_not_allowed
    do_PATCH = _method_not_allowed


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    httpd = ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(ROOT)))
    httpd.daemon_threads = True
    print(f"Serving {ROOT} on http://127.0.0.1:{port} (data dir: {DATA})")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
