# The Plan to Keep Building

## How to add the next case (exact steps, ~30 minutes)

1. **Copy a case card** in `website/index.html` (`<article class="case">` in `#work`),
   keeping the three-beat structure from Week 2: **Problem → Decisions → Outcome**
   (with measured numbers and one honest limit — never a claim without its file).
2. **Order it honestly:** strongest measured case stays first; insert new cases by
   evidence strength, not by recency. Update the proof strip only if a number beats
   the current one.
3. **Add one real visual** (chart/screenshot from a repo artefact, per the image rules
   in `W03-kill-your-darlings/curation.md`) — generated decoration only as connective tissue.
4. **Mirror it in text:** add the same three beats to
   `assignments/W02-frame-it-as-cases/cases.md`, and update the content map in
   `assignments/W03-through-line/through-line.md` if the page order changes.
5. **Verify:** serve locally (`uv run python website/server.py 8765`), click the new
   card's anchor, run `uv run python tools/audit_site.py`, check `audit-results.json`.

## Named next piece of work

**Deploy the capstone paper + website publicly and embed the graduate badge.**
Concretely: publish `ml-track/work/paper/` and `website/` to a free host (Python-capable
for the form), replace the local `file://` line in `ml-track/submission/paper_url.txt`
with the public URL, set `og:url`, run the phone + speed checks, then paste the badge
embed into `#flyrank-badge` when issued after capstone review.

**Concrete reminder evidence:** `weekly-reminder.ics` in this folder — import it once and
every Monday 09:00 it prompts "FlyRank keep-building: 30 min — add/improve one case or
check the playbook triggers." (Import: double-click the .ics, or import into any calendar.)

## Keep the Claude Project preserved

The prepared project configuration lives at
`assignments/W01-FL01-workflow-audit/claude-project-instructions.md` (v3: voice card +
identity style note + proof statement + tutor brief). When the Project is created in
Claude, paste v1+v2+v3 exactly as written there; the file stays the source of truth.
Nothing in this plan depends on the account existing today.
