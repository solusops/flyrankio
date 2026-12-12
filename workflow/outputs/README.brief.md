# Brief: FlyRank Internship — Local Workspace (Week 1–5)

Source: `README.md` · 600 words · 
Keywords: locally, done, assignments, agent, track, python, local, notebooks

## Key points (extracted first sentences)
- Owner: Anshuman Singh · Track: Machine Learning (specialization) + AI Fluency Location: `I:\FlyRankio` (everything is performed locally here)
- No-upload rule (per task instruction):** nothing is submitted to the FlyRank portal, no GitHub/Netlify/etc.
- Root uv project: `pyproject.toml` + `.python-version` (Python 3.12) → `uv sync` creates `I:\FlyRankio\.venv` Run anything with: `uv run python ...` from this folder (set `PYTHONIOENCODING=utf-8` on Windows consoles) ML starter repo (cloned locally, unmodified except `work/`): `ml-track/`
- | Code | Assignment | Local artefact | Status | |---|---|---|---| | ML-01 | Run the Starter Notebooks | `ml-track/notebooks/01…`, `02…` (executed) + `assignments/W01-ML01-starter-notebooks/` | Done locally | | FL-01 | AI Workflow Audit and Tool Setup | `assignments/W01-FL01-workflow-audit/` | Done locally* | | — | Draw the Path: Portfolio Sitemap + Toolkit | `assignments/W01-draw-the-path/` | Done locally* | | — | What Are You Proving?
- \* Local-only deviation documented inside that assignment folder (external account / live deploy / gated-data token / cross-model run / real headshot deliberately not done under the no-upload instruction).
- ```powershell cd I:\FlyRankio uv run python scripts/run_all.py            # ML reference pipeline (in ml-track/) uv run python workflow/run_pipeline.py --help uv run python agent/run_mcp_tasks.py        # FL-05 three MCP tasks uv run python agent/research_scout.py "your question" uv run python -m http.server 8000 --directory website   # then http://localhost:8000 ```

## Evidence lines (contain numbers)
- # FlyRank Internship — Local Workspace (Week 1–5)
- Root uv project: `pyproject.toml` + `.python-version` (Python 3.12) → `uv sync` creates `I:\FlyRankio\.venv`
- Run anything with: `uv run python ...` from this folder (set `PYTHONIOENCODING=utf-8` on Windows consoles)
- | ML-01 | Run the Starter Notebooks | `ml-track/notebooks/01…`, `02…` (executed) + `assignments/W01-ML01-starter-notebooks/` | Done locally |
- | FL-01 | AI Workflow Audit and Tool Setup | `assignments/W01-FL01-workflow-audit/` | Done locally* |
- | — | Draw the Path: Portfolio Sitemap + Toolkit | `assignments/W01-draw-the-path/` | Done locally* |
- | — | What Are You Proving? | `assignments/W01-what-are-you-proving/` | Done locally |
- | ML-02 | Research Question and Provisional Lane | — | **Skipped per instruction ("except research")** |

## Structure
- # FlyRank Internship — Local Workspace (Week 1–5)
- ## Environment (uv)
- ## Assignment index
- ## How to verify quickly

## Review flags (human check needed)
- None. Spot-check quotes against source.
