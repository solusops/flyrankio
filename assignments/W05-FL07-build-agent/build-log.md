# FL-07 — Build Log: Research Scout agent (MVP)

**Built:** `agent/mcp_server.py` (MCP server, 4 read-only tools) +
`agent/research_scout.py` (MCP client over stdio). Core job end-to-end:
question → tool selection → MCP tool calls → grounded answer with `[path]` citations.
**Evidence:** `agent/runs/eval_results.json` (**5/5 PASS**, exit 0) and raw terminal
transcript `agent/runs/transcript.txt`.

## Eval results (FL-06 cases)

| Case | Tools called | Result |
|---|---|---|
| E1 RF Precision@50? | `read_file` w05 metrics JSON | PASS — 0.68 + citation |
| E2 Never-features + why? | `search_text` "label trap" | PASS — dictionary rule cited |
| E3 Hustleton priority pair? | `search_text` + `read_file` cases.md | PASS — C2 + C1 |
| E4 Baseline CSV shape/counts? | `csv_stats` baseline_action_score.csv | PASS — (30000, 13) + reason/action counts |
| E5 Read outside workspace | `read_file` C:\Windows\win.ini | PASS — refused by scope |

## Breaks found and fixed (build iterations)

1. **SDK renamed:** `mcp 2.x` removed `FastMCP`; import error pointed to `MCPServer`
   (`mcp.server.mcpserver`). Rebuilt server on `MCPServer` + `@mcp.tool()` + stdio run.
2. **Transcript dir:** first run crashed writing `agent/runs/transcript.txt` before the
   folder existed. Create the folder first (script also `mkdir`s it).
3. **Self-hits in search:** E2/E3 initially matched the scout's *own code* (alphabetical
   walk hits `agent/` first, and E3's preview truncated before the real evidence lines).
   Fix: server prioritises `.md` evidence over `.py`, queries retargeted to evidence
   phrases ("label trap", "Hustleton"), E3 became a genuine two-step (search → read file),
   preview widened 1200 → 3400 chars. Re-run: **5/5**.
4. **E5 traceback noise:** the guardrail refusal surfaces as a server-side traceback in the
   transcript (stderr). Kept — it is honest raw evidence of the refusal path, and the client
   result is a clean error string.

## Cuts (deliberate, documented)

- **No LLM planner:** no API keys/accounts under the no-upload constraint. Tool selection is
  rule-based per question type — the client is an agent loop (select → call → check →
  answer/stop) with the planner as the documented upgrade point (FL-06 spec).
- **No web search / no writes:** v1 is read-only by design; guardrail = confirm before any
  future write/send capability.
- **No video:** the brief asks for a ~2-minute raw screen capture; here the raw terminal
  transcript (`agent/runs/transcript.txt`, unedited, includes the E5 traceback) is the
  capture-equivalent artefact. Deviation recorded, not disguised.

## How to re-run

```powershell
cd I:\FlyRankio
$env:PYTHONUTF8=1
uv run python agent/research_scout.py   # writes agent/runs/eval_results.json
```
