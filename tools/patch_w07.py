"""Patch w07 priority logic + md3 tail bullet; capstone rec-2 caveat. Re-execute after."""
import json
from pathlib import Path

ML = Path(__file__).resolve().parent.parent / "ml-track"

p = ML / "work" / "notebooks" / "w07_action_playbook.ipynb"
nb = json.loads(p.read_text(encoding="utf-8"))
# md cell 3: replace the tail bullet
src = "".join(nb["cells"][3]["source"])
start = src.index("- The tail (below ~top 200)")
end = src.index("- Scores are a transparent rule")
new_bullet = ("- The tail is weak-signal triage material: all top-500 rows have ≥100 impressions/90d,\n"
              "  but deeper down 7,994 rows fall below 100 impressions and are forced to Monitor-only\n"
              "  in the export. Reason medians also warn against blind ranking: `page_one_decay_risk`\n"
              "  pages sit at top positions yet median only 47 impressions/90d (low-volume page-ones),\n"
              "  and `general_refresh_review` medians 268 — check volume before spending editor time.\n")
nb["cells"][3]["source"] = (src[:start] + new_bullet + src[end:]).splitlines(keepends=True)
# code cell 10: priority logic — monitor-action or low-volume rows are never High/Standard
code = "".join(nb["cells"][10]["source"])
old = "play['review_priority'] = ['High' if r <= 50 else ('Standard' if r <= 200 else 'Monitor') for r in play['rank']]"
new = "play['review_priority'] = ['Monitor' if (a == 'monitor' or imp < 100) else ('High' if r <= 50 else ('Standard' if r <= 200 else 'Monitor')) for r, a, imp in zip(play['rank'], play['action'], play['impressions_90d'])]"
assert old in code
code = code.replace(old, new)
nb["cells"][10]["source"] = code.splitlines(keepends=True)
nb["cells"][10]["outputs"] = []
nb["cells"][10]["execution_count"] = None
p.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print("patched w07")

p = ML / "work" / "notebooks" / "capstone.ipynb"
nb = json.loads(p.read_text(encoding="utf-8"))
src = "".join(nb["cells"][11]["source"])
src = src.replace("check SERP/cannibalisation before refreshing.",
                  "check SERP/cannibalisation **and volume** before refreshing (this group's median is only 47 impressions/90d — defend only where impressions justify the time).")
nb["cells"][11]["source"] = src.splitlines(keepends=True)
p.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print("patched capstone rec2")
