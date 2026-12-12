"""Build ml-track/work/paper/index.html (ML-11) + figures + submission/paper_url.txt.

Local/paper artefact under the no-upload rule: public deploy pending (documented in the
paper footer and README). Data read from executed notebook outputs only.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ML = ROOT / "ml-track"
PAPER = ML / "work" / "paper"
FIG = PAPER / "figures"


def main():
    import pandas as pd

    metrics = json.loads((ML / "work" / "outputs" / "w05_model_metrics.json").read_text(encoding="utf-8"))
    by = {r["model"]: r for r in metrics}
    play_metrics = json.loads((ML / "work" / "outputs" / "content_action_playbook_metrics.json").read_text(encoding="utf-8"))
    play = pd.read_csv(ML / "work" / "outputs" / "content_action_playbook.csv").sort_values("rank")
    FIG.mkdir(parents=True, exist_ok=True)
    for name in ["model_comparison.png", "playbook_reason_counts.png", "decay_by_age.png"]:
        shutil.copy(ML / "work" / "figures" / name, FIG / name)

    def row(key, label):
        r = by[key]
        return (f"<tr><td>{label}</td><td>{r['precision_at_20']:.2f}</td><td><strong>{r['precision_at_50']:.2f}</strong></td>"
                f"<td>{r['precision_at_100']:.2f}</td><td>{r['roc_auc']:.3f}</td><td>{r['average_precision']:.3f}</td></tr>")

    rows = "\n".join([
        row("my_w04_baseline", "Week-4 baseline rule (transparent)"),
        row("logistic_regression", "Logistic regression"),
        row("decision_tree_d5", "Decision tree (depth 5)"),
        row("random_forest", "Random forest (200 trees, depth 10)"),
    ])
    top10 = "\n".join(
        f"<tr><td>{int(r['rank'])}</td><td>{r['archetype']}</td><td><code>{r['reason_code']}</code></td>"
        f"<td>{r['action']}</td><td>{r['review_priority']}</td></tr>"
        for _, r in play.head(10).iterrows())
    reasons = ", ".join(f"<code>{k}</code> ({v:,})" for k, v in play_metrics["reasons_all"].items())

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Which pages should we refresh first? — a client-holdout ranking study</title>
<meta name="description" content="Can a ranking model identify declining pages better than a transparent rule on unseen clients? Client-holdout Precision@50: baseline 0.22, random forest and decision tree 0.68.">
<style>
:root{{--paper:#FAF9F6;--ink:#111827;--teal:#0F766E;--amber:#B45309;--line:rgba(17,24,39,.16)}}
body{{margin:0;background:var(--paper);color:var(--ink);font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.65}}
main{{max-width:880px;margin:0 auto;padding:36px 20px 72px}}
h1,h2{{font-family:"Space Grotesk",Inter,system-ui,sans-serif;line-height:1.2}}
h1{{font-size:2.3rem}} h2{{margin-top:2.2em;border-bottom:2px solid var(--teal);padding-bottom:.2em}}
.abstract{{background:#fff;border:1px solid var(--line);border-left:6px solid var(--teal);border-radius:10px;padding:16px 20px}}
figure{{margin:20px 0}} figure img{{max-width:100%;height:auto;border:1px solid var(--line);border-radius:10px;background:#fff}}
figcaption{{font-size:.95rem;color:#374151;margin-top:8px}} figcaption strong{{color:var(--teal)}}
table{{border-collapse:collapse;width:100%;background:#fff;font-size:.95rem}}
th,td{{border:1px solid var(--line);padding:8px 10px;text-align:left}} th{{background:#ECE7DF}}
code{{background:#ECE7DF;padding:1px 5px;border-radius:5px;font-size:.92em}}
footer{{border-top:1px solid var(--line);padding:24px 20px;color:#4b5563;font-size:.92rem;text-align:center}}
</style>
</head>
<body>
<main>
<h1>Which pages should we refresh first? A client-holdout ranking study of a search-content refresh queue</h1>
<p>Anshuman Singh · FlyRank ML Internship capstone (local build)</p>

<section id="abstract"><h2>Abstract</h2>
<div class="abstract"><p>Editors can refresh only a few dozen pages a week, so the order matters as much as the effort. We study a 30,000-row panel of pseudonymised content items from 32 clients and ask whether ranking models identify pages labelled declining better than a transparent baseline rule at the editor-actionable top 50. Using a grouped-by-client holdout — never random row splits, which leak client identity and inflate scores from 0.68 to 0.98 — a random forest and a shallow decision tree both reach Precision@50 of 0.68, against 0.22 for the rule and a 39.1% grouped-test base rate. Every flagged page carries a reason code and a named human check, and the deliverable is decision-support for review, not automated action. All numbers regenerate from the notebooks and output files listed under Reproducibility.</p></div>
</section>

<section><h2>1. Introduction — the problem in the room</h2>
<p>A FlyRank-style search lead faces the same concrete problem every week: thousands of published pages, a small editorial team, and no agreed order for what to refresh first. Guessing wastes the week on pages that were never decaying while strong pages quietly slip. The March 2026 FlyRank study (<em>The State of AI-Driven SEO in Numbers</em>) reaches the same conclusion from portfolio evidence: the most useful decisions came from simple validated comparisons — refresh strong content before it decays, protect page-one positions. This paper turns that advice into a measurable queue: a ranking whose top of the list is tested, on clients it has never seen, against a rule a lead can audit line by line.</p>
</section>

<section><h2>2. Data</h2>
<p>Starter release <code>content_refresh_anonymized.csv</code>: 30,000 rows × 44 columns; grain is one pseudonymised content item × client over a trailing-90-day window with a 30-day trend comparison; 32 clients. Rates are stored ×100. <code>avg_position = 0</code> means no data (1,205 rows); scroll/AI rates can exceed 100 by construction. Excluded, deliberately: the 78.8M-row warehouse fact table (gated — no token exists in this local workspace, so warehouse SQL prepared in Week 3 was never run); the final-month <code>_sample</code> from any label-logic development; and label-derived columns from the feature set (below). Nothing client-identifying (names, domains, URLs, queries, titles) appears anywhere in this paper.</p>
</section>

<section><h2>3. Methodology</h2>
<p><strong>Label (proxy, stated plainly):</strong> <code>is_declining_label = (trend_direction == 'down')</code> — derived from the trailing window, not a future outcome. <strong>Features:</strong> 18 numeric (incl. log transforms) + 8 categorical groups = 52 columns, all knowable at decision time. <strong>Baseline:</strong> the Week-4 transparent rule (visibility 0.45 + staleness 0.35 + position opportunity 0.20 by percentile ranks; no label inputs). <strong>Validation:</strong> grouped-by-client holdout (seed 42; 6 test clients; train 27,675 / test 2,325), chosen after the Week-6 audit showed a random row split inflating the same forest from 0.68 to 0.98. <strong>Metric (named before modelling):</strong> Precision@50 primary, then P@20/P@100, AUC, average precision. <strong>Leakage checks:</strong> <code>trend_direction</code>, <code>trend_pct</code>, IDs and future-window/decision-derived flags excluded from features — adding <code>trend_pct</code> jumps a depth-5 tree from 0.68 to a fake-perfect 1.00 (Week-6 audit).</p>
</section>

<section><h2>4. Results</h2>
<p>Same grouped split for every model:</p>
<table>
<tr><th>Model</th><th>P@20</th><th>P@50</th><th>P@100</th><th>AUC</th><th>Avg precision</th></tr>
{rows}
</table>
<figure><img src="figures/model_comparison.png" alt="Bar chart of Precision@50 by model on the client holdout">
<figcaption><strong>Takeaway:</strong> forest and shallow tree tie at the working cut-off (0.68) — prefer the auditable tree when they tie; both far exceed the rule (0.22) and the 39.1% grouped base rate.</figcaption></figure>
<p>Error shape matters as much as the headline: the forest's top 50 contains 34 pages labelled declining and 16 that are not — roughly 1 in 3 flags may be wrong. Permutation importance is led by days_with_impressions (0.083), log impressions (0.030) and CTR (0.021): model reliance, descriptive only, never a causal lever.</p>
<figure><img src="figures/decay_by_age.png" alt="Decline-label rate by content-age bucket with counts">
<figcaption><strong>Takeaway:</strong> age alone is not destiny — decline rates fall with age tier in this panel, so "refresh oldest first" is a poor queue; combination signals (stale <em>and</em> visible) carry the value.</figcaption></figure>
</section>

<section><h2>5. Limitations</h2>
<ul>
<li>The label is a trailing-window proxy, not future decline; nothing here proves refreshing changes future impressions (decision-support, directional at best).</li>
<li>Snapshot panel only: the gated warehouse was never accessed under the local no-upload rule; <code>_sample</code> discipline was followed by exclusion.</li>
<li><code>avg_position = 0</code> (no-data) rows were modelled with the raw value in Week 5 — a known wart; <code>word_count</code> is missing systematically on keyword-article rows.</li>
<li>Grouped test prevalence (39.1%) ≠ panel prevalence (54.2%): precision does not transport unchanged to other client mixes.</li>
<li>Low-visibility decline is hard to rank (Week-6 hard misses: median 3 impressions/90d); the queue is strongest exactly where pages are already visible.</li>
<li>One anonymised dataset, one window: seasonality/consolidation confounds are handled by human review (playbook), not by the model.</li>
</ul>
</section>

<section><h2>6. Ranked recommendations</h2>
<ol>
<li><strong>Review low-CTR visible pages first</strong> (<code>low_ctr_visible_page → refresh_and_review_ctr</code>) — check title/intent match and position tier.</li>
<li><strong>Defend page-one decay risk where volume justifies it</strong> (<code>page_one_decay_risk → refresh</code>) — this group's median is only 47 impressions/90d, so check volume and cannibalisation first.</li>
<li><strong>Work the broader stale-and-visible pocket in queue order</strong> (≥90d since update &amp; ≥500 impressions: 6,575 rows, 61.6% labelled declining, 43.8% of impressions) — by combined score, never by age alone.</li>
<li><strong>Sample general-review rows; monitor-only below 100 impressions/90d.</strong></li>
<li><strong>Adopt monitoring triggers before scaling</strong> — acceptance decay, drift, prevalence shift, quarterly re-validation (Week-7 playbook).</li>
</ol>
<figure><img src="figures/playbook_reason_counts.png" alt="Queue rows by reason code">
<figcaption><strong>Takeaway:</strong> the queue's work is concentrated in a few reason codes ({reasons}) — staff the review by archetype, not by raw rank alone.</figcaption></figure>
<table>
<tr><th>Rank</th><th>Archetype</th><th>Reason code</th><th>Action</th><th>Review priority</th></tr>
{top10}
</table>
<p>Top 10 of the exported playbook (30,000-row queue; label column dropped on export; full queue with per-row human checks in <code>content_action_playbook.csv</code>).</p>
</section>

<section><h2>7. Reproducibility</h2>
<p>Notebooks (run top-to-bottom, seed 42 throughout): <code>work/notebooks/w01_research_question.ipynb</code> (lane &amp; question), <code>w02_ml_task_framing.ipynb</code>, <code>w03_data_contract.ipynb</code>, <code>w04_baseline_score.ipynb</code> (+ <code>work/outputs/baseline_action_score.csv</code>), <code>w05_model.ipynb</code> (+ <code>w05_model_metrics.json</code>), <code>w06_validation_audit.ipynb</code>, <code>w07_action_playbook.ipynb</code> (+ <code>content_action_playbook.csv</code>), <code>capstone.ipynb</code>. Rerun from the repo root:</p>
<pre><code>uv sync
uv run python scripts/run_all.py
uv run jupyter nbconvert --to notebook --execute --inplace work/notebooks/w05_model.ipynb work/notebooks/w06_validation_audit.ipynb work/notebooks/w07_action_playbook.ipynb work/notebooks/capstone.ipynb</code></pre>
<p>Metric definitions: Precision@K = share of the top-K ranked test rows whose label is declining; grouped split = permutation (rng 42) of unique clients, first 20% as test.</p>
</section>

<section><h2>Acknowledgments &amp; data credit</h2>
<p>Built on the <a href="https://flyrank.ai">FlyRank ML Internship dataset</a> (starter release and research paper, March 2026). Thanks to the FlyRank team for the starter notebooks, the data contract and lane guides, and the paper that set the evidence standard this capstone tries to follow. Analysis and writing were done with an AI assistant under human-specified validation rules; every number herein regenerates from the executed notebooks above.</p>
</section>
</main>
<footer>Local build in <code>ml-track/work/paper/</code> — public deployment deliberately pending under this workspace's no-upload rule; the recorded URL in <code>submission/paper_url.txt</code> is the local file until then.</footer>
</body>
</html>
"""
    (PAPER / "index.html").write_text(html, encoding="utf-8")
    url_line = "file:///I:/FlyRankio/ml-track/work/paper/index.html"
    (ML / "submission" / "paper_url.txt").write_text(url_line + "\n", encoding="utf-8")
    h2 = html.count("<h2>")
    print(f"wrote {PAPER/'index.html'} h2-sections={h2} bytes={len(html)}")
    print(f"paper_url.txt -> {url_line} | figures: {sorted(p.name for p in FIG.iterdir())}")


if __name__ == "__main__":
    main()
