#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Reduce the built site to what the host should serve. Idempotent.

- ssg writes sitemap.xml, rss.xml, news-sitemap.xml, robots.txt and
  manifest.json into every page directory as well as the root; pages
  link only the root copies, so the nested ones are removed. The news
  sitemap (every page listed as news, the 404 page included) goes
  everywhere, and so do the files only GitHub Pages or ssg itself read:
  CNAME, .meta/, .ssg-cache, .ssg-plugin-cache.json.
- The 404 page is published only as the root 404.html (worker/notFound.js
  serves it with status 404); /404/ would be a soft-404 page.
- The 404 page drops its canonical and hreflang links: they name /404/,
  which is not published, and a 404 response has no canonical URL.
- The 404, thank-you and offline pages carry exactly one robots meta,
  noindex, follow; ssg adds a second, indexable one to the 404 page.
- Fails when a page still links an image on this origin: every image is
  served from cloudcdn.pro.

Usage: prune-output.py <output-dir>
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

NESTED_COPIES = (
    "sitemap.xml",
    "rss.xml",
    "news-sitemap.xml",
    "robots.txt",
    "manifest.json",
)
DROPPED_FILES = ("news-sitemap.xml", "CNAME", ".ssg-plugin-cache.json", ".ssg-cache")
DROPPED_DIRS = (".meta", ".ssg-cache", "404")
NOINDEX_PAGES = ("404.html", "thanks/index.html", "offline/index.html")
ROBOTS_META = re.compile(r'<meta name="robots" content="[^"]*"\s*/?>')
NOINDEX = '<meta name="robots" content="noindex, follow">'
NOT_FOUND_LINKS = re.compile(
    r'\s*<link rel="(?:canonical|alternate)" href="[^"]*/404/"[^>]*>'
)
LOCAL_IMAGE = re.compile(
    r'(?:src|href|poster|content)="(?:https://whitecollarboxingtraining\.com)?/(?:images/|favicon)[^"]*"'
)


def drop_nested_copies(out: Path) -> int:
    removed = 0
    for page in out.rglob("index.html"):
        if page.parent == out:
            continue
        for name in NESTED_COPIES:
            copy = page.parent / name
            if copy.is_file():
                copy.unlink()
                removed += 1
    return removed


def drop_unpublished(out: Path) -> None:
    for name in DROPPED_FILES:
        path = out / name
        if path.is_file():
            path.unlink()
    for name in DROPPED_DIRS:
        shutil.rmtree(out / name, ignore_errors=True)


def mark_noindex(out: Path) -> None:
    for rel in NOINDEX_PAGES:
        page = out / rel
        text = page.read_text(encoding="utf-8")
        if not ROBOTS_META.search(text):
            sys.exit(f"prune-output: no robots meta in {page}")
        first = [True]

        def one_noindex(_match: re.Match[str], first: list[bool] = first) -> str:
            if first[0]:
                first[0] = False
                return NOINDEX
            return ""

        page.write_text(ROBOTS_META.sub(one_noindex, text), encoding="utf-8")


def unlink_not_found(out: Path) -> None:
    page = out / "404.html"
    page.write_text(
        NOT_FOUND_LINKS.sub("", page.read_text(encoding="utf-8")), encoding="utf-8"
    )


def check_no_local_images(out: Path) -> None:
    for page in out.rglob("*.html"):
        found = LOCAL_IMAGE.search(page.read_text(encoding="utf-8"))
        if found:
            sys.exit(
                f"prune-output: {page} links an image on this origin: {found.group(0)}"
            )


def main(argv: list[str]) -> None:
    if len(argv) != 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    out = Path(argv[1])
    removed = drop_nested_copies(out)
    drop_unpublished(out)
    mark_noindex(out)
    unlink_not_found(out)
    check_no_local_images(out)
    print(
        f"prune-output: removed {removed} nested copies; 404 published as 404.html only"
    )


if __name__ == "__main__":
    main(sys.argv)
