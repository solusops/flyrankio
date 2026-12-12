"""W07 Break Your Own Site - contact-form break tests against the REAL server.

Spawns website/server.py on a free port with a temp data dir, runs abuse cases,
writes assignments/W07-break-site/test-results.json, exits non-zero on any failure.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "assignments" / "W07-break-site" / "test-results.json"


def free_port() -> int:
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close()
    return p


def main() -> int:
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    data_dir = Path(tempfile.mkdtemp(prefix="flyrankio-test-data-"))
    env = {**os.environ, "PYTHONUTF8": "1", "FLYRANKIO_DATA_DIR": str(data_dir)}
    proc = subprocess.Popen([sys.executable, str(ROOT / "website" / "server.py"), str(port)],
                            cwd=str(ROOT), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    results = []
    try:
        # wait for health
        for _ in range(50):
            try:
                if httpx.get(base + "/api/health", timeout=1).status_code == 200:
                    break
            except Exception:
                time.sleep(0.2)
        else:
            raise RuntimeError("server did not come up")

        def post(payload=None, ctype="application/json", raw=None):
            if raw is not None:
                return httpx.post(base + "/api/contact", content=raw, headers={"Content-Type": ctype}, timeout=5)
            return httpx.post(base + "/api/contact", json=payload, headers={"Content-Type": ctype}, timeout=5)

        def case(name, resp, expect_status, check=None):
            ok = resp.status_code == expect_status
            detail = ""
            try:
                body = resp.json()
            except Exception:
                body = {"raw": resp.text[:200]}
            if check:
                try:
                    ok = ok and check(body, resp)
                except Exception as e:
                    ok, detail = False, str(e)
            results.append({"case": name, "status": resp.status_code, "expected": expect_status,
                            "pass": bool(ok), "detail": detail, "body": body})
            print(f"{'PASS' if ok else 'FAIL'} {name}: {resp.status_code} (expected {expect_status}) {detail}")
            return body

        valid = {"name": "Test Person", "email": "test@example.com", "message": "Hello from the break-test harness."}
        case("valid submission", post(valid), 201, lambda b, r: b.get("ok") is True and bool(b.get("id")))
        case("empty name", post({**valid, "name": "  "}), 400, lambda b, r: b.get("field") == "name")
        case("bad email", post({**valid, "email": "not-an-email"}), 400, lambda b, r: b.get("field") == "email")
        case("garbage long message (2001 chars)", post({**valid, "message": "x" * 2001}), 400,
             lambda b, r: b.get("field") == "message")
        case("oversized body >16KB", post(raw=json.dumps({**valid, "message": "y" * 17000})), 413)
        case("wrong content-type", post(raw=json.dumps(valid), ctype="text/plain"), 415)
        case("GET on POST endpoint", httpx.get(base + "/api/contact", timeout=5), 405)
        case("double-submit identical (fast)", post(valid), 409, lambda b, r: "duplicate" in (b.get("error") or ""))
        xss = {**valid, "email": "xss@example.com", "message": "<script>alert(1)</script>"}
        r = post(xss)
        case("XSS payload stored as inert data", r, 201, lambda b, resp: "<script>" not in resp.text)
        home = httpx.get(base + "/", timeout=5)
        case("home page has form + OG meta", home, 200,
             lambda b, resp: 'id="contactForm"' in resp.text and "og:image" in resp.text and "<script>alert(1)</script>" not in resp.text)
        case("stats endpoint counts", httpx.get(base + "/api/stats", timeout=5), 200,
             lambda b, r: b.get("counts", {}).get("submissions", 0) >= 2 and b.get("counts", {}).get("page_views", 0) >= 1)
        stored = [json.loads(x) for x in (data_dir / "submissions.jsonl").read_text(encoding="utf-8").splitlines()]
        print(f"stored submissions: {len(stored)} (expected 2 valid: test + xss-as-data)")
        results.append({"case": "stored records check", "pass": len(stored) == 2 and stored[1]["message"] == xss["message"],
                        "stored_emails": [s["email"] for s in stored]})
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps({"port": port, "data_dir": str(data_dir), "results": results}, indent=2), encoding="utf-8")
    passed = sum(1 for r in results if r.get("pass"))
    print(f"{passed}/{len(results)} checks passed -> {RESULTS}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
