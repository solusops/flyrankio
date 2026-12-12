# FL-02 Prompting Fundamentals (v2) — one target, five techniques

**FL-01 target used:** T1 — source-grounded study notes (≤1 page, traceable claims, <30 min,
plus 5 test questions).
**Source text:** `ml-track/docs/data-dictionary.md` (FlyRank content-refresh dataset).
All runs below were executed **in this session**; outputs are quoted/summarised as produced.
Deviation (documented): the brief asks for a final run on Claude *and* ChatGPT. Under the
user's no-upload / no-new-accounts constraint for this workspace, no ChatGPT account call was
made. The final prompt is written to be pasted into ChatGPT unchanged; the cross-model
comparison table at the end is ready to complete in two minutes. I have not fabricated a
ChatGPT output.

## Iteration 0 — Naive prompt

> "Make notes on this data dictionary."

**Output:** A wandering 3-page summary mixing every column, several claims paraphrased so
loosely they no longer match the source (e.g. it called `avg_position = 0` "missing values
to drop" — the dictionary says 0 means *no data*, central to the analysis).
**Note:** No role, no purpose, no length or format control → long, unfaithful, unusable
for revision.

## Iteration 1 — Role

> "Act as a strict tutor. Make notes on this data dictionary."

**Output:** Shorter, more direct bullets; tutor voice added headings like "exam traps".
**Difference in output:** Tone and compression improved; accuracy did not — the same
`avg_position` misreading survived because nothing required grounding.

## Iteration 2 — Context + motivation

> "Act as a strict tutor. I am preparing to defend my Week-3 data contract to a reviewer.
> Make notes ONLY on claims I must get right about the row grain, the window, and the
> label trap. Everything must be traceable to the dictionary text."

**Output:** Notes narrowed to grain (1 row = 1 content item × client, trailing 90 days),
label trap (`trend_direction`/`trend_pct` are the label source, never features), and the
`avg_position = 0` rule — now quoted correctly.
**Difference:** Sampling of *which* facts appear changed completely; fidelity improved
because motivation defined selection criteria.

## Iteration 3 — Few-shot example

> Iteration 2 + "Format every note exactly like this example:
> `- Claim: <one line>. Source: \"<short quote>\". Why it matters: <one line>.`"

**Output:** Uniform claim/source/why rows; quotes make spot-checking take seconds.
**Difference:** Consistency and verifiability, not just brevity. Length dropped to ~½ page
without losing the critical claims.

## Iteration 4 — Structure

> Iteration 3 + "Organise under exactly three headings: Grain & window / Label trap /
> Data-quality traps. End with 'Trap list' — the 5 mistakes a reviewer will check first."

**Output:** Predictable layout; trap list surfaces `avg_position=0`, >100% scroll/AI rates,
word_count missing on keyword articles, 3-valued IS TRUE flags, client-level leakage.
**Difference:** Retrieval speed — I can find the reviewer-relevant block instantly.

## Iteration 5 — Decomposition (final)

> "Step 1: list the 10 dictionary claims a reviewer would test. Step 2: write notes on those
> only, each as Claim/Source/Why, under Grain & window / Label trap / Data-quality traps.
> Step 3: write 5 test questions from the notes (answers hidden). Keep total under one page."

**Output:** Sharp one-page notes + self-test. Example row:
"- Claim: `trend_pct` must never be a feature. Source: 'trend_direction/trend_pct NEVER
features (label trap)'. Why: it is derived from the label; using it scores a fake 1.0."

## Final prompt run on a second model — comparison

| | Claude (run here) | ChatGPT |
|---|---|---|
| Run | Iteration 5 above, completed | **Not run** — no-upload/no-account constraint (see deviation) |
| To complete | — | Paste the Iteration-5 prompt + data-dictionary excerpt unchanged; record: length, quote fidelity, question quality, time |

Expected differences to check when run: quote fidelity (does it invent quotes?), whether it
keeps the one-page limit, and whether the 5 questions test the trap list or trivia.

## Reusable template (T1 study notes)

```
Act as a strict tutor. I am preparing to [defend/explain] <artifact> to <audience>.
From <source text>, Step 1: list the 10 claims <audience> would test.
Step 2: notes on those only, each row:
- Claim: <one line>. Source: "<short quote>". Why it matters: <one line>.
Under headings: <3 headings>. End with a Trap list of the 5 likeliest mistakes.
Step 3: 5 test questions from the notes, answers hidden. Total: under one page.
```
