import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image, ImageDraw, ImageFont

def font(size, bold=False):
    names = ['arialbd.ttf' if bold else 'arial.ttf', 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf']
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except Exception:
            continue
    return ImageFont.load_default()

W, H = 1100, 340
img = Image.new('RGB', (W, H), '#FAF9F6')
d = ImageDraw.Draw(img)
d.text((30, 24), 'Portfolio sitemap — one page, one action', font=font(24, True), fill='#111827')
d.text((30, 58), 'Claim: ranked, evidence-backed refresh queue for a search/content lead · Action: book a 20-minute queue review', font=font(14), fill='#374151')
boxes = [
    (30, 110, 220, 110, '#0F766E', '1 · Hero #top', ['One-line claim', 'CTA → Contact']),
    (300, 110, 260, 110, '#111827', '2 · Work #work', ['3 cases: ML refresh ranking ·', 'traffic case · automation/agent']),
    (610, 110, 200, 110, '#D97706', '3 · About #about', ['4–5 lines, real person,', 'how I work']),
    (860, 110, 210, 110, '#FAF9F6', '4 · Contact #contact', ['Book 20-min review', '+ email only']),
]
for (x, y, w, h, color, title, lines) in boxes:
    outline = '#0F766E' if color == '#FAF9F6' else None
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=color, outline=outline, width=3)
    tc = '#111827' if color == '#FAF9F6' else '#FFFFFF'
    d.text((x + 20, y + 22), title, font=font(16, True), fill=tc)
    for i, ln in enumerate(lines):
        d.text((x + 20, y + 52 + i * 22), ln, font=font(13), fill=tc)
for ax in (258, 568, 818):
    d.text((ax, 152), '→', font=font(24, True), fill='#111827')
d.text((30, 255), 'Cut on purpose (pressure-test): Blog page · Services page · extra contact exits — nothing else earns its place.', font=font(14), fill='#374151')
d.text((30, 282), 'FlyRank Week 1 — Draw the Path · local artefact (sitemap.png); vector source: sitemap.svg', font=font(12), fill='#6B7280')
img.save('assignments/W01-draw-the-path/sitemap.png')
print('written assignments/W01-draw-the-path/sitemap.png')
