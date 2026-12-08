# SPDX-FileCopyrightText: 2015-2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
.PHONY: all brand build audit contrast validate lint test verify serve theme-sync clean help

all: verify

help:
	@echo "Available Makefile targets:"
	@echo "  make brand      - Write brand.toml into every page's front matter"
	@echo "  make build      - Build the site into public/, prune it and run ssg audit"
	@echo "  make audit      - Run WCAG 2.2 AAA checks and SSG audit"
	@echo "  make contrast   - Verify color tokens against WCAG 2.2 AAA math ratios"
	@echo "  make validate   - Validate Markdown frontmatter schema integrity"
	@echo "  make lint       - Validate README, release versions, notes, and SPDX headers"
	@echo "  make test       - Run automated regression tests"
	@echo "  make verify     - Run full gate: lint, test, audit"
	@echo "  make serve      - Serve compiled site locally from public/"
	@echo "  make theme-sync THEME_DIR=<ssg-themes>/themes/arena - copy _layouts/ from the theme"
	@echo "  make clean      - Remove build artifacts and temporary files"

# Builds are reproducible: ssg dates generated files (the SBOM) from
# SOURCE_DATE_EPOCH, set to the release date in CITATION.cff, so CI can
# check that the committed public/ is what the sources build.
SOURCE_DATE_EPOCH ?= $(shell date -u -d "$$(sed -n 's/^date-released: "\(.*\)"/\1/p' CITATION.cff)" +%s)
export SOURCE_DATE_EPOCH

# ssg comes from mise (mise.toml); CI installs the same release from its
# checksummed archive. post-build.py owns the fixes ssg does not make;
# prune-output.py removes what the host must not serve; `ssg audit`
# then checks the final files.
# The Arena theme reads every brand string from page front matter, which
# ssg 0.0.77 only passes flat; brand.toml holds them once.
brand:
	@python3 scripts/brand_sync.py brand.toml _posts

build:
	@python3 scripts/brand_sync.py brand.toml _posts --check
	@rm -rf public
	@ssg build -f ssg.toml -q
	@python3 scripts/post-build.py
	@python3 scripts/prune-output.py public
	@ssg audit -f ssg.toml -o public --severity warn --fail-on warn --skip-network

test:
	@python3 scripts/regression-test.py
	@node --test tests/property.test.js

audit: contrast validate
	ssg audit -f ssg.toml -o public --severity warn --fail-on warn

contrast:
	@python3 scripts/audit-contrast.py
	@python3 audit/contrast.py

validate:
	@python3 scripts/validate-frontmatter.py

lint:
	@./scripts/verify_release_version.sh
	@python3 scripts/validate_readme.py
	@python3 scripts/release_notes.py --check
	@python3 scripts/validate_spdx_headers.py

verify: lint test audit

serve: build
	@cd public && python3 -m http.server 8000 --bind 127.0.0.1

# The layouts come from the anonymous Arena theme (themes/arena) in
# ssg-themes.github.io; CI fails when _layouts/ differs from the theme at
# its pinned commit.
theme-sync:
	@test -d "$(THEME_DIR)/_layouts" || { echo "theme not found at $(THEME_DIR) (set THEME_DIR)"; exit 1; }
	rm -rf _layouts
	cp -R "$(THEME_DIR)/_layouts" _layouts
	@git --no-pager diff --stat -- _layouts

clean:
	@rm -rf public dist .cache coverage *.log
	@echo "Workspace cleaned."
