# FL-04 — Shipped Automation Workflow: Markdown briefs (`workflow/run_workflow.py`)

**Pipeline chosen:** source-grounded notes/briefs (gather → synthesise → draft → review →
format). Deterministic and extractive: every line in an output brief is copied from the
source, so claims stay traceable.

```
 in.md ──▶ GATHER ──▶ SYNTHESISE ──▶ DRAFT ──▶ REVIEW ──▶ FORMAT ──▶ out.brief.md
           read file   headings,      template   flags:     + runs.json
           (scoped)    1st sentences, brief from  no H1 /   (timings)
                       number lines,  extracts    short /
                       keywords                     no evidence
```

**Config:** CLI paths only (`uv run python workflow/run_workflow.py <files…>`), workspace-
scoped (refuses outside `I:\FlyRankio`), outputs to `workflow/outputs/`, manual baseline
estimate 15 min/file (documented in code as an estimate).

## Five real runs (measured machine time; `workflow/outputs/runs.json`)

| Input | Output | Words | Review flags |
|---|---|---|---|
| `README.md` | `workflow/outputs/README.brief.md` | (see runs.json) | 0 |
| `assignments/W02-frame-it-as-cases/cases.md` | `cases.brief.md` | (see runs.json) | 0 |
| `assignments/W03-consistency-not-talent/consistency.md` | `consistency.brief.md` | (see runs.json) | 0 |
| `assignments/W01-FL01-workflow-audit/workflow-audit.md` | `workflow-audit.brief.md` | (see runs.json) | 0 |
| `ml-track/docs/data-dictionary.md` | `data-dictionary.brief.md` | (see runs.json) | 0 |

Machine time per file: milliseconds (printed `0.00s` at 2 d.p.; exact values in `runs.json`).
**Time saved (honest arithmetic):** manual estimate 5 × 15 min = **75 min**; machine ≈ 0 min;
realistic net saving after my human spot-check of each brief ≈ **60 min** — the workflow
removes reading/copying labour, not judgement.

## Where it breaks / human-check points (found by reading outputs)

- **Review flags = 0/5:** the review step is structural only (H1 present? length? numbers?).
  Well-formed docs pass cleanly, so "no flags" must never be read as "brief is correct".
  Human spot-checks quotes against source (stated in every output footer).
- **First-sentence extraction** can lift a weak sentence (e.g. a lead-in clause) — the
  synthesise step is extractive, not semantic; it cannot rephrase or prioritise by meaning.
- **Evidence lines capped at 8** and keyword ranking is frequency-based — a rare but crucial
  number can be crowded out. Check the source's own tables for anything load-bearing.
- **Fixed order, fixed steps:** if the source format changes (PDF, HTML), gather/synthesise
  must be rewritten. That rigidity is what makes this a *workflow*; FL-05 covers the agent
  upgrade (question-driven tool choice) built on the same workspace tools.
