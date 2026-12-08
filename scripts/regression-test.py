#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2015-2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Automated regression test suite for whitecollarboxingtraining.com."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
BASE_URL = "https://whitecollarboxingtraining.com"


def assert_true(cond: bool, msg: str) -> None:
    if not cond:
        print(f"[FAIL] {msg}", file=sys.stderr)
        sys.exit(1)


def check_required_files() -> None:
    required = [
        "index.html",
        "404.html",
        "story/index.html",
        "whats-involved/index.html",
        "trainers/index.html",
        "classes/index.html",
        "get-in-touch/index.html",
        "contact/index.html",
        "faqs/index.html",
        "_redirects",
        "sitemap.xml",
        "robots.txt",
        "llms.txt",
        "llms-full.txt",
        "agents.txt",
        "manifest.json",
        "security.txt",
        ".well-known/security.txt",
    ]
    for rel in required:
        assert_true(
            (PUBLIC / rel).is_file(), f"Missing required build output: public/{rel}"
        )
    # Not served: GitHub Pages and generator files, the soft-404 page,
    # images (cloudcdn.pro serves them) and endpoints the site lacks.
    for rel in (
        "CNAME",
        "_headers",
        "wrangler.toml",
        "404",
        "images",
        ".meta",
        ".well-known/ai-plugin.json",
        ".well-known/mcp.json",
        "story.html",
    ):
        assert_true(
            not (PUBLIC / rel).exists(), f"Unexpected build output: public/{rel}"
        )


def check_content_and_seo() -> None:
    home = (PUBLIC / "index.html").read_text(encoding="utf-8")
    for fact in (
        "Gary Foley",
        "Sean Murphy",
        "07749 116927",
        "07729 980677",
        "Anchor Hall",
        "EN5 5EX",
        "application/ld+json",
        "ExerciseGym",
        "https://sebastienrousseau.com/",
    ):
        assert_true(
            fact in home, f"Homepage missing expected content or schema token: {fact}"
        )

    trainers = (PUBLIC / "trainers" / "index.html").read_text(encoding="utf-8")
    assert_true(
        "Commonwealth Games Gold" in trainers,
        "Trainers page missing Commonwealth Games Gold",
    )
    assert_true("Lonsdale Belt" in trainers, "Trainers page missing Lonsdale Belt")

    llms = (PUBLIC / "llms.txt").read_text(encoding="utf-8")
    assert_true(
        "51.651161, -0.17987" in llms, "llms.txt missing Barnet GPS coordinates"
    )

    redirects = (PUBLIC / "_redirects").read_text(encoding="utf-8")
    for slug in ("story", "whats-involved", "trainers", "classes", "get-in-touch"):
        assert_true(
            f"/{slug}.html /{slug}/ 301" in redirects,
            f"_redirects missing legacy /{slug}.html",
        )

    security = (PUBLIC / ".well-known" / "security.txt").read_text(encoding="utf-8")
    for field in (
        "Contact:",
        "Expires:",
        "Policy:",
        "Preferred-Languages:",
        "Canonical:",
    ):
        assert_true(field in security, f"security.txt missing {field}")
    assert_true(
        security == (PUBLIC / "security.txt").read_text(encoding="utf-8"),
        "security.txt copies differ",
    )


def main() -> int:
    check_required_files()
    check_content_and_seo()
    print("[regression-test] All static, SEO, AI search, and Workers checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
