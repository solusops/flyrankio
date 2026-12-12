import json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = 'ml-track/work/notebooks/w05_model.ipynb'
nb = json.load(open(p, encoding='utf-8'))
note = (
    "\n\n**Measured result (post-run, client holdout 27,675 train / 2,325 test) —** "
    "my Week-4 baseline: Precision@50 **0.22** (P@20 0.15, ROC-AUC 0.619). "
    "Logistic Regression: P@50 0.40. Decision Tree (depth=5): P@50 **0.68**, P@20 0.80. "
    "Random Forest: P@50 **0.68**, P@20 0.70, ROC-AUC 0.747, avg-precision 0.610 (best overall ranking quality). "
    "So the depth-5 tree *ties* the forest at the P@50 operating point with a readable 5-level rule — "
    "for an editor-facing shortlist, that readability is worth real money, while the forest wins on "
    "full-ranking quality (AP/AUC). Permutation importance is dominated by `days_with_impressions` "
    "(0.083 drop), then log-impressions, CTR and search_volume. Top-50 false positives look almost "
    "identical to true positives on impressions/staleness (medians ~1,030 impr / 20d) but sit deeper "
    "(median position 22.1 vs 12.6) and on fewer days (70 vs 79) — visible-but-shallower pages are "
    "the hard case, which is a human-review queue design lesson, not just a metric.\n"
)
c = nb['cells'][7]
s = ''.join(c.get('source', []))
if 'Measured result (post-run' not in s:
    c['source'] = (s.rstrip() + note).splitlines(keepends=True)
    json.dump(nb, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('patched cell 7')
else:
    print('already patched')
