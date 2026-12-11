#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Check the static reader and assemble a local, dependency-free copy."""

import argparse
import json
import shutil
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LocalFiles(HTMLParser):
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        links = [values.get("src")] if tag == "script" else []
        if tag == "link":
            links.append(values.get("href"))
        for link in links:
            if not link or not (ROOT / "app" / link).is_file():
                raise SystemExit(f"Missing local page asset: {link}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="check the HTML entry point and its assets",
    )
    args = parser.parse_args()
    LocalFiles().feed((ROOT / "app/index.html").read_text())
    if args.check_only:
        return
    page = json.loads((ROOT / "results/page.json").read_text())
    if not page["cases"] or not page["pooled"]["arms"]:
        raise SystemExit("The reader requires recorded test cases and pooled readings.")
    for reading in [page["worked"], *page["cases"]]:
        for path in reading["example"]["records"]:
            if not (ROOT / path).is_file():
                raise SystemExit(f"Missing source record: {path}")
    destination = ROOT / "build/site"
    for name in ("app", "features", "results", "docs/diagrams", "PROVENANCE.md"):
        source = ROOT / name
        target = destination / name
        if source.is_dir():
            shutil.copytree(source, target, dirs_exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    print("Built the static reader in build/site/app/.")


if __name__ == "__main__":
    main()
