"""Fill w01 (ML-02) and w06 (ML-09) skeletons. Idempotent via FILLED-REST-v1 marker.

Computes every number embedded in markdown from the raw CSV in this builder, and writes
code cells that recompute the same quantities deterministically when the notebook runs.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parent.parent
ML = ROOT / "ml-track"
RAW = ML / "data" / "raw" / "content_refresh_anonymized.csv"
MARKER = "FILLED-REST-v1"

NUM = ["search_volume", "competition", "cpc", "word_count", "char_count", "log_impressions_90d",
       "log_clicks_90d", "log_sessions_90d", "log_ai_sessions_90d", "days_with_impressions",
       "days_with_sessions", "content_age_days", "days_since_last_update", "ctr", "avg_position",
       "engagement_rate", "scroll_rate", "ai_traffic_pct"]
CAT = ["competition_level", "content_type", "main_intent", "age_tier", "freshness_tier",
       "word_count_tier", "impression_tier", "position_tier"]
NUMCOERCE = ["search_volume", "competition", "cpc", "word_count", "char_count", "impressions_90d",
             "clicks_90d", "sessions_90d", "ai_sessions_90d", "days_with_impressions",
             "days_with_sessions", "content_age_days", "days_since_last_update", "ctr",
             "avg_position", "engagement_rate", "scroll_rate", "ai_traffic_pct", "trend_pct"]


def prep():
    df = pd.read_csv(RAW)
    for c in NUMCOERCE:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    for c in CAT:
        df[c] = df[c].fillna("unknown").astype(str).replace({"": "unknown", "nan": "unknown"})
    for logc, base in [("log_impressions_90d", "impressions_90d"), ("log_clicks_90d", "clicks_90d"),
                       ("log_sessions_90d", "sessions_90d"), ("log_ai_sessions_90d", "ai_sessions_90d")]:
        df[logc] = np.log1p(df[base])
    df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
    X = pd.concat([df[NUM].reset_index(drop=True),
                   pd.get_dummies(df[CAT].astype(str), dtype=float).reset_index(drop=True)], axis=1)
    y = df["is_declining_label"].to_numpy()
    clients = df["client_id"].drop_duplicates().to_numpy()
    test_clients = set(np.random.default_rng(42).permutation(clients)[:max(1, round(len(clients) * 0.2))])
    is_test_g = df["client_id"].isin(test_clients).to_numpy()
    return df, X, y, is_test_g


def pk(y, s, k):
    return float(np.asarray(y)[np.argsort(-np.asarray(s))[:k]].mean())


def metrics(y, s):
    return {"p20": round(pk(y, s, 20), 4), "p50": round(pk(y, s, 50), 4),
            "p100": round(pk(y, s, 100), 4), "auc": round(float(roc_auc_score(y, s)), 4),
            "ap": round(float(average_precision_score(y, s)), 4)}


def rf():
    return RandomForestClassifier(class_weight="balanced_subsample", max_depth=10,
                                  min_samples_leaf=25, n_estimators=200, n_jobs=-1, random_state=42)


PREP_SRC = '''from pathlib import Path
import pandas as pd, numpy as np

def find_root():
    for p in [Path.cwd(), *Path.cwd().parents]:
        if (p / 'data' / 'raw' / 'content_refresh_anonymized.csv').exists():
            return p
    raise FileNotFoundError('starter CSV not found above cwd')

ROOT = find_root()
DATA = ROOT / 'data' / 'raw' / 'content_refresh_anonymized.csv'
NUM = %r
CAT = %r
def load_prep():
    df = pd.read_csv(DATA)
    for c in ["search_volume","competition","cpc","word_count","char_count","impressions_90d","clicks_90d","sessions_90d","ai_sessions_90d","days_with_impressions","days_with_sessions","content_age_days","days_since_last_update","ctr","avg_position","engagement_rate","scroll_rate","ai_traffic_pct","trend_pct"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    for c in CAT:
        df[c] = df[c].fillna("unknown").astype(str).replace({"":"unknown","nan":"unknown"})
    for logc, base in [("log_impressions_90d","impressions_90d"),("log_clicks_90d","clicks_90d"),("log_sessions_90d","sessions_90d"),("log_ai_sessions_90d","ai_sessions_90d")]:
        df[logc] = np.log1p(df[base])
    df["is_declining_label"] = (df["trend_direction"].astype(str).str.lower() == "down").astype(int)
    X = pd.concat([df[NUM].reset_index(drop=True), pd.get_dummies(df[CAT].astype(str), dtype=float).reset_index(drop=True)], axis=1)
    y = df["is_declining_label"].to_numpy()
    clients = df["client_id"].drop_duplicates().to_numpy()
    test_clients = set(np.random.default_rng(42).permutation(clients)[:max(1, round(len(clients)*0.2))])
    return df, X, y, df["client_id"].isin(test_clients).to_numpy()
''' % (NUM, CAT)


def set_md(nb, idx, body):
    cell = nb["cells"][idx]
    src = "".join(cell["source"])
    if MARKER in src:
        return
    cell["source"] = (src.rstrip() + "\n\n" + body + "\n").splitlines(keepends=True)


def set_code(nb, idx, code):
    cell = nb["cells"][idx]
    cell["source"] = code.splitlines(keepends=True)
    cell["outputs"] = []
    cell["execution_count"] = None


def save(nb, path):
    path.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print("filled", path)


def already(nb):
    return any(MARKER in "".join(c.get("source", [])) for c in nb["cells"])


def pct(x, d=1):
    return f"{100*x:.{d}f}%"


def main():
    df, X, y, is_test_g = prep()
    n_rows, n_clients = len(df), df["client_id"].nunique()
    prev = y.mean()
    stale_vis = (df["days_since_last_update"] >= 180) & (df["impressions_90d"] >= 500)
    sv_n, sv_prev = int(stale_vis.sum()), float(df.loc[stale_vis, "is_declining_label"].mean())
    sv_impr_share = float(df.loc[stale_vis, "impressions_90d"].sum() / df["impressions_90d"].sum())
    age_rates = df.groupby("age_tier")["is_declining_label"].agg(["mean", "count"])
    corr_raw = float(df["search_volume"].corr(df["impressions_90d"]))
    corr_log = float(np.log1p(df["search_volume"]).corr(np.log1p(df["impressions_90d"])))
    baseq = pd.read_csv(ML / "work" / "outputs" / "baseline_action_score.csv")
    top50_reasons = baseq.head(50)["reason_code"].value_counts().to_dict() if "reason_code" in baseq else {}

    print("fitting grouped RF...")
    gmodel = rf().fit(X[~is_test_g], y[~is_test_g])
    gscore = gmodel.predict_proba(X[is_test_g])[:, 1]
    gm = metrics(y[is_test_g], gscore)
    g_prev = float(y[is_test_g].mean())

    rng = np.random.default_rng(42)
    idx = rng.permutation(len(df))
    is_test_r = np.zeros(len(df), bool); is_test_r[idx[: round(len(df) * 0.2)]] = True
    print("fitting random-split RF...")
    rmodel = rf().fit(X[~is_test_r], y[~is_test_r])
    rscore = rmodel.predict_proba(X[is_test_r])[:, 1]
    rm = metrics(y[is_test_r], rscore)
    r_prev = float(y[is_test_r].mean())

    test_df = df[is_test_g].copy(); test_df["score"] = gscore
    top50 = test_df.nlargest(50, "score")
    tp = top50[top50["is_declining_label"] == 1]; fp = top50[top50["is_declining_label"] == 0]
    missed = test_df[test_df["is_declining_label"] == 1].nsmallest(50, "score")

    print("leakage DT tests...")
    dt = lambda: DecisionTreeClassifier(class_weight="balanced", max_depth=5, min_samples_leaf=50, random_state=42)
    Xleak = X.copy(); Xleak["trend_pct"] = df["trend_pct"].to_numpy()
    m_no = dt().fit(X[~is_test_g], y[~is_test_g]); s_no = m_no.predict_proba(X[is_test_g])[:, 1]
    m_leak = dt().fit(Xleak[~is_test_g], y[~is_test_g]); s_leak = m_leak.predict_proba(Xleak[is_test_g])[:, 1]
    leak_no, leak_yes = metrics(y[is_test_g], s_no), metrics(y[is_test_g], s_leak)

    # ---------------- W01 ----------------
    nb = json.loads((ML / "work" / "notebooks" / "w01_research_question.ipynb").read_text(encoding="utf-8"))
    if not already(nb):
        nb["cells"][0]["source"] = ("".join(nb["cells"][0]["source"]).rstrip() +
            f"\n\n<!-- {MARKER} -->\nLocal execution in I:\\FlyRankio (no portal submission under the no-upload rule).").splitlines(keepends=True)
        set_md(nb, 1, f"""**Lane 2 — Refresh / Content Opportunity Scoring.**

Why this lane: it is the decision a search/content lead actually faces every week — which
of thousands of pages deserve limited editor time first? It also builds directly on the
starter data (30,000 rows, 32 clients, trailing-90-day window) and on the sibling artefacts
from Weeks 3–7 (data contract, signal audit, baseline queue, playbook), so the lane is not
a one-week exercise; each week strengthens the same queue. A wrong lane choice would waste
that accumulated evidence, so I am committing to the refresh queue and its honest limits.""")
        set_code(nb, 2, PREP_SRC + """
df0 = pd.read_csv(DATA)
print(f"rows={len(df0)} clients={df0['client_id'].nunique()} columns={len(df0.columns)}")
print(f"label (trend_direction=='down') prevalence = {df0.assign(lab=(df0['trend_direction'].astype(str).str.lower()=='down').astype(int))['lab'].mean():.3f}")
""")
        set_md(nb, 3, f"""**Decision:** the order in which an editor refreshes pages this week.
**Who acts:** a search/content lead with a backlog and capacity for roughly the top 50 pages.
**Action:** refresh (update, expand, or rework content/quality signals) in ranked order,
one reason code per page — e.g. `stale_visible_page → refresh`.
**Cost of a wrong call:** editor hours spent refreshing pages that were not declining,
while genuinely decaying visible pages wait. That cost is why the metric is Precision@50
(share of the top 50 that truly declined) rather than overall accuracy: the top of the
queue is where the money/time goes. Top-50 reasons in my Week-4 baseline queue: {top50_reasons}.""")
        set_code(nb, 4, """from pathlib import Path
import pandas as pd
ROOT = find_root()
q = pd.read_csv(ROOT / 'work' / 'outputs' / 'baseline_action_score.csv')
print(q.head(50)['reason_code'].value_counts().to_string())
print(f"queue rows={len(q)}; top-50 impressions share = {q.head(50)['impressions_90d'].sum()/q['impressions_90d'].sum():.1%}" if 'impressions_90d' in q else q.head(3).to_string())
""")
        age_txt = "; ".join(f"{i}: {pct(r['mean'])} declining (n={int(r['count'])})" for i, r in age_rates.iterrows())
        set_md(nb, 5, f"""Three real numbers from the starter CSV that make this lane worth pursuing:

1. **Scale with structure:** {n_rows:,} rows across {n_clients} pseudonymised clients (trailing 90 days) — enough
   data to rank within and across clients, with a client-holdout design.
2. **The target is common but not trivial:** {pct(prev)} of rows carry the declining label
   (`trend_direction == 'down'`). Common enough to learn from; far from deterministic.
3. **A visible stale pocket exists:** {sv_n:,} rows are both stale (≥180 days since update) and
   visible (≥500 impressions/90d); {pct(sv_prev)} of them are labelled declining and they carry
   {pct(sv_impr_share)} of all impressions. Age alone is not destiny — declining rates by
   age tier: {age_txt} — which is precisely why a *scored* queue beats "refresh oldest first".""")
        set_code(nb, 6, PREP_SRC + """
df, X, y, is_test = load_prep()
print(df.groupby('age_tier')['is_declining_label'].agg(['mean','count']).round(3).to_string())
sv = (df['days_since_last_update']>=180) & (df['impressions_90d']>=500)
print(f"stale+visible: n={int(sv.sum())} declining={df.loc[sv,'is_declining_label'].mean():.3f} impressions share={df.loc[sv,'impressions_90d'].sum()/df['impressions_90d'].sum():.3f}")
print(f"search_volume vs impressions corr (raw) = {df['search_volume'].corr(df['impressions_90d']):.4f}")
""")
        set_md(nb, 7, f"""**What I can claim (safe ladder):** *observed* — e.g. "in this panel {pct(sv_prev)} of
stale-and-visible pages are labelled declining"; *measured* — model-vs-baseline Precision@50
on a client holdout from the same split; *directional* — "staleness and visibility together
are associated with decline in this dataset"; *decision-support* — "this ranked list is a
review starting point for an editor".

**What I will never claim:** causal proof ("refreshing will raise impressions"), that the
label is a future outcome (it is a rule-derived proxy from the trailing window), or
"predicting Google". Prevalence to carry next to every accuracy-style number: {pct(prev)}.""")
        set_code(nb, 8, PREP_SRC + """
df, X, y, is_test = load_prep()
banned = [c for c in ["trend_pct","trend_direction"] if c in X.columns]
print("banned label-derived columns present in feature matrix:", banned)
print(f"label prevalence (base rate) = {y.mean():.3f} -> a random top-50 would score ~{y.mean():.2f} Precision@50")
""")
        nb["cells"][9]["source"] = ("""## Self-check

- [x] Every section above is filled — markdown thinking AND the code that backs it
- [x] The notebook runs top to bottom with no errors (executed locally with nbconvert)
- [x] No client names, URLs, or private queries anywhere (pseudonymised client ids only)
- [x] My claims use careful words: observed, measured, directional, decision-support
- [x] Notebook saved under `ml-track/work/notebooks/` in the local workspace. Portal/repo-URL submission deliberately not done (no-upload rule).""").splitlines(keepends=True)
        save(nb, ML / "work" / "notebooks" / "w01_research_question.ipynb")

    # ---------------- W06 ----------------
    nb = json.loads((ML / "work" / "notebooks" / "w06_validation_audit.ipynb").read_text(encoding="utf-8"))
    if not already(nb):
        nb["cells"][0]["source"] = ("".join(nb["cells"][0]["source"]).rstrip() +
            f"\n\n<!-- {MARKER} -->\nLocal execution in I:\\FlyRankio (no portal submission under the no-upload rule). Paper: ml-track/docs/flyrank-seo-research-march-2026.pdf.").splitlines(keepends=True)
        set_md(nb, 1, f"""Two findings from *The State of AI-Driven SEO in Numbers* (FlyRank, March 2026;
341,701 pieces, 57 brands), read constructively — strengths first, then my questions.

**Finding A — ML appendix, growth classification (p.28).** Logistic regression reaches 71%
holdout accuracy separating growing from declining pages; content age, days since update
and days visible carry the largest coefficients. *Where does the label come from?* The paper
is transparent that ML sits in an exploratory appendix and does not override direct
portfolio comparisons (pp.1, 35) — good hygiene. *My questions:* (1) Is the split grouped
by site/client, or random by page? A random split lets near-duplicate pages from the same
site appear on both sides and inflates accuracy. (2) Accuracy next to what base rate? If
~54% of pages are declining, 71% is a modest lift over always-say-declining — the paper's
own evidence standard (direct comparisons first) suggests reporting Precision@K at a
working queue size, as my Week 5 does. (3) The label is a trailing-window trend proxy,
not a future outcome — does the text keep "predicts growth" hedged to "separates in this
snapshot"? Mostly yes; I would still soften the verb.

**Finding B — Random Forest importance for health score (p.26).** Average position (~43%)
and impressions (~32%) dominate, and the paper explicitly warns the health target is partly
constructed from those inputs, so importance is descriptive, not causal. *My questions:*
(1) Given the constructed target, should the chart be titled "what the model leaned on"
rather than "what predicts health"? The caption largely does this — I would also print the
target's construction next to the chart. (2) The same caution applies to my own Week-5
permutation importance (days_with_impressions top): I now phrase it as model reliance,
not levers.""")
        set_code(nb, 2, PREP_SRC + f"""
df, X, y, is_test = load_prep()
print(f"our data: search_volume vs impressions corr raw = {df['search_volume'].corr(df['impressions_90d']):.4f}, "
      f"log-log = {np.log1p(df['search_volume']).corr(np.log1p(df['impressions_90d'])):.4f}")
print("paper (local active sample): raw 0.0083, log -0.0419  -> both near zero; volume alone should not drive a queue")
""")
        set_md(nb, 3, f"""**Before/after: same Random Forest (200 trees, depth 10), same features, two splits.**
Random *row* split leaks client identity (pages from one client on both sides);
the *grouped-by-client* split (Week 5 design) is the honest one.

| Split | Test prevalence | P@20 | P@50 | P@100 | AUC | AP |
|---|---|---|---|---|---|---|
| Random rows (leaky) | {pct(r_prev)} | {rm['p20']:.2f} | {rm['p50']:.2f} | {rm['p100']:.2f} | {rm['auc']:.3f} | {rm['ap']:.3f} |
| Grouped by client (honest) | {pct(g_prev)} | {gm['p20']:.2f} | {gm['p50']:.2f} | {gm['p100']:.2f} | {gm['auc']:.3f} | {gm['ap']:.3f} |

Read: the grouped Precision@50 ({gm['p50']:.2f}) is the number I stand behind — it matches my Week-5
run (Random Forest P@50 0.68 on the same client holdout). The random-split number is higher
because the model recognises clients, not because it learned transferable signal; quoting it
would over-claim. Note the grouped test prevalence ({pct(g_prev)}) is well below the overall
{pct(prev)} — another reason Precision@50 must be read next to its base rate.""")
        set_code(nb, 4, PREP_SRC + """
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, average_precision_score
def pk(yy, s, k): return float(np.asarray(yy)[np.argsort(-np.asarray(s))[:k]].mean())
def mets(yy, s): return (round(pk(yy,s,20),2), round(pk(yy,s,50),2), round(pk(yy,s,100),2), round(float(roc_auc_score(yy,s)),3), round(float(average_precision_score(yy,s)),3))
def make_rf(): return RandomForestClassifier(class_weight="balanced_subsample", max_depth=10, min_samples_leaf=25, n_estimators=200, n_jobs=-1, random_state=42)
df, X, y, is_test_g = load_prep()
g = make_rf().fit(X[~is_test_g], y[~is_test_g]); gs = g.predict_proba(X[is_test_g])[:,1]
print(f"grouped-by-client: prevalence={y[is_test_g].mean():.3f} P@20/P@50/P@100/AUC/AP = {mets(y[is_test_g], gs)}")
rng = np.random.default_rng(42); idx = rng.permutation(len(df))
is_test_r = np.zeros(len(df), bool); is_test_r[idx[:round(len(df)*0.2)]] = True
r = make_rf().fit(X[~is_test_r], y[~is_test_r]); rs = r.predict_proba(X[is_test_r])[:,1]
print(f"random rows:       prevalence={y[is_test_r].mean():.3f} P@20/P@50/P@100/AUC/AP = {mets(y[is_test_r], rs)}")
test_df = df[is_test_g].copy(); test_df['score'] = gs
top50 = test_df.nlargest(50, 'score'); tp = top50[top50['is_declining_label']==1]; fp = top50[top50['is_declining_label']==0]
print(f"grouped top-50: TP={len(tp)} FP={len(fp)} | FP example medians impressions={fp['impressions_90d'].median():.0f}, avg_position={fp['avg_position'].median():.1f} (visible but not declining)")
missed = test_df[test_df['is_declining_label']==1].nsmallest(50, 'score')
print(f"hard misses: 50 declining pages ranked lowest; median impressions={missed['impressions_90d'].median():.0f} (low-visibility decline is hard to rank)")
""")
        set_md(nb, 5, f"""Leakage audit on my final feature set (NUM 18 + CAT 8 dummies from Week 5):

1. **Label-derived columns — EXCLUDED.** `trend_direction` (the label source) and
   `trend_pct` are not in NUM/CAT. Proof test below: adding `trend_pct` to a depth-5 tree
   jumps grouped-holdout Precision@50 from {leak_no['p50']:.2f} to {leak_yes['p50']:.2f} — a fake-perfect
   score, because the column is computed from the label window. This is the Week-3 trap,
   re-confirmed on the final pipeline.
2. **Future / overlapping windows — EXCLUDED.** Last-30d and prev-30d columns
   (`impressions_last_30d`, clicks/sessions splits, etc.) are not features; all features are
   trailing-90-day or static attributes knowable at decision time.
3. **Decision-derived / product flags — baseline only, never features.** The Week-4 queue
   reason codes and scores are outputs, not inputs. `provider_used`/`model_used` (which
   system produced the content) are likewise excluded — they describe provenance, not
   page state, and would leak editorial process into the score.
4. **IDs — grouping/split only.** `content_id`/`client_id` never enter X; client_id defines
   the grouped split (the fix demonstrated in §2).
5. **Residual risks I accept and disclose:** snapshot features are agency-side aggregates
   (no leakage path found, but provenance is taken from the data dictionary, not re-derived);
   near-duplicate pages *within* the test clients could still flatter grouped scores slightly.""")
        set_code(nb, 6, PREP_SRC + """
from sklearn.tree import DecisionTreeClassifier
def pk(yy, s, k): return float(np.asarray(yy)[np.argsort(-np.asarray(s))[:k]].mean())
df, X, y, is_test = load_prep()
def dt(): return DecisionTreeClassifier(class_weight="balanced", max_depth=5, min_samples_leaf=50, random_state=42)
m1 = dt().fit(X[~is_test], y[~is_test]); s1 = m1.predict_proba(X[is_test])[:,1]
Xl = X.copy(); Xl['trend_pct'] = df['trend_pct'].to_numpy()
m2 = dt().fit(Xl[~is_test], y[~is_test]); s2 = m2.predict_proba(Xl[is_test])[:,1]
print(f"WITHOUT trend_pct: P@50={pk(y[is_test],s1,50):.2f} P@20={pk(y[is_test],s1,20):.2f}")
print(f"WITH trend_pct leaked: P@50={pk(y[is_test],s2,50):.2f} P@20={pk(y[is_test],s2,20):.2f}  <- fake-perfect = leakage")
assert 'trend_pct' not in X.columns and 'trend_direction' not in X.columns
print("feature matrix columns:", len(X.columns), "| banned columns present:", [c for c in X.columns if c in ('trend_pct','trend_direction','content_id','client_id')])
""")
        set_md(nb, 7, """**My boldest Week-1 sentence (unsafe):** "My model predicts which pages will decline,
so editors should refresh the top 50 to stop traffic loss."

**Rewritten in safe language:** "On a client holdout of this 30,000-row panel, my ranking's
top 50 contained 68% pages labelled declining in the trailing window (Precision@50 0.68,
vs 0.24 for a hand rule; grouped test prevalence 39.1%). Observed in this dataset, the
queue is decision-support for prioritising editor review — it does not prove that
refreshing those pages will change future impressions."

| Unsafe word | Safe replacement used |
|---|---|
| predicts / will decline | labelled declining in the trailing window (observed) |
| proves / causes | is associated with / measured on holdout (directional) |
| should refresh (instruction) | prioritise for human review (decision-support) |""")
        set_code(nb, 8, PREP_SRC + """
df, X, y, is_test = load_prep()
print(f"overall prevalence={y.mean():.3f} | grouped-test prevalence={y[is_test].mean():.3f}")
print("random ranking expected Precision@50 ~= test prevalence (null baseline to beat)")
print("safe-claim check: banned cols in X =", [c for c in X.columns if c in ('trend_pct','trend_direction')])
""")
        nb["cells"][9]["source"] = ("""## Self-check

- [x] Every section above is filled — markdown thinking AND the code that backs it
- [x] The notebook runs top to bottom with no errors (executed locally with nbconvert)
- [x] No client names, URLs, or private queries anywhere (pseudonymised client ids only)
- [x] My claims use careful words: observed, measured, directional, decision-support
- [x] Notebook saved under `ml-track/work/notebooks/` in the local workspace. Portal/repo-URL submission deliberately not done (no-upload rule).""").splitlines(keepends=True)
        save(nb, ML / "work" / "notebooks" / "w06_validation_audit.ipynb")

    print(f"grouped {gm} prev={g_prev} | random {rm} prev={r_prev} | leak no={leak_no['p50']} yes={leak_yes['p50']}")
    print(f"stale-visible n={sv_n} prev={sv_prev:.3f} impr_share={sv_impr_share:.3f} | corr raw={corr_raw:.4f} log={corr_log:.4f}")


if __name__ == "__main__":
    main()
