# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from reader import copy_reader, reader_files  # noqa: E402


class ReaderBundle(unittest.TestCase):
    def test_follows_evidence_links_and_omits_unrelated_files(self):
        with TemporaryDirectory() as checkout, TemporaryDirectory() as site:
            root = Path(checkout).resolve()
            example = {"example": {"records": ["results/raw/example.jsonl"]}}
            published = {
                "app/index.html": '<a href="../results/RESULTS.md">Full results</a>',
                "results/page.json": json.dumps(
                    {
                        "cases": [example],
                        "worked": example,
                        "pooled": {"arms": {"original": {}}},
                    }
                ),
                "results/RESULTS.md": "[Cases](raw/) · [Protocol](../docs/protocol.md#rules)",
                "docs/protocol.md": "[Scoring rules](../packages/scoring.py)",
                "packages/scoring.py": "",
                "results/raw/example.jsonl": "{}",
            }
            for name, contents in published.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(contents)
            (root / "unrelated.txt").write_text("Tracked, outside the reader.")
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            (root / "results/raw/notes.txt").write_text("Untracked working notes.")
            copy_reader(Path(site), reader_files(root), root)
            built = {
                p.relative_to(site).as_posix()
                for p in Path(site).rglob("*")
                if p.is_file()
            }
            self.assertEqual(built, set(published))
