# Frame It as Cases — Anshuman Singh

Voice card: **direct, warm, plain-spoken, evidence-first, no buzzwords**
(full card in `voice-card.md`; also pasted into the Claude Project instructions)

## Bio (own voice)

I turn messy search and content data into ranked action lists a lead can act on this week.
My recent work: a client-holdout ML pipeline on 30,000 content items that beats a hand rule
(Precision@50 0.68 vs 0.24 baseline), a structured problem-solving case for a fictional city,
and local automation/agent tooling built with Python's MCP SDK. I show the numbers, name the
limits, and keep the explanation plain enough that a non-specialist can check my working.

## Contact copy

Email: anshuman.su.dev@gmail.com · Page: see `website/` (local build).
One ask: book a 20-minute review of a ranked refresh queue built from your content.

---

## Case 1 — Ranked refresh queue from search data (strongest case, shown first)

**Problem.** A content/search team has thousands of pages, limited editor time, and no agreed
order for what to refresh first. Guessing wastes the week.

**Decisions I took.**
- Framed it as *ranking*, not classification: the output is an ordered queue with one reason
  code per page (e.g. `stale_visible_page → refresh`), because editors work down a list.
- Split train/test by *client* (27,675 / 2,325 rows), never by row — rows from the same client
  must not leak across the split.
- Refused the label-derived columns (`trend_direction`, `trend_pct`) as features. Using them
  scores a fake-perfect 1.0; that is leakage, not skill.

**Outcome (measured, client holdout).**
- Hand baseline rule: Precision@50 0.24 · Logistic regression: 0.40 · Random forest: 0.68
- My transparent W4 rule (in-sample, descriptive): Precision@50 0.36 — weaker than the forest,
  which is exactly why the queue carries a reason code a human can check.
- Honest limit: precision@50 of 0.68 means roughly 1 in 3 flagged pages may not be declining.
  The queue is a starting list for review, not an automatic instruction.

## Case 2 — Hustleton traffic (structured problem solving)

**Problem.** Fictional mayor: average rush-hour commute ~60 minutes, target 30 minutes in
5 years, traffic worsening, public-transport share fallen 55% → 20% (2021–23) while cars rose
30% → 55%.

**Decisions I took.** Wrote a SMART problem statement first; built a MECE issue tree
(A car/taxi trip volume, B road capacity/flow, C public-transport viability, each with two
sub-issues); prioritised by impact × feasibility instead of jumping to solutions.
Priorities: PT quality at rush hour (C2) and PT coverage/hours gaps (C1).

**Outcome.** A submitted one-page-equivalent case answer (SMART statement + tree +
prioritisation) marking the full Case Assignment component complete. Lesson applied:
define the problem before proposing fixes.

## Case 3 — Local research-scout agent (automation/agent build)

**Problem.** Finding grounded answers across a growing local workspace (docs, notebooks,
CSVs) by hand is slow and error-prone; chat answers without sources cannot be trusted.

**Decisions I took.** Built a small MCP server exposing workspace-scoped tools
(`search_text`, `read_file`, `list_files`, `csv_stats`) and a scripted client that must cite
the file it used. No external uploads, no API keys invented.

**Outcome.** End-to-end runs answering real questions from FlyRank docs/data with file
citations, plus a refusal outside the workspace scope. Limits documented in the build log
(deterministic scout, not a general LLM agent).

---

## Before / after — one piece rewritten in my voice

**Before (generic):**
> "Leveraging cutting-edge AI-driven synergies, this innovative solution empowers stakeholders
> to proactively streamline workflows and unlock unprecedented value across the ecosystem."

**After (my voice):**
> "This ranks your pages by which ones to refresh first, shows the one reason per page, and
> was tested on clients it had never seen: 34 of its top 50 flags were right."

Why the edit matters: the first version claims everything and proves nothing. The second
names the output, the check, and the measured hit rate — a reader can verify or argue with it.
