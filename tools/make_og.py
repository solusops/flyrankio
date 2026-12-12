"""Generate website/assets/og-image.png (1200x630 social preview)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
out = ROOT / "website" / "assets" / "og-image.png"
out.parent.mkdir(parents=True, exist_ok=True)
img = Image.new("RGB", (1200, 630), (15, 118, 110))
d = ImageDraw.Draw(img)
d.rectangle([0, 500, 1200, 630], fill=(17, 24, 39))
try:
    f_big = ImageFont.truetype("arialbd.ttf", 64)
    f_med = ImageFont.truetype("arial.ttf", 36)
    f_small = ImageFont.truetype("arial.ttf", 30)
except OSError:
    f_big = f_med = f_small = ImageFont.load_default()
d.text((64, 70), "AS", fill=(250, 249, 246), font=f_big)
d.text((64, 180), "Ranked refresh queues", fill=(250, 249, 246), font=f_big)
d.text((64, 260), "from search data", fill=(250, 249, 246), font=f_big)
d.text((64, 370), "Which pages to fix first — and how often the ranking is right.", fill=(250, 249, 246), font=f_med)
d.text((64, 540), "Anshuman Singh  ·  Precision@50 0.68 on unseen clients (baseline 0.24)", fill=(250, 249, 246), font=f_small)
img.save(out)
print("wrote", out, out.stat().st_size, "bytes")
