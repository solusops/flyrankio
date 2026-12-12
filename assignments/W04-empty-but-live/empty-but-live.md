# Empty but Live — local equivalent (deploy deliberately not done)

Brief: create an empty project in the chosen stack on a free host, near-blank page live,
confirm on a phone; drop identity/cases/content map into the Claude Project.

**Local artefact (this workspace's no-upload rule replaces the public deploy):**
- Stack chosen in Three Roads: hand-written static HTML/CSS/JS, no build step.
- The `website/` folder *is* the project (it grew from the empty page into the PF-04 site).
- Served locally: `uv run python -m http.server 8765` inside `website/`
  → `http://127.0.0.1:8765/` returned **HTTP 200**, title
  "Anshuman Singh — ranked refresh queues from search data".
- Behaviour verified in a real browser at scrollY 1671: header pinned (top = 0),
  `scrolled` shadow class on, "Work" nav link underlined by the scrollspy.
- Responsive: `@media (max-width:640px)` rules in `style.css`; a physical-phone check is
  only possible after the (not-taken) public deploy — recorded as a pending step, with the
  exact deploy instructions in `assignments/W05-PF04-personal-website/dns-walkthrough.md`.

**Claude Project drop-in:** identity style note + voice card appended to
`assignments/W01-FL01-workflow-audit/claude-project-instructions.md` (v3); cases and content
map are `assignments/W02-frame-it-as-cases/cases.md` and
`assignments/W03-through-line/through-line.md`. Nothing uploaded; the same texts paste into
the Project unchanged when it is created.
