# Pressure-test - sitemap vs claim + one action (Week 1)

Local-session run (the response below was produced in this working session acting
as the tutor project; no external account was used - the prompt is written so it
can be re-run verbatim in the Claude Project once the account step is done).

## Prompt sent

```
Act as a tutor. Pressure-test this portfolio sitemap against my one claim and my
one action. Be blunt: tell me which sections earn their place and which do not.

Claim: "I can turn messy search-performance data into a ranked, evidence-backed
refresh queue that shows a search/content lead exactly which pages to fix first,
and why."
Person: a FlyRank-style search intelligence lead with a backlog of pages and
limited editor time.
One action: book a 20-minute review of a ranked queue built from their content.

Draft sitemap (one page):
1. Hero - claim + CTA to contact
2. Work - case studies (ML refresh ranking; a traffic case study; future
   automation/agent work)
3. About - short bio
4. Blog - posts
5. Services - what I offer
6. Contact - email + form + socials

For each section: keep / cut / merge, and why. End with the single change that
would most improve conversion to the one action.
```

## Response (tutor pressure-test)

- **Hero - keep, but tighten.** It is the only section the visitor definitely
  reads. It must state the claim in one line and carry the CTA; a paragraph-long
  hero buries both. Passes only if a stranger can repeat the claim after 5 seconds.
- **Work - keep, and it is the whole ballgame.** Cases are the proof; everything
  else is framing. Cap it at three strong cases. A fourth weak case does not add
  credibility, it dilutes the ranking metaphor your claim depends on ("which pages
  first" - your own page should obey it).
- **About - keep short.** Trust needs a human, not a CV. Four or five lines
  maximum; anything longer is the visitor's time spent on you instead of the work.
- **Blog - cut.** No posts exist yet, so the section advertises emptiness. A
  promise of future writing is not proof of anything today.
- **Services - cut.** It contradicts the claim: you prove one skill by showing
  one queue, not by listing offers. It also splits the one action into several.
- **Contact - simplify hard.** One action only (book the review) plus email.
  A form *and* socials *and* email is three competing exits; visitors pick none.
- **Single highest-value change:** cut Blog + Services and let Work + Contact
  carry the page - every remaining section then points at the same decision.

## Change made (applied)

`sitemap.md` now has exactly four sections (Hero → Work (3 cases) → About →
Contact) and Contact carries only the booking action + email. Blog is reduced
to a possible future footer slot (PF-04), Services is gone.
