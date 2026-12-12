"""FL-05 MCP server (mcp 2.x MCPServer, stdio transport).

Workspace-scoped tools over I:\\FlyRankio only. Run standalone:
  uv run python agent/mcp_server.py
or via the scout client (agent/research_scout.py), which spawns it over stdio.
"""
from __future__ import annotations

import re
from pathlib import Path

from mcp.server.mcpserver import MCPServer

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".venv", "__pycache__", ".git", "node_modules"}

mcp = MCPServer("flyrankio-scout", instructions="Read-only scout tools over the FlyRankio workspace. Paths must stay inside the workspace.")


def _scoped(path_str: str) -> Path:
    p = (ROOT / path_str).resolve() if not Path(path_str).is_absolute() else Path(path_str).resolve()
    if ROOT != p and ROOT not in p.parents:
        raise ValueError(f"Outside workspace, refused: {path_str}")
    return p


def _walk_files():
    for p in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file():
            yield p


@mcp.tool()
def list_files(suffix: str = ".md", limit: int = 100) -> str:
    """List workspace files with the given suffix (relative paths)."""
    out = []
    for p in _walk_files():
        if suffix in ("", "*") or p.suffix.lower() == suffix.lower():
            out.append(str(p.relative_to(ROOT)))
        if len(out) >= limit:
            break
    return "\n".join(out) if out else "(no files)"


@mcp.tool()
def read_file(path: str, max_chars: int = 4000) -> str:
    """Read a workspace text file (path inside FlyRankio only), truncated to max_chars."""
    p = _scoped(path)
    if not p.exists() or not p.is_file():
        return f"NOT FOUND: {path}"
    text = p.read_text(encoding="utf-8", errors="replace")
    return text[:max_chars]


@mcp.tool()
def search_text(query: str, max_results: int = 20) -> str:
    """Search workspace .md/.py/.txt/.json files for a literal string; returns file:line snippets."""
    hits = []
    prio = {".md": 0, ".json": 1, ".txt": 2, ".py": 3}
    files = sorted(_walk_files(), key=lambda f: (prio.get(f.suffix.lower(), 9), str(f)))
    for p in files:
        if p.suffix.lower() not in {".md", ".py", ".txt", ".json"}:
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for i, ln in enumerate(lines, 1):
            if query in ln:
                hits.append(f"{p.relative_to(ROOT)}:{i}: {ln.strip()[:160]}")
                if len(hits) >= max_results:
                    return "\n".join(hits)
    return "\n".join(hits) if hits else f"(no matches for {query!r})"


@mcp.tool()
def csv_stats(path: str) -> str:
    """Summarise a workspace CSV: shape, columns, reason/action counts if present, numeric head."""
    import pandas as pd

    p = _scoped(path)
    if not p.exists():
        return f"NOT FOUND: {path}"
    df = pd.read_csv(p)
    lines = [f"shape: {df.shape}", f"columns: {list(df.columns)}"]
    for col in df.columns:
        low = col.lower()
        if "reason" in low or "action" in low:
            counts = df[col].value_counts(dropna=False).head(8)
            lines.append(f"{col} counts:\n{counts.to_string()}")
    num = df.select_dtypes("number")
    if not num.empty:
        lines.append("numeric describe (head):\n" + num.describe().loc[["mean", "min", "max"]].round(3).to_string())
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")
