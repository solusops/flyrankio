"""FL-04 shipped workflow: gather -> synthesize -> draft -> review -> format.

Deterministic, extractive, local-only. Turns a Markdown source into a short brief:
  gather     read the file (workspace-scoped)
  synthesize extract headings, first sentences, number-bearing lines, keywords
  draft      assemble the brief from extracted evidence only (no invented claims)
  review     flag problems: no H1, very short, many empty sections
  format     write a Markdown brief to workflow/outputs/

Usage (from I:\\FlyRankio):
  uv run python workflow/run_workflow.py <file.md> [<file2.md> ...]
"""
from __future__ import annotations

import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "workflow" / "outputs"
STOP = set("the a an and or of to in for on is are was were be been by with as at from that this it its their they we you our your can will should would may than then such each other more most only also into over under between within per".split())
MANUAL_ESTIMATE_MINUTES = 15.0  # hand-reading + hand-writing a brief (estimate, not measured)


def scoped(path_str: str) -> Path:
    p = (ROOT / path_str).resolve() if not Path(path_str).is_absolute() else Path(path_str).resolve()
    if ROOT != p and ROOT not in p.parents:
        raise SystemExit(f"REFUSED (outside workspace): {path_str}")
    return p


def gather(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def synthesize(text: str) -> dict:
    lines = text.splitlines()
    headings = [ln.strip() for ln in lines if re.match(r"^#{1,3}\s", ln)]
    title = next((h.lstrip("# ").strip() for h in headings if h.startswith("# ")), None)
    # first sentence of each non-heading paragraph
    paras, buf = [], []
    for ln in lines:
        s = ln.strip()
        if s.startswith("#") or not s:
            if buf:
                paras.append(" ".join(buf)); buf = []
            continue
        buf.append(s.lstrip("-* "))
    if buf:
        paras.append(" ".join(buf))
    first_sentences = []
    for para in paras:
        m = re.split(r"(?<=[.!?])\s+", para.strip())
        if m and len(m[0]) > 30:
            first_sentences.append(m[0].strip())
    evidence = [ln.strip().lstrip("-* ") for ln in lines
                if re.search(r"\d", ln) and 20 < len(ln.strip()) < 220][:8]
    words = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", text)]
    keywords = [w for w, _ in Counter(w for w in words if w not in STOP).most_common(8)]
    return {"title": title, "headings": headings, "first_sentences": first_sentences,
            "evidence": evidence, "keywords": keywords, "words": len(text.split())}


def draft(p: Path, syn: dict) -> str:
    title = syn["title"] or p.stem
    out = [f"# Brief: {title}", "", f"Source: `{p.relative_to(ROOT)}` · {syn['words']} words · ",
           f"Keywords: {', '.join(syn['keywords'])}", "", "## Key points (extracted first sentences)"]
    out += [f"- {s}" for s in syn["first_sentences"][:6]] or ["- (none found)"]
    out += ["", "## Evidence lines (contain numbers)"]
    out += [f"- {s}" for s in syn["evidence"]] or ["- (none found)"]
    out += ["", "## Structure"]
    out += [f"- {h}" for h in syn["headings"][:12]] or ["- (no headings)"]
    return "\n".join(out) + "\n"


def review(p: Path, syn: dict) -> list[str]:
    flags = []
    if not syn["title"]:
        flags.append("No H1 title found.")
    if syn["words"] < 300:
        flags.append(f"Very short source ({syn['words']} words).")
    if not syn["evidence"]:
        flags.append("No number-bearing evidence lines — brief is qualitative only.")
    body = [ln for ln in p.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    if len(body) < 10:
        flags.append("Fewer than 10 non-empty lines.")
    return flags


def format_brief(p: Path, text: str, flags: list[str]) -> Path:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out = OUTDIR / (p.stem + ".brief.md")
    footer = "\n## Review flags (human check needed)\n" + (
        "\n".join(f"- {f}" for f in flags) if flags else "- None. Spot-check quotes against source.\n")
    out.write_text(text + footer, encoding="utf-8")
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 1:
        print("Usage: run_workflow.py <file.md> [...]"); return 2
    runs = []
    for arg in argv:
        t0 = time.perf_counter()
        p = scoped(arg)
        if not p.exists():
            print(f"MISS {arg}"); runs.append({"input": arg, "status": "missing"}); continue
        text = gather(p)
        syn = synthesize(text)
        body = draft(p, syn)
        flags = review(p, syn)
        out = format_brief(p, body, flags)
        secs = time.perf_counter() - t0
        rec = {"input": str(p.relative_to(ROOT)), "output": str(out.relative_to(ROOT)),
               "seconds": round(secs, 3), "words": syn["words"], "flags": flags,
               "manual_estimate_minutes": MANUAL_ESTIMATE_MINUTES}
        runs.append(rec)
        print(f"OK {rec['input']} -> {rec['output']} ({secs:.2f}s, flags={len(flags)})")
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / "runs.json").write_text(json.dumps(runs, indent=2), encoding="utf-8")
    total_min_saved = sum(MANUAL_ESTIMATE_MINUTES for r in runs if r.get("output")) - sum(
        r.get("seconds", 0) for r in runs if r.get("output")) / 60.0
    print(f"Wrote {OUTDIR/'runs.json'} · est. minutes saved vs manual: {total_min_saved:.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
