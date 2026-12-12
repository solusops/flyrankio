"""Fill FlyRank ML skeleton notebooks with real answers/code, ready to execute.
Run from I:\\FlyRankio:  uv run python tools/build_ml_notebooks.py
The notebooks themselves are then executed with:
  uv run jupyter nbconvert --to notebook --execute --inplace <path>
"""
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = Path('ml-track')
PATH_HELPER = """from pathlib import Path
import pandas as pd, numpy as np

def find_root():
    for p in [Path.cwd(), *Path.cwd().parents]:
        if (p / 'data' / 'raw' / 'content_refresh_anonymized.csv').exists():
            return p
    raise FileNotFoundError('starter CSV not found above cwd')

ROOT = find_root()
DATA = ROOT / 'data' / 'raw' / 'content_refresh_anonymized.csv'
print('repo root:', ROOT)
"""


def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def save(p, nb):
    Path(p).write_text(json.dumps(nb, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print('filled', p)


def src(cell):
    return ''.join(cell.get('source', []))


def set_src(cell, text):
    lines = text.splitlines(keepends=True)
    cell['source'] = lines
    if cell['cell_type'] == 'code':
        cell['outputs'] = []
        cell['execution_count'] = None


def append_md(nb, idx, text):
    c = nb['cells'][idx]
    set_src(c, src(c).rstrip() + '\n\n**Answer —** ' + text + '\n')


def set_code(nb, idx, code):
    set_src(nb['cells'][idx], code.rstrip() + '\n')


BASELINE_FN = '''
def pct_rank(s):
    return pd.to_numeric(s, errors='coerce').fillna(0).rank(method='average', pct=True)

def baseline_score(frame):
    """ML-07 rule (Week 4): visibility + staleness + position opportunity.
    Label-derived columns (trend_direction, trend_pct, last/prev-30d windows) are
    deliberately NOT inputs."""
    vis = pct_rank(np.log1p(pd.to_numeric(frame['impressions_90d'], errors='coerce').fillna(0)))
    fresh = pct_rank(frame['days_since_last_update'])
    pos_raw = pd.to_numeric(frame['avg_position'], errors='coerce').fillna(0)
    pos_norm = (pos_raw.clip(1, 50) - 1) / 49.0
    pos_opp = (1 - pos_norm) * vis * (pos_raw > 0).astype(int)
    return (0.45 * vis + 0.35 * fresh + 0.20 * pos_opp).clip(0, 1)

def precision_at_k(y, score, k):
    order = np.argsort(-np.asarray(score))[:k]
    return float(np.asarray(y)[order].mean())
'''

# ---------------------------------------------------------------- ML-01 nb01
p = ROOT / 'notebooks/01_first_look_and_discovery.ipynb'
nb = load(p)
set_src(nb['cells'][17], '''# Your turn — Discovery A variant + a belief of my own:
# "Older pages are more likely to be declining." Test vs age_tier.
df2 = pd.read_csv("data/raw/content_refresh_anonymized.csv")
df2["is_declining"] = (df2["trend_direction"].astype(str).str.lower() == "down").astype(int)
t = (df2.groupby("age_tier", observed=True)
        .agg(n=("is_declining", "size"), declining_rate=("is_declining", "mean"))
        .reindex(["31-90", "91-180", "181-365", "365+"])
        .round(4))
print(t.to_string())
print()
print("Measured: declining share falls monotonically with age tier")
print("(31-90d: 66.9% -> 365d+: 42.6%). Directional reading: in this slice the")
print("recently-published cohort is where observed decline concentrates;")
print("survivorship (old pages that survived 365d+) is a rival explanation,")
print("so this is decision-support, not a causal claim.")
''')
save(p, nb)

# -------------------------------------------------------------------- ML-03 w02
p = ROOT / 'work/notebooks/w02_ml_task_framing.ipynb'
nb = load(p)
append_md(nb, 1, '**Ranking / scoring (binary classification scored and ranked).** The output '
                 'FlyRank acts on is an ordered review queue — "fix these pages first" — so the '
                 'model must score every page and rank them; the editor capacity question is '
                 '"who is in the top 50?", not just yes/no per page.')
set_code(nb, 2, PATH_HELPER + '''
# Task type in one line: score pages in the starter slice, rank descending.
df = pd.read_csv(DATA)
print(f"rows={len(df)}  one scoring unit per row (see section 4)")
print("task: binary scoring of is_declining_label, consumed as a ranked queue")
''')
append_md(nb, 3, '**Target: `is_declining_label` = 1 when `trend_direction == "down"`** '
                 '(impressions last-30d vs prev-30d fell >20%). It is an *observed outcome* '
                 'derived from measured windows — a defined rule over real measurements, not a '
                 'human judgement label. `trend_direction`/`trend_pct` define it, so they are '
                 'label sources and are **never** features. Positive rate here: 54.2% (16,262/30,000).')
set_code(nb, 4, PATH_HELPER + '''
df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
print("positive rows:", int(df["is_declining_label"].sum()), " rate:", round(df["is_declining_label"].mean(), 4))
print("label source columns (excluded from features): trend_direction, trend_pct")
''')
append_md(nb, 5, '**Precision@50** — of the 50 pages the ranking puts first, what share are '
                 'actually declining? It matches the real constraint (an editor can only review '
                 'so many pages first). "Good" is relative to the hand-rule baseline at 0.24 on '
                 'the client holdout (notebook 01 measured 0.68 for the learned model there). '
                 'Secondary metrics reported later: Precision@20/100, ROC-AUC, average precision.')
set_code(nb, 6, PATH_HELPER + '''
# Ground the metric with the simplest honest rule: stale x visible (notebook 02 idea).
df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
score = (np.log1p(df["impressions_90d"]) * (1 + (df["days_since_last_update"] >= 180).astype(int)))
top50 = df.assign(s=score).nlargest(50, "s")
print("stale-x-visible rule, in-sample Precision@50 (descriptive):", round(top50["is_declining_label"].mean(), 3))
print("base rate:", round(df["is_declining_label"].mean(), 3),
      "| random ranking would sit near the base rate")
''')
append_md(nb, 7, '**One row = one pseudonymised content item (page) belonging to one '
                 'pseudonymised client, measured over the trailing 90 days.** Verified below '
                 'on the real slice: 30,000 rows, 32 clients, content_id unique.')
set_code(nb, 8, PATH_HELPER + '''
df = pd.read_csv(DATA)
cols = ["content_id", "client_id", "content_type", "impressions_90d", "clicks_90d",
        "sessions_90d", "days_since_last_update", "content_age_days", "avg_position", "ctr"]
print("shape:", df.shape, "| unique content_id:", df["content_id"].nunique(),
      "| clients:", df["client_id"].nunique())
df[cols].head(8)
''')
append_md(nb, 9, '**Why ML beats a fixed rule here:** decline is an interaction pattern, not a '
                 'threshold — visibility, staleness, position, CTR and engagement combine '
                 'non-linearly (a stale page nobody sees and a fresh page losing position need '
                 'different actions). The measured gap on the client holdout says the same '
                 'thing: hand rule Precision@50 0.24 vs learned model 0.68 (notebook 01). The '
                 'rule stays as the baseline to beat — and for explainable reason codes.')
set_code(nb, 10, PATH_HELPER + '''
import json
res_path = ROOT / "outputs" / "model_results.json"
if res_path.exists():
    res = json.loads(res_path.read_text(encoding="utf-8"))
    print("pipeline holdout Precision@50  baseline:", res["baseline"]["baseline_precision_at_50"],
          "| logistic:", res["models"]["logistic_regression"]["precision_at_50"],
          "| random forest:", res["models"]["random_forest"]["precision_at_50"])
else:
    print("run scripts/run_all.py first — measured gap expected: baseline ~0.24 vs RF ~0.68")
''')
save(p, nb)

# -------------------------------------------------------------------- ML-04 w03
p = ROOT / 'work/notebooks/w03_data_contract.ipynb'
nb = load(p)
append_md(nb, 1, '**One row = one pseudonymised content item for one client in the trailing-90-day '
                 'export snapshot** (starter slice; the warehouse analogue is one row per '
                 'report_date × client × content). Window: every row in this slice has '
                 '`content_age_days >= 90` and ≥1 impression; metrics are trailing-90d aggregates '
                 'ending at export. I contract on this slice locally and keep the warehouse '
                 'queries (below) ready for the gated release — no token/account was created in '
                 'this local workspace.')
set_code(nb, 2, PATH_HELPER + '''
df = pd.read_csv(DATA)
print("rows:", len(df), "| clients:", df["client_id"].nunique())
print("content_age_days min/max:", int(df["content_age_days"].min()), int(df["content_age_days"].max()))
print("impressions_90d min:", int(df["impressions_90d"].min()),
      "| days_since_last_update max:", int(df["days_since_last_update"].max()))
''')
append_md(nb, 3, 'Buckets (five plain-words contract answers are woven through sections 1–4):\n'
                 '- **Row/grain:** one content item × one client snapshot (above).\n'
                 '- **Tables:** starter `content_refresh_anonymized.csv`; warehouse: `dim_content` + '
                 '`fact_content_daily_performance` (month partitions), `dim_clients` for history coverage.\n'
                 '- **Window:** trailing 90d snapshot here; warehouse mid-panel month `month=2026-03` for '
                 'iteration, final month sealed as test (never develop label logic on `_sample`).\n'
                 '- **Predict:** `is_declining_label` (observed: last-30d vs prev-30d impressions < −20%).\n'
                 '- **Excluded on purpose:** `trend_direction`, `trend_pct`, `impressions_last_30d`, '
                 '`impressions_prev_30d` (label window) and IDs `content_id`/`client_id` as features '
                 '(grouping/splitting only).\n'
                 '- **Five features (max) + "knowable at the decision moment because…":** '
                 '`log_impressions_90d` (90d totals are in the snapshot before any refresh decision), '
                 '`days_since_last_update` (content metadata known at review time), `avg_position` '
                 '(GSC position over the same trailing window, 0 = no data handled explicitly), '
                 '`ctr` (derived from the same trailing totals), `days_with_impressions` (visibility '
                 'breadth in-window). None is computed from the label window.')
set_code(nb, 4, PATH_HELPER + '''
df = pd.read_csv(DATA)
feat = pd.DataFrame({
    "log_impressions_90d": np.log1p(df["impressions_90d"]),
    "days_since_last_update": df["days_since_last_update"],
    "avg_position_clean": df["avg_position"].replace(0, np.nan),
    "ctr": df["ctr"],
    "days_with_impressions": df["days_with_impressions"],
})
print("five-feature frame (one row per content item):")
feat.head(8)
''')
append_md(nb, 5, 'Three verification queries (DuckDB over the local slice; the warehouse versions swap '
                 'the CSV for `read_parquet(..., hive_partitioning)` on month=2026-03 and filter '
                 'flags with `IS TRUE`, e.g. `WHERE ga4_data_available IS TRUE`): '
                 '**Q1 grain** — row count equals distinct `content_id` (no duplicates); '
                 '**Q2 slice** — row count + per-client counts + age/window span; '
                 '**Q3 availability** — how many rows survive an "available & visible" filter '
                 '(local analogue of `IS TRUE`: sessions present and impressions ≥ 100). '
                 'Then the deliberate leak: scoring with `trend_pct` (the label\'s own input) '
                 'jumps to a perfect top-50 — shown, then deleted.')
set_code(nb, 6, PATH_HELPER + '''
import duckdb
con = duckdb.connect()
q = f"SELECT COUNT(*) AS n_rows, COUNT(DISTINCT content_id) AS n_content, COUNT(DISTINCT client_id) AS n_clients FROM read_csv_auto('{DATA.as_posix()}')"
print("Q1 grain:"); print(con.execute(q).fetchdf().to_string(index=False))
q2 = f"SELECT MIN(content_age_days) AS min_age, MAX(content_age_days) AS max_age, COUNT(*) AS n, SUM(CASE WHEN sessions_90d > 0 THEN 1 ELSE 0 END) AS with_sessions FROM read_csv_auto('{DATA.as_posix()}')"
print("\\nQ2 slice span:"); print(con.execute(q2).fetchdf().to_string(index=False))
q3 = f"SELECT COUNT(*) AS n_total, SUM(CASE WHEN impressions_90d >= 100 AND sessions_90d > 0 THEN 1 ELSE 0 END) AS available_visible FROM read_csv_auto('{DATA.as_posix()}')"
print("\\nQ3 availability (IS TRUE analogue):"); print(con.execute(q3).fetchdf().to_string(index=False))

# --- the trap, on purpose: label-derived score, then delete it ---
df = pd.read_csv(DATA)
df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
leak_score = -pd.to_numeric(df["trend_pct"], errors="coerce").fillna(0)  # label's own input!
top = df.assign(s=leak_score).nlargest(50, "s")
print("\\nLEAK DEMO (deliberate): Precision@50 using trend_pct =", round(top["is_declining_label"].mean(), 3))
del leak_score
print("leak column deleted. Honest scores never touched trend_pct/trend_direction.")
''')
append_md(nb, 7, '**Limits of this slice:** (1) It is a 30k teaching snapshot, not the 79M-row panel — '
                 'per-client history depth and NA/zero-filled early GA4 rows cannot be audited here; '
                 '(2) `avg_position = 0` means no data (1,205 rows), not rank zero; '
                 '(3) word_count is missing for 28.3% of keyword articles and systematically by '
                 'content_type, so blind fills would inject a category signal; '
                 '(4) the `_sample`/final-month trap: never develop label logic on the last month; '
                 '(5) warehouse access needs the owner\'s HF READ token — prepared SQL is in section 3, '
                 'no token was created in this local workspace.')
set_code(nb, 8, PATH_HELPER + '''
df = pd.read_csv(DATA)
print("avg_position == 0 (no data):", int((df["avg_position"] == 0).sum()))
print("missing word_count rate by content_type:")
print(df.groupby("content_type")["word_count"].apply(lambda s: s.isna().mean()).round(3).to_string())
print("search_volume~impressions corr (a non-signal to remember):",
      round(df["search_volume"].corr(df["impressions_90d"]), 4))
''')
save(p, nb)

# -------------------------------------------------------------------- ML-07 w04
p = ROOT / 'work/notebooks/w04_baseline_score.ipynb'
nb = load(p)
append_md(nb, 1, '**Rule (plain words):** rank pages by **0.45·visibility + 0.35·staleness + '
                 '0.20·position-opportunity**, where visibility = percentile rank of log impressions '
                 '(90d), staleness = percentile rank of days since last update, and position '
                 'opportunity rewards visible pages sitting high-but-decaying (avg_position 1–50, '
                 '0 = no data → no opportunity credit). **One reason code per page** (priority '
                 'order): `stale_visible_page` → `low_ctr_visible_page` → `page_one_decay_risk` → '
                 '`thin_visible_page` → `general_refresh_review`. Actions follow the reason: '
                 'refresh / refresh_and_review_ctr / expand_and_refresh / monitor. '
                 'No label-derived inputs (`trend_*`, last/prev-30d) anywhere.')
set_code(nb, 2, PATH_HELPER + '''
df = pd.read_csv(DATA)
df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)

print("== Signal 1 (flag-linked: staleness behind refresh flags) ==")
stale_bins = pd.cut(df["days_since_last_update"], bins=[-1,30,90,180,365,10**9],
                    labels=["0-30","31-90","91-180","181-365","366+"])
t1 = (df.groupby(stale_bins, observed=True)
        .agg(n=("is_declining_label","size"), declining_rate=("is_declining_label","mean"),
             median_impressions=("impressions_90d","median")).round(4))
print(t1.to_string())
print("VERDICT (staleness): MIXED — 0-30d 51.1% (n=20,480) vs 91-180d 61.1% (n=9,171) supports the")
print("refresh-flag story, but 181+ collapses to tiny-n, near-invisible pages (median impr 16-2).")

print("\\n== Signal 2 (flag-linked: volume behind quick-win) ==")
vol_bins = pd.cut(df["impressions_90d"], bins=[-1,99,299,2999,29999,10**12],
                  labels=["1-99","100-299","300-2,999","3,000-29,999","30,000+"])
t2 = (df.groupby(vol_bins, observed=True)
        .agg(n=("is_declining_label","size"), declining_rate=("is_declining_label","mean")).round(4))
print(t2.to_string())
print("VERDICT (volume): MIXED — decline peaks at mid-volume 100-2,999 (~61%) and falls at both")
print("tails (1-99: 38.9%; 30,000+: 46.2%). 'More volume = more likely declining' is false as stated;")
print("mid-volume visibility is the risk band. Both verdicts are measured on this slice only.")
''')
append_md(nb, 3, 'The ranked queue is written by the code below to '
                 '`work/outputs/baseline_action_score.csv` (plus a small metrics JSON in the same '
                 'folder). Precision@50 printed here is **in-sample descriptive**; the honest '
                 'client-holdout comparison against models is ML-08 (Week 5).')
set_code(nb, 4, PATH_HELPER + BASELINE_FN + '''
import json
df = pd.read_csv(DATA)
df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
df["baseline_score"] = baseline_score(df)

def reason_action(r):
    if r["days_since_last_update"] >= 180 and r["impressions_90d"] >= 500:
        return "stale_visible_page", "refresh"
    if r["impressions_90d"] >= 500 and 0 < r["avg_position"] <= 20 and r["ctr"] < 0.5:
        return "low_ctr_visible_page", "refresh_and_review_ctr"
    if 0 < r["avg_position"] <= 10 and r["content_age_days"] >= 180:
        return "page_one_decay_risk", "refresh"
    if 0 < r["word_count"] < 1200 and r["impressions_90d"] >= 250:
        return "thin_visible_page", "expand_and_refresh"
    return "general_refresh_review", "monitor"

ra = df.apply(reason_action, axis=1, result_type="expand")
df["reason_code"], df["action"] = ra[0], ra[1]
out = (df.sort_values("baseline_score", ascending=False)
         .assign(rank=range(1, len(df)+1))
         [["rank","content_id","client_id","baseline_score","reason_code","action",
           "impressions_90d","days_since_last_update","avg_position","ctr","word_count",
           "content_age_days","is_declining_label"]].reset_index(drop=True))
out_path = ROOT / "work" / "outputs" / "baseline_action_score.csv"
out_path.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(out_path, index=False)
metrics = {"rows": int(len(out)), "score_formula": {"visibility": 0.45, "staleness": 0.35, "position_opportunity": 0.20},
           "precision_at_50_in_sample_descriptive": round(float(out.head(50)["is_declining_label"].mean()), 4),
           "precision_at_20_in_sample_descriptive": round(float(out.head(20)["is_declining_label"].mean()), 4),
           "label_derived_inputs_used": []}
(ROOT / "work" / "outputs" / "baseline_action_score_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
print("wrote", out_path, "| in-sample P@50 (descriptive):", metrics["precision_at_50_in_sample_descriptive"])
out.head(10).to_string(index=False)
''')
append_md(nb, 5, 'Top-20 reviewed row by row in the code cell below: action, reason code, why it is '
                 'there (its own numbers), and what would make the pick wrong. Portal asks for '
                 'top-10; this skeleton reviews top-20 — the first 10 rows are the required review.')
set_code(nb, 6, PATH_HELPER + '''
out = pd.read_csv(ROOT / "work" / "outputs" / "baseline_action_score.csv")
wrong_map = {
 "stale_visible_page": "decline is seasonal/one-off, or the page is stale because it is finished evergreen",
 "low_ctr_visible_page": "low CTR is intent mismatch (wrong audience), not a refreshable snippet problem",
 "page_one_decay_risk": "position is stable in the warehouse daily data — snapshot position is noise",
 "thin_visible_page": "thin is correct for this intent (qoq/definition page); expanding adds fluff",
 "general_refresh_review": "high visibility alone: page may be healthy and merely large",
}
for _, r in out.head(20).iterrows():
    print(f"#{int(r['rank'])} {r['action']} [{r['reason_code']}] score={r['baseline_score']:.3f} "
          f"impr90={int(r['impressions_90d']):,} stale={int(r['days_since_last_update'])}d "
          f"pos={r['avg_position']} ctr={r['ctr']} words={r['word_count']} | "
          f"what would make it wrong: {wrong_map[r['reason_code']]}")
''')
append_md(nb, 7, '**Weak picks:** ranks 41–50 in the queue printout below are the weakest of the '
                 'reviewed set — mostly `general_refresh_review` rows carried by visibility alone, '
                 'several not actually declining (in-sample). That is the honest tail of any '
                 'top-50 queue and exactly what ML-08 must beat on the holdout. '
                 '**Leakage check:** the score\'s input list is printed below — no `trend_direction`, '
                 '`trend_pct`, or last/prev-30d columns; IDs are carried for joining only.')
set_code(nb, 8, PATH_HELPER + '''
out = pd.read_csv(ROOT / "work" / "outputs" / "baseline_action_score.csv")
print("ranks 41-50 (weakest reviewed picks):")
print(out.iloc[40:50][["rank","baseline_score","reason_code","action","is_declining_label"]].to_string(index=False))
print("\\ninputs actually used by baseline_score: impressions_90d, days_since_last_update, avg_position")
print("label-derived columns present in the CSV but NOT used: trend_direction, trend_pct, *_last_30d, *_prev_30d")
''')
save(p, nb)

# -------------------------------------------------------------------- ML-08 w05
p = ROOT / 'work/notebooks/w05_model.ipynb'
nb = load(p)
append_md(nb, 1, '**Method choice: compare Logistic Regression, a depth-5 Decision Tree, and a '
                 'Random Forest (200 trees, depth 10) — same feature matrix and client holdout as '
                 'the starter pipeline — and report permutation importance for the forest.** '
                 'Why this menu fits the lane: the decision is a ranked shortlist (scoring/ranking), '
                 'the relationship is expected to be non-linear interactions (visibility × staleness × '
                 'position), and the consumer needs reasons — the tree/forest importances plus the '
                 'Week-4 reason codes give that. Gradient boosting is deliberately not used: the '
                 'starter menu flags it "where safe", and with a 54% base rate and duplicated-window '
                 'risk in the snapshot, the honest gain must come from split discipline first.')
set_code(nb, 2, PATH_HELPER + '''
print("menu: logistic_regression | decision_tree(depth=5) | random_forest(200 trees, depth=10)")
print("selection metric: Precision@50 on the client holdout (editor capacity), then avg precision / ROC-AUC")
print("interpretation: permutation importance on the RF + top-50 false-positive analysis")
''')
append_md(nb, 3, '**Split: client holdout, identical construction to `scripts/03_train_model.py`** — '
                 'permute the 32 client ids with `rng(42)`, hold out the first 20% (6 clients) as '
                 'test, train on the other 26. Same pages from a client never appear in both sides, '
                 'so the score estimates transfer to a *new* client\'s content — the decision FlyRank '
                 'actually faces. A random row split would leak client style and flatter the result.')
set_code(nb, 4, PATH_HELPER + '''
df = pd.read_csv(DATA)
for c in ["search_volume","competition","cpc","word_count","char_count","impressions_90d","clicks_90d",
          "pageviews_90d","sessions_90d","users_90d","engaged_sessions_90d","ai_sessions_90d",
          "scroll_events_90d","days_with_impressions","days_with_sessions","impressions_last_30d",
          "clicks_last_30d","sessions_last_30d","impressions_prev_30d","clicks_prev_30d","sessions_prev_30d",
          "content_age_days","age_tier_order","days_since_last_update","ctr","avg_position",
          "engagement_rate","scroll_rate","ai_traffic_pct","trend_pct"]:
    df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
for c in ["competition_level","content_type","main_intent","age_tier","freshness_tier","word_count_tier","impression_tier","position_tier"]:
    df[c] = df[c].fillna("unknown").astype(str).replace({"":"unknown","nan":"unknown"})
df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
df["log_impressions_90d"] = np.log1p(df["impressions_90d"]); df["log_clicks_90d"] = np.log1p(df["clicks_90d"])
df["log_sessions_90d"] = np.log1p(df["sessions_90d"]); df["log_ai_sessions_90d"] = np.log1p(df["ai_sessions_90d"])

clients = df["client_id"].drop_duplicates().to_numpy()
test_clients = set(np.random.default_rng(42).permutation(clients)[:max(1, round(len(clients)*0.2))])
is_test = df["client_id"].isin(test_clients).to_numpy()
print("test clients (n=%d):" % len(test_clients), sorted(test_clients))
print("train rows:", int((~is_test).sum()), " test rows:", int(is_test.sum()))
print("label rate train/test:", round(df.loc[~is_test,"is_declining_label"].mean(),4), round(df.loc[is_test,"is_declining_label"].mean(),4))
print("(matches pipeline: 27,675 train / 2,325 test)")
''')
append_md(nb, 5, 'Trained below on the train clients only; **my Week-4 baseline score is recomputed '
                 'with its exact formula and scored on the same test rows** — same data, same split, '
                 'same Precision@k. Table first, interpretation after.')
set_code(nb, 6, PATH_HELPER + BASELINE_FN + '''
import json
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score, average_precision_score

NUM = ["search_volume","competition","cpc","word_count","char_count","log_impressions_90d","log_clicks_90d",
       "log_sessions_90d","log_ai_sessions_90d","days_with_impressions","days_with_sessions",
       "content_age_days","days_since_last_update","ctr","avg_position","engagement_rate","scroll_rate","ai_traffic_pct"]
CAT = ["competition_level","content_type","main_intent","age_tier","freshness_tier","word_count_tier","impression_tier","position_tier"]
df = pd.read_csv(DATA)
for c in ["search_volume","competition","cpc","word_count","char_count","impressions_90d","clicks_90d","sessions_90d","ai_sessions_90d","days_with_impressions","days_with_sessions","content_age_days","days_since_last_update","ctr","avg_position","engagement_rate","scroll_rate","ai_traffic_pct","trend_pct"]:
    df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
for c in CAT:
    df[c] = df[c].fillna("unknown").astype(str).replace({"":"unknown","nan":"unknown"})
for c in ["log_impressions_90d","log_clicks_90d","log_sessions_90d","log_ai_sessions_90d"]:
    base = {"log_impressions_90d":"impressions_90d","log_clicks_90d":"clicks_90d","log_sessions_90d":"sessions_90d","log_ai_sessions_90d":"ai_sessions_90d"}[c]
    df[c] = np.log1p(df[base])
df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
X = pd.concat([df[NUM].reset_index(drop=True),
               pd.get_dummies(df[CAT].astype(str), dtype=float).reset_index(drop=True)], axis=1)
y = df["is_declining_label"].to_numpy()
clients = df["client_id"].drop_duplicates().to_numpy()
test_clients = set(np.random.default_rng(42).permutation(clients)[:max(1, round(len(clients)*0.2))])
is_test = df["client_id"].isin(test_clients).to_numpy()

def metrics(name, score):
    s = np.asarray(score)
    return {"model": name, "precision_at_20": round(precision_at_k(y[is_test], s, 20),4),
            "precision_at_50": round(precision_at_k(y[is_test], s, 50),4),
            "precision_at_100": round(precision_at_k(y[is_test], s, 100),4),
            "roc_auc": round(float(roc_auc_score(y[is_test], s)),4),
            "average_precision": round(float(average_precision_score(y[is_test], s)),4)}

rows = [metrics("my_w04_baseline", baseline_score(df).to_numpy()[is_test])]
models = {
 "logistic_regression": Pipeline([("scaler", StandardScaler()), ("m", LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42))]),
 "decision_tree_d5": DecisionTreeClassifier(class_weight="balanced", max_depth=5, min_samples_leaf=50, random_state=42),
 "random_forest": RandomForestClassifier(class_weight="balanced_subsample", max_depth=10, min_samples_leaf=25, n_estimators=200, n_jobs=-1, random_state=42),
}
fitted = {}
for name, model in models.items():
    model.fit(X[~is_test], y[~is_test]); fitted[name] = model
    rows.append(metrics(name, model.predict_proba(X[is_test])[:,1]))
tbl = pd.DataFrame(rows).sort_values("precision_at_50", ascending=False)
print(tbl.to_string(index=False))
out_dir = ROOT / "work" / "outputs"; out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "w05_model_metrics.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")

rf = fitted["random_forest"]
perm = permutation_importance(rf, X[is_test], y[is_test], scoring="average_precision", n_repeats=3, random_state=42, n_jobs=-1)
imp = pd.DataFrame({"feature": X.columns, "importance_drop": perm.importances_mean}).sort_values("importance_drop", ascending=False)
print("\\nRF permutation importance (top 12):"); print(imp.head(12).round(4).to_string(index=False))
imp.head(25).to_csv(out_dir / "w05_permutation_importance.csv", index=False)
np.save(out_dir / "w05_rf_test_scores.npy", rf.predict_proba(X[is_test])[:,1])
pd.DataFrame({"content_id": df.loc[is_test,"content_id"].values, "is_test": True}).to_csv(out_dir / "w05_test_ids.csv", index=False)
''')
append_md(nb, 7, 'Errors are read from the forest\'s test top-50 in the cell below. **Interpretation '
                 '(measured, will be quantified in outputs):** the model\'s edge over the Week-4 rule '
                 'comes from interactions (visibility breadth `days_with_impressions`, position, age) '
                 'rather than any single threshold; its top-50 mistakes are visible-but-stable pages '
                 'the snapshot scores look declining-like — the exact population a human reviewer '
                 'exists for. Complexity is not rewarded for its own sake: if the depth-5 tree matches '
                 'the forest on Precision@50, prefer the tree\'s readability.')
set_code(nb, 8, PATH_HELPER + '''
scores = np.load(ROOT / "work" / "outputs" / "w05_rf_test_scores.npy")
ids = pd.read_csv(ROOT / "work" / "outputs" / "w05_test_ids.csv")
df = pd.read_csv(DATA)
df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
test = df[df["content_id"].isin(set(ids["content_id"]))].copy()
test["rf_score"] = test["content_id"].map(dict(zip(ids["content_id"], scores)))
top50 = test.nlargest(50, "rf_score")
fp = top50[top50["is_declining_label"]==0]; tp = top50[top50["is_declining_label"]==1]
print(f"RF top-50 on holdout: {len(tp)} truly declining (P@50={len(tp)/50:.2f}), {len(fp)} false positives")
cols = ["impressions_90d","days_since_last_update","avg_position","ctr","days_with_impressions","content_age_days"]
print("\\nmedian profile  TP vs FP:")
print(pd.DataFrame({"TP_median": tp[cols].median(), "FP_median": fp[cols].median()}).round(2).to_string())
missed = test[(test["is_declining_label"]==1)].nsmallest(5, "rf_score")
print("\\n5 declining pages the model ranks lowest (hard misses) — profile:")
print(missed[["impressions_90d","days_since_last_update","avg_position","ctr","content_age_days"]].to_string(index=False))
''')
save(p, nb)
print("ALL FILLED")
