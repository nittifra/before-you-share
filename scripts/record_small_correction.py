#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Record the corrected 4B check from the archived paired requests, sequentially."""
import argparse
from datetime import datetime, timezone
import fcntl
from importlib import import_module
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.dont_write_bytecode = True
pilot = import_module("pilot")

ROOT = pilot.ROOT
CORRECTION = ROOT / "results/rerun-small"
BASELINE_COMMIT = "d34148bf828e4861e7a9120db29c34a9416fdd7a"
CORRECTED_NUM_PREDICT = 384


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def digest(data):
    return pilot.inst.sha(pilot.inst.canonical(data))


def corrected_request(original):
    if original["model"] != "qwen3:4b" or original.get("think") is not False:
        raise ValueError("Unexpected 4B model or thinking setting.")
    if original["options"]["num_predict"] != 160:
        raise ValueError("Unexpected original 4B token limit.")
    return {**original, "options": {**original["options"], "num_predict": CORRECTED_NUM_PREDICT}}


def scheduled(freeze, cfg):
    cases, worked = pilot.fixtures()
    if len(cases) != 8:
        raise ValueError("Expected the eight published test cases.")
    for case in [*cases, worked]:
        case_id = case["id"]
        rel = f"results/raw/small/{case_id}.jsonl"
        source = (ROOT / rel).read_bytes()
        recorded = subprocess.check_output(["git", "show", BASELINE_COMMIT + ":" + rel], cwd=ROOT)
        if source != recorded:
            raise ValueError("Archived 4B data differs from the original recording: " + rel)
        rows = [json.loads(line) for line in source.splitlines()]
        expected = [
            ["small", case_id, repeat, arm, "infer"]
            for repeat in range(pilot.inst.REPEATS) for arm in pilot.inst.ARMS
        ]
        if [row["key"] for row in rows] != expected:
            raise ValueError("Unexpected original 4B schedule: " + rel)
        for row in rows:
            pilot.validate_row(row, row["key"], row["request"], freeze, cfg)
            corrected_request(row["request"])
        yield case_id, rows


def validate(row, baseline, freeze, cfg):
    body = corrected_request(baseline["request"])
    pilot.validate_row(row, baseline["key"], body, freeze, cfg)
    response = row["response"]
    if (
        row["baselineCommit"] != BASELINE_COMMIT
        or row["baselineRequestSha256"] != baseline["sha256"]
        or row["baselineResponseSha256"] != digest(baseline["response"])
        or row["responseSha256"] != digest(response)
        or response.get("done") is not True
        or response.get("done_reason") not in ("length", "stop")
        or type(row["elapsedNs"]) is not int
        or row["elapsedNs"] <= 0
    ):
        raise ValueError("Invalid response or provenance for " + str(baseline["key"]))
    start, end = (datetime.fromisoformat(row[k]) for k in ("sentAt", "recordedAt"))
    if any(t.tzinfo is None or t.utcoffset().total_seconds() != 0 for t in (start, end)) or end < start:
        raise ValueError("Invalid UTC recording timestamps for " + str(baseline["key"]))


def record(baseline, freeze, cfg):
    body = corrected_request(baseline["request"])
    sent = utc_now()
    start = time.monotonic_ns()
    response = pilot.api("/api/chat", body)
    elapsed = time.monotonic_ns() - start
    row = {
        "key": baseline["key"], "request": body, "sha256": digest(body),
        "freeze": freeze, "runtime": cfg["runtime"], "digest": cfg["models"][body["model"]],
        "response": response, "responseSha256": digest(response),
        "baselineCommit": BASELINE_COMMIT, "baselineRequestSha256": baseline["sha256"],
        "baselineResponseSha256": digest(baseline["response"]), "elapsedNs": elapsed,
        "sentAt": sent, "recordedAt": utc_now(),
    }
    validate(row, baseline, freeze, cfg)
    return row


def run(folder):
    freeze = pilot.frozen()
    cfg = pilot.inst.config()
    batches = list(scheduled(freeze, cfg))
    paths = {folder / (case_id + ".jsonl") for case_id, _ in batches}
    if any(path not in paths or path.is_symlink() or not path.is_file() for path in folder.iterdir()):
        raise ValueError("The output directory contains an unexpected file.")
    counts = {}
    elapsed = 0
    for case_id, scheduled_rows in batches:
        rows = pilot.read_prefix(folder / (case_id + ".jsonl"), live=True)
        if len(rows) > len(scheduled_rows):
            raise ValueError("Extra corrected 4B records for " + case_id)
        for row, original in zip(rows, scheduled_rows):
            validate(row, original, freeze, cfg)
            elapsed += row["elapsedNs"]
        counts[case_id] = len(rows)

    total = sum(len(rows) for _, rows in batches)
    reused = sum(counts.values())
    if reused < total:
        pilot.preflight(cfg)
    for case_id, originals in batches:
        if counts[case_id] == len(originals):
            continue
        path = folder / (case_id + ".jsonl")
        with path.open("a", encoding="utf-8") as out:
            for original in originals[counts[case_id]:]:
                row = record(original, freeze, cfg)
                out.write(pilot.inst.canonical(row) + "\n")
                out.flush()
                os.fsync(out.fileno())
                elapsed += row["elapsedNs"]
        print(f"Validated {len(originals)} corrected 4B calls for {case_id}.", flush=True)
    print(f"Verified {total} corrected 4B records ({total-reused} fresh, {reused} reused). "
          f"Summed request time {elapsed/1e9:.3f} s.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=CORRECTION,
                        help="Output folder. Use a fresh folder to repeat instead of resuming.")
    folder = parser.parse_args().output.resolve()
    if folder == ROOT or (folder.is_relative_to(ROOT) and folder != CORRECTION
                          and not folder.is_relative_to(ROOT / "out")):
        parser.error("Choose the correction directory, an out subdirectory, or an external directory.")
    folder.mkdir(parents=True, exist_ok=True)
    lock = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(folder)
    finally:
        os.close(lock)


if __name__ == "__main__":
    main()
