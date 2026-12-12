"""Static audit of website/ (W06 Open It on Your Phone + W07 meta checks).

Reports: link inventory + anchor-target validity, image sizes, meta/OG presence,
form presence/labels, CSS touch/focus/motion rules, and WCAG contrast ratios for the
identity palette. Writes website/audit-results.json. Run before and after fixes.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "website"


def luminance(hexcolor: str) -> float:
    h = hexcolor.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return round((hi + 0.05) / (lo + 0.05), 2)


def main():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    css = (WEB / "style.css").read_text(encoding="utf-8")
    ids = set(re.findall(r'id="([^"]+)"', html))
    links = []
    for m in re.finditer(r'<a[^>]+href="([^"]*)"[^>]*>(.*?)</a>', html, re.S):
        href, text = m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()[:60]
        kind = ("anchor" if href.startswith("#") and len(href) > 1 else
                "placeholder" if href in ("#", "") else
                "mailto" if href.startswith("mailto:") else "external")
        valid = (href[1:] in ids) if kind == "anchor" else None
        links.append({"href": href, "text": text, "kind": kind, "anchor_target_exists": valid})
    images = []
    for m in re.finditer(r'<img[^>]+src="([^"]+)"', html):
        src = m.group(1)
        p = WEB / src
        info = {"src": src, "exists": p.exists()}
        if p.exists():
            info["bytes"] = p.stat().st_size
            try:
                from PIL import Image
                with Image.open(p) as im:
                    info["dimensions"] = list(im.size)
            except Exception:
                pass
        images.append(info)
    meta = {k: (f'name="{k}"' in html or f'property="{k}"' in html)
            for k in ["description", "og:title", "og:description", "og:image", "og:type",
                      "twitter:card", "theme-color"]}
    checks = {
        "nav_touch_min_height_44px": ("min-height:44px" in css.replace(" ", "")),
        "focus_visible_rule": (":focus-visible" in css),
        "reduced_motion_rule": ("prefers-reduced-motion" in css),
        "form_present": ("<form" in html),
        "form_inputs": len(re.findall(r"<input|<textarea", html)),
        "labels_for_inputs": len(re.findall(r"<label", html)),
        "input_font_16px": ("font-size:16px" in css.replace(" ", "")),
        "anchors_all_valid": all(l["anchor_target_exists"] for l in links if l["kind"] == "anchor"),
    }
    pairs = {"ink_on_paper": ("#111827", "#FAF9F6"), "white_on_teal_button": ("#FFFFFF", "#0F766E"),
             "teal_on_paper": ("#0F766E", "#FAF9F6"), "muted_on_paper": ("#4b5563", "#FAF9F6"),
             "amber_text_on_paper": ("#B45309", "#FAF9F6"), "amber_brand_large_only": ("#D97706", "#FAF9F6")}
    ratios = {k: contrast(a, b) for k, (a, b) in pairs.items()}
    out = {"links": links, "images": images, "meta": meta, "checks": checks, "contrast_ratios": ratios}
    (WEB / "audit-results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"links={len(links)} (anchors ok={checks['anchors_all_valid']}, placeholders={sum(l['kind']=='placeholder' for l in links)}, mailto={sum(l['kind']=='mailto' for l in links)})")
    for im in images:
        print(f"img {im['src']}: exists={im['exists']} bytes={im.get('bytes')} dims={im.get('dimensions')}")
    print("meta:", meta)
    print("checks:", checks)
    print("contrast:", ratios)
    print("wrote website/audit-results.json")


if __name__ == "__main__":
    main()
