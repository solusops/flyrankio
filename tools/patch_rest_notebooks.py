"""Patch two wording issues found after execution (numbers recomputed here)."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ML = ROOT / "ml-track"
df = pd.read_csv(ML / "data" / "raw" / "content_refresh_anonymized.csv")
for c in ["days_since_last_update", "impressions_90d"]:
    df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
df["lab"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)

def stats(days, impr):
    m = (df["days_since_last_update"] >= days) & (df["impressions_90d"] >= impr)
    return int(m.sum()), float(df.loc[m, "lab"].mean()) if m.sum() else 0.0, float(df.loc[m, "impressions_90d"].sum() / df["impressions_90d"].sum())

n180, p180, s180 = stats(180, 500)
n90, p90, s90 = stats(90, 500)
n_stale180 = int((df["days_since_last_update"] >= 180).sum())
print(f">=180d&>=500: n={n180} decl={p180:.3f} share={s180:.4f} | >=90d&>=500: n={n90} decl={p90:.3f} share={s90:.4f} | all >=180d: n={n_stale180}")

# --- w01 md cell 5: honest stale-pocket wording ---
p = ML / "work" / "notebooks" / "w01_research_question.ipynb"
nb = json.loads(p.read_text(encoding="utf-8"))
src = "".join(nb["cells"][5]["source"])
old_start = src.index("3. **A visible stale pocket exists:**")
old_end = src.index("\n", src.index("older first", old_start)) if "older first" in src[old_start:] else None
# replace from point 3 to end of that paragraph (next blank line after point 3 block)
tail = src[old_start:]
cut = tail.find("\n\n")
new_para = (f"3. **Staleness needs visibility to matter — and extreme staleness is rare:** only "
            f"{n_stale180} of 30,000 rows are ≥180 days since update at all. Under the strict "
            f"Week-4 rule (≥180d and ≥500 impressions) just {n180} rows qualify ({p180:.0%} labelled "
            f"declining, {s180:.1%} of impressions). Loosening to ≥90d & ≥500 impressions gives "
            f"{n90:,} rows ({p90:.0%} declining, {s90:.1%} of impressions) — a pocket worth ranking, "
            f"but defined by the *combination*, not age alone. Age tiers alone decline "
            f"non-monotonically (see code), which is precisely why a *scored* queue beats "
            f"\"refresh oldest first\".")
src = src[:old_start] + new_para + (tail[cut:] if cut != -1 else "")
nb["cells"][5]["source"] = src.splitlines(keepends=True)
p.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print("patched w01 md cell5")

# --- w06 code cell 2: accurate corr wording (re-execute after) ---
p = ML / "work" / "notebooks" / "w06_validation_audit.ipynb"
nb = json.loads(p.read_text(encoding="utf-8"))
src = "".join(nb["cells"][2]["source"])
src = src.replace("-> both near zero; volume alone should not drive a queue",
                  "-> raw near zero and log weak (|r| < 0.08) in both samples; volume alone should not drive a queue")
nb["cells"][2]["source"] = src.splitlines(keepends=True)
nb["cells"][2]["outputs"] = []
nb["cells"][2]["execution_count"] = None
p.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print("patched w06 code cell2 (re-execution required)")
