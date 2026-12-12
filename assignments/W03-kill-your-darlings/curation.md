# Kill Your Darlings - image curation mapped to the content map

Rule from the brief: real captures for my work, generated images only as connective tissue
in one consistent style, a real photo for a real person. Files in `images/`.

| # | Page slot | Image | Real or generated | Verdict |
|---|---|---|---|---|
| 1 | Case 1 (ML ranking) | `images/ml-model-comparison.png` - bar chart built from my measured holdout metrics (P@50: baseline 0.24, logistic 0.40, tree/RF 0.68) | **Real** (my data, my script `tools/make_charts.py`) | **Keeper - hero evidence.** The one image a reader should remember. In-sample rule hatched and labelled, so the chart itself is honest. |
| 2 | Case 2 (Hustleton) | `images/real-sitemap.png` - screenshot/render of my own Week-1 sitemap | **Real** (my artefact) | Keeper, small. Shows planning structure; no invented city imagery. |
| 3 | Hero/section dividers | `images/connective-teal.png` - quiet teal→ink gradient, consistent with identity kit | Generated (PIL) | Keeper as connective tissue only, low-contrast behind text areas. It carries no claim. |
| 4 | Anywhere | `images/connective-amber-busy.png` - amber gradient with circles | Generated (PIL) | **Rejected** (see note below). Kept in folder as audit evidence of the rejection. |
| 5 | About (person) | *none yet* - monogram (`logo.svg`) only | - | Real headshot TODO when supplied. **Never a generated fake portrait.** |

## Rejection note (the graded bit)

**Rejected `connective-amber-busy.png`:** the amber gradient fights the identity rule
(amber = one highlight per view) and its circles compete with the chart numbers for
attention. Connective tissue must be quiet; teal gradient does that job. One keeper,
one cut - that is the discipline.

## Where real beats AI (explicit)

- **Data:** the model-comparison chart - a generated "dashboard" image would be fiction;
  mine is reproducible from `w05_model_metrics.json`.
- **Process:** sitemap/screenshots of my own artefacts - proof of work, not mood imagery.
- **Person:** a real headshot later; until then the monogram says less but lies never.
- Generated earns its place only where nothing is being claimed (quiet dividers).
