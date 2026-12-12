# Explain It Like You Built It - the sticky header + nav highlighting

**The piece:** the top bar of my website (`website/index.html` + `style.css` + `script.js`).
A bar stays pinned at the top while you scroll, gains a shadow once you move, underlines
whichever section (Work / About / Contact) you are currently reading, and clicking a link
glides to that section without the header covering its title.

*How I got here (tutor loop):* I explained each part out loud in plain words, asked myself
"what happens if…", and fixed the one real bug found that way: anchor jumps landing with
the section title hidden under the pinned bar.

## The plain-words explanation (for a friend who has never built a page)

Imagine a book with a ribbon bookmark tied to the top of every page. Wherever you open
it, the ribbon is there showing the chapter names.

- **The skeleton (HTML)** is the book itself: header first, then Hero, Work, About,
  Contact - in that order, like chapters. The links in the header are just chapter names.
- **The pin (CSS `position: sticky`)** is the ribbon trick. Normally content scrolls away,
  but "sticky" means: scroll with the page until you hit the top edge, then stop and stay
  pinned there. One line of CSS does the whole trick.
- **The "don't cover the title" fix (`scroll-margin-top`)** - when you tap "Work", the
  browser jumps so Work's title sits at the very top of the screen… which is exactly where
  the pinned bar now lives, hiding the title. The fix is a spacer: "leave 96 pixels of
  headroom when you jump." That was the bug; the spacer is the repair.
- **The shadow (CSS class + a whisper of JavaScript)** - when you start scrolling, the JS
  adds a class called `scrolled`; CSS turns that into a soft shadow so the bar looks
  lifted off the page. Remove the class at the top and the shadow goes.
- **The underline that follows you (scrollspy)** - the other JS job. On each scroll tick it
  asks, for Work, About, Contact in order: "has this section's top reached my eyeline?"
  The last one that has is "current", and its nav link gets underlined. When you are back
  at the hero, none is current and no link is underlined - correct.

## The three jobs, side by side

| File | Job in one line | Analogy |
|---|---|---|
| `index.html` | The content and order | the book |
| `style.css` | Looks + the pin + the headroom | ribbon and page furniture |
| `script.js` | Shadow on scroll + underline tracking | a finger keeping your place |

## Words you can now use correctly

- **Sticky:** scrolls away until it hits its limit, then stays pinned.
- **Anchor:** a named jump target (`#work`); the link says where, the browser does the jump.
- **Scrollspy:** code that watches scroll position to mark the current section.
- **scroll-margin:** reserved space so a jump target is not hidden under pinned UI.

## Self-test (answers in brackets)

1. Why does the bar not cover the section title after a jump? (scroll-margin-top headroom)
2. Which file would you change to restyle the underline? (`style.css`, the `nav a.active` rule)
3. What breaks if JavaScript is off? (Only the shadow + underlining go; pin, jumps and
   content all still work - the JS is enhancement, not foundation. That order is deliberate.)
