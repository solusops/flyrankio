# FL-01 — AI Workflow Audit and Tool Setup (Week 1 · AI Fluency)

## 1. Workflow audit — 15 recurring tasks from my real week

Classification key (based on Ethan Mollick's task-classification idea):
**Just me** = I do/deceide it myself · **Delegate to AI (with my review)** =
AI drafts/runs it, I check · **Collaborate** = human + AI iterate together ·
**Fully automate** = a deterministic/system step runs it, I only monitor exceptions.

| # | Recurring task | Classification | One-line rationale |
|---|---|---|---|
| 1 | Learning ML concepts from docs/notebooks (e.g. leakage, holdout splits) | Collaborate | AI as tutor explains and quizzes me, but I must be able to re-derive it unaided. |
| 2 | Debugging notebook/pipeline errors | Collaborate | AI suggests likely causes fast; I run and verify each fix myself. |
| 3 | Summarising articles/papers into source-grounded notes | Delegate to AI (with review) | Mechanical compression is delegable if every claim stays traceable to the source text. |
| 4 | Framing an analysis problem (task type, target, metric) | Collaborate | The judgement is the work; AI can challenge options but must not silently choose the frame. |
| 5 | Deciding final claims/recommendations I stand behind | **Just me** | My name is on the claim; accountability cannot be delegated. |
| 6 | Boilerplate code (data loading, plots, file handling) | Delegate to AI (with review) | Pattern code is low-risk if I read it and test the output numbers. |
| 7 | Checking my own code logic before trusting results | **Just me** | I must understand the checks myself — an unchecked check is no check. |
| 8 | Drafting routine messages/emails to mentors or team | Delegate to AI (with review) | Tone/format help is fine, but I write the actual ask and press send. |
| 9 | Recording experiment results in a tracking table | Delegate to AI (with review) | AI can structure the table; I verify each number against the run output. |
| 10 | Finding references/examples for a topic | Delegate to AI (with review) | Good for discovery across many sources; I verify quality/relevance before citing. |
| 11 | Formatting documents/slides for presentation | Delegate to AI (with review) | Layout mechanics delegate well; content decisions stay mine. |
| 12 | Choosing data-cleaning treatments (missing values, outliers) | Collaborate | Options/trade-offs benefit from AI input, but the choice changes results so I decide. |
| 13 | Weekly metrics snapshot of a finished pipeline (run + collect key numbers) | Fully automate | Deterministic script, same inputs every time; I only review anomalies. |
| 14 | Planning my week (priorities, timeboxing) | Collaborate | AI can surface conflicts from my list; I set the priorities. |
| 15 | Personal learning reflection / journal | **Just me** | Reflection only counts if it is genuinely my own words. |

Honest "just me" count: **3** (tasks 5, 7, 15) — each because accountability,
verification, or authenticity is the point of the task.

## 2. Three target tasks (reused in FL-02 → FL-04)

### Target 1 — Source-grounded study notes
Turn a course doc/paper/notebook section into revision notes I can test myself from.
**"Done well" = measurable:** ≤ 1 page; every substantive claim traceable to a named
source section; zero invented facts/numbers (spot-check 5 claims against source);
includes 5 self-test questions; produced in < 30 minutes.

### Target 2 — Ranked refresh-queue analysis (ML lane work)
Frame a FlyRank search-data question, build features with no label leakage, a rule
baseline, and a model comparison in one executed notebook.
**"Done well" = measurable:** task/target/metric named up front; client-holdout (or
time-aware) split stated; baseline vs model compared on the *same* split and
Precision@50; top-10 reviewed with "what would make it wrong"; notebook runs
top-to-bottom with no errors.

### Target 3 — Portfolio & agent build iterations
Draft/iterate website copy, page structure, and agent prompts as I build.
**"Done well" = measurable:** each iteration states the single change made and why;
output checked against the identity kit/voice card; nothing published without my
read-through; a working preview exists locally after every iteration.

## 3. Tool setup

Required free toolkit and local-first status (no accounts were created from this
workspace, per the no-upload instruction — this is the prepared setup record):

- [ ] Claude account — *account step left for the owner; nothing uploaded*
- [ ] ChatGPT account — *account step left for the owner*
- [ ] Anthropic Academy — *enrol in "AI Fluency: Framework & Foundations", complete ≥ module 1* (owner step)
- [x] Local AI workflow ready: this workspace + uv/Python toolchain (`I:\FlyRankio\.venv`)
- [x] Claude Project configuration prepared (below) — paste into Claude Projects when the account step is done

Evidence substitute for the portal-requested screenshot: `claude-project-instructions.md`
in this folder (exact project name, custom instructions, and first prompt) + the
pressure-test transcript in `../W01-draw-the-path/`.

## 4. Claude Project — custom instructions (prepared)

**Project name:** `Anshuman — FlyRank Portfolio & ML Internship`

**Custom instructions (paste-ready):**

> You are working with Anshuman Singh, an ML-track intern (FlyRank AI Internship:
> Machine Learning specialization + AI Fluency track). Tone: direct, warm,
> plain-spoken, evidence-first, no buzzwords. Always prefer: (1) show the number and
> where it came from, (2) name what would change your mind, (3) keep claims honest —
> "observed / measured / directional", never overstated. Act as a tutor: explain
> first, give the answer second, and ask one checking question. Current goals:
> finish Week 1–5 artefacts locally (ML notebooks + AI-fluency portfolio/agent),
> with honest validation — no leakage, no invented results.

Full text: `claude-project-instructions.md`.
