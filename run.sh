#!/bin/sh
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
set -eu
cd "$(dirname "$0")"
case "${1-}" in
  '')
    python3 scripts/pilot.py replay --verify
    echo "Open ./run.sh --page to explore the worked example, case conversations and both checks."
    ;;
  --page)
    exec python3 scripts/serve.py
    ;;
  --rerun-models)
    shift
    exec python3 scripts/pilot.py rerun "$@"
    ;;
  *)
    echo "Usage: ./run.sh [--page | --rerun-models [--quick]]" >&2
    exit 2
    ;;
esac
