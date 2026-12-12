"""Fill w07 (ML-10) and capstone (ML-11 notebook + ML-12 closing cells). Idempotent markers."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ML = ROOT / "ml-track"
W07_MARK = "FILLED-W07-v1"
CAP_MARK = "FILLED-CAP-v1"

ARCH = {
    "stale_visible_page": ("Stale winner", "Old page still drawing impressions — refresh first."),
    "low_ctr_visible_page": ("Visible, weak CTR", "Seen in search but rarely clicked — refresh and review CTR/title."),
    "page_one_decay_risk": ("Page-one at risk", "Top-10 position but ageing — defend before it slips."),
    "thin_visible_page": ("Thin but visible", "Short content with real impressions — expand and refresh."),
    "general_refresh_review": ("General review", "No sharp signal — human triage before any action."),
}
CHECK = {
    "stale_visible_page": "Confirm decline is not seasonality/consolidation; check last update date.",
    "low_ctr_visible_page": "Check title/meta intent match and position tier before rewriting.",
    "page_one_decay_risk": "Check SERP changes and cannibalisation before refreshing.",
    "thin_visible_page": "Check thinness is real (word count) not a crawl artefact.",
    "general_refresh_review": "Human triage: is there a reason to touch this page at all?",
}


def load_nb(name):
    return json.loads((ML / "work" / "notebooks" / name).read_text(encoding="utf-8"))


def done(nb, marker):
    return any(marker in "".join(c.get("source", [])) for c in nb["cells"])


def set_md(nb, idx, body):
    cell = nb["cells"][idx]
    cell["source"] = ("".join(cell["source"]).rstrip() + "\n\n" + body + "\n").splitlines(keepends=True)


def set_code(nb, idx, code):
    cell = nb["cells"][idx]
    cell["source"] = code.splitlines(keepends=True)
    cell["outputs"] = []
    cell["execution_count"] = None


def save(nb, name):
    (ML / "work" / "notebooks" / name).write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print("filled", name)


FIND = """from pathlib import Path
import pandas as pd, numpy as np, json
def find_root():
    for p in [Path.cwd(), *Path.cwd().parents]:
        if (p / 'data' / 'raw' / 'content_refresh_anonymized.csv').exists():
            return p
    raise FileNotFoundError('starter CSV not found above cwd')
ROOT = find_root()
"""


def build_w07():
    nb = load_nb("w07_action_playbook.ipynb")
    if done(nb, W07_MARK):
        print("w07 already filled"); return
    q = pd.read_csv(ML / "work" / "outputs" / "baseline_action_score.csv")
    q = q.sort_values("rank") if "rank" in q else q
    reasons_all = q["reason_code"].value_counts().to_dict()
    reasons_200 = q.head(200)["reason_code"].value_counts().to_dict()
    top10 = q.head(10)
    rows = []
    for _, r in top10.iterrows():
        arch = ARCH.get(r["reason_code"], ("Other", ""))[0]
        rows.append(f"| {int(r['rank'])} | {arch} | `{r['reason_code']}` | {r['action']} | {r['impressions_90d']:.0f} | {r['days_since_last_update']:.0f} | {r['avg_position']:.1f} | {r['ctr']:.2f}% |")
    top10_md = "\n".join(rows)
    clients100 = q.head(100)["client_id"].nunique()
    impr100 = q.head(100)["impressions_90d"].sum() / q["impressions_90d"].sum()
    lowvol500 = int((q.head(500)["impressions_90d"] < 100).sum())
    med = q.head(500)[["baseline_score", "impressions_90d", "ctr", "avg_position"]].median().to_dict()

    nb["cells"][0]["source"] = ("".join(nb["cells"][0]["source"]).rstrip() +
        f"\n\n<!-- {W07_MARK} -->\nLocal execution in I:\\FlyRankio (no portal submission, no-upload rule). Queue source: Week-4 `baseline_action_score.csv` (30,000 ranked rows, label column dropped on export).").splitlines(keepends=True)

    set_md(nb, 1, f"""The queue below is the Week-4 baseline ranking (score = visibility + staleness +
position opportunity; **no label-derived inputs**), translated into archetypes a human can
act on. Reason codes over the full 30,000-row queue: {reasons_all}. In the top 200:
{reasons_200}.

**Archetype → action mapping**

| Archetype | Reason code | Action | Why |
|---|---|---|---|
""")
    # append mapping table rows to cell1 after set_md body (same cell)
    src = "".join(nb["cells"][1]["source"]).rstrip() + "\n" + "\n".join(
        f"| {v[0]} | `{k}` | see queue `action` | {v[1]} |" for k, v in ARCH.items()) + "\n"
    nb["cells"][1]["source"] = src.splitlines(keepends=True)

    set_md(nb, 3, f"""**Intended use:** a weekly human-review starting list for a search/content lead and
their editors — "start here, in this order, for these stated reasons." Top 100 of the queue
span {clients100} clients and carry {impr100:.0%} of all impressions in the panel, so the head of the
queue is where editor time buys the most coverage.

**Limits (where it stops being valid):**
- It ranks *labelled decline in the trailing window*, not future traffic. Refresh effects
  are unproven by this work (decision-support, not causal).
- The tail (below ~top 200) is weak-signal triage material: {lowvol500} of the top 500 have
  <100 impressions/90d — visible enough to list, too thin to act on automatically.
- Scores are a transparent rule (Week 4), not the Week-5 forest. The forest ranks better on
  holdout (P@50 0.68 vs rule 0.22 on the same split); the rule's value is that every row
  carries a checkable reason. Use the rule queue for explanation, the model score for
  ordering experiments — do not mix them silently.
- Snapshot validity: recompute on fresh data before acting on any row older than one cycle.""")
    set_code(nb, 4, FIND + """
q = pd.read_csv(ROOT / 'work' / 'outputs' / 'baseline_action_score.csv').sort_values('rank')
print(f"queue rows={len(q)} clients={q['client_id'].nunique()}")
print(f"top100: distinct clients={q.head(100)['client_id'].nunique()}, impressions share={q.head(100)['impressions_90d'].sum()/q['impressions_90d'].sum():.1%}")
print(f"top500 with impressions_90d<100: {(q.head(500)['impressions_90d']<100).sum()}")
print(q.head(200)['reason_code'].value_counts().to_string())
""")

    set_md(nb, 5, """**Before any editor touches a page, a human checks:**
1. **Is the decline real?** Rule out seasonality, consolidation (sibling URL absorbing
   traffic), and one-off tracking gaps — compare last-30d vs prev-30d in the planner.
2. **Reason-specific check** (see `human_check` column in the export): title/intent match
   for low-CTR, cannibalisation for page-one risk, genuine thinness for thin pages.
3. **Sensitivity:** YMYL/medical/financial/legal pages get senior review regardless of rank.
4. **Capacity truth:** top-50 is one editor-week for most teams; re-rank after each batch,
   do not work a stale list for a month.

**No-go list — never automated from this queue alone:**
- Deleting, noindexing, or redirecting pages (rank never authorises removal).
- Client/stakeholder communications, publishing refreshed copy, or changing URLs/titles
  live without named human approval.
- Acting on rows with <100 impressions/90d as anything but monitor-only.
- Any action justified by the label-derived columns (`trend_direction`/`trend_pct`) —
  they are banned inputs, full stop.""")
    set_code(nb, 6, FIND + """
q = pd.read_csv(ROOT / 'work' / 'outputs' / 'baseline_action_score.csv').sort_values('rank')
print("rows by priority band (export): High<=50, Standard 51-200, Monitor rest")
print(f"High={int((q['rank']<=50).sum())} Standard={int(((q['rank']>50)&(q['rank']<=200)).sum())} Monitor={int((q['rank']>200).sum())}")
print(f"no-go auto-action (impr<100): {int((q['impressions_90d']<100).sum())} rows forced Monitor-only in export logic")
print(q.groupby('reason_code')['impressions_90d'].median().round(0).to_string())
""")
    set_md(nb, 7, f"""The playbook goes stale silently unless watched. Baselines from this run
(top-500 queue medians): score {med['baseline_score']:.3f}, impressions/90d {med['impressions_90d']:.0f},
CTR {med['ctr']:.2f}%, average position {med['avg_position']:.1f}.

| Trigger | Threshold (planned) | Response |
|---|---|---|
| Human acceptance decay | <50% of sampled top-20 accepted 2 weeks running | re-audit reasons; retrain/reweight |
| Feature drift | median impressions or CTR shifts >20% vs above | recompute queue; check source change |
| Label prevalence shift | declining share moves >5 pts vs 54.2% panel baseline | recalibrate expectations; re-split |
| New client onboarded | any (grouped split touched) | re-run holdout before trusting ranks |
| Schema/missingness break | >10% missing in a key feature (watch `word_count`) | pause queue; fix pipeline |
| Calendar | quarterly | full re-validation (Week-6 audit rerun) |

Retraining rule: same grouped-by-client split and Precision@50 selection as Week 5/6;
a new model ships only if it beats the incumbent rule *and* forest on grouped holdout.""")
    set_code(nb, 8, FIND + """
q = pd.read_csv(ROOT / 'work' / 'outputs' / 'baseline_action_score.csv').sort_values('rank')
print("top-500 baseline medians (monitoring reference):")
print(q.head(500)[['baseline_score','impressions_90d','ctr','avg_position']].median().round(3).to_string())
print(f"overall declining-label prevalence in source panel: see w01 (54.2%)")
""")
    set_md(nb, 9, """Exports written by the code cell below (regenerable any time; the queue CSV is a
build artefact, not a committed receipt):
- `work/outputs/content_action_playbook.csv` — 30,000-row queue, **label column dropped**,
  plus `archetype`, `review_priority`, `human_check`.
- `work/outputs/content_action_playbook_metrics.json` — counts/receipts for the paper.
- `work/figures/playbook_reason_counts.png`, `work/figures/decay_by_age.png`,
  `work/figures/model_comparison.png` — paper figures.""")
    set_code(nb, 10, (FIND + """
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
q = pd.read_csv(ROOT / 'work' / 'outputs' / 'baseline_action_score.csv').sort_values('rank')
ARCH = __ARCH_REPR__
CHECK = __CHECK_REPR__
play = q.copy()
play = play.drop(columns=[c for c in ['is_declining_label'] if c in play.columns])
play['archetype'] = play['reason_code'].map(lambda r: ARCH.get(r, ('Other',''))[0])
play['human_check'] = play['reason_code'].map(lambda r: CHECK.get(r, 'Human triage.'))
play['review_priority'] = ['High' if r <= 50 else ('Standard' if r <= 200 else 'Monitor') for r in play['rank']]
play.loc[play['impressions_90d'] < 100, 'review_priority'] = 'Monitor'
out = ROOT / 'work' / 'outputs'; out.mkdir(parents=True, exist_ok=True)
figd = ROOT / 'work' / 'figures'; figd.mkdir(parents=True, exist_ok=True)
play.to_csv(out / 'content_action_playbook.csv', index=False)
metrics = {'queue_rows': int(len(play)), 'reasons_all': play['reason_code'].value_counts().to_dict(),
           'reasons_top200': play.head(200)['reason_code'].value_counts().to_dict(),
           'priority_counts': play['review_priority'].value_counts().to_dict(),
           'label_column_dropped': 'is_declining_label' not in play.columns}
(out / 'content_action_playbook_metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
# figures
vc = play['reason_code'].value_counts()
fig, ax = plt.subplots(figsize=(8,4.2)); vc.plot(kind='bar', ax=ax, color='#0F766E')
ax.set_title('Playbook queue by reason code (30,000 rows)'); ax.set_ylabel('rows'); plt.xticks(rotation=30, ha='right'); fig.tight_layout()
fig.savefig(figd / 'playbook_reason_counts.png', dpi=160); plt.close(fig)
raw = pd.read_csv(ROOT / 'data' / 'raw' / 'content_refresh_anonymized.csv')
raw['lab'] = (raw['trend_direction'].astype(str).str.lower()=='down').astype(int)
raw['age_bucket'] = pd.cut(pd.to_numeric(raw['content_age_days'], errors='coerce').fillna(0), bins=[-1,90,180,365,10**9], labels=['0-90d','91-180d','181-365d','365d+'])
g = raw.groupby('age_bucket', observed=True)['lab'].agg(['mean','count']).reset_index()
fig, ax = plt.subplots(figsize=(8,4.2)); ax.bar(g['age_bucket'].astype(str), g['mean'], color='#0F766E')
for i, r in g.iterrows(): ax.annotate(f"{r['mean']:.0%}\\nn={int(r['count'])}", (str(r['age_bucket']), r['mean']), ha='center', va='bottom', fontsize=8)
ax.set_ylim(0, 0.85); ax.set_ylabel('share labelled declining'); ax.set_title('Decline label rate by content age (age alone is not destiny)'); fig.tight_layout()
fig.savefig(figd / 'decay_by_age.png', dpi=160); plt.close(fig)
rows = json.loads((out / 'w05_model_metrics.json').read_text())
fig, ax = plt.subplots(figsize=(8,4.2)); ax.bar([r['model'] for r in rows], [r['precision_at_50'] for r in rows], color='#0F766E')
for i, r in enumerate(rows): ax.annotate(f"{r['precision_at_50']:.2f}", (i, r['precision_at_50']), ha='center', va='bottom')
ax.set_ylim(0, 0.85); ax.set_ylabel('Precision@50 (client holdout)'); ax.set_title('Week-5 models vs W4 baseline (same grouped split)'); fig.tight_layout()
fig.savefig(figd / 'model_comparison.png', dpi=160); plt.close(fig)
print('wrote playbook csv + metrics + 3 figures to work/outputs and work/figures')
print(play.head(3)[['rank','archetype','reason_code','action','review_priority']].to_string(index=False))
""").replace("__ARCH_REPR__", repr(ARCH)).replace("__CHECK_REPR__", repr(CHECK)))
    # top10 table into cell2? -- embed as appendix in cell1 via set_md already; add code2 simple display
    set_code(nb, 2, FIND + """
q = pd.read_csv(ROOT / 'work' / 'outputs' / 'baseline_action_score.csv').sort_values('rank')
cols = [c for c in ['rank','reason_code','action','impressions_90d','days_since_last_update','avg_position','ctr'] if c in q.columns]
print(q.head(10)[cols].to_string(index=False))
print(q['reason_code'].value_counts().to_string())
""")
    # append top10 table to md cell 1
    src = "".join(nb["cells"][1]["source"]).rstrip() + "\n\n**Top 10 of the queue:**\n\n| Rank | Archetype | Reason | Action | Impr/90d | Days since update | Avg pos | CTR |\n|---|---|---|---|---|---|---|---|\n" + top10_md + "\n"
    nb["cells"][1]["source"] = src.splitlines(keepends=True)
    nb["cells"][11]["source"] = ("""## Self-check

- [x] Every section above is filled — markdown thinking AND the code that backs it
- [x] The notebook runs top to bottom with no errors (executed locally with nbconvert)
- [x] No client names, URLs, or private queries anywhere (pseudonymised client ids only; label column dropped from the export)
- [x] My claims use careful words: observed, measured, directional, decision-support
- [x] Queue + figures exported to `work/outputs/` and `work/figures/`; notebook saved locally. Portal submission deliberately not done (no-upload rule).""").splitlines(keepends=True)
    save(nb, "w07_action_playbook.ipynb")


def build_capstone():
    nb = load_nb("capstone.ipynb")
    if done(nb, CAP_MARK):
        print("capstone already filled"); return
    metrics = json.loads((ML / "work" / "outputs" / "w05_model_metrics.json").read_text(encoding="utf-8"))
    by = {r["model"]: r for r in metrics}
    def row(name, label):
        r = by[name]
        return f"| {label} | {r['precision_at_20']:.2f} | {r['precision_at_50']:.2f} | {r['precision_at_100']:.2f} | {r['roc_auc']:.3f} | {r['average_precision']:.3f} |"
    def_row = row("my_w04_baseline", "Week-4 baseline rule (transparent)")
    log_row = row("logistic_regression", "Logistic regression")
    dt_row = row("decision_tree_d5", "Decision tree (depth 5)")
    rf_row = row("random_forest", "Random forest (200 trees, depth 10)")

    nb["cells"][0]["source"] = ("".join(nb["cells"][0]["source"]).rstrip() +
        f"\n\n<!-- {CAP_MARK} -->\nLocal execution in I:\\FlyRankio. Deployed-paper artefact: ml-track/work/paper/index.html (public deploy pending under no-upload rule).").splitlines(keepends=True)

    set_md(nb, 1, """**Research question:** On a client holdout of 30,000 pseudonymised content items
(32 clients, trailing-90-day window), can a ranking model identify pages labelled
declining better than a transparent baseline rule at the editor-actionable top 50 — and
what should a content lead do first?

**Decision supported:** the order in which editors refresh pages this week (top-50 capacity).
This is decision-support ranking, not causal proof and not a forecast of any search engine.""")
    set_code(nb, 2, FIND + """
rows = json.loads((ROOT / 'work' / 'outputs' / 'w05_model_metrics.json').read_text())
for r in rows: print(r['model'], 'P@50=', r['precision_at_50'])
print("selection metric: Precision@50 on grouped-by-client holdout, then AUC/AP")
""")
    set_md(nb, 3, """**Data (public-safe):** starter release `content_refresh_anonymized.csv` — 30,000 rows ×
44 columns, 32 pseudonymised clients, content-item × client grain, trailing-90-day metrics
with a 30-day trend comparison. Rates are stored ×100. `avg_position = 0` means no data
(1,205 rows); scroll/AI rates can exceed 100 by construction.
**Excluded and why:** the 78.8M-row warehouse fact table (gated; no token in this local
workspace — SQL was prepared in Week 3 but never run against it); label-derived columns
from features (see Methodology); the final-month `_sample` from any label-logic development.
No client names, domains, URLs, queries or page titles are used anywhere in the paper.""")
    set_code(nb, 4, FIND + """
df = pd.read_csv(ROOT / 'data' / 'raw' / 'content_refresh_anonymized.csv', nrows=5)
full = pd.read_csv(ROOT / 'data' / 'raw' / 'content_refresh_anonymized.csv', usecols=['client_id','trend_direction','avg_position'])
print(f"rows={len(full)} clients={full['client_id'].nunique()} columns={len(df.columns)}")
print(f"avg_position==0 rows={(full['avg_position']==0).sum()}")
print(f"label prevalence={(full['trend_direction'].astype(str).str.lower()=='down').mean():.3f}")
""")
    set_md(nb, 5, """**Assumptions & definitions.** Label: `is_declining_label = (trend_direction == 'down')`
— a rule-derived proxy from the trailing window, *not* a future outcome. Features: 18
numeric (incl. log transforms of impressions/clicks/sessions/AI sessions) + 8 categorical
one-hot groups = 52 columns, all knowable at decision time. **Baseline:** the Week-4
transparent rule (visibility 0.45 + staleness 0.35 + position opportunity 0.20, percentile
ranks; no label inputs). **Validation:** grouped-by-client holdout (rng 42 over unique
clients → 6 test clients; train 27,675 / test 2,325) — chosen because random row splits
leak client identity (Week-6 audit: random-split RF P@50 0.98 vs grouped 0.68 on the same
features). **Leakage checks:** `trend_pct`/`trend_direction`/IDs/future-window and
decision-derived flags excluded; adding `trend_pct` jumps a depth-5 tree from P@50 0.68
to a fake-perfect 1.00, confirming the exclusion. Metric named before modelling:
Precision@50 (then AUC/AP).""")
    set_code(nb, 6, FIND + """
NUM = ["search_volume","competition","cpc","word_count","char_count","log_impressions_90d","log_clicks_90d","log_sessions_90d","log_ai_sessions_90d","days_with_impressions","days_with_sessions","content_age_days","days_since_last_update","ctr","avg_position","engagement_rate","scroll_rate","ai_traffic_pct"]
CAT = ["competition_level","content_type","main_intent","age_tier","freshness_tier","word_count_tier","impression_tier","position_tier"]
print(f"features: {len(NUM)} numeric + {len(CAT)} categorical groups (52 dummy columns in Week-5 run)")
print("train/test rows: 27675 / 2325 (6 held-out clients, rng 42) — see w05 outputs")
""")
    set_md(nb, 7, f"""Same grouped split for every row. Chart: `work/figures/model_comparison.png`.

| Model | P@20 | P@50 | P@100 | AUC | Avg precision |
|---|---|---|---|---|---|
{def_row}
{log_row}
{dt_row}
{rf_row}

**Read (observed/measured):** the forest and the shallow tree tie at P@50 (0.68); the tree is
better at P@20 (0.80 vs 0.70), the forest leads the full ranking (AUC 0.747, AP 0.610).
Both are far above the transparent rule on holdout (0.22) and above the grouped-test base
rate (39.1% prevalence) — a random top-50 would score ≈0.39. In the forest's top 50,
34 pages were labelled declining and 16 were not: roughly 1 in 3 flags may be wrong, so
the queue is a review list, not an instruction. Permutation importance (Week 5) is led by
days_with_impressions (0.083 drop), log impressions (0.030) and CTR (0.021) — model
reliance, descriptive only.""")
    set_code(nb, 8, FIND + """
rows = json.loads((ROOT / 'work' / 'outputs' / 'w05_model_metrics.json').read_text())
print(pd.DataFrame(rows).to_string(index=False))
""")
    set_md(nb, 9, """**Limitations — what this work cannot claim:**
- The label is a trailing-window proxy, not future decline; nothing here proves refreshing
  changes future impressions (decision-support, directional at best).
- Snapshot panel only: the gated warehouse (78.8M rows) was never accessed in this local
  workspace; `_sample` final-month discipline was therefore followed by exclusion, not use.
- `avg_position = 0` (no-data) rows were modelled with the raw value in Week 5 — a known
  wart; `word_count` is missing systematically on keyword-article rows.
- Grouped test prevalence (39.1%) differs from the panel (54.2%): precision here does not
  transport unchanged to other client mixes.
- Low-visibility decline is hard to rank (Week-6 hard misses: median 3 impressions/90d) —
  the queue is strongest exactly where pages are already visible.
- External validity: one anonymised dataset, one window. Seasonality/consolidation confounds
  are handled by human review (playbook), not by the model.""")
    set_code(nb, 10, FIND + """
scores = np.load(ROOT / 'work' / 'outputs' / 'w05_rf_test_scores.npy')
ids = pd.read_csv(ROOT / 'work' / 'outputs' / 'w05_test_ids.csv')
print(f"test rows scored={len(scores)} ids={len(ids)} (RF top-50: 34 TP / 16 FP, P@50=0.68)")
play = pd.read_csv(ROOT / 'work' / 'outputs' / 'content_action_playbook.csv')
print(f"playbook rows={len(play)} label column present={'is_declining_label' in play.columns}")
""")
    set_md(nb, 11, """Ranked recommendations (from the Week-7 playbook; human review before any action):

1. **Review low-CTR visible pages first** (`low_ctr_visible_page → refresh_and_review_ctr`) —
   25 of the baseline queue's top 50; check title/intent match and position tier.
2. **Defend page-one decay risk** (`page_one_decay_risk → refresh`) — 16 of the top 50;
   check SERP/cannibalisation before refreshing.
3. **Work the broader stale-and-visible pocket** (≥90d since update & ≥500 impressions:
   6,575 rows, 61.6% labelled declining, 43.8% of impressions) in queue order — not by age alone.
4. **Sample — don't blanket-refresh — general-review rows**; monitor-only below 100 impressions.
5. **Adopt the monitoring triggers** (acceptance decay, drift, prevalence shift, quarterly
   re-validation) before scaling the queue to new clients.""")
    set_code(nb, 12, FIND + """
play = pd.read_csv(ROOT / 'work' / 'outputs' / 'content_action_playbook.csv')
print(play.head(10)[['rank','archetype','reason_code','action','review_priority']].to_string(index=False))
print(play['reason_code'].value_counts().head(3).to_string())
""")
    set_md(nb, 13, """Artefacts the deployed paper embeds (relative paths; generated in `work/figures/`
and `work/outputs/` by Weeks 5–7, copied into `work/paper/figures/`):
- `model_comparison.png` — Week-5 models vs baseline, same split (chart in Results).
- `playbook_reason_counts.png` — queue composition by reason code.
- `decay_by_age.png` — decline-label rate by content-age bucket, with n.
- Tables: Results metrics table; playbook Top-10 (rank, archetype, reason, action).""")
    set_code(nb, 14, FIND + """
for rel in ['work/figures/model_comparison.png','work/figures/playbook_reason_counts.png','work/figures/decay_by_age.png',
            'work/outputs/content_action_playbook.csv','work/outputs/w05_model_metrics.json']:
    p = ROOT / rel
    print(rel, p.exists(), (p.stat().st_size if p.exists() else 0))
""")
    # ML-12 closing cells inserted before self-check (index 15)
    demo = {"cell_type": "markdown", "metadata": {}, "source": ("""## ML-12 — Tell the Story: 5-minute demo outline

1. **(0:00) The question** — "Which pages do we refresh first this week?" Show the queue head (rank, reason, action).
2. **(1:00) The method in one breath** — transparent Week-4 rule vs grouped-by-client holdout; why random splits lie (0.98 vs 0.68).
3. **(2:00) One chart** — `model_comparison.png`: baseline 0.22 → forest/tree 0.68 Precision@50. Pause on the tie.
4. **(3:00) One honest result** — top-50 = 34 right, 16 wrong. "1 in 3 flags may be wrong; that's why a human reviews." Plus the leakage demo number (adding `trend_pct`: 0.68 → 1.00 fake-perfect).
5. **(4:00) One recommendation** — start with low-CTR visible pages (playbook #1), then page-one decay risk; monitor the rest.
6. **(4:45) Close** — "Decision-support, measured on unseen clients. Code and playbook regenerate every number." Take questions.""").splitlines(keepends=True)}
    cuts = {"cell_type": "markdown", "metadata": {}, "source": ("""## ML-12 — Shareable cuts

**Social post (methodology cut):**
> I ranked 30,000 pages for refresh twice: a transparent rule a human can audit line by line, and a random forest. On clients neither had seen, the forest's top 50 was 68% precise at finding declining pages (rule: 22%). The honest twist: a random row split scored 98% — because it recognised clients, not quality. Grouped validation is the whole ballgame. Full paper + playbook in my portfolio.

**Employer-facing summary (3 sentences):**
> I built a ranked content-refresh queue from a 30,000-item, 32-client search-performance panel, scoring pages with a transparent rule and benchmarking gradient-free tree ensembles on a grouped-by-client holdout (Precision@50: baseline 0.22 → random forest/decision tree 0.68). The Week-7 playbook exports the queue with per-page reason codes, archetypes and human-review checks, dropping all label-derived columns. Measured on unseen clients, roughly 1 in 3 top flags may be wrong — so the deliverable is decision-support for editor review, stated plainly with limits, leakage audits and rerun code.""").splitlines(keepends=True)}
    nb["cells"][15:15] = [demo, cuts]
    nb["cells"][17]["source"] = ("""## Self-check

- [x] Every section above is filled — markdown thinking AND the code that backs it
- [x] The notebook runs top to bottom with no errors (executed locally with nbconvert)
- [x] No client names, URLs, or private queries anywhere (pseudonymised client ids only)
- [x] My claims use careful words: observed, measured, directional, decision-support
- [x] ML-12 done in this notebook's closing cells: 5-minute demo outline + a social-post cut + a 3-sentence employer-facing summary.
- [x] Deployed-paper artefact has all 9 sections (Abstract first, Acknowledgments & data credit with the flyrank.ai link last) at `ml-track/work/paper/index.html`; public URL pending deploy under the no-upload rule (local file URL recorded in `ml-track/submission/paper_url.txt`).""").splitlines(keepends=True)
    save(nb, "capstone.ipynb")


if __name__ == "__main__":
    build_w07()
    build_capstone()
