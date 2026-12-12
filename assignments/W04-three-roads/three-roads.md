# Three Roads — choosing the stack for my one-page site

## The four constraints I gave the AI (and myself)

1. **Free:** hosting and tooling must cost £0 now.
2. **Skill:** I can write honest HTML/CSS/JS; I am learning Python, not a JS framework dev.
3. **Sitemap + content map fixed:** one page — Hero → proof → 3 cases → About → Contact.
4. **Display needs:** long-form text, a chart image, code/output links, phone-readable.
   **Dynamic?** Not yet — no accounts, forms, or database needed for v1.

## Three roads, simplest → most powerful

### A. Hand-written static HTML/CSS/JS (chosen)
Build: three small files, no build step. Host: any free static host (Netlify-class) or a
local folder. Backend: none. Trade-off: I hand-maintain CSS, but there is almost nothing
to break, nothing to update, and the page works from a folder forever. Display: perfect
for long-form + images. Maintainability: highest for a solo non-framework dev.

### B. Vite + React SPA
Build: component app with a JS toolchain. Host: same free static hosts. Backend: none
unless I add one later. Trade-off: nicer component structure if the site grows into many
pages, but I would be debugging the toolchain (versions, builds) instead of the content.
Display: same result for the reader; more moving parts for me.

### C. Astro (static site generator)
Build: content-first SSG, ships static HTML by default. Host: free static tier.
Backend: none by default; APIs can be added later. Trade-off: best middle ground *if* I
had many long-form posts to manage as files. For one page and three cases today, it is
extra concepts (frontmatter, islands) buying nothing the reader can see.

## Pressure-test on the frontrunner (A)

- "What if you need a blog later?" → Static files still work; Astro (C) becomes the migration
  path then. Splitting that decision now is premature.
- "What breaks?" → A typo. No dependencies, no build, no database — the failure surface is
  the content itself, which I can check by eye.
- "Can you prove it is live/readable?" → Serve the folder locally (`python -m http.server`),
  open it, screenshot desktop + phone widths. (Live public URL is *deliberately not created*
  in this workspace per the no-upload instruction; the same folder deploys unchanged.)

## Decision (my words)

**Road A — hand-written static HTML/CSS/JS.** It matches my actual skill, costs nothing,
displays long-form writing and evidence images exactly as needed, and has no backend to
maintain because v1 needs none. I am choosing maintainability and readability over
framework leverage I cannot yet check properly. If the site grows into many posts or needs
dynamic features (forms, search over cases), I will revisit Astro — with a reason, not novelty.
