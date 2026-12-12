# ML-08 Paper Reflection — "The State of AI-Driven SEO in Numbers" (FlyRank, March 2026)

Source: `ml-track/docs/flyrank-seo-research-march-2026.pdf` (36 pp, extracted locally with
pypdf). Study scale: 341,701 content pieces, 57 brands, 469,879,632 impressions,
1,514,819 clicks, 1,635,404 sessions, 17,344 AI sessions (Abstract, p.1). Evidence standard
stated up front: direct portfolio comparisons lead; ML is an exploratory appendix and does
not override direct evidence (p.1, p.35).

## What the paper's ML appendix found — and how it meets my W5 results

1. **Logistic regression for growth classification — 71% holdout accuracy (p.28).**
   My client-holdout logistic model: AUC 0.7003, Precision@50 0.40 on the anonymised
   30,000-row dataset — a different sample and a ranking metric (Precision@k), not accuracy,
   so the numbers are not directly comparable. The shared lesson is directional: a simple
   linear model separates growing from declining pages only moderately. That is exactly why
   I reported ranking quality at the top of the queue (where editors act) rather than a
   single accuracy number.

2. **Random Forest feature importance is descriptive, not causal (p.26).** For health score,
   average position (43%) and impressions (32%) dominate, and the paper warns the target is
   partly constructed from those inputs. My W5 permutation importance tells a similar story
   with a different target (declining label): days_with_impressions (0.0825),
   log impressions (0.0302), CTR (0.0210) lead. Both results teach the same caution I hit
   with the label trap: importance measured against a constructed/derived target describes
   model reliance, not a lever you can pull and expect causation.

3. **Search volume ≈ does not predict impressions.** The paper reports raw correlation
   0.0083 and log correlation −0.0419 between stored search volume and impressions in its
   local active-content sample (p.8-ish cut). My nb01 found corr ≈ 0.001 on the anonymised
   dataset. Two samples, same near-zero result — independent corroboration that keyword
   volume alone should not drive a refresh queue. (Samples differ: the paper's local cut is
   active content with impressions > 0 and sessions > 0; mine is the full anonymised panel.)

4. **Thesis alignment:** "refresh strong content before it decays, protect page-one
   positions" (p.1). My measured W4 signals agree in structure: staleness buckets were
   MIXED overall (51%→61% declining with age, but tiny-n pockets), while the strongest
   practical rule was precisely *stale × visible* (old **and** still getting impressions).
   The paper's direct-comparison evidence standard also validates keeping my transparent
   W4 rule (P@50 0.36 in-sample) next to the forest (0.68 holdout): readability has value
   when a human must act on each flag.

## Limitations — theirs and mine (stated, not hidden)

Paper (p.35): observational study — correlations do not prove causation; health score is a
FlyRank composite, not a Google standard; cached local snapshot rather than fresh warehouse
pulls; no page-level engagement seconds or full ranking-query universe in the feature
vector. Mine (W5): anonymised panel only (no warehouse access under the local constraint);
`avg_position = 0` means no data on 1,205 rows; `word_count` missing systematically on
keyword-article rows; Precision@50 ≈ 0.68 still implies ~1 in 3 top flags may be wrong.

## What I take into the capstone (Week 6)

- Lead with direct, checkable comparisons; treat ML scores as exploratory support.
- Report Precision@k at editor-actionable cut-offs, with errors inspected (my W5 FP/TP
  comparison), not accuracy alone.
- Never let a constructed target's importance be sold as causality.
- Keep the decision-tree tie (P@50 0.68, better P@20) in view: when the forest does not
  beat a readable shallow tree at the working cut-off, prefer the model a lead can audit.
