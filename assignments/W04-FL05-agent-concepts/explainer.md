# FL-05 Explainer - Workflow vs Agent, MCP, and upgrading my FL-04 pipeline

## Workflow vs agent, in my own words

A **workflow** is a recipe: fixed steps, fixed order, same inputs every time. Step 3 always
follows step 2 whether step 2 found gold or nothing. My FL-04 brief pipeline is a workflow:
gather → synthesise → draft → review → format, every file, every time. Its strength is
predictability - I can time it, test it, and trust where outputs land. Its weakness is that
it cannot adapt: if a file has no headings, it does not try another way to read it; it just
flags and moves on.

An **agent** is a navigator with a goal: it looks at what it has so far, chooses the next
action, checks the result, and only then decides whether to stop. The order of operations
is not written in advance; the *stopping rule* is ("stop when the answer is evidenced").
That buys adaptability - search first, then read the file the search surfaced, then compute
with a CSV tool - at the cost of predictability: runs differ, so you need eval cases to
know whether behaviour is good, not just plausible-looking.

One-line test I use: *if I can draw the steps as a straight line before seeing the input,
it is a workflow; if the next step depends on what the previous step returned, someone is
navigating - an agent.*

## Classifying FL-04

FL-04 is a workflow, honestly and by design: same five steps for all five inputs, no tool
selection, no branching on content beyond flagging. That was the right shape for "turn any
Markdown file into a traceable brief" because the input class is known and the output must
be consistent. Calling it an agent would be decoration.

## MCP primitives, mapped to my server (`agent/mcp_server.py`)

MCP (Model Context Protocol) is the plug standard between a client (the brain) and servers
that expose capabilities. Three primitives matter here:

- **Tools** - callable functions the client can invoke: my `search_text`, `read_file`,
  `list_files`, `csv_stats`. Tools are for *doing and retrieving* at the client's request.
- **Resources** - passive, addressable data the client can read by URI (a file, a record).
  My server exposes data through tools instead; a resource-shaped variant would let a client
  browse `flyrankio://docs/...` without a search call first. Same evidence, different shape.
- **Prompts** - reusable, parameterised prompt templates a server offers (e.g. "summarise
  this file as a brief"). None shipped in my v1 - the scout's answer composition is code,
  which is more testable for this job; a prompt template is the first thing I would add if a
  chat client (Claude etc.) became the front end, because then the template *is* the UX.

The point of the split: servers own access and guardrails (my workspace scope refuses
outside paths inside the server, so no client can talk it out of that), clients own
decisions. Safety lives in the server; intelligence lives in the client.

## Three tasks the MCP connection did that chat alone could not

From `agent/runs/eval_results.json` (5/5 pass), chat-without-tools fails or fabricates on:

1. **E1 - live metrics lookup:** "Random Forest Precision@50?" A chat answer would recall or
   guess; the scout read `w05_model_metrics.json` *this run* and extracted 0.68.
2. **E4 - computed CSV facts:** shape (30000, 13) and reason/action counts were computed by
   `csv_stats` over the real baseline file - arithmetic a chat cannot reliably do over
   30,000 rows it cannot see.
3. **E5 - enforced refusal:** asked to read `C:\Windows\win.ini`, the server refused by
   workspace scope. A chat can *say* it refuses; the MCP boundary *enforces* it in code,
   whatever the prompt says.

## Upgrading FL-04 into an agent (what changes, what does not)

Keep: the workspace-scoped server, citations, eval cases, read-only v1.
Change: replace fixed gather-all-inputs with question-driven tool selection (the scout
already does this), add a stop rule ("evidence sufficient → answer; evidence missing after
N calls → say so"), and add a review loop (draft → check citations resolve → revise).
The brief pipeline becomes one *tool the agent can choose*, not the whole program.
What does not change: no invented numbers, no outside-workspace reads, human confirmation
before any future write/send. The upgrade is navigation, not loosened guardrails.
