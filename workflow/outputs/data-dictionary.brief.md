# Brief: Data Dictionary - `content_refresh_anonymized.csv`

Source: `ml-track\docs\data-dictionary.md` · 1662 words · 
Keywords: content, number, impressions, sessions, days, data, window, blank

## Key points (extracted first sentences)
- One row per content item (page): **30,000 rows × 44 columns**, covering **32 pseudonymized clients**.
- | Column | Type | Meaning | Notes | |---|---|---|---| | `content_id` | text | Pseudonymous page id (`content_` + 12 hex chars) | Unique per row.
- > **Missingness is systematic, not random.** Keyword-context columns are missing along > `content_type` lines (e.g.
- | Column | Type | Meaning | Notes | |---|---|---|---| | `search_volume` | number | Search-volume estimate for the page's target keyword | 0–74,000 in this slice; blank for 2,468 rows with no keyword data | | `competition` | number | Keyword competition score, 0–1 | Blank when no keyword data | | `competition_level` | category | `LOW` / `MEDIUM` / `HIGH` | Blank when no keyword data | | `cpc` | number | Cost-per-click estimate for the target keyword | Blank when no keyword data | | `content_type` | category | `keyword article` / `feedly article` / `comparison article` | | | `main_intent` | category | `informational` / `transactional` / `commercial` / `navigational` | Blank when unknown |
- | Column | Type | Meaning | Notes | |---|---|---|---| | `word_count` | number | Article word count | Blank for 7,699 rows (not measured) | | `char_count` | number | Article character count | Blank alongside `word_count` | | `provider_used` | category | LLM provider that generated the article: `openai` / `google` / `other` | Blank when unknown.
- | Column | Type | Meaning | |---|---|---| | `impressions_90d` | number | GSC search impressions (every row in this slice has ≥ 1) | | `clicks_90d` | number | GSC clicks from search results | | `pageviews_90d` | number | GA4 pageviews | | `sessions_90d` | number | GA4 sessions | | `users_90d` | number | GA4 users | | `engaged_sessions_90d` | number | GA4 engaged sessions | | `ai_sessions_90d` | number | GA4 sessions referred from AI tools - **click-throughs from AI assistants, not citations or rankings** | | `scroll_events_90d` | number | GA4 scroll events | | `days_with_impressions` | number | Days in the 90-day window with ≥ 1 impression (0–90) | | `days_with_sessions` | number | Days in the window with ≥ 1 session (0–90) |

## Evidence lines (contain numbers)
- One row per content item (page): **30,000 rows × 44 columns**, covering **32 pseudonymized
- clients**. All metrics are aggregated over a trailing 90-day window ending at export time.
- ## Read this first - the three rules that prevent 90% of mistakes
- 1. **Rate columns are ×100 percentages.** `ctr = 0.76` means **0.76%**, not 76%. Applies to
- 2. **The label comes from `trend_direction`.** The pipeline defines
- must **never** be model features - that's the leakage notebook 02 demonstrates.
- 3. **IDs are for grouping only.** `content_id` / `client_id` are pseudonyms: use them for
- | `content_id` | text | Pseudonymous page id (`content_` + 12 hex chars) | Unique per row. Grouping/joins only |

## Structure
- # Data Dictionary - `content_refresh_anonymized.csv`
- ## Read this first - the three rules that prevent 90% of mistakes
- ## Identifiers
- ## Keyword context (from content metadata)
- ## Content properties
- ## 90-day activity totals (GSC = Google Search Console, GA4 = Google Analytics)
- ## 30-day comparison windows (the trend inputs)
- ## Derived rates (all ×100 percentages)
- ## Buckets / tiers (transparent, threshold-based)
- ## Columns the prep step adds (44 → 52 in `refresh_feature_vector.csv`)
- # The full warehouse release (weeks 3+)
- ## Tables

## Review flags (human check needed)
- None. Spot-check quotes against source.
