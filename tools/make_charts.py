"""Make real-evidence charts + generated connective textures + identity preview.

Real data (verified in notebooks): client-holdout Precision@50 —
baseline 0.24, logistic 0.40, decision tree (d5) 0.68, random forest 0.68;
my W4 rule in-sample (descriptive only) 0.36.
Generated connective textures are decoration only (see Kill Your Darlings curation).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assignments" / "W03-kill-your-darlings" / "images"
IMG.mkdir(parents=True, exist_ok=True)

# --- Real chart: model comparison (holdout) ---
labels = ["Hand baseline", "Logistic\nregression", "Decision tree\n(depth 5)", "Random forest", "My W4 rule\n(in-sample*)"]
vals = [0.24, 0.40, 0.68, 0.68, 0.36]
colors = ["#111827", "#5b6770", "#0F766E", "#0F766E", "#D97706"]
fig, ax = plt.subplots(figsize=(9, 4.6))
bars = ax.bar(labels, vals, color=colors)
bars[-1].set_hatch("///")
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.2f}", ha="center", fontweight="bold")
ax.set_ylim(0, 0.82)
ax.set_ylabel("Precision@50 (client holdout)")
ax.set_title("Refresh-ranking models — same client holdout split\n*W4 rule is in-sample/descriptive, shown for honesty, not comparable head-to-head")
fig.tight_layout()
fig.savefig(IMG / "ml-model-comparison.png", dpi=160)
plt.close(fig)

# --- Generated connective textures (decoration only) ---
def gradient(path: Path, c1, c2, circles=True):
    w, h = 1600, 900
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(0, w, 4):
            t = (x + y) / (w + h)
            col = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
            for dx in range(4):
                if x + dx < w:
                    px[x + dx, y] = col
    if circles:
        d = ImageDraw.Draw(img, "RGBA")
        for cx, cy, r in [(1250, 180, 210), (1380, 300, 120), (180, 720, 160)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 249, 246, 46))
    img.save(path)

gradient(IMG / "connective-teal.png", (15, 118, 110), (17, 24, 39))
gradient(IMG / "connective-amber-busy.png", (217, 119, 6), (250, 249, 246), circles=True)

# --- Identity preview (palette/type poster) ---
W, H = 1400, 800
img = Image.new("RGB", (W, H), (250, 249, 246))
d = ImageDraw.Draw(img)
try:
    f_title = ImageFont.truetype("arialbd.ttf", 54)
    f_body = ImageFont.truetype("arial.ttf", 30)
except OSError:
    f_title = f_body = ImageFont.load_default()
d.text((60, 50), "Identity Kit — Anshuman Singh", fill=(17, 24, 39), font=f_title)
d.text((60, 130), "Headings: Space Grotesk · Body: Inter (Google Fonts, free)", fill=(17, 24, 39), font=f_body)
swatches = [("Paper #FAF9F6", (250, 249, 246)), ("Ink #111827", (17, 24, 39)),
            ("Teal #0F766E", (15, 118, 110)), ("Amber #D97706", (217, 119, 6))]
x = 60
for name, col in swatches:
    d.rectangle([x, 220, x + 280, 380], fill=col, outline=(17, 24, 39), width=3)
    d.text((x, 400), name, fill=(17, 24, 39), font=f_body)
    x += 320
# monogram tile
d.rounded_rectangle([60, 500, 200, 640], radius=28, fill=(15, 118, 110))
d.text((92, 545), "AS", fill=(250, 249, 246), font=f_title)
d.text((240, 555), "AS monogram — logo.svg / favicon.svg", fill=(17, 24, 39), font=f_body)
img.save(ROOT / "assignments" / "W03-identity-kit" / "identity-preview.png")

print(f"Wrote chart + 2 textures to {IMG}")
print(f"Wrote identity preview to {ROOT/'assignments'/'W03-identity-kit'/'identity-preview.png'}")
