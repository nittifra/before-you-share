#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Check the static reader and assemble a local, dependency-free copy."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from reader import ROOT, copy_reader, reader_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-only", action="store_true", help="check every reader and evidence link"
    )
    args = parser.parse_args()
    files = reader_files()
    if args.check_only:
        return

    destination = ROOT / "build/site"
    if destination.resolve() != destination:
        raise ValueError("The build destination must be inside this checkout.")
    destination.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as scratch:
        fresh = Path(scratch) / "site"
        copy_reader(fresh, files)
        previous = Path(scratch) / "previous"
        try:
            if destination.exists():
                destination.rename(previous)
            fresh.rename(destination)
        finally:
            if previous.exists() and not destination.exists():
                previous.rename(destination)
    print("Built the static reader in build/site/app/.")


if __name__ == "__main__":
    main()
