# FlyRank Internship — Local Workspace (Weeks 1–8+, all 36 cards)

Owner: Anshuman Singh · Track: Machine Learning (specialization) + AI Fluency
Location: `I:\FlyRankio` (everything is performed locally here)

**Submission status:** this workspace is published to GitHub as a monorepo
(`github.com/solusops/flyrankio`) so every artefact is version-controlled in one place.
Nothing has been submitted to the FlyRank portal and no live deploy (GitHub Pages/hosting)
has been enabled — both happen only after explicit owner confirmation. Where an
assignment's portal brief expects an external account, a live URL, a screenshot of a
configured service, or a deployed paper URL, this workspace contains the complete local
artefact plus a note naming the exact external step that is still pending.

## Environment (uv)

- Root uv project: `pyproject.toml` + `.python-version` (Python 3.12) → `uv sync` creates `I:\FlyRankio\.venv`
- Run anything with: `uv run python ...` from this folder (set `PYTHONIOENCODING=utf-8` on Windows consoles)
- ML starter repo (cloned locally, unmodified except `work/`): `ml-track/`

## Repository

- Remote: `github.com/solusops/flyrankio` (public, branch `main`) — one monorepo for the
  whole internship. `ml-track/` is flattened into it (starter clone of
  `flyrank-bih/flyrank-ml-internship-starter` @ `882b73e`; its nested `.git` was removed
  so the notebooks and work artefacts version together with the rest).
- Layout: `assignments/` (Week 1–8 documents) · `ml-track/` (pipeline, notebooks, paper)
  · `agent/` (MCP server + research scout) · `workflow/` (FL-04 pipeline)
  · `website/` (portfolio site + contact server) · `tools/` (build/audit/test scripts).
- Deliberately not committed (regenerable/runtime): `.venv/`, `website/data/`,
  `ml-track/data/processed/`, `ml-track/work/outputs/*.csv` (notebooks regenerate the
  queues; metrics JSONs are kept), `agent/runs/transcript.txt` (eval JSON kept).
- `claude-academy-progress.md` is a pre-existing workspace progress log, included as-is.

## Assignment index

| Code | Assignment | Local artefact | Status |
|---|---|---|---|
| ML-01 | Run the Starter Notebooks | `ml-track/notebooks/01…`, `02…` (executed) + `assignments/W01-ML01-starter-notebooks/` | Done locally |
| FL-01 | AI Workflow Audit and Tool Setup | `assignments/W01-FL01-workflow-audit/` | Done locally* |
| — | Draw the Path: Portfolio Sitemap + Toolkit | `assignments/W01-draw-the-path/` | Done locally* |
| — | What Are You Proving? | `assignments/W01-what-are-you-proving/` | Done locally |
| ML-02 | Research Question and Provisional Lane | `ml-track/work/notebooks/w01_research_question.ipynb` (executed, Lane 2) | Done locally |
| — | Frame It as Cases | `assignments/W02-frame-it-as-cases/` | Done locally |
| — | The Prompt Ladder | `assignments/W02-prompt-ladder/` | Done locally |
| FL-02 | Prompting Fundamentals on Real Tasks v2 | `assignments/W02-FL02-prompting-fundamentals/` | Done locally* |
| ML-03 | Frame Your Lane as an ML Task | `ml-track/work/notebooks/w02_ml_task_framing.ipynb` (executed) | Done locally |
| — | Consistency, Not Talent | `assignments/W03-consistency-not-talent/` | Done locally |
| — | Decide Once: Build Your Identity Kit | `assignments/W03-identity-kit/` (html kit, preview png, logo/favicon svg, style note) | Done locally |
| — | Kill Your Darlings: Curate Your Images | `assignments/W03-kill-your-darlings/` (curation + real chart/sitemap + generated textures) | Done locally* |
| — | The Through-Line: Map Content & CTAs | `assignments/W03-through-line/` | Done locally |
| ML-04 | Search Intelligence Data Contract | `ml-track/work/notebooks/w03_data_contract.ipynb` (executed) | Done locally* |
| — | Three Roads: Choose Your Stack with AI | `assignments/W04-three-roads/` | Done locally |
| — | Empty but Live: Ship a Blank Page | `website/` (local preview) + `assignments/W04-empty-but-live/` | Local only* |
| FL-04 | Ship an Automation Workflow v2 | `workflow/` + `assignments/W04-FL04-workflow/` | Done locally |
| FL-05 | Agent Concepts and MCP Basics | `agent/` (MCP server + client evidence) + `assignments/W04-FL05-agent-concepts/` | Done locally |
| ML-07 | Baseline Action Score and Top-10 Review | `ml-track/work/notebooks/w04_baseline_score.ipynb` (executed) + `ml-track/work/outputs/baseline_action_score.csv` | Done locally |
| — | Explain It Like You Built It | `assignments/W05-explain-it/` | Done locally |
| FL-06 | Design Your Personal Agent | `assignments/W05-FL06-design-agent/` | Done locally |
| FL-07 | Build the Agent | `agent/` (research-scout agent, eval 5/5) + `assignments/W05-FL07-build-agent/` | Done locally* |
| PF-04 | Personal Website Live on the FlyRank Domain | `website/` + `assignments/W05-PF04-personal-website/` (DNS walkthrough) | Local only* |
| ML-08 | Capstone Modeling Lane | `ml-track/work/notebooks/w05_model.ipynb` (executed) + `assignments/W05-ML08-capstone-modeling/paper-reflection.md` | Done locally |
| — | Make It Do Something | `website/server.py` (contact backend) + `assignments/W06-make-it-do-something/explainer.md` | Done locally* |
| — | Open It on Your Phone | `tools/audit_site.py` (before/after) + `assignments/W06-open-phone/fix-log.md` | Done locally* |
| — | Survive the Crit | `assignments/W06-survive-crit/crit.md` (must-fixes applied) | Done locally* |
| ML-09 | Validation and Research Claim Audit | `ml-track/work/notebooks/w06_validation_audit.ipynb` (executed) | Done locally |
| — | Break Your Own Site | `tools/test_contact_form.py` (12/12) + `assignments/W07-break-site/break-log.md` | Done locally* |
| — | Plant Your Flag: Domain + Badge | `assignments/W07-plant-flag/launch-checklist.md` + badge placeholder/`/api/stats` in `website/` | Local only* |
| ML-10 | Content Action Playbook | `ml-track/work/notebooks/w07_action_playbook.ipynb` + `work/outputs/content_action_playbook.csv` + figures | Done locally |
| — | Show It / Tell the Story (FL-09+FL-10) | `assignments/W08-show-it/` (retrospective, hours log, demo.mp4 3m48s, final package) | Done locally* |
| — | The Plan to Keep Building | `assignments/W08-plan-keep-building/` (+ weekly-reminder.ics) | Done locally |
| FL-09 | Documentation and Demo Video | `agent/README.md` + `assignments/W08-show-it/demo-script.md`/`demo.mp4` | Done locally* |
| ML-11 | Ship the Paper | `ml-track/work/notebooks/capstone.ipynb` + `ml-track/work/paper/index.html` + `ml-track/submission/paper_url.txt` | Local only* |
| ML-12 | Tell the Story | Capstone closing cells (demo outline + shareable cuts) + paper abstract/intro | Done locally |

\* Local-only deviation documented inside that assignment folder (external account /
live deploy / gated-data token / cross-model run / real headshot deliberately not done
under the no-upload instruction).

## How to verify quickly

```powershell
cd I:\FlyRankio
$env:PYTHONUTF8=1
uv run python ml-track/scripts/run_all.py     # ML reference pipeline: P@50 base .24 / logreg .40 / RF .68
uv run python workflow/run_workflow.py README.md assignments/W02-frame-it-as-cases/cases.md   # FL-04 (5 inputs in walkthrough)
uv run python agent/research_scout.py         # FL-07 eval cases -> agent/runs/eval_results.json (5/5 PASS)
uv run jupyter nbconvert --to notebook --execute --inplace ml-track/work/notebooks/w01_research_question.ipynb ml-track/work/notebooks/w06_validation_audit.ipynb ml-track/work/notebooks/w07_action_playbook.ipynb ml-track/work/notebooks/capstone.ipynb
uv run python website/server.py 8765          # website + contact backend -> http://127.0.0.1:8765 (verified 200 + form 201)
uv run python tools/test_contact_form.py      # W07 break tests (12/12, temp data dir)
uv run python tools/audit_site.py             # W06 audit -> website/audit-results.json
uv run python tools/build_paper.py            # ML-11 paper -> ml-track/work/paper/index.html + paper_url.txt
uv run python tools/make_demo_video.py        # FL-09 demo -> assignments/W08-show-it/demo.mp4 (3m48s)
```

Key measured evidence: ML holdout Precision@50 baseline 0.24 / logistic 0.40 / decision-tree
0.68 / random-forest 0.68 (`ml-track/work/outputs/w05_model_metrics.json`); workflow 5/5 runs
OK (`workflow/outputs/runs.json`); agent eval 5/5 PASS (`agent/runs/eval_results.json` +
raw `agent/runs/transcript.txt`); website served locally HTTP 200 with sticky-header/
scrollspy verified in-browser.
