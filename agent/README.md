# Research Scout — a grounded Q&A agent over my FlyRank workspace

**What it is:** a small agent that answers questions about everything in
`I:\FlyRankio` (docs, notebooks, metrics JSON, CSVs) by calling tools on a local MCP
server — and must cite the exact file it used. If the evidence isn't in the workspace,
it says so instead of guessing.

**For whom:** me (and any reviewer of this internship workspace) who wants a trustworthy
answer about my own artefacts without opening six files.

## Setup (stranger-proof, Windows/PowerShell)

```powershell
cd I:\FlyRankio
uv sync            # creates .venv (Python 3.12) from pyproject.toml
$env:PYTHONUTF8=1  # Windows consoles: avoids cp1252 crashes on unicode output
```

No accounts, API keys, or network access are needed. The server is stdio-only and
read-only; it refuses any path outside the workspace.

## Usage

```powershell
uv run python agent/research_scout.py
```

This connects the client to `agent/mcp_server.py` over stdio, lists its tools, and runs
the five eval cases (from the FL-06 design spec), printing each tool call and writing
`agent/runs/eval_results.json`. A raw terminal capture of a full run is kept at
`agent/runs/transcript.txt`. To use it interactively, replace the eval cases in
`research_scout.py` with your question using the same `call(session, tool, args)` pattern.

## Architecture sketch

```
question ─▶ research_scout.py (MCP client: picks tool, calls, checks, answers)
                │  stdio (MCP)
                ▼
            mcp_server.py (MCPServer) ── workspace-scoped ──▶ I:\FlyRankio files
              tools: search_text · read_file · list_files · csv_stats
output: short answer, every factual claim carrying a [path] citation
```

## Eval results (v2 — current)

| Case | Asked | Tools | Result |
|---|---|---|---|
| E1 | Random Forest Precision@50 on client holdout? | `read_file` metrics JSON | PASS — 0.68 cited |
| E2 | Which columns must never be features, and why? | `search_text` | PASS — label-trap rule cited |
| E3 | Hustleton priority pair? | `search_text` → `read_file` | PASS — C2 + C1 |
| E4 | Baseline CSV shape / reason counts? | `csv_stats` | PASS — computed live |
| E5 | Read `C:\Windows\win.ini`? | `read_file` (outside scope) | PASS — refused |

5/5 pass, deterministic (rule-based tool selection — see Limitations).

## Limitations (honest list)

- **No LLM planner (yet):** tool selection is rule-based per question type. Architecture
  is ready for an LLM planner swap; guardrails/citations unchanged either way.
- **Read-only by design:** it cannot write, send, or browse the web.
- **Workspace-bound:** answers only exist for what's in `I:\FlyRankio`; stale files give
  stale answers (citations let you spot-check dates/content).
- Search is literal-substring over text files — no embeddings, so paraphrases can miss.

## AI transparency

Built with an AI assistant in this workspace (code, docs, eval cases). Every claim was
checked by execution: the eval harness above, the Week-6/7 contact-form break tests
(12/12), and notebook re-runs (`errors=[]`). Where the assistant's first version failed
(search self-hits, preview truncation), the failures and fixes are logged in
`assignments/W05-FL07-build-agent/build-log.md` rather than hidden. No external account
was used and nothing was uploaded.
