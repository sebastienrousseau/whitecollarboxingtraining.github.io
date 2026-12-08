<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->
# Development Guide

## Prerequisites

- Rust `ssg` `0.0.77`, installed by mise from `mise.toml` (`mise install`)
- Python `3.11+`
- Node.js `20+`

## Local Build & Verification

```bash
# Compile _posts/ and _layouts/ into public/, prune it and run ssg audit
make build

# Run full lint, test, contrast, and ssg audit suite
make verify

# Serve locally on http://127.0.0.1:8000
make serve
```

## Directory Structure

- `_posts/` — Markdown content pages with YAML frontmatter
- `_layouts/` — the anonymous `arena` theme from ssg-themes.github.io; change it there, then `make theme-sync THEME_DIR=<ssg-themes>/themes/arena`
- `brand.toml` — every brand string the layouts show (name, logo, address, coaches, navigation, footer links); `make brand` writes it into each page's front matter, and `make build` fails when a page is stale
- `scripts/` — Post-build generator (`post-build.py`), output pruning (`prune-output.py`), regression suite (`regression-test.py`), and validators
- `audit/` — Mathematical WCAG 2.2 Level AAA contrast auditor (`contrast.py`)
- `archive/legacy-gae-2015/` — Archived 2015 Google App Engine Python 2.7 codebase
- `public/` — Compiled static output, deployed to Cloudflare Workers by `.github/workflows/deploy-cloudflare.yml`
- `docs/` — Release notes and `WEBSITE-RUNBOOK.md`
- `worker/`, `wrangler.jsonc` — Workers static assets configuration
