#!/bin/sh
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
set -eu
cd "$(dirname "$0")"
case "${1-}" in
  '')
    python3 -B scripts/replay_correction.py
    echo "Open ./run.sh --page for the pilot findings, then explore the cases and both versions of the small check."
    ;;
  --page)
    exec python3 scripts/serve.py
    ;;
  --rerun-small)
    if [ "$#" -ne 1 ]; then
      echo "Usage: ./run.sh --rerun-small" >&2
      exit 2
    fi
    mkdir -p out/reruns
    dest=$(mktemp -d out/reruns/small-XXXXXX)
    echo "Recording the corrected small check in $dest"
    exec python3 -B scripts/record_small_correction.py --output "$dest"
    ;;
  --rerun-models)
    shift
    exec python3 scripts/pilot.py rerun "$@"
    ;;
  *)
    echo "Usage: ./run.sh [--page | --rerun-models [--quick] | --rerun-small]" >&2
    exit 2
    ;;
esac
