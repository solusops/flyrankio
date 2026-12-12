# Brief: Frame It as Cases — Anshuman Singh

Source: `assignments\W02-frame-it-as-cases\cases.md` · 644 words · 
Keywords: problem, case, first, voice, client, page, refresh, queue

## Key points (extracted first sentences)
- Voice card: **direct, warm, plain-spoken, evidence-first, no buzzwords** (full card in `voice-card.md`; also pasted into the Claude Project instructions)
- I turn messy search and content data into ranked action lists a lead can act on this week.
- Email: anshuman.su.dev@gmail.com · Page: see `website/` (local build).
- Problem.** A content/search team has thousands of pages, limited editor time, and no agreed order for what to refresh first.
- Decisions I took.** Framed it as *ranking*, not classification: the output is an ordered queue with one reason code per page (e.g.
- Outcome (measured, client holdout).** Hand baseline rule: Precision@50 0.24 · Logistic regression: 0.40 · Random forest: 0.68 My transparent W4 rule (in-sample, descriptive): Precision@50 0.36 — weaker than the forest, which is exactly why the queue carries a reason code a human can check.

## Evidence lines (contain numbers)
- My recent work: a client-holdout ML pipeline on 30,000 content items that beats a hand rule
- (Precision@50 0.68 vs 0.24 baseline), a structured problem-solving case for a fictional city,
- One ask: book a 20-minute review of a ranked refresh queue built from your content.
- ## Case 1 — Ranked refresh queue from search data (strongest case, shown first)
- Split train/test by *client* (27,675 / 2,325 rows), never by row — rows from the same client
- scores a fake-perfect 1.0; that is leakage, not skill.
- Hand baseline rule: Precision@50 0.24 · Logistic regression: 0.40 · Random forest: 0.68
- My transparent W4 rule (in-sample, descriptive): Precision@50 0.36 — weaker than the forest,

## Structure
- # Frame It as Cases — Anshuman Singh
- ## Bio (own voice)
- ## Contact copy
- ## Case 1 — Ranked refresh queue from search data (strongest case, shown first)
- ## Case 2 — Hustleton traffic (structured problem solving)
- ## Case 3 — Local research-scout agent (automation/agent build)
- ## Before / after — one piece rewritten in my voice

## Review flags (human check needed)
- None. Spot-check quotes against source.
