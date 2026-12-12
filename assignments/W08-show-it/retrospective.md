# Retrospective — for my Week-1 self

Dear Week-1 me,

You set out to prove one sentence: that you can turn messy search-performance data
into a ranked, evidence-backed refresh queue showing exactly which pages to fix first,
and why. Eight weeks later, the honest version of that sentence is on your website,
your capstone paper states it with measured limits, and — more usefully — you can
rerun every number that supports it from the notebooks in `ml-track/`. This is what
actually happened, what changed while doing it, and what I would protect next time.

**What I set out to do.** Run the starter notebooks, frame the work as one ML task,
build a baseline queue an editor could act on, then improve it with real models on an
honest split. Around that spine, the AI Fluency track asked for a portfolio that frames
the work without upstaging it: one claim, three cases, one action for the reader.

**What changed.** Three things surprised me. First, the hardest part was never the
model. It was the label: `trend_direction` and `trend_pct` look like gift features
until you realise they are computed from the answer, at which point a "perfect" score
(1.00 in my leakage test) becomes evidence of cheating, not skill. Week 6 made the
second surprise undeniable: the same forest scores 0.98 on a random row split and
0.68 grouped by client. The gap between those numbers is the gap between recognising
clients and learning anything transferable — and most casual ML demos never show you
the second number. Third, the portfolio work inverted my instinct. I wanted to polish
pages; the crit taught me to shorten them. The final site is plainer than the Week-3
kit I imagined, and better: glossed jargon, numbers a cold reader can check, and one
action (a working contact form) instead of five exits.

**Three transferable learnings.** (1) *Name the decision before the model.* Every
good week started from "who acts, on what list, at what cost if wrong" — the metric
(Precision@50) fell out of that sentence, not out of a library. (2) *Audit before
you optimise.* The data contract, the leakage hunt and the grouped-split rerun each
found a way my earlier numbers were lying to me; none of that required a bigger model,
just harder questions. (3) *Ship the checkable artefact.* A queue with a reason code
per row, an agent that must cite its file, a form that refuses garbage loudly — tools
people can verify beat claims people must trust.

**What I would do differently.** I would read the research paper in Week 1 instead of
Week 5; its evidence standard (direct comparisons first, ML as exploratory appendix)
would have saved me presenting model scores with more confidence than their design
supported. I would also protect the boring cadence earlier — contract, audit, baseline,
model, playbook — because each week genuinely did stand on the previous one's checks.

**Next build.** Deploy the paper and site publicly, embed the graduate badge when issued,
and swap the scout's rule-based planner for an LLM planner behind the same eval cases
and workspace guardrails. The measure of that build will not be a demo that sounds
fluent; it will be the same five cases passing, with citations, on the first run.

You were right about the claim. You were wrong about how much of the work would be
proving you were allowed to make it. That proving — grouped splits, leakage tests,
break-tests, honest limits — turned out to be the portfolio.

— Week 8

*(Build-in-public post draft: "Eight weeks ago I claimed I could rank which search pages to refresh first. This week I shipped the proof: a client-holdout study where the honest score is 0.68 — and the dishonest one was 0.98. The gap between those numbers is the whole lesson. Paper, playbook and code in my portfolio; demo video narrated, limitations included.")*
