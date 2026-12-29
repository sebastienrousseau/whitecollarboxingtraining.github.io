<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->
# White Collar Boxing Training Website Runbook

Domain: whitecollarboxingtraining.com · Repository: sebastienrousseau/whitecollarboxingtraining.github.io · Worker: whitecollarboxingtraining
Last verified: 2026-12-08

Part 2 of `WEBSITE-STANDARD.md`. Output directory: `public`. Contact:
`https://github.com/sebastienrousseau/whitecollarboxingtraining.github.io/security/advisories/new`.
Policy: `https://github.com/sebastienrousseau/whitecollarboxingtraining.github.io/blob/main/SECURITY.md`.
Retired paths: `/story.html`, `/whats-involved.html`, `/trainers.html`,
`/classes.html`, `/get-in-touch.html` (to `/<slug>/`).

Zone changes are prepared in the owner's zone script
(`zone-whitecollarboxingtraining.sh`, outside the repository); items it
covers stay unticked until it has run and the live check passes.

## 1. Hosting and deploy
- [x] Workers named by product and type
  (2026-12-29: `whitecollarboxingtraining` is now `whitecollarboxingtraining-site` and `whitecollarboxingtraining-preview` is now
  `whitecollarboxingtraining-site-preview`; earlier entries use the old names.)
- [x] wrangler config: preview and env.production, route whitecollarboxingtraining.com/*. 2026-12-08: `wrangler@4.168.0 deploy --dry-run --env=""` and `--env=production` both exit 0.
- [x] not_found_handling 404-page; html_handling auto-trailing-slash. 2026-12-08, preview Worker: `/no-such-page` 404 with the site's 404 page, `/404` and `/404/` 404 (worker/notFound.js), `/trainers` 307 to `/trainers/`.
- [x] Deploy workflow: preview on pull requests, production from main. 2026-12-08: "Deploy Cloudflare" run 1 (push of feat/v0.0.3) succeeded and the preview answers 200 on `/`; pull requests run the dry run; production runs on main.
- [x] Deploy token created by the owner and stored as a secret. 2026-12-08: the preview deploy with `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` succeeded (values not seen).
- [ ] GitHub Pages kept as fallback until one release has shipped. Pending: the migration retires Pages once production is verified on the live domain (finish script), by the owner's decision for this migration.

## 2. Cloudflare zone
- [ ] DNSSEC on, DS at registrar, AD returned. Pending: owner zone script (2026-12-08: `dig +dnssec @1.1.1.1` has no `ad` flag).
- [x] Apex and www proxied; verification records DNS-only. 2026-12-08: apex and www resolve to Cloudflare 104.21.94.142 / 172.67.136.218; the two `google-site-verification` TXT records answer from DNS.
- [x] SPF -all, DMARC reject, null MX, empty DKIM. 2026-12-08: `v=spf1 -all`; `_dmarc` `p=reject; sp=reject`; MX `0 .`; `*._domainkey` `v=DKIM1; p=`.
- [x] CAA. 2026-12-08: issue and issuewild for comodoca.com, digicert.com, letsencrypt.org, pki.goog, ssl.com only.
- [ ] Full (strict), TLS >= 1.2, TLS 1.3, Always HTTPS, HTTPS rewrites. Pending: owner zone script sets Full (strict) once Pages is retired (2026-12-08: TLS 1.3 negotiated, `http://` answers 301 to `https://`; SSL mode not readable without a token).
- [ ] HSTS 12 months, includeSubDomains, preload; preload list submitted. Pending: preload submission is the owner's (2026-12-08: header `max-age=31536000; includeSubDomains; preload` present; docs. still fails HTTPS with a 525 until the zone script runs).
- [x] Redirect 1: retired paths, ordered first. 2026-12-08: served by `_redirects` in the Worker, not a zone rule; preview `/story.html` 301 to `/story/`.
- [x] Redirect 2: www to apex, one hop, both schemes. 2026-12-08: `http://www./about/?q=1` and `https://www./about/?q=1` 301 to `https://whitecollarboxingtraining.com/about/?q=1`.
- [ ] Redirect 3: /index.html to directory. Pending: owner zone script (the Worker alone answers 307).
- [ ] Redirect 4: trailing slash. Pending: owner zone script (the Worker alone answers 307).
- [ ] Security headers rule, CSP covering every third-party host. Pending: owner zone script does not add it yet; today the zone sets HSTS, nosniff, X-Frame-Options, Referrer-Policy and Permissions-Policy, and the CSP is the page's meta tag (cloudcdn.pro and formspree.io).
- [ ] Cache rule for fingerprinted assets. Pending: owner.
- [ ] WAF managed rules and the scanner/method block rule. Pending: owner (the contact form posts to formspree.io, so the site needs no POST).
- [ ] Rate limit, log read after one week. Pending: owner.
- [ ] Bot Fight Mode off, no AI-crawler block, Email Obfuscation off. Pending: owner (not readable without a token).
- [ ] security.txt: Contact, Policy, Expires. Pending: owner zone script turns off Cloudflare's managed security.txt, which today shadows `/.well-known/security.txt` with a personal mailbox. The site's file (all five fields, Expires 2027-12-01) is served at `/security.txt` and `/.well-known/security.txt` on the preview.

## 3. Build
- [x] ssg at the latest release, pinned in mise. 2026-12-08: latest release v0.0.77 (github.com releases/latest); `mise.toml` `"cargo:ssg" = "0.0.77"`; CI archive SHA-256 4e2633b0...5452 matches the downloaded asset.
- [x] Post-build script idempotent; drops unpublished outputs. 2026-12-08: rerunning post-build.py and prune-output.py leaves the tree hash unchanged; two `make build` runs give the same tree.
- [x] No development host in the output. 2026-12-08: no `127.0.0.1` or `localhost` in public/ or on the preview.

## 4. Pages and SEO
- [x] Canonical, og:url, hreflang, sitemap and links use /x/. 2026-12-08: `ssg audit` hreflang and links gates pass; sitemap lists 14 directory URLs.
- [x] Titles <= 60, descriptions 110 to 160, unique. 2026-12-08: titles 38 to 59 characters, descriptions 129 to 158.
- [x] One h1 per page. 2026-12-08: every page has exactly one `<h1`.
- [x] noindex on 404, thank-you and retired pages; not in the sitemap. 2026-12-08: 404.html, thanks/ and offline/ carry one `noindex, follow` and are not in the sitemap; retired `.html` paths redirect.
- [x] JSON-LD valid. 2026-12-08: `ssg audit` jsonld gate passes.
- [x] llms.txt. 2026-12-08: preview `/llms.txt` 200.
- [ ] Every external link 200; forms post to real endpoints. Pending: the cloudcdn.pro logo and icons answer 404 until the assets are published there (2026-12-08: sebastienrousseau.com, skeletonic.com, static-site-generator.com, Google Maps and OpenStreetMap links 200).
- [ ] Image alt, width and height; social cards. Pending: images load once published on cloudcdn.pro (2026-12-08: `ssg audit` images gate passes; every page has an og:image banner).

## 5. Search consoles
- [ ] Google Search Console verified; sitemap submitted; old ones removed. Pending: owner.
- [ ] Bing Webmaster Tools verified; sitemap submitted. Pending: owner.
- [ ] Ahrefs Webmaster Tools verified; site audit run. Pending: owner.
- [ ] Fixed issues sent for validation after the release. Pending: owner.

## 6. Release
- [ ] feat/v0.0.3 pull request, preview checked, merged by the owner. Pending: preview checked 2026-12-08; pull request and merge in the finish script.

## 7. Verification (live domain, after deploy)
- [ ] Every check in WEBSITE-STANDARD.md section 7 passes. Pending: production deploy.

## Log
- 2026-12-08: v0.0.3 moves hosting to Workers static assets; preview `https://whitecollarboxingtraining-preview.team-rousseau-account.workers.dev` serves 200 on `/` and every key page, 404 on `/no-such-page`, and all 48 files byte-identical to public/. docs.whitecollarboxingtraining.com answers 525 (its origin does not speak TLS); the zone script redirects it to the apex.
