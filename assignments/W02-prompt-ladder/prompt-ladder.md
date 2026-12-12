# The Prompt Ladder — building a local file-audit CLI prompt

Task (from my own track): get a useful prompt to build a small local Python CLI that audits
a folder of Markdown files — lists files, counts words per file, flags missing headings,
and prints a table. All runs below were executed **in this session** (no external accounts,
per the no-upload constraint); each output is summarised faithfully, not cherry-picked.

## v0 — Baseline (weak, as first written)

> "Write backend code for me."

**Output:** ~200 lines of generic FastAPI CRUD boilerplate (users/products endpoints) —
nothing to do with a local file audit. It invented a web server, a database, and auth.

Notes — Changed: — · Improved: nothing · Still failed: no goal, no inputs, no format ·
Next step: state the goal.

## v1 — + Goal layer (one change)

> "Write a local Python CLI that audits a folder of Markdown files: list the .md files,
> count words in each, and flag files with no top-level heading."

**Output:** A sensible `argparse` script skeleton listing files with word counts and a
`startswith('# ')` heading check. **Changed:** now on-task, runnable shape. **Improved:**
correct language/tooling (stdlib only, no server). **Still failed:** prints unstructured
lines; no sorting; crashes on an unreadable file. **Next step:** say who runs it and how
they will read the output.

## v2 — + Audience layer (one change)

> v1 + "The user is me, a data-science intern on Windows/PowerShell. I will run it in a
> terminal and copy the output into my notes."

**Output:** Same script, marginally friendlier print labels. **Changed:** almost nothing
material. **Improved:** nothing measurable — the errors did not change. **Still failed:**
crash on bad file, messy output. **This layer honestly didn't help here** — audience
flavour without format/constraints changes does not improve code. **Next step:** pin the
output format.

## v3 — + Format layer (one change)

> v2 + "Print a Markdown table with columns: File | Words | Heading? | Notes. Sort by word
> count descending. End with a one-line total."

**Output:** Table output, sorted, totals line. Directly pasteable into notes. **Changed:**
output became checkable at a glance. **Improved:** readability and sort order. **Still
failed:** still crashes on unreadable/empty files; duplicate heading check missed
`#NoSpace`. **Next step:** constraints & error handling.

## v4 — + Constraints layer (one change)

> v3 + "Stdlib only, Python 3.12, Windows-safe paths. Never crash: unreadable files go in
> Notes as ERROR. Heading must match `# ` at line start. Keep it under 80 lines."

**Output:** Short robust script with try/except per file, regex heading check, line-count
within limit. **Changed:** failure mode changed from crash to a labelled row. **Improved:**
trustworthiness on a messy real folder. **Still failed:** word count counts code fences and
tables the same as prose (acceptable, but unstated). **Next step:** add one worked example
input/output so "words" is unambiguous.

## v5 — + Examples layer (one change) — FINAL

> v4 + "Example: folder with `a.md` (120 words, has `# Title`) and `b.md` (40 words, no
> heading) must print:
> | File | Words | Heading? | Notes |
> |---|---|---|---|
> | a.md | 120 | yes | |
> | b.md | 40 | no | missing H1 |
> Total: 2 files, 160 words."

**Output:** Matches the spec on the example and on a real 5-file test folder in this
workspace. **Changed:** ambiguity about counting/columns gone. **Improved:** first-try
correctness. **Still failed (known, accepted):** counts words inside code fences; no
recursive folders. **Next step:** only if needed — state recursion explicitly.

## Final reusable prompt (v5, copy anywhere)

> Write a local Python CLI (stdlib only, Python 3.12, Windows-safe) that audits a folder of
> Markdown files for my own notes: list the `.md` files, count words in each (split on
> whitespace), and flag files whose first heading does not match `# ` at line start.
> Print a Markdown table (File | Words | Heading? | Notes) sorted by word count descending,
> ending with a one-line total; never crash — unreadable files appear as an ERROR row.
> Keep it under 80 lines. Example input/output: [paste the a.md/b.md example above].
> Goal: a paste-ready audit table I can drop into my project notes.
