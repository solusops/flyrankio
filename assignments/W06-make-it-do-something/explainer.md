# Make It Do Something — contact form with its own backend (plain words)

**The one dynamic feature:** the contact form on `website/index.html`. Exactly one —
no blog engine, no accounts, no database service.

## What a backend is (plain words)

The web page you see is the shop front. The **backend** is the back room: a small
program that lives on the server machine, never seen by visitors, which receives what
the form sends, checks it, and keeps it. When a visitor presses "Send message", the
browser posts the fields to the back room (our server). The server — `website/server.py`,
plain Python standard library, no cloud account — validates the fields (name present,
email shaped like an email, message length capped), stores the submission as one JSON
line in `website/data/submissions.jsonl`, bumps a counter, and replies
"201 received, reference `8f88135f`". The page shows that reference; nothing is emailed
by the local build, and nothing leaves this machine.

## Data flow

```
Browser form ──POST JSON──▶ website/server.py ──validate──▶ data/submissions.jsonl
     ▲                              │  └─ dedupe (same email+message <5s → 409)
     └──── {ok, id} / {error} ◀─────┘  └─ counters → data/analytics.json (/api/stats)
```

## Genuine test evidence (not a mock)

- **Automated break-test harness** (`tools/test_contact_form.py`) spawned the real server
  on a temp port/data dir: **12/12 checks passed** — valid 201, empty/bad/long fields 400,
  oversized body 413, wrong content-type 415, GET on the POST endpoint 405, fast
  double-submit 409, XSS payload accepted as inert JSON data and never reflected into
  HTML, stats endpoint counting correctly (`assignments/W07-break-site/test-results.json`).
- **Real browser submission:** the form was filled and submitted in Chrome against the
  running server → status text "Thanks — message received (reference 8f88135f)",
  server log `POST /api/contact 201`, `/api/stats` showed submissions=1. The stored
  record is in `website/data/submissions.jsonl` (id `8f88135f`, labelled as a test).

## Free-tier honesty / deviation

The server is free (stdlib Python, no paid services). But it is *not* static: a purely
static host cannot run `server.py`. Deploying means either a small free Python host for
`server.py` or porting the endpoint to that host's serverless functions plus email
notification — the exact step deliberately not taken under this workspace's no-upload
rule. Locally, the feature is genuinely end-to-end: real HTTP, real validation, real
storage, real refusal of bad submissions.
