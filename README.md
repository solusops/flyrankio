# FlyRank Internship

Anshuman Singh. Machine Learning track plus AI Fluency. Weeks 1 to 8.

## Key results

- Client-holdout Precision@50: baseline rule 0.22, logistic regression 0.40, decision tree 0.68, random forest 0.68.
- Random row split scores 0.98 on the same forest. Grouped-by-client is the honest split.
- Adding the label-derived column `trend_pct` jumps a tree from 0.68 to a fake-perfect 1.00. It is excluded from all features.
- Research scout agent: 5/5 eval cases pass, with file citations and an outside-workspace refusal.
- Contact form backend: 12/12 break tests pass. Website audit: all checks pass after fixes.
- Capstone paper: `work/paper/index.html` (9 sections, 5-sentence abstract).

## Structure

- `notebooks/` - starter notebooks 01 to 03 (executed)
- `work/notebooks/` - assignment notebooks w01 to w07 plus capstone (executed)
- `work/outputs/` - metrics JSONs and exports (large queue CSVs regenerate from notebooks)
- `work/figures/` - paper figures
- `work/paper/` - capstone paper page
- `scripts/` - ML pipeline (prepare, baseline, train, evaluate, report)
- `data/raw/` - anonymized starter dataset (30,000 rows, 32 clients)
- `docs/` - data dictionary, guides, starter README, academy progress log
- `skills/` - task skills for AI assistants
- `assignments/` - week-by-week assignment documents (W01 to W08)
- `agent/` - MCP server (4 tools) and research scout client
- `workflow/` - brief-making pipeline (FL-04)
- `website/` - one-page portfolio site plus contact-form server
- `submission/` - `paper_url.txt`
- `tools/` - build, audit and test scripts

## Run

```powershell
uv sync
uv run python scripts/run_all.py
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_first_look_and_discovery.ipynb notebooks/02_your_first_readable_model.ipynb work/notebooks/w02_ml_task_framing.ipynb work/notebooks/w03_data_contract.ipynb work/notebooks/w04_baseline_score.ipynb work/notebooks/w05_model.ipynb work/notebooks/w06_validation_audit.ipynb work/notebooks/w07_action_playbook.ipynb work/notebooks/capstone.ipynb
uv run python workflow/run_workflow.py <file.md>
uv run python agent/research_scout.py
uv run python website/server.py 8765
uv run python tools/test_contact_form.py
uv run python tools/audit_site.py
uv run python tools/build_paper.py
```

## Data credit

Built on the FlyRank ML Internship dataset. Starter code from
`github.com/flyrank-bih/flyrank-ml-internship-starter`, flattened into this repo.
