# PF-04 — How the web finds my page (DNS walkthrough, plain words)

Status: the site is built locally in `website/` and served/tested on localhost.
Publishing it on a free host with my own name is deliberately **not done** in this
workspace (no-upload rule). This walkthrough is what would happen next, so the step
is understood rather than skipped silently.

## The journey of one visit, step by step

1. **You type a name** (for example `anshuman.netlify.app`) into the browser and press
   Enter. The browser does not yet know which computer runs that site.
2. **The resolver is asked.** The browser asks a "resolver" — usually run by your
   internet provider or a public service — "where is `anshuman.netlify.app`?" Think of
   the resolver as a librarian who keeps a card index of the whole internet.
3. **Nameservers answer authoritatively.** The card index points to *nameservers* —
   the computers that hold the official address book for that name. For a free-host
   subdomain, the host (e.g. Netlify) runs those nameservers.
4. **A CNAME does the forwarding.** `anshuman.netlify.app` is typically a **CNAME** —
   an alias record meaning "this name is really that other name" (`anshuman.netlify.app`
   → the host's server name). Like a forwarding address on an envelope: mail sent to the
   alias reaches the real mailbox.
5. **The response comes back.** The nameserver answers with an IP address (the actual
   computer's network address). The resolver caches it briefly, hands it to the browser,
   and the browser connects to that computer.
6. **HTTPS handshake.** Before any page loads, the server proves its identity with a
   certificate (the padlock). Free hosts issue this automatically — that is the
   "HTTPS free" step in the brief.
7. **The page arrives.** The server sends `index.html`, `style.css` and `script.js`;
   the browser draws the page you see.

## Words, translated

- **Resolver:** the librarian you ask first.
- **Nameserver:** the office that owns the official address book for your name.
- **CNAME:** "forward to this other name."
- **Response:** the librarian handing back the address.
- **HTTPS:** the sealed envelope + ID check before anything is exchanged.

## To publish later (not done here)

Upload the `website/` folder unchanged to a free static host, rename the site to
`anshuman.netlify.app` (or similar), confirm the padlock/HTTPS, check on a phone,
then replace the placeholder links (LinkedIn/GitHub/CV/booking) with real URLs.
