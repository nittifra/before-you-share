#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Serve the static reader from the loopback interface."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import partial
import os

from reader import copy_reader, reader_files


def main():
    with TemporaryDirectory(prefix="before-you-share-") as directory:
        copy_reader(Path(directory), reader_files())
        handler = partial(SimpleHTTPRequestHandler, directory=directory)
        with ThreadingHTTPServer(
            ("127.0.0.1", int(os.getenv("PORT", "8000"))), handler
        ) as server:
            print(
                f"Open http://127.0.0.1:{server.server_port}/app/ for the pilot findings and case explorer.",
                flush=True,
            )
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
