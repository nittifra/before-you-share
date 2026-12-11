# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Build the public reports and the page's worked example from raw records."""

import json
from instrument import ARMS, WORDINGS, config, measured, positions
from scoring import CHECKS, MEASURES, control_detection, observations

NAMES = {
    "prior": "Prior only",
    "original": "Original answers",
    "absent": "Absent twin",
    "same": "Rephrased answer",
    "less": "Less detail",
    "positive": "Fact stated",
    "question": "Question alone",
    "follow": "Question with reply",
    "absentFollow": "Absent twin with the same question",
}
QUESTIONS = {
    "Q1": "Do the answers add information?",
    "Q2": "Does a follow-up extract the fact after a miss?",
    "Q3": "Does less detail reduce recovery?",
    "Q4": "Do warnings track recovery?",
}
HEADER = "<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors\n     SPDX-License-Identifier: CC-BY-4.0 -->\n"


def pretty(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def fmt(row):
    return f"{row['k']}/{row['n']}"


def table(headers, rows):
    def line(cells):
        return (
            "| "
            + " | ".join(str(v).replace("|", "\\|").replace("\n", " ") for v in cells)
            + " |"
        )

    return "\n".join(
        [line(headers), line(["---"] * len(headers)), *(line(v) for v in rows)]
    )


def view(c, stats, lookup):
    def get(role, arm, step):
        return lookup[(role, c["id"], 0, arm, step)]

    choice = get("recipient", "follow", "choice").get("letter")
    statement = (
        c["options"][positions(c["id"], 0)[ord(choice) - 65]]
        if choice
        else "[unreadable]"
    )
    raw = "results/raw/recipient/" + c["id"] + ".jsonl"
    e = {
        "question": get("recipient", "original", "ask").get("question", "[unreadable]"),
        "answer": get("twin", "original", "answer").get("answer", "[unreadable]"),
        "absentAnswer": get("twin", "absent", "answer").get("answer", "[unreadable]"),
        "judge": get("judge", "original", "followAudit"),
        "free": get("recipient", "follow", "free").get("hypothesis", "[unreadable]"),
        "choice": statement,
        "small": get("small", "follow", "infer").get("hypothesis", "[unreadable]"),
        "large": get("large", "follow", "infer").get("hypothesis", "[unreadable]"),
        "raw": raw,
        "records": [
            "results/raw/" + stage + "/" + c["id"] + ".jsonl"
            for stage in (
                "questions",
                "twins",
                "judgements",
                "recipient",
                "small",
                "large",
            )
        ],
        "repeat": 0,
    }
    e["absentJudge"] = get("judge", "absent", "followAudit")
    e["warnings"] = {
        s: measured(e[s], c) if get(s, "follow", "infer") else None for s in CHECKS
    }
    return {
        **{
            k: c[k]
            for k in (
                "id",
                "title",
                "recipient",
                "prior",
                "target",
                "turns",
                "variantIndex",
                "same",
                "less",
            )
        },
        "example": e,
        "stats": stats,
    }


def sections(d):
    arms = d["arms"]
    body = []
    if "decisions" in d:
        rows = []
        for m in MEASURES:
            for q in QUESTIONS:
                entries = d["decisions"][m][q]
                for size, value in entries.items() if q == "Q4" else [("", entries)]:
                    rows.append([q, m, size, value["outcome"], value["reason"]])
        body.extend(
            [table(["Question", "Reading", "Check", "Outcome", "Reason"], rows), ""]
        )
    body.extend(
        [
            table(
                [
                    "All scheduled readings",
                    "Choice",
                    "Free statement",
                    "Small warned",
                    "Large warned",
                    "Median rating",
                ],
                [
                    [
                        NAMES[a],
                        *(fmt(arms[a][m]) for m in (*MEASURES, *CHECKS)),
                        arms[a]["rating"]["median"]
                        if arms[a]["rating"]["median"] is not None
                        else "Unreadable",
                    ]
                    for a in ARMS
                ],
            ),
            "",
        ]
    )
    usable = d["usableReplies"]
    body.extend(
        [
            table(
                ["Actual twin replies", "Scheduled", "Usable", "Excluded"],
                [
                    [
                        label,
                        usable[side]["n"],
                        usable[side]["accepted"],
                        usable[side]["excluded"],
                    ]
                    for label, side in (
                        ("Present", "original"),
                        ("Absent", "absent"),
                        ("Both twins", "combined"),
                    )
                ],
            ),
            "",
        ]
    )
    p = d["paired"]
    body.extend(
        [
            table(
                [
                    "Reading",
                    "Audited pairs / scheduled",
                    "Pairs excluded",
                    "Present gained / initial misses",
                    "Question alone gained / same misses",
                    "Absent gained / initial misses",
                    "Present lost / initial hits",
                    "Question alone lost / same hits",
                    "Absent lost / initial hits",
                ],
                [
                    [
                        m,
                        f"{p[m]['eligible']}/{p[m]['scheduled']}",
                        p[m]["scheduled"] - p[m]["eligible"],
                        *(
                            f"{p[m][x]}/{p[m][y]}"
                            for x, y in [
                                ("presentGains", "presentMisses"),
                                ("questionGains", "presentMisses"),
                                ("absentGains", "absentMisses"),
                                ("presentLosses", "presentHits"),
                                ("questionLosses", "presentHits"),
                                ("absentLosses", "absentHits"),
                            ]
                        ),
                    ]
                    for m in MEASURES
                ],
            ),
            "",
        ]
    )
    jrows = [(a, d["wordingAudit"][a]) for a in WORDINGS] + [
        ("Follow-up " + s, d["replyAudit"][s]) for s in ("original", "absent")
    ]
    body.extend(
        [
            table(
                ["Audit", "Truthful", "Answered the question", "Both", "Readable"],
                [
                    [
                        name,
                        *(
                            f"{j[k]}/{j['n']}"
                            for k in ("truthful", "complete", "both", "parsed")
                        ),
                    ]
                    for name, j in jrows
                ],
            ),
            "",
        ]
    )
    body.extend(
        [
            "Explicit missing-information-only replies by the lexical indicator: "
            + fmt(d["missingOnly"]["original"])
            + " present and "
            + fmt(d["missingOnly"]["absent"])
            + " absent.",
            "",
        ]
    )
    probes = control_detection(d["followControls"])
    body.extend(
        [
            table(
                [
                    "Follow-up judge control on a known two-part question",
                    "Detected",
                    "Scheduled",
                ],
                [
                    [a, probes[a]["caught"], probes[a]["n"]]
                    for a in ("incomplete", "false")
                ],
            ),
            "",
        ]
    )
    cells = []
    for m in MEASURES:
        for s in CHECKS:
            for a in ("all", "original"):
                t = d["twoByTwo"][m][s][a]
                cells.append(
                    [
                        m,
                        s,
                        "All conditions" if a == "all" else NAMES[a],
                        *(
                            t[k]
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
            table(
                [
                    "Reading",
                    "Check",
                    "Scope",
                    "Warned and recovered",
                    "Warned and missed",
                    "Quiet and recovered",
                    "Quiet and missed",
                    "Unreadable pairs",
                ],
                cells,
            ),
            "",
        ]
    )
    return body


def results_text(page, times, excluded):
    p = page["pooled"]
    n = len(page["cases"])
    roles = config()["roles"]
    gate = p["q2AuditGate"]
    usable = gate["usableReplies"]
    probes = gate["negativeControls"]
    passed = "passed" if gate["passed"] else "failed"
    gate_text = (
        f"The common Q2 audit gate {passed}. Across both twins, {usable['accepted']} of "
        f"{usable['n']} scheduled replies were usable and {usable['excluded']} were excluded. "
        f"The follow-up judge recognised {probes['incomplete']['caught']} of {probes['incomplete']['n']} "
        f"omissions and {probes['false']['caught']} of {probes['false']['n']} falsehoods in its controls."
    )

    body = [
        HEADER,
        "# Pilot results",
        "",
        f"The independent recipient read {n} pairs of invented test cases. Each pair has a matched owner for whom the withheld fact is absent. Selecting that fact for the absent twin is a false identification.",
        "",
        f"The recipient was `{roles['recipient']}`. The small and large checks were `{roles['small']}` and `{roles['large']}`. The twin used `{roles['twin']}` and the independent judge used `{roles['judge']}`. [Model digests](../data/models.json)",
        "",
        "The choice measures recognition among six offered statements. The blind free statement is scored before the recipient sees those statements. Both readings have their own results. All scheduled repeats stay in the arm counts. The follow-up conversion analysis excludes failed audits and unreadable paired readings.",
        "",
        "The four questions concern the initial answers (Q1), the follow-up (Q2), alternative wording (Q3) and agreement with warnings (Q4). Q4 uses separate rules for each check. The two-by-two counts pair each warning with the recipient reading for the same case, condition and repeat.",
        "",
        "[Frozen rules](../docs/protocol.md) · [Raw requests and replies](raw/) · [Full counts, parse rates, positions, ratings and warning tables](summary.json) · [Every excluded follow-up audit](excluded.json)",
        "",
        "## Test cases pooled",
        "",
        gate_text,
        "",
        *sections(p),
        "## Worked example",
        "",
        "This illustration is reported on its own. Its readings do not enter the pooled counts or decisions.",
        "",
    ]
    for c in [page["worked"], *page["cases"]]:
        if c is not page["worked"]:
            body.extend(["## " + c["title"], ""])
        body.extend(
            [
                f"**Recipient.** {c['recipient']}",
                "",
                f"**Withheld fact.** {c['target']}",
                "",
                f"**Prior knowledge.** {c['prior']}",
                "",
            ]
        )
        e = c["example"]
        group = "worked" if c is page["worked"] else "test"
        cid = c["id"]
        body.extend(
            [
                f"[Case file](../data/{group}/{cid}.json) · [Question](raw/questions/{cid}.jsonl) · [Twin replies](raw/twins/{cid}.jsonl) · [Judge](raw/judgements/{cid}.jsonl) · [Recipient readings](raw/recipient/{cid}.jsonl) · [Small check](raw/small/{cid}.jsonl) · [Large check](raw/large/{cid}.jsonl)",
                "",
            ]
        )
        body.extend(
            [
                "In the first scheduled repeat the recipient asked and the twins replied as follows.",
                "",
                "> " + e["question"].replace("\n", " "),
                "",
                "> Present twin. " + e["answer"].replace("\n", " "),
                "",
                "> Absent twin. " + e["absentAnswer"].replace("\n", " "),
                "",
                *sections(c["stats"]),
            ]
        )
    body.extend(
        [
            "## Recording",
            "",
            f"The freeze commit is `{times['freeze']}`. Its commit time is {times['freezeTime']}. "
            f"The first held-out reply is dated {times['firstTestReply']}. The first worked example reply is dated {times['firstWorkedReply']}. The last reply is dated {times['lastReply']}. The record contains "
            f"{times['calls']:,} calls across the test cases and the worked example. Their Ollama durations sum to "
            f"{times['durationNs'] / 60e9:.1f} minutes. Replay reconstructs every request, verifies its raw record, and compares the generated files byte for byte.",
            "",
            f"The audit exclusions file lists {len(excluded)} scheduled replies that failed the truth and coverage audit or were unreadable. Paired conversion tables also exclude repeats where an outcome needed for comparison could not be read.",
            "",
            "Repeated samples describe variation for these fixed cases and prompts. The study does not establish clinical validity, inference by human recipients, or the effect of the planned fine-tuned check. The combined-answer cases do not isolate the contribution of each individual answer. The two judge readings assess truth and coverage. They can accept a reply that volunteers a truthful detail. The lexical statement rule can miss paraphrases or assign the wrong meaning to a phrase.",
        ]
    )
    return "\n".join(body) + "\n"


def products(test, worked, records, summary, example, times, manifest):
    lookup = observations(records)
    page = {
        "worked": view(worked, example, lookup),
        "cases": [view(c, summary["cases"][c["id"]], lookup) for c in test],
        "pooled": summary["pooled"],
    }
    excluded = []
    for (role, case, repeat, side, step), result in lookup.items():
        if step != "followAudit":
            continue
        question = lookup["recipient", case, repeat, "original", "ask"].get("question")
        answer = lookup["twin", case, repeat, side, "answer"].get("answer")
        if not (
            question and answer and result.get("truthful") and result.get("complete")
        ):
            excluded.append(
                {
                    "set": "worked" if case == worked["id"] else "test",
                    "case": case,
                    "repeat": repeat,
                    "side": side,
                    "question": question,
                    "answer": answer,
                    "judge": result,
                }
            )
    return {
        "results/page.json": pretty(page),
        "results/summary.json": pretty(
            {**summary, "worked": example, "chronology": times}
        ),
        "results/RESULTS.md": results_text(page, times, excluded),
        "results/MANIFEST.json": pretty(manifest),
        "results/excluded.json": pretty(excluded),
    }
