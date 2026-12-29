<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->
# Changelog

All notable changes to `whitecollarboxingtraining.com` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to strict `+0.0.1` Semantic Versioning increments.

## [Unreleased]

### Changed

- The Cloudflare Workers say what they are: `whitecollarboxingtraining` is now `whitecollarboxingtraining-site` and
  `whitecollarboxingtraining-preview` is now `whitecollarboxingtraining-site-preview`. The route and the site are
  unchanged.

## [0.0.3] - 2026-12-08

### Changed
- Hosting moves from GitHub Pages to Cloudflare Workers static assets: `wrangler.jsonc` (preview Worker `whitecollarboxingtraining-preview` on workers.dev, production Worker `whitecollarboxingtraining` on `whitecollarboxingtraining.com/*`), `worker/notFound.js` for the 404 status, and `.github/workflows/deploy-cloudflare.yml`. The GitHub Pages workflow, `CNAME`, `wrangler.toml` and `_headers` are removed; the zone sets the security headers.
- ssg 0.0.77, pinned in `mise.toml` and in CI with the release archive's SHA-256; builds are reproducible (`SOURCE_DATE_EPOCH` from `CITATION.cff`) and CI checks the committed `public/`.
- `_layouts/` comes from the anonymous `arena` theme of ssg-themes.github.io (`make theme-sync`, CI job "Layouts match the theme"), which passes every gallery gate: AAA colour in light and dark, a three-state colour mode control that follows the system by default, 44px targets, and reflow at 320px. Every brand string now lives in `brand.toml`; `make brand` (`scripts/brand_sync.py`) writes it into each page's front matter and `make build` fails when a page is stale.
- The home hero shows its photograph beside the copy instead of behind a gradient, the header is opaque, and the bands are flat colours; content classes are renamed from `visage-*` to `arena-*`. The third programme card uses its own photograph rather than repeating the sparring one.
- Internal links use the canonical `/page/` form instead of `/page/index.html`.
- Every image (photos, logo, favicons) is served from `cloudcdn.pro/whitecollarboxingtraining/v1/`; `images/` is no longer published.
- The 2015 `.html` URLs redirect (301) to their directory form through `_redirects` instead of serving duplicate pages.
- `docs/` no longer mirrors `public/`; it holds the release notes and `docs/WEBSITE-RUNBOOK.md`.

### Removed
- `.well-known/ai-plugin.json` and `.well-known/mcp.json`: the site has no API or MCP endpoint for them to describe.

### Fixed
- The 404, thank-you and offline pages carry one `noindex, follow` robots meta; `security.txt` (root and `.well-known/`) carries the RFC 9116 `Policy` field.

## [0.0.2] - 2026-11-01

### Added
- **Rust SSG & Skeletonic CSS Architecture**: Added `ssg.toml`, `_layouts/` (`base.html`, `header.html`, `footer.html`, `index.html`, `page.html`, `contact.html`, `404.html`, `styles.css`, `skeletonic.min.css`, `theme-init.js`, `main.js`), and `_posts/*.md`.
- **Legacy Code Archive**: Archived the 2015 Google App Engine Python 2.7 (`webapp2` + `jinja2`) application in `archive/legacy-gae-2015/`.
- **SEO, Google Search & AI Search Discovery**: Added Schema.org `@graph` JSON-LD (`ExerciseGym`, `SportsActivityLocation`, `LocalBusiness`, `Person` for Gary Foley and Sean Murphy, `OfferCatalog`), `llms.txt`, `llms-full.txt`, `agents.txt`, `.well-known/ai-plugin.json`, and `.well-known/mcp.json`.
- **Cloudflare Configuration**: Added `wrangler.toml`, `_headers`, `_redirects`, and `CNAME` (`whitecollarboxingtraining.com`).
- **Quality Gates**: Added `Makefile`, `audit/contrast.py`, `scripts/audit-contrast.py`, `scripts/validate-frontmatter.py`, `scripts/regression-test.py`, `tests/property.test.js`, and GitHub Actions CI workflows.

### Changed
- Upgraded visual contrast from legacy `#878787` (`3.5:1`) to WCAG 2.2 Level AAA (`>= 7.59:1`) across light and dark modes.
- Replaced deprecated third-party embeds (Facebook Login SDK, AddThis, Google+, HTTP Google Maps v2, and external Google Calendar iframe) with privacy-first, zero-cookie static components.

## [0.0.1] - 2026-11-01

### Fixed
- Enforced `https://whitecollarboxingtraining.com` in `sitemap.xml` and `robots.txt`.
- Added dual `Apache-2.0 OR MIT` license files.
