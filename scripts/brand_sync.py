#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2015-2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Write the site-wide brand keys into every page's front matter.

ssg passes page front matter, not config, to layouts, and a layout cannot
read a nested key, so every value the header, footer and structured data
need (name, logo, address, coaches, navigation, footer links...) has to
sit flat in every page. They live once in a TOML file of string values;
this script writes them into each Markdown page, after the page's own
keys, replacing any earlier copy.

    brand_sync.py BRAND.toml CONTENT_DIR          write
    brand_sync.py BRAND.toml CONTENT_DIR --check  fail if any page is stale

A page may override a brand key by setting it before the marker comment;
keys after the marker are rewritten on every run.
"""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

MARKER = "# --- brand keys (scripts/brand_sync.py) ---"


def split(text: str) -> tuple[list[str], str] | None:
    """The front-matter lines above the marker, and the body."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    lines = text[4:end].split("\n")
    if MARKER in lines:
        lines = lines[: lines.index(MARKER)]
    return lines, text[end + 5 :]


def page_keys(lines: list[str]) -> set[str]:
    keys = set()
    for line in lines:
        key, sep, _ = line.partition(":")
        if sep and key and not key.startswith((" ", "#")):
            keys.add(key.strip())
    return keys


def render(lines: list[str], body: str, brand: dict[str, str]) -> str:
    own = page_keys(lines)
    block = [MARKER] + [
        f"{key}: {json.dumps(value, ensure_ascii=False)}"
        for key, value in brand.items()
        if key not in own
    ]
    return "---\n" + "\n".join(lines + block) + "\n---\n" + body


def sync(brand: dict[str, str], root: Path, check: bool) -> list[Path]:
    """Pages whose brand keys are stale; rewritten unless `check`."""
    stale = []
    for page in sorted(root.rglob("*.md")):
        text = page.read_text(encoding="utf-8")
        parts = split(text)
        if parts is None:
            continue
        new = render(*parts, brand)
        if new != text:
            stale.append(page)
            if not check:
                page.write_text(new, encoding="utf-8")
    return stale


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    brand = tomllib.loads(Path(argv[1]).read_text(encoding="utf-8"))
    bad = [k for k, v in brand.items() if not isinstance(v, str)]
    if bad:
        print(f"brand keys must be strings: {', '.join(bad)}", file=sys.stderr)
        return 2
    check = "--check" in argv[3:]
    stale = sync(brand, Path(argv[2]), check)
    if check and stale:
        for page in stale:
            print(f"brand keys out of date: {page}", file=sys.stderr)
        print("run: make brand", file=sys.stderr)
        return 1
    verb = "would update" if check else "updated"
    print(f"brand_sync: {verb} {len(stale)} page(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
