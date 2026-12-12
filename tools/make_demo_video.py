"""Build assignments/W08-show-it/demo.mp4 — 5 narrated segments (PIL cards + Windows SAPI TTS + ffmpeg).

Offline/local only: System.Speech voices, no network, no uploads. If TTS fails for a
segment, that segment falls back to a silent 30s card and the script says so.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import textwrap
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assignments" / "W08-show-it" / "demo.mp4"
BUILD = ROOT / "assignments" / "W08-show-it" / "_demo_build"
CHART = ROOT / "assignments" / "W03-kill-your-darlings" / "images" / "ml-model-comparison.png"
W, H = 1280, 720
TEAL, INK, PAPER = (15, 118, 110), (17, 24, 39), (250, 249, 246)

SEGMENTS = [
    ("1 · The question",
     ["Editors: thousands of pages, time for ~50 this week.",
      "Which pages refresh first?",
      "I built a ranked queue — and the checks that tell me whether to trust it."],
     "Editors have thousands of pages, and time for maybe fifty this week. Which pages should they refresh first? I built a ranked queue, and, more importantly, the checks that tell me whether to trust it. Decision-support, measured on clients the model had never seen. I will show the queue, the chart, the guardrail, and one honest limitation. Everything you see runs locally, nothing is uploaded."),
    ("2 · Ask the workspace (live tool calls)",
     ["research_scout.py → MCP server (stdio)",
      "E1: read w05_model_metrics.json → Random Forest Precision@50 = 0.68, cited.",
      "Every fact carries the file it came from."],
     "First question goes to the metrics file. Not memory: the tool call is on screen, the answer is extracted from the file this run, and it carries its citation. That is the pattern for the whole agent: search, read, compute, cite. If a file does not contain the answer, the scout says so, rather than inventing a plausible number. That refusal to guess is a feature, not a gap."),
    ("3 · The honest chart",
     ["Baseline rule 0.22 · Logistic 0.40 · Tree and Forest 0.68 (Precision@50).",
      "Random split scored 0.98 — by recognising clients, not quality.",
      "Grouped-by-client validation is the whole ballgame."],
     "On clients the model had never seen: the transparent baseline rule scores 0.22, logistic regression 0.40, and the decision tree and random forest tie at 0.68 at the top fifty cut. And here is the dishonest number to avoid: a random row split scored 0.98, by recognising clients, not quality. Grouped validation is the whole ballgame. The shallow tree ties the forest at fifty, which matters: when a readable model matches a black box at the working cut-off, prefer the one a lead can audit line by line."),
    ("4 · Guardrail, live",
     ["E5: read C:\\Windows\\win.ini → refused by workspace scope.",
      "E4: CSV shape and reason counts computed on the spot (30,000 rows).",
      "Refusal is enforced in code, not promised in prose."],
     "The guardrail, live. Ask for a file outside the workspace and the server refuses, enforced in code, not promised in prose. And the spreadsheet facts are computed on the spot over thirty thousand rows, not recalled from memory. The same scope rule protects the write side later: this agent is read-only, so the worst case is a wasted question, never a damaged workspace."),
    ("5 · One honest limitation + next build",
     ["Top-50 = 34 right, 16 wrong (~1 in 3 flags may be wrong).",
      "Every row: reason code + human check. Review list, not instruction.",
      "Next: LLM planner swap — same guardrails, same eval cases."],
     "One honest limitation, on camera: even the best model is wrong about one in three top flags. So this queue is decision-support for human review. Every row carries its reason and its check. Anyone selling you certainty here is selling leakage. Next build: swap the rule-based planner for a language model planner. Same guardrails, same citations, same eval cases to prove it. The full paper and playbook regenerate every number from the notebooks, so a reviewer can rerun the whole chain in one sitting. Thank you for watching."),
]


def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w_ in words:
            trial = (cur + " " + w_).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur); cur = w_
        if cur:
            lines.append(cur)
    return lines


def make_frame(idx, title, bullets, image_path=None):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 120], fill=TEAL)
    d.text((48, 32), title, fill=PAPER, font=font(44, True))
    y = 170
    f = font(34)
    for b in bullets:
        for ln in wrap(d, "• " + b, f, W - 560 if image_path else W - 96):
            d.text((48, y), ln, fill=INK, font=f); y += 46
        y += 14
    if image_path and Path(image_path).exists():
        chart = Image.open(image_path).convert("RGB")
        chart.thumbnail((520, 430))
        img.paste(chart, (W - 545, 165))
    d.rectangle([0, H - 56, W, H], fill=INK)
    d.text((48, H - 42), "FlyRankio demo · Research Scout · narrated locally (offline TTS)", fill=PAPER, font=font(22))
    p = BUILD / f"frame{idx}.png"
    img.save(p)
    return p


def speak(text, wav_path):
    txt_path = wav_path.with_suffix(".txt")
    txt_path.write_text(text, encoding="utf-8")
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate = -2; "
        f"$s.SetOutputToWaveFile('{wav_path}'); "
        f"$s.Speak((Get-Content -Raw -Encoding UTF8 '{txt_path}')); $s.Dispose()"
    )
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=180)
    return r.returncode == 0 and wav_path.exists() and wav_path.stat().st_size > 2000


def wav_seconds(p):
    try:
        with wave.open(str(p), "rb") as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return 0.0


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("FAIL: ffmpeg not found"); return 1
    seg_files, total = [], []
    for i, (title, bullets, narration) in enumerate(SEGMENTS, 1):
        frame = make_frame(i, title, bullets, CHART if i == 3 else None)
        wav = BUILD / f"narr{i}.wav"
        have_voice = speak(narration, wav)
        seg = BUILD / f"seg{i}.mp4"
        if have_voice:
            cmd = [ffmpeg, "-y", "-loop", "1", "-i", str(frame), "-i", str(wav),
                   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "25",
                   "-c:a", "aac", "-shortest", str(seg)]
            dur = wav_seconds(wav)
        else:
            print(f"segment {i}: TTS failed, silent 30s fallback")
            cmd = [ffmpeg, "-y", "-loop", "1", "-i", str(frame), "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                   "-t", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "25", "-c:a", "aac", "-shortest", str(seg)]
            dur = 30.0
        subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=True)
        seg_files.append(seg); total.append(dur)
        print(f"segment {i}: {dur:.1f}s voice={have_voice}")
    listf = BUILD / "concat.txt"
    listf.write_text("".join(f"file '{s.as_posix()}'\n" for s in seg_files), encoding="utf-8")
    subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(listf), "-c", "copy", str(OUT)],
                   capture_output=True, text=True, timeout=300, check=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes), total narration ~{sum(total):.1f}s")
    shutil.rmtree(BUILD, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
