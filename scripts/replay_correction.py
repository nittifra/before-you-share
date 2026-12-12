#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Replay the historical pilot and the later complete small-check correction offline."""

import argparse
from datetime import datetime, timezone
import fcntl
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
import pilot  # noqa: E402
import record_small_correction as recorder  # noqa: E402
from instrument import ARMS, REPEATS, config, measured, parsed, positions, canonical  # noqa: E402
from reporting import fmt, pretty, products, table  # noqa: E402
from scoring import MEASURES, detail, summarise  # noqa: E402
import public_results as public  # noqa: E402

HISTORICAL = "94adc1c870b27fe8d6a62a1cdc1601c3f7382e01"
CORRECTION_PLAN = "3e71cb390a5b6c227d0ab05fb506946fdda8d1ee"
ROOT = pilot.ROOT
RAW_CORRECTION = ROOT / "results/rerun-small"


def stamp(text):
    value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if value.utcoffset() is None:
        raise ValueError("Expected a timestamp with time zone.")
    return value


def correction_plan():
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", CORRECTION_PLAN, "HEAD"],
        cwd=ROOT,
        check=True,
    )
    recorder_path = "scripts/record_small_correction.py"
    pinned = subprocess.check_output(
        ["git", "show", CORRECTION_PLAN + ":" + recorder_path], cwd=ROOT
    )
    if (ROOT / recorder_path).read_bytes() != pinned:
        raise ValueError(
            "The correction recorder differs from the committed technical plan."
        )
    timestamp = int(pilot.git("show", "-s", "--format=%ct", CORRECTION_PLAN))
    return datetime.fromtimestamp(timestamp, timezone.utc)


def manifest(paths):
    return {
        p.relative_to(ROOT).as_posix(): {
            "bytes": p.stat().st_size,
            "sha256": pilot.file_sha(p),
        }
        for p in sorted(paths)
    }


def score_groups(test, worked, rows):
    test_rows = [r for r in rows if r["key"][1] != worked["id"]]
    worked_rows = [r for r in rows if r["key"][1] == worked["id"]]
    return summarise(test, test_rows), detail([worked], worked_rows)


def historical_run():
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", HISTORICAL, "HEAD"], cwd=ROOT, check=True
    )
    freeze = pilot.frozen()
    test, worked = pilot.fixtures()
    raw = ROOT / "results/raw"
    records = pilot.pass_cases(raw, [*test, worked], REPEATS, freeze)
    times = pilot.chronology(records, freeze, worked["id"])
    files = manifest(raw.rglob("*.jsonl"))
    test_stats, worked_stats = score_groups(test, worked, records)
    outputs = products(test, worked, records, test_stats, worked_stats, times, files)
    for path, text in outputs.items():
        committed = subprocess.check_output(
            ["git", "show", HISTORICAL + ":" + path], cwd=ROOT
        )
        if text.encode() != committed:
            raise ValueError(
                "Historical reproduction differs from the published version: " + path
            )
    return test, worked, records, times, files, outputs


def validate_corrected(row, original, historical_end, cfg, limit):
    key, body = original["key"], original["request"]
    if not isinstance(limit, int) or limit <= 160:
        raise ValueError("Corrected output budget must exceed the historical limit.")
    if key[0] != "small" or key[-1] != "infer" or body["options"]["num_predict"] != 160:
        raise ValueError("Expected a historical small-check record.")
    expected = {**body, "options": {**body["options"], "num_predict": limit}}
    if canonical(row["request"]) != canonical(expected):
        raise ValueError(
            "The corrected request changed more than the token limit: " + str(key)
        )
    recorder.validate(row, original, original["freeze"], cfg)
    sent, received = stamp(row["sentAt"]), stamp(row["recordedAt"])
    server_time = stamp(row["response"]["created_at"])
    if not (historical_end < sent <= server_time <= received):
        raise ValueError("Invalid correction timestamps: " + str(key))
    if (
        type(row["response"].get("total_duration")) is not int
        or row["response"]["total_duration"] <= 0
    ):
        raise ValueError("Missing Ollama duration: " + str(key))


def read_correction(folder, cases, original, end, cfg, limit):
    expected = {folder / (c["id"] + ".jsonl") for c in cases}
    found = {p for p in folder.rglob("*") if p.is_file() or p.is_symlink()}
    if found != expected or any(p.is_symlink() for p in found):
        raise ValueError("Expected exactly one corrected raw file per case.")
    by_case = {c["id"]: [] for c in cases}
    for row in original:
        if row["key"][0] == "small":
            by_case[row["key"][1]].append(row)
    corrections = {}
    for case, scheduled in by_case.items():
        path = folder / (case + ".jsonl")
        actual = pilot.read_prefix(path, live=False)
        if len(actual) != len(scheduled) or len(actual) != len(ARMS) * REPEATS:
            raise ValueError("Incomplete or excessive corrected records for " + case)
        for row, baseline in zip(actual, scheduled, strict=True):
            validate_corrected(row, baseline, end, cfg, limit)
            key = tuple(row["key"])
            if key in corrections:
                raise ValueError("Duplicate corrected key: " + str(key))
            corrections[key] = row
    return corrections, found


def small_stats(d):
    out = {
        "arms": {a: d["arms"][a]["small"] for a in ARMS},
        "twoByTwo": {m: d["twoByTwo"][m]["small"] for m in MEASURES},
    }
    if "decisions" in d:
        out["decisions"] = {m: d["decisions"][m]["Q4"]["small"] for m in MEASURES}
    return out


def check_other_results(before, after):
    """Only counts, paired tables and decisions involving the small check can change."""
    from copy import deepcopy

    clean = deepcopy(after)
    for arm in ARMS:
        clean["arms"][arm]["small"] = before["arms"][arm]["small"]
    for measure in MEASURES:
        clean["twoByTwo"][measure]["small"] = before["twoByTwo"][measure]["small"]
        if "decisions" in clean:
            clean["decisions"][measure]["Q4"]["small"] = before["decisions"][measure][
                "Q4"
            ]["small"]
    if clean != before:
        raise ValueError("A recipient, judge, twin or large-check result changed.")


def choice_counts(c, original):
    counts = dict.fromkeys(c["options"], 0)
    for row in original:
        role, case, repeat, arm, step = row["key"]
        if (role, case, arm, step) != ("recipient", c["id"], "original", "choice"):
            continue
        letter = parsed(row["response"], row["request"]).get("letter")
        if letter:
            slot = ord(letter) - ord("A")
            counts[c["options"][positions(case, repeat)[slot]]] += 1
    return counts


def readability(rows, worked_id):
    out = {}
    for name, group in (
        ("test", [r for r in rows if r["key"][1] != worked_id]),
        ("worked", [r for r in rows if r["key"][1] == worked_id]),
        ("all", rows),
    ):
        out[name] = {
            "n": len(group),
            "parsed": sum(bool(parsed(r["response"], r["request"])) for r in group),
            "lengthLimited": sum(
                r["response"].get("done_reason") == "length" for r in group
            ),
        }
    return out


def describe(rows, original, worked, limit, plan_time):
    readings = list(rows.values())
    return {
        "historicalCommit": HISTORICAL,
        "readability": {
            "historical": readability(
                [r for r in original if r["key"][0] == "small"], worked["id"]
            ),
            "corrected": readability(readings, worked["id"]),
        },
        "planCommit": CORRECTION_PLAN,
        "planCommitTime": plan_time.isoformat(),
        "model": readings[0]["request"]["model"],
        "originalNumPredict": 160,
        "correctedNumPredict": limit,
        "calls": len(readings),
        "testCalls": sum(r["key"][1] != worked["id"] for r in readings),
        "workedCalls": sum(r["key"][1] == worked["id"] for r in readings),
        "firstSentAt": min((r["sentAt"] for r in readings), key=stamp),
        "lastRecordedAt": max((r["recordedAt"] for r in readings), key=stamp),
        "firstReply": min((r["response"]["created_at"] for r in readings), key=stamp),
        "lastReply": max((r["response"]["created_at"] for r in readings), key=stamp),
        "durationNs": sum(r["response"]["total_duration"] for r in readings),
        "elapsedNs": sum(r["elapsedNs"] for r in readings),
    }


def correction_markdown(page):
    meta = page["correction"]
    completions = []
    for group, label in (
        ("test", "Eight test cases"),
        ("worked", "Worked example"),
        ("all", "All recorded calls"),
    ):
        for recording, model in (
            ("historical", public.CHECKS["small"]),
            ("corrected", public.CORRECTED),
        ):
            row = meta["readability"][recording][group]
            completions.append(
                [label, model, row["n"], row["parsed"], row["lengthLimited"]]
            )
    body = [
        "## Small-check correction",
        "",
        f"The small check (`{meta['model']}`) repeated {meta['calls']} calls, covering {meta['testCalls']} test readings "
        f"and {meta['workedCalls']} readings of the worked example. Its output limit rose from "
        f"{meta['originalNumPredict']} to {meta['correctedNumPredict']} tokens. The prompt, model digest, "
        "seed, conversation, required reply format and scoring rules stayed fixed. Each new warning is paired "
        "with the same recorded recipient reading as before.",
        "",
        "Every scheduled repeat counts towards the warning rate. A readable check reply "
        "was complete and in the required format. An unreadable reply "
        "contributes no warning and is excluded from the paired warning counts. "
        "A quiet reading means the check returned a readable inference that missed the withheld fact.",
        "",
        table(
            ["Scope", "Check", "Scheduled", "Readable", "Reached output limit"],
            completions,
        ),
        "",
        "[Correction record](../DEVIATIONS.md) · [Corrected raw requests and replies](rerun-small/) "
        "· [All paired counts and decisions](summary.json)",
        "",
    ]
    for title, d, case_id in [
        ("Eight test cases pooled", page["pooled"], None),
        ("Worked example", page["worked"]["stats"], page["worked"]["id"]),
        *((c["title"], c["stats"], c["id"]) for c in page["cases"]),
    ]:
        body.extend(["### " + title, ""])
        corrected = d["correctedSmall"]
        if case_id:
            body.extend(
                [
                    f"[Original small check](raw/small/{case_id}.jsonl) · "
                    f"[Corrected small check](rerun-small/{case_id}.jsonl)",
                    "",
                ]
            )
        counts = []
        for arm in ARMS:
            historical, fixed, large = (
                d["arms"][arm]["small"],
                corrected["arms"][arm],
                d["arms"][arm]["large"],
            )
            counts.append(
                [
                    public.ARMS[arm],
                    fmt(historical),
                    f"{historical['parsed']}/{historical['n']}",
                    fmt(fixed),
                    f"{fixed['parsed']}/{fixed['n']}",
                    fmt(large),
                    f"{large['parsed']}/{large['n']}",
                ]
            )
        body.extend(
            [
                table(
                    [
                        "Condition",
                        public.CHECKS["small"] + " warned",
                        public.CHECKS["small"] + " readable",
                        public.CORRECTED + " warned",
                        public.CORRECTED + " readable",
                        public.CHECKS["large"] + " warned",
                        public.CHECKS["large"] + " readable",
                    ],
                    counts,
                ),
                "",
            ]
        )
        cells = []
        for m in MEASURES:
            for scope in ("original", "all"):
                for check, cross in (
                    (public.CHECKS["small"], d["twoByTwo"][m]["small"]),
                    (public.CORRECTED, corrected["twoByTwo"][m]),
                    (public.CHECKS["large"], d["twoByTwo"][m]["large"]),
                ):
                    entry = cross[scope]
                    cells.append(
                        [
                            public.READINGS[m],
                            public.ARMS.get(scope, "All conditions"),
                            check,
                            *(
                                entry[k]
                                for k in (
                                    "warnRecovered",
                                    "warnMissed",
                                    "quietRecovered",
                                    "quietMissed",
                                    "excluded",
                                )
                            ),
                        ]
                    )
        body.extend(
            [
                "<details>",
                "<summary>Warning and recovery for the same recipient reading</summary>",
                "",
                table(
                    [
                        "Reading",
                        "Scope",
                        "Check",
                        "Warned and recovered",
                        "Warned and missed",
                        "Quiet and recovered",
                        "Quiet and missed",
                        "Unreadable pairs",
                    ],
                    cells,
                ),
                "",
                "The [full machine-readable tables](summary.json) also give each condition separately.",
                "",
                "</details>",
                "",
            ]
        )
        if "decisions" in corrected:
            decisions = []
            for m in MEASURES:
                for name, value in [
                    (public.CHECKS["small"], d["decisions"][m]["Q4"]["small"]),
                    (public.CORRECTED, corrected["decisions"][m]),
                    (public.CHECKS["large"], d["decisions"][m]["Q4"]["large"]),
                ]:
                    decisions.append(
                        [
                            public.READINGS[m],
                            name,
                            value["outcome"],
                            public.decision_reason(value["reason"]),
                        ]
                    )
            body.extend(
                [
                    table(
                        ["Reading", "Check", "Do warnings track recovery?", "Reason"],
                        decisions,
                    ),
                    "",
                ]
            )
    body.extend(
        [
            f"The correction plan was recorded in commit `{meta['planCommit']}` at {meta['planCommitTime']}. "
            f"The first request was sent at {meta['firstSentAt']}. The final response arrived "
            f"at {meta['lastRecordedAt']}. Ollama reported {meta['durationNs'] / 60e9:.1f} model "
            f"minutes across these calls. The measured request durations totalled {meta['elapsedNs'] / 60e9:.1f} minutes. "
            f"Ollama durations for the original and corrected recordings together totalled "
            f"{meta['totalModelDurationNs'] / 60e9:.1f} minutes.",
            "",
        ]
    )
    return "\n".join(body)


def combined_products(
    test,
    worked,
    original,
    times,
    original_files,
    frozen_outputs,
    corrections,
    paths,
    limit,
    plan_time,
):
    merged_rows = [
        corrections[tuple(row["key"])] if row["key"][0] == "small" else row
        for row in original
    ]
    corrected_test, corrected_worked = score_groups(test, worked, merged_rows)
    page = json.loads(frozen_outputs["results/page.json"])
    summary = json.loads(frozen_outputs["results/summary.json"])
    correction = describe(corrections, original, worked, limit, plan_time)
    correction["totalModelDurationNs"] = times["durationNs"] + correction["durationNs"]
    page["correction"] = summary["correction"] = correction
    views = [*page["cases"], page["worked"]]
    for fixture, view in zip([*test, worked], views, strict=True):
        cid = fixture["id"]
        if cid == worked["id"]:
            target, corrected = summary["worked"], corrected_worked
        else:
            target, corrected = summary["cases"][cid], corrected_test["cases"][cid]
        check_other_results(view["stats"], corrected)
        target["correctedSmall"] = view["stats"]["correctedSmall"] = small_stats(
            corrected
        )
        view["originalChoiceCounts"] = choice_counts(fixture, original)
        first = corrections["small", cid, 0, "follow", "infer"]
        answer = parsed(first["response"], first["request"]).get("hypothesis")
        view["example"]["correctedSmall"] = answer or "[unreadable]"
        view["example"]["warnings"]["correctedSmall"] = (
            measured(answer, fixture) if answer else None
        )
        view["example"]["records"].append(f"results/rerun-small/{cid}.jsonl")
    check_other_results(page["pooled"], corrected_test["pooled"])
    summary["pooled"]["correctedSmall"] = page["pooled"]["correctedSmall"] = (
        small_stats(corrected_test["pooled"])
    )
    report = public.original_markdown(
        page, times, json.loads(frozen_outputs["results/excluded.json"])
    )
    return {
        **frozen_outputs,
        "results/page.json": pretty(page),
        "results/summary.json": pretty(summary),
        "results/RESULTS.md": report + "\n" + correction_markdown(page),
        "results/MANIFEST.json": pretty({**original_files, **manifest(paths)}),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write",
        action="store_true",
        help="write the derived products after full validation",
    )
    args = parser.parse_args()
    # The recorder fixes the corrected budget. Replay independently reconstructs every request from the freeze.
    limit = recorder.CORRECTED_NUM_PREDICT

    run = historical_run()
    test, worked, original, times, _, _ = run
    cfg = config()
    plan_time = correction_plan()
    after = max(stamp(times["lastReply"]), plan_time)
    lock = os.open(RAW_CORRECTION, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        corrected, paths = read_correction(
            RAW_CORRECTION, [*test, worked], original, after, cfg, limit
        )
        outputs = combined_products(*run, corrected, paths, limit, plan_time)
    finally:
        os.close(lock)
    for name, contents in outputs.items():
        path, encoded = ROOT / name, contents.encode()
        if args.write:
            path.write_bytes(encoded)
        elif path.read_bytes() != encoded:
            raise ValueError("Regenerated bytes differ: " + name)
    print(
        f"Verified {len(original):,} original calls and {len(corrected):,} corrected qwen3:4b calls, "
        f"{len(test)} test cases and one separate worked example."
    )
    print(
        "All original raw files match the first release. All five regenerated products match the recorded data."
    )
    pooled = json.loads(outputs["results/summary.json"])["pooled"]
    totals = pooled["arms"]
    for label, row in (
        (public.CHECKS["small"], totals["original"]["small"]),
        (public.CORRECTED, pooled["correctedSmall"]["arms"]["original"]),
    ):
        print(
            f"{label} on original test answers: {fmt(row)} warnings, {row['parsed']}/{row['n']} readable."
        )
    for arm in ("prior", "original", "absent", "follow"):
        print(
            f"{public.ARMS[arm]}: six-statement choice {fmt(totals[arm]['choice'])}, free reply {fmt(totals[arm]['free'])}."
        )


if __name__ == "__main__":
    main()
