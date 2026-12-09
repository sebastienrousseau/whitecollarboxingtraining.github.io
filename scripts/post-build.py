#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2015-2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Post-build pipeline for whitecollarboxingtraining.com.

Runs after `ssg build` and owns every fix the generator does not make.
It is idempotent: running it twice gives the same tree.

- Copies `_redirects` (read by Workers static assets) and the gym
  video into public/. Images are not copied: every image the site shows
  is served from cloudcdn.pro.
- Wraps tables for small screens and gives images without a size one.
- Publishes the 404 page as the root 404.html.
- Writes sitemap.xml, robots.txt, humans.txt, the llms.txt appendix and
  the RFC 9116 security.txt (at the root and under .well-known/).
- Replaces any development host with the site's origin.

scripts/prune-output.py then removes what the host must not serve.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

BASE_URL = "https://whitecollarboxingtraining.com"
REPO_URL = "https://github.com/sebastienrousseau/whitecollarboxingtraining.github.io"
NOT_IN_SITEMAP = {"404", "offline", "thanks"}
DEV_HOSTS = re.compile(r"https?://(?:127\.0\.0\.1|localhost)(?::\d+)?")
TEXT_SUFFIXES = {".html", ".xml", ".json", ".txt"}

LLMS_APPENDIX = """
## Gym & Coaching Quick Reference
- **Address**: Anchor Hall, Bulwer Rd, Barnet, London EN5 5EX, UK
- **GPS Coordinates**: 51.651161, -0.17987
- **Head Coach**: Gary Foley (`07749 116927` / `+44 7749 116927`) — 20+ years London white collar boxing experience, 9+ years qualified trainer.
- **Senior Coach**: Sean Murphy (`07729 980677` / `+44 7729 980677`) — Commonwealth Games Gold Medallist, British Lonsdale Belt Outright Winner, World Title contender.
- **Programmes**: Basic/Beginner Boxing, Amateur/Mid-Level Boxing, Advanced Fight Camp, and 1-to-1 Private Coaching.
"""

ROBOT_AGENTS = (
    "*",
    "Googlebot",
    "Bingbot",
    "GPTBot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "ClaudeBot",
    "PerplexityBot",
    "Google-Extended",
    "Applebot-Extended",
)

SECURITY_TXT = f"""Contact: {REPO_URL}/security/advisories/new
Expires: 2027-12-01T00:00:00.000Z
Policy: {REPO_URL}/blob/main/SECURITY.md
Preferred-Languages: en
Canonical: {BASE_URL}/.well-known/security.txt
"""

HUMANS_TXT = """/* TEAM */
Author: Sebastien Rousseau
Site: https://sebastienrousseau.com
Head Coach: Gary Foley (07749 116927)
Senior Coach: Sean Murphy (07729 980677)
Location: Anchor Hall, Bulwer Rd, Barnet, London EN5 5EX, UK

/* SITE */
Last update: 2026-12-08
Language: English (en-GB)
Standards: HTML5, CSS3, WCAG 2.2 AAA, Schema.org JSON-LD, OpenGraph
Components: Rust Static Site Generator (SSG), Skeletonic CSS, Cloudflare Workers
"""


def copy_site_files(root: Path, pub: Path) -> None:
    """Copy _redirects and the legacy gym video into the output."""
    shutil.copy2(root / "_redirects", pub / "_redirects")
    videos = root / "archive" / "legacy-gae-2015" / "videos"
    shutil.copytree(videos, pub / "videos", dirs_exist_ok=True)


def _sized_img(match: re.Match[str]) -> str:
    tag = match.group(0)
    if "width=" in tag:
        return tag
    return tag[:-1] + ' width="1280" height="720" loading="lazy">'


def enhance_html_file(html_path: Path) -> None:
    """Wrap tables for small screens and size images that lack it."""
    content = html_path.read_text(encoding="utf-8")
    content = content.replace('<div class="table-responsive"><table>', "<table>")
    content = content.replace("</table></div>", "</table>")
    content = content.replace("<table>", '<div class="table-responsive"><table>')
    content = content.replace("</table>", "</table></div>")
    content = re.sub(r"<img\b[^>]*>", _sized_img, content)
    html_path.write_text(content, encoding="utf-8")


def publish_not_found(pub: Path) -> None:
    """Publish the 404 page as the root 404.html (prune-output drops /404/)."""
    page = pub / "404" / "index.html"
    if page.is_file():
        shutil.copy2(page, pub / "404.html")


def sitemap_urls(pub: Path) -> list[str]:
    urls = []
    for page in sorted(pub.rglob("index.html")):
        rel = page.parent.relative_to(pub)
        if rel.parts and rel.parts[0] in NOT_IN_SITEMAP:
            continue
        urls.append(
            f"{BASE_URL}/" if not rel.parts else f"{BASE_URL}/{rel.as_posix()}/"
        )
    return urls


def write_sitemap(pub: Path) -> None:
    entries = "".join(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>2026-11-01</lastmod>\n"
        "    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>\n"
        for loc in sitemap_urls(pub)
    )
    (pub / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}</urlset>\n",
        encoding="utf-8",
    )


def write_text_files(pub: Path) -> None:
    """robots.txt, humans.txt, security.txt and the llms.txt appendix."""
    robots = "\n".join(f"User-agent: {agent}\nAllow: /\n" for agent in ROBOT_AGENTS)
    (pub / "robots.txt").write_text(
        f"{robots}\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8"
    )
    (pub / "humans.txt").write_text(HUMANS_TXT, encoding="utf-8")
    (pub / "security.txt").write_text(SECURITY_TXT, encoding="utf-8")
    well_known = pub / ".well-known"
    well_known.mkdir(parents=True, exist_ok=True)
    (well_known / "security.txt").write_text(SECURITY_TXT, encoding="utf-8")
    for name in ("llms.txt", "llms-full.txt", "agents.txt"):
        path = pub / name
        text = (
            path.read_text(encoding="utf-8")
            if path.is_file()
            else "# White Collar Boxing Training\n"
        )
        if "51.651161, -0.17987" not in text:
            path.write_text(text.rstrip() + "\n" + LLMS_APPENDIX, encoding="utf-8")


def replace_dev_hosts(pub: Path) -> int:
    changed = 0
    for path in pub.rglob("*"):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8")
        fixed = DEV_HOSTS.sub(BASE_URL, text)
        if fixed != text:
            path.write_text(fixed, encoding="utf-8")
            changed += 1
    return changed


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    pub = root / "public"
    copy_site_files(root, pub)
    for html_path in pub.rglob("*.html"):
        enhance_html_file(html_path)
    publish_not_found(pub)
    write_sitemap(pub)
    write_text_files(pub)
    changed = replace_dev_hosts(pub)
    print(f"post-build: done ({changed} file(s) had a development host)")


if __name__ == "__main__":
    main()
