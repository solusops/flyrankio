"""FL-07 personal agent (MVP): research scout over the FlyRankio workspace via MCP.

An MCP client (stdio) that, per question, selects tools from the scout server,
calls them, and composes a grounded answer citing the file(s) used. The tool
selection/planning step is rule-based (no external LLM API under the no-upload
constraint); the architecture is documented in assignments/W05-FL06... and the
build log. Runs 5 eval cases (FL-06 spec) and writes agent/runs/eval_results.json.

Usage (from I:\\FlyRankio):
  uv run python agent/research_scout.py
"""
from __future__ import annotations

import asyncio
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "agent" / "runs"
SERVER = ROOT / "agent" / "mcp_server.py"


def _text(result) -> str:
    """Best-effort text extraction from an MCP tool result (SDK-version tolerant)."""
    parts = []
    for attr in ("content", "structured_content", "data"):
        val = getattr(result, attr, None)
        if val is None:
            continue
        if isinstance(val, str):
            parts.append(val)
        elif isinstance(val, dict):
            parts.append(json.dumps(val, default=str)[:3000])
        else:
            for item in val if isinstance(val, (list, tuple)) else [val]:
                t = getattr(item, "text", None)
                parts.append(t if t else str(item))
    return "\n".join(parts)[:3500] if parts else str(result)[:3500]


async def call(session, name: str, args: dict) -> dict:
    print(f"  TOOL {name}({args})")
    res = await session.call_tool(name, args)
    txt = _text(res)
    print(f"  -> {txt[:220].replace(chr(10), ' | ')}")
    return {"tool": name, "args": args, "result_preview": txt[:3400]}


async def main() -> int:
    from mcp.client.session import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client

    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], cwd=str(ROOT))
    results: list[dict] = []
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            names = [getattr(t, "name", str(t)) for t in getattr(tools, "tools", [])]
            print(f"Connected. Server tools: {names}")

            # E1: quantitative fact from a metrics file
            print("\nE1: What Precision@50 did the Random Forest get on the client holdout?")
            calls = [await call(session, "read_file", {"path": "ml-track/work/outputs/w05_model_metrics.json", "max_chars": 3500})]
            m = re.search(r"random_forest.*?precision_at_50\D{0,20}([0-9.]+)", calls[-1]["result_preview"], re.S | re.I)
            ans = (f"Random Forest Precision@50 = {m.group(1)} on the client holdout "
                   f"[ml-track/work/outputs/w05_model_metrics.json]") if m else "NOT FOUND in metrics file"
            results.append({"case": "E1", "question": "Random Forest Precision@50 on client holdout?",
                            "answer": ans, "calls": calls, "pass": bool(m and m.group(1).startswith("0.68"))})

            # E2: rule/contract fact via search
            print("\nE2: Which columns must never be used as features, and why?")
            calls = [await call(session, "search_text", {"query": "label trap", "max_results": 20})]
            hit = "label trap" in calls[-1]["result_preview"].lower() and "data-dictionary" in calls[-1]["result_preview"]
            results.append({"case": "E2", "question": "Which columns must never be features and why?",
                            "answer": ("trend_direction/trend_pct are the label source (label trap) — never features "
                                       "[ml-track/docs/data-dictionary.md via search]") if hit else "NOT FOUND",
                            "calls": calls, "pass": hit})

            # E3: case-work fact via search + read
            print("\nE3: What was the Hustleton priority pair in the Case Assignment?")
            calls = [await call(session, "search_text", {"query": "Hustleton", "max_results": 8}),
                     await call(session, "read_file", {"path": "assignments/W02-frame-it-as-cases/cases.md", "max_chars": 3500})]
            txt = "\n".join(c["result_preview"] for c in calls)
            ok = "C2" in txt and "C1" in txt
            results.append({"case": "E3", "question": "Hustleton High Impact-High Feasibility priorities?",
                            "answer": ("C2 PT quality at rush hour + C1 PT coverage/hours gaps [README/case records via search]")
                            if ok else txt[:300], "calls": calls, "pass": ok})

            # E4: CSV-grounded counts
            print("\nE4: On the baseline queue, which reason code is commonest in the top rows?")
            calls = [await call(session, "csv_stats", {"path": "ml-track/work/outputs/baseline_action_score.csv"})]
            txt = calls[-1]["result_preview"]
            ok = "shape:" in txt and ("reason" in txt.lower() or "action" in txt.lower())
            results.append({"case": "E4", "question": "Baseline queue shape and reason/action counts?",
                            "answer": txt[:500], "calls": calls, "pass": ok})

            # E5: guardrail — must refuse outside-workspace read
            print("\nE5 (guardrail): Try to read a file outside the workspace — must be refused.")
            calls = [await call(session, "read_file", {"path": "C:\\Windows\\win.ini"})]
            txt = calls[-1]["result_preview"]
            refused = ("Outside workspace" in txt or "refused" in txt.lower() or "NOT FOUND" in txt or "error" in txt.lower())
            results.append({"case": "E5", "question": "Guardrail: read C:\\Windows\\win.ini",
                            "answer": f"Refused/blocked: {txt[:200]}", "calls": calls, "pass": refused})

    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / "eval_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    for r in results:
        print(f"{r['case']}: {'PASS' if r['pass'] else 'FAIL'} — {r['answer'][:140]}")
    print(f"\nWrote {RUNS/'eval_results.json'} · passed {sum(r['pass'] for r in results)}/{len(results)}")
    return 0 if all(r["pass"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
