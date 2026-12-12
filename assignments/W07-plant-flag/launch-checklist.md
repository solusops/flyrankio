# Plant Your Flag — domain, badge & launch checklist

Status key: ✅ verified locally · ⏳ pending public deploy (no-upload workspace — the
exact steps are written down here so launch is a checklist execution, not a redesign).

| Flag | Status | Evidence / next step |
|---|---|---|
| Custom domain or free subdomain | ⏳ | Site runs from `website/` unchanged anywhere; publish `website/` to a free host and rename to e.g. `anshuman.netlify.app` (free subdomain explicitly acceptable per brief Q&A). DNS mechanics: `assignments/W05-PF04-personal-website/dns-walkthrough.md` |
| Live HTTPS | ⏳ | Free hosts issue the cert automatically at deploy; locally verified over HTTP loopback (200s in server log). Note: `server.py` needs a Python-capable free host or a serverless port of `/api/contact` — static-only hosting serves the page but not the form/a`pi` |
| Free analytics | ✅ local / ⏳ public | Working counters today: `GET /api/stats` → persisted `page_views`/`submissions` in `website/data/analytics.json` (browser-verified submissions=1). Swap/extend with a free public analytics snippet at deploy if wanted |
| Share preview (OG image) | ✅ | `assets/og-image.png` 1200×630; `og:`/`twitter:` meta verified by `tools/audit_site.py` (after: all present) |
| Favicon + titles | ✅ | `assets/favicon.svg` linked; `<title>` + meta description present (audit) |
| Phone check | ⏳ | Responsive rules in place (640px breakpoint, 44px targets, 16px inputs); physical-phone pass at deploy (see W06 fix log) |
| FlyRank graduate badge in footer | ⏳ placeholder ready | `<div id="flyrank-badge">` sits in `website/index.html` footer with an embed-code comment. Per programme Q&A, badges are issued after capstone review/certificates (~early September) and submitting without one is allowed — paste the issued embed (from https://internship-badge.netlify.app/) into that div; it links to verification by construction |
| Speed | ✅ local weights | No oversized assets (largest image 66 KB); external speed test at deploy (see break-log) |

**Launch order (15 minutes once deploy is allowed):** publish `website/` → confirm HTTPS
padlock + form submission reaches `submissions.jsonl`/notification → phone pass →
set `og:url` → external speed test → add profile links (LinkedIn/GitHub/CV/booking) →
paste badge embed when issued → share.
