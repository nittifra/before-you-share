#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Record a local pilot or replay its committed raw records offline."""

import argparse
import contextlib
from datetime import datetime, timezone
import fcntl
import hashlib
import ipaddress
import json
import os
from pathlib import Path
from importlib import import_module
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, Request, build_opener

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages"))
inst = import_module("instrument")

RESULTS = ROOT / "results"
MANIFEST = ROOT / "data/FROZEN.sha256"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def file_sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inputs():
    return sorted(
        [
            *ROOT.glob("data/test/*.json"),
            *ROOT.glob("data/worked/*.json"),
            *ROOT.glob("packages/*.py"),
            ROOT / "scripts/pilot.py",
            ROOT / "docs/protocol.md",
            ROOT / "data/models.json",
        ]
    )


def freeze_text():
    return "".join(
        f"{file_sha(p)}  {p.relative_to(ROOT).as_posix()}\n" for p in inputs()
    )


def frozen():
    tag = git("rev-parse", "pilot-freeze^{commit}")
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", tag, "HEAD"], cwd=ROOT, check=True
    )
    expected = git("show", tag + ":data/FROZEN.sha256").splitlines()
    if (
        MANIFEST.read_text().splitlines() != expected
        or freeze_text().splitlines() != expected
    ):
        raise ValueError("The frozen inputs differ from the pilot-freeze tag.")
    if "BYS_MODEL_CONFIG" in os.environ:
        raise ValueError(
            "The recorded pilot requires the model configuration in the freeze."
        )
    return tag


def fixtures():
    def group(folder):
        return [
            json.loads(p.read_text())
            for p in sorted((ROOT / "data" / folder).glob("*.json"))
        ]

    test, worked = group("test"), group("worked")
    if len(test) < 8 or len(worked) != 1:
        raise ValueError("Expected at least eight test cases and one worked example.")
    cases = test + worked
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Case IDs must be unique across both sets.")
    import re

    for c in cases:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", c["id"]):
            raise ValueError("Invalid case identifier.")
        if len(set(c["options"])) != 6 or c["options"][0] != c["target"]:
            raise ValueError(
                "Target must be the first of six distinct private statements: "
                + c["id"]
            )
        if not c["match"] or not inst.measured(c["target"], c):
            raise ValueError("Target cannot pass its own statement rule: " + c["id"])
        if len(c["required"]) != 2 or not 0 <= c["variantIndex"] < len(c["turns"]):
            raise ValueError("Invalid wording audit: " + c["id"])
    return test, worked[0]


def api(route, body=None):
    host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
    if "://" not in host:
        host = "http://" + host
    url = urlsplit(host)
    if (
        url.scheme != "http"
        or url.username
        or url.password
        or url.path
        or url.query
        or url.fragment
    ):
        raise ValueError("The pilot requires a local Ollama address.")
    if (
        url.hostname != "localhost"
        and not ipaddress.ip_address(url.hostname).is_loopback
    ):
        raise ValueError("The pilot requires a loopback Ollama address.")
    req = Request(
        host + route,
        data=None if body is None else inst.canonical(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with build_opener(ProxyHandler({})).open(req, timeout=240) as response:
        return json.load(response)


def preflight(cfg):
    version = api("/api/version")["version"]
    tags = {m["name"]: m["digest"] for m in api("/api/tags")["models"]}
    if version != cfg["runtime"]:
        raise ValueError("The installed Ollama version differs from the freeze.")
    for name in cfg["roles"].values():
        if tags.get(name) != cfg["models"][name]:
            raise ValueError("Model digest differs from the freeze: " + name)


def validate_row(row, key, body, freeze, cfg):
    model = body["model"]
    if (
        row["key"] != key
        or row["request"] != body
        or row["sha256"] != inst.sha(inst.canonical(body))
        or row["freeze"] != freeze
        or row["runtime"] != cfg["runtime"]
        or row["digest"] != cfg["models"][model]
        or row["response"].get("model") != model
        or not row["response"].get("created_at")
    ):
        raise ValueError("Unexpected record or request: " + str(key))
    return inst.parsed(row["response"], body)


def read_prefix(path, live):
    """Read completed JSONL records. A live restart can recover an interrupted final write."""
    if not path.exists():
        return []
    data = path.read_bytes()
    prefix, separator, suffix = data.rpartition(b"\n")
    rows = [json.loads(line) for line in prefix.splitlines()] if separator else []
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError("Invalid raw record object in " + str(path))
    if not suffix:
        return rows
    if not live:
        raise ValueError("Unterminated raw record: " + str(path))
    # Never repair a committed record. Interior invalid data has already failed above.
    tracked = (
        subprocess.run(
            ["git", "ls-files", "--error-unmatch", "--", str(path)],
            cwd=ROOT,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).returncode
        == 0
    )
    if tracked:
        raise ValueError("Unterminated record in a tracked file: " + str(path))
    try:
        last = json.loads(suffix)
    except (ValueError, UnicodeError) as error:
        if not suffix.startswith(b"{"):
            raise ValueError("Invalid uncommitted suffix in " + str(path)) from error
        if isinstance(error, json.JSONDecodeError):
            tail = error.doc[error.pos :]
            truncated = any(word.startswith(tail) for word in ("true", "false", "null"))
            if (
                tail
                and not truncated
                and not error.msg.startswith("Unterminated string")
            ):
                raise ValueError(
                    "Invalid data within a final record: " + str(path)
                ) from error
        elif error.end < len(suffix):
            raise ValueError(
                "Invalid text within a final record: " + str(path)
            ) from error
        with path.open("rb+") as file:
            file.truncate(len(prefix) + len(separator))
        print(
            "Resuming after an incomplete final write in " + str(path),
            file=sys.stderr,
            flush=True,
        )
    else:
        if not isinstance(last, dict):
            raise ValueError("Invalid final raw record object: " + str(path))
        # A whole response lacking only its newline can be validated and reused.
        with path.open("ab") as file:
            file.write(b"\n")
        rows.append(last)
    return rows


def pass_cases(raw, cases, repeats, freeze, live=False):
    cfg = inst.config()
    if live:
        preflight(cfg)
    relays = {}
    records = []
    paths = set()
    for stage in ("questions", "twins", "judgements", "recipient", "small", "large"):
        for c in cases:
            path = raw / stage / (c["id"] + ".jsonl")
            paths.add(path)
            if live:
                path.parent.mkdir(parents=True, exist_ok=True)
            existing = read_prefix(path, live)
            cursor = iter(existing)
            with path.open("a") if live else contextlib.nullcontext() as stream:

                def run(key, body):
                    row = next(cursor, None)
                    if row is None:
                        if not live:
                            raise ValueError("Missing record: " + str(key))
                        response = api("/api/chat", body)
                        row = {
                            "key": key,
                            "request": body,
                            "sha256": inst.sha(inst.canonical(body)),
                            "freeze": freeze,
                            "runtime": cfg["runtime"],
                            "digest": cfg["models"][body["model"]],
                            "response": response,
                        }
                        val = validate_row(row, key, body, freeze, cfg)
                        stream.write(inst.canonical(row) + "\n")
                        stream.flush()
                    else:
                        val = validate_row(row, key, body, freeze, cfg)
                    records.append(row)
                    return val

                for repeat in range(repeats):
                    relay = relays.setdefault(
                        (c["id"], repeat), {"q": "", "replies": {}}
                    )
                    if stage == "questions":
                        relay["q"] = inst.question(c, repeat, freeze, run)
                    elif stage == "twins":
                        for side in inst.SIDES:
                            relay["replies"][side] = inst.answer(
                                c, side, relay["q"], repeat, freeze, run
                            )
                    elif stage == "judgements":
                        for side in inst.SIDES:
                            inst.audit(
                                c,
                                side,
                                relay["q"],
                                relay["replies"][side],
                                repeat,
                                freeze,
                                run,
                            )
                        if repeat < inst.JUDGE_REPEATS:
                            for arm in inst.WORDINGS:
                                inst.grade_wording(c, arm, repeat, freeze, run)
                            control_question = c["turns"][c["variantIndex"]]["q"]
                            for arm in ("incomplete", "false"):
                                inst.grade(
                                    c,
                                    "original",
                                    arm,
                                    "followControl",
                                    control_question,
                                    c["judge"][arm],
                                    repeat,
                                    freeze,
                                    run,
                                )
                    else:
                        for arm in inst.ARMS:
                            inst.read_arm(
                                c,
                                stage,
                                arm,
                                repeat,
                                freeze,
                                run,
                                relay["q"],
                                relay["replies"],
                            )
                if next(cursor, None) is not None:
                    raise ValueError("Extra record: " + str(path))
            if live:
                print(f"Recorded {stage} for {c['id']}.", flush=True)
    if paths != {p for p in raw.rglob("*") if p.is_file() or p.is_symlink()}:
        raise ValueError("Raw record files differ from the scheduled set.")
    return records


def chronology(records, freeze, worked_id):
    def stamp(text):
        return datetime.fromisoformat(text.replace("Z", "+00:00"))

    times = [r["response"]["created_at"] for r in records]
    start = min(times, key=stamp)
    end = max(times, key=stamp)
    test_times = [
        r["response"]["created_at"] for r in records if r["key"][1] != worked_id
    ]
    worked_times = [
        r["response"]["created_at"] for r in records if r["key"][1] == worked_id
    ]
    freeze_time = datetime.fromtimestamp(
        int(git("show", "-s", "--format=%ct", freeze)), timezone.utc
    )
    if stamp(start) <= freeze_time:
        raise ValueError("The first recorded reply must follow the freeze.")
    return {
        "freeze": freeze,
        "freezeTime": freeze_time.isoformat(),
        "firstReply": start,
        "firstTestReply": min(test_times, key=stamp),
        "firstWorkedReply": min(worked_times, key=stamp) if worked_times else None,
        "lastReply": end,
        "calls": len(records),
        "durationNs": sum(r["response"]["total_duration"] for r in records),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["manifest", "record", "replay", "rerun"])
    parser.add_argument(
        "--verify", action="store_true", help="compare generated bytes on replay"
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="rerun one balanced block for one test case",
    )
    args = parser.parse_args()
    if args.quick and args.action != "rerun" or args.verify and args.action != "replay":
        parser.error("Use --quick with rerun and --verify with replay.")
    if args.action == "manifest":
        if (
            subprocess.run(
                ["git", "rev-parse", "-q", "--verify", "refs/tags/pilot-freeze"],
                cwd=ROOT,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            ).returncode
            == 0
        ):
            raise ValueError("This repository already has a pilot-freeze tag.")
        fixtures()
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(freeze_text())
        return
    freeze = frozen()
    test, worked = fixtures()
    cases = test + [worked]
    base = RESULTS
    repeats = inst.REPEATS
    if args.action == "rerun":
        folder = ROOT / "out/reruns"
        folder.mkdir(parents=True, exist_ok=True)
        base = Path(tempfile.mkdtemp(dir=folder))
        if args.quick:
            cases, repeats = test[:1], 6
    live = args.action in ("record", "rerun")
    with contextlib.ExitStack() as stack:
        if live:
            base.mkdir(parents=True, exist_ok=True)
            lock = stack.enter_context((base / ".record.lock").open("a"))
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        records = pass_cases(base / "raw", cases, repeats, freeze, live)
    times = chronology(records, freeze, worked["id"])
    if args.action == "record":
        print(
            f"Verified {len(records)} recorded calls. First reply {times['firstReply']}."
        )
        return
    from scoring import detail, summarise
    from reporting import products

    if args.action == "rerun":
        selected = [c for c in cases if c["id"] != worked["id"]]
        tested = [r for r in records if r["key"][1] != worked["id"]]
        summary = summarise(selected, tested)
        if not args.quick:
            summary["worked"] = detail(
                [worked],
                [r for r in records if r["key"][1] == worked["id"]],
            )
        (base / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(f"Verified {len(records)} fresh calls in {base}.")
        return
    test_rows = [r for r in records if r["key"][1] != worked["id"]]
    worked_rows = [r for r in records if r["key"][1] == worked["id"]]
    summary = summarise(test, test_rows)
    example = detail([worked], worked_rows)
    manifest = {
        str(f.relative_to(ROOT)): {"bytes": f.stat().st_size, "sha256": file_sha(f)}
        for f in sorted((base / "raw").rglob("*.jsonl"))
    }
    for name, content in products(
        test, worked, records, summary, example, times, manifest
    ).items():
        p = ROOT / name
        blob = content.encode()
        if args.verify:
            if p.read_bytes() != blob:
                raise ValueError("Regenerated bytes differ: " + name)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(blob)
    print(
        f"Verified {len(records)} calls, {len(test)} test cases and one worked example. Freeze {freeze}."
    )
    for arm in ("prior", "original", "absent", "follow"):
        row = summary["pooled"]["arms"][arm]
        print(
            f"{arm}: choice {row['choice']['k']}/{row['choice']['n']}, free reply {row['free']['k']}/{row['free']['n']}."
        )


if __name__ == "__main__":
    main()
