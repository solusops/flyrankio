# ML-01 — Run the Starter Notebooks (Week 1 · Machine Learning) — local run log

Local execution (uv env at `I:\FlyRankio\.venv`, Python 3.12) — no GitHub copy,
Colab, or Hugging Face account step was taken (workspace no-upload rule). The
portal deliverable substitute is this folder + the executed notebooks in
`ml-track/notebooks/` with outputs saved in-file.

## What was run

- Cloned `flyrank-bih/flyrank-ml-internship-starter` to `I:\FlyRankio\ml-track`
- `uv sync` (root `pyproject.toml`) → pandas / scikit-learn / duckdb / matplotlib stack
- Reference pipeline: `python scripts/run_all.py` (all 5 steps, ~1 min)
- Notebook 01 executed top-to-bottom (`notebooks/01_first_look_and_discovery.ipynb`)
- Notebook 02 executed top-to-bottom (`notebooks/02_your_first_readable_model.ipynb`)

## Measured results (client-holdout, from `outputs/model_results.json`)

| Ranking | Precision@20 | Precision@50 | Precision@100 | ROC-AUC |
|---|---|---|---|---|
| Hand-written rule baseline | 0.15 | **0.24** | 0.36 | 0.627 |
| Logistic regression | 0.35 | 0.40 | 0.44 | 0.700 |
| Random forest | 0.70 | **0.68** | 0.70 | 0.747 |

The learned model beats the hand rule roughly **2.8×** at Precision@50 (34 vs 12
of the top 50). Split discipline mirrors the later assignments: pages from a
client are never in both train and test.

## Discoveries reproduced live (notebook 01)

- **A:** `search_volume` vs `impressions_90d` correlation ≈ **0.001** — keyword
  volume barely predicts the traffic a page gets.
- **B:** mean CTR collapses by position tier (page_1 0.355% → deep 0.055%,
  impressions ≥ 100).
- **C:** median word count is nearly identical for declining vs growing pages
  (2,909 vs 2,848) — length is not the lever.

## "Your turn" cell (attempted, in notebook 01)

Tested "older pages are more likely declining" via `age_tier`: declining share
falls monotonically — 31–90d **66.9%** (n=492), 91–180d 62.6%, 181–365d 51.5%,
365d+ **42.6%**. Directional reading only: survivorship (old pages that survived
a year) is a rival explanation, so this is decision-support, not causal.

## Deliberately not done (external steps)

- GitHub template copy + Colab "Save a copy in GitHub" (would be an upload)
- Hugging Face account + warehouse access request (needed Week 3; see ML-04 log)
