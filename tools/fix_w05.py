import json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = 'ml-track/work/notebooks/w05_model.ipynb'
nb = json.load(open(p, encoding='utf-8'))
old = 'for c in NUM + ["impressions_90d","trend_pct"]:'
new = ('for c in ["search_volume","competition","cpc","word_count","char_count","impressions_90d","clicks_90d",'
       '"sessions_90d","ai_sessions_90d","days_with_impressions","days_with_sessions","content_age_days",'
       '"days_since_last_update","ctr","avg_position","engagement_rate","scroll_rate","ai_traffic_pct","trend_pct"]:')
fixed = 0
for cell in nb['cells']:
    if cell['cell_type'] != 'code':
        continue
    s = ''.join(cell.get('source', []))
    if old in s:
        s = s.replace(old, new)
        cell['source'] = s.splitlines(keepends=True)
        fixed += 1
print('patched cells:', fixed)
json.dump(nb, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
