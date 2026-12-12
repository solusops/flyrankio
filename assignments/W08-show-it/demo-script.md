# FL-09 Demo — script & storyboard (target 3–5 min, live run, no slides deck)

Record this in OBS/Loom against the *running* artefacts (commands below), voice-over
live. A locally generated narrated MP4 cut from the same script and terminal transcripts
is at `demo.mp4` in this folder (3m48s, 3.3 MB, offline TTS narration — deviation: no screen capture of a live desktop session
was possible in the headless workspace; the spoken script and every on-screen number are
identical, and the raw run transcript is `../../agent/runs/transcript.txt`).

| Time | On screen (live) | Say (script) |
|---|---|---|
| 0:00–0:40 | `agent/research_scout.py` header + the question “Which pages do we refresh first?” with the playbook head printed | “Editors have thousands of pages and time for maybe fifty this week. I built a ranked queue — and, more importantly, the checks that tell me whether to trust it.” |
| 0:40–1:30 | Run the scout (E1): `read_file` metrics JSON → answer 0.68 cited | “First question goes to the metrics file. Not memory — the tool call is on screen, and the answer carries its citation.” |
| 1:30–2:15 | Chart `model_comparison.png`; then Week-6 numbers spoken | “On clients the model had never seen: baseline rule 0.22, logistic 0.40, tree and forest tied at 0.68 at the top-50 cut. And here's the dishonest number to avoid: a random split scored 0.98 by recognising clients. Grouped validation is the whole ballgame.” |
| 2:15–3:10 | Run E5 (outside-workspace read refused) + E4 CSV stats | “The guardrail, live: ask it for a file outside the workspace and the server refuses — enforced in code, not promised in prose. And the CSV facts are computed on the spot, not recalled.” |
| 3:10–4:00 | Limitation segment: playbook top-10 + “34 of 50” | “One honest limitation, on camera: even the best model is wrong about 1 in 3 top flags. So this queue is decision-support for human review — every row carries its reason and its check. Anyone selling you certainty here is selling leakage.” |
| 4:00–4:40 | Close: `agent/README.md` limitations + “no accounts, nothing uploaded” | “Everything runs locally with the MCP tools I built. Next build: swap the rule-based planner for an LLM planner — same guardrails, same citations, same eval cases to prove it.” |

**Recording checklist:** terminal font large; run commands live (no pre-recorded
outputs); say the limitation segment out loud (4th row); end on the README, not on ads.
**Upload step (not taken, no-upload workspace):** post the recording unlisted and link it
from the showcase post draft in `retrospective.md`'s package section.
