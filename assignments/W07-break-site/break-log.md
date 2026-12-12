# Break Your Own Site (W07) — attempt log, triage, fixes

Harness: `tools/test_contact_form.py` spawns the real `website/server.py` on a free port
with a temp data dir and asserts status codes. Full machine results:
`test-results.json` (this folder) — **12/12 pass**. Server access log from the browser
session corroborates: `POST /api/contact 201`, `GET /api/stats 200`.

## Attempts to break it

| # | Attack | Result | Verdict |
|---|---|---|---|
| 0 | POST to the old static-only site (`python -m http.server`) | 501/405 — no backend existed | **Fix-now** → built `server.py` (W06) |
| 1 | Valid submission | 201 + reference id, stored as JSON line | Works |
| 2 | Empty/blank name | 400 `{field: name}` | Blocked |
| 3 | Malformed email | 400 `{field: email}` | Blocked |
| 4 | Garbage: 2,001-char message | 400 `{field: message}` | Blocked |
| 5 | Oversized body (>16 KB) | 413 before JSON parse | Blocked |
| 6 | Wrong Content-Type (`text/plain`) | 415 | Blocked |
| 7 | GET on the POST endpoint | 405 | Blocked |
| 8 | Identical double-submit (fast) | first 201, second **409** duplicate | Blocked (5 s dedupe window) |
| 9 | XSS payload `<script>alert(1)</script>` as message | 201 stored as inert JSON data; response and home page contain no reflected script | Safe by construction (never rendered back) |
| 10 | Click every link | audit: 6 links — all anchors resolve, mailto valid, form labelled | Works |
| 11 | Other browser/device | Chrome desktop verified (render, sticky header, scrollspy, form). Firefox/phone = pending deploy | Known limitation (below) |
| 12 | Submit twice fast via the real form UI | covered by #8 at HTTP level + browser submit returned reference `8f88135f` | Works |

## SEO / share / speed checks

- Title + meta description present; OG/Twitter/theme-color added Week 6 (audit before:
  all missing → after: all present); social image `assets/og-image.png` (1200×630, 47 KB);
  favicon present. Search-my-own-name and external speed tests require the public deploy
  (localhost is not indexable/testable by external tools) — pending-deploy deviation.
- Local weights: chart PNG 66 KB, OG image 47 KB, connective texture 53 KB, SVGs <1 KB;
  page + assets served 200 with no oversized images (audit). Local response is instant;
  a deployed PageSpeed run remains to be done at launch.

## Triage

**Fixed now:** no-backend POST failure · all validation/dedupe/size/type guards above ·
missing OG/Twitter/theme meta · touch targets <44px · no focus style · no reduced-motion ·
amber text contrast 3.03 → 4.77 AA · placeholder links polluting the contact flow.

**Known limitations (accepted, documented):** no CAPTCHA/spam scoring (local/demo backend;
add a challenge at deploy if abused) · submissions stored (not emailed) until a deploy
wires notification · dedupe only catches identical email+message within 5 s · stats
counters live in a local JSON file (reset if data dir cleared) · `og:url` unset until the
public URL exists · physical phone + Firefox checks pending deploy · hardening review by a
mentor/peer is an external step not taken under the no-upload rule (the structured crit in
Week 6 is the local equivalent).

Gate note: exit criteria for launch — every fix-now item above is closed and verified;
remaining items are deploy-dependent by construction, listed in the launch checklist.
