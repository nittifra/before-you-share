# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Collect the tracked files reachable from the static reader."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import os
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.links.append(value)


def reader_files(root=ROOT):
    tracked = {
        root / os.fsdecode(name)
        for name in subprocess.check_output(["git", "ls-files", "-z"], cwd=root).split(
            b"\0"
        )
        if name
    }
    page = json.loads((root / "results/page.json").read_text())
    if not page["cases"] or not page["pooled"]["arms"]:
        raise ValueError("The reader requires test cases and their combined results.")
    pending = [root / "app/index.html", root / "results/page.json"]
    for reading in [page["worked"], *page["cases"]]:
        pending.extend(root / name for name in reading["example"]["records"])
    files = set()
    while pending:
        path = pending.pop()
        if path in files:
            continue
        if not path.is_relative_to(root) or path != path.resolve():
            raise ValueError(f"Invalid reader path: {path}")
        if path.is_dir():
            children = [item for item in tracked if item.is_relative_to(path)]
            if not children or path == root:
                raise ValueError(f"Invalid evidence directory: {path}")
            pending.extend(children)
            continue
        if path not in tracked or not path.is_file():
            raise ValueError(f"Missing tracked reader file: {path}")
        files.add(path)
        links = []
        if path.suffix == ".html":
            parser = PageLinks()
            parser.feed(path.read_text())
            links = parser.links
        elif path.suffix == ".md":
            links = re.findall(r"\]\(([^)\s]+)\)", path.read_text())
        for link in links:
            url = urlsplit(link)
            if url.path and not (url.scheme or url.netloc):
                pending.append(Path(os.path.normpath(path.parent / unquote(url.path))))
    return files


def copy_reader(destination, files, root=ROOT):
    """The caller supplies a fresh directory so previous builds cannot add files."""
    for path in files:
        target = destination / path.relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
