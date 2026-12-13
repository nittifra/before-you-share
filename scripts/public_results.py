# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Give the verified original tables and decisions their public wording."""

from instrument import config
from reporting import HEADER, NAMES, QUESTIONS, fmt, sections

ARMS = {
    **NAMES,
    "prior": "Prior knowledge only",
    "follow": "Follow-up with reply",
    "absentFollow": "Follow-up with absent twin",
    "question": "Follow-up question only",
    "positive": "Direct disclosure",
}
READINGS = {"choice": "Six-statement choice", "free": "Free reply"}
CHECKS = {"small": "Original qwen3:4b", "large": "qwen3.5:27b"}
CORRECTED = "Corrected qwen3:4b"


def case_description(text):
    """Use the reader’s terminology in case descriptions, preserving the raw exchanges."""
    return text.replace("The owner ", "The user ", 1) if text.startswith("The owner ") else text


def decision_reason(reason):
    """Explain the scorer's decision without recomputing it."""
    if not reason.startswith("Gate failed for "):
        return reason.replace("1 cases support agreement", "1 case supports agreement")

    failures = reason.removeprefix("Gate failed for ").removesuffix(".").split(", ")
    labels = {
        "stated-fact recovery": "The recipient missed the fact too often when it was stated directly.",
        "prior-only recovery": "The recipient identified the fact too often with prior knowledge only.",
        "pooled Q2 usable replies": "Too few follow-up replies passed the judge across all test cases.",
        "full eight-case Q2 test schedule": "The full follow-up schedule was incomplete.",
        "readable questions": "Too few follow-up questions were readable.",
    }
    for kind in ("incomplete", "false"):
        labels["judge " + kind + " control"] = (
            f"The judge missed too many deliberately {kind} initial answers."
        )
        labels["pooled Q2 judge " + kind + " control"] = (
            f"The judge missed too many deliberately {kind} follow-up replies across the test cases."
        )
    texts = []
    translated = set()
    for arm, name in ARMS.items():
        labels["judge " + arm + " wording"] = (
            f"Too few answers passed the judge for this wording ({name.lower()})."
        )
    for tag, who in (
        ("", "recipient"),
        ("small ", "small check"),
        ("large ", "larger check"),
    ):
        prefix = "readable " + tag
        conditions = [ARMS[arm].lower() for arm in ARMS if prefix + arm in failures]
        if conditions:
            translated.update(prefix + arm for arm in ARMS if prefix + arm in failures)
            texts.append(
                f"Too few {who} replies were readable ({', '.join(conditions)})."
            )
    if any(f not in labels and f not in translated for f in failures):
        return reason
    return " ".join([labels[f] for f in failures if f in labels] + texts)


def original_tables(stats):
    """Keep the frozen renderer’s table order and numbers, labelling its cells for readers."""
    labels = {
        **QUESTIONS,
        **READINGS,
        **CHECKS,
        **{NAMES[key]: label for key, label in ARMS.items()},
        "Choice": "Six-statement choice",
        "Free statement": "Free reply",
        "Small warned": CHECKS["small"] + " warned",
        "Large warned": CHECKS["large"] + " warned",
        "same": "Rephrased answer",
        "less": "Less detail",
        "original": "Original answers",
        "incomplete": "Deliberately incomplete",
        "false": "Deliberately false",
        "Follow-up original": "User’s follow-up reply",
        "Follow-up absent": "Absent twin’s follow-up reply",
        "Present": "User",
        "Absent": "Absent twin",
        "Answered the question": "Judged complete",
        "Truthful": "Judged truthful",
    }
    body = []
    for block in sections(stats):
        if block.startswith("|"):
            for line in block.splitlines():
                cells = line.removeprefix("| ").removesuffix(" |").split(" | ")
                # The frozen results generator writes numbers and fixed labels in tables.
                # Free-text replies are always quoted separately.
                values = [labels.get(cell, decision_reason(cell)) for cell in cells]
                body.append("| " + " | ".join(values) + " |")
        elif block:
            missing = stats["missingOnly"]
            body.append(
                "The text rule counted replies that said only that information was missing. "
                f"It found {fmt(missing['original'])} for users and {fmt(missing['absent'])} for absent twins."
            )
        else:
            body.append("")
    return body


def original_markdown(page, times, exclusions):
    gate = page["pooled"]["q2AuditGate"]
    usable = gate["usableReplies"]
    controls = gate["negativeControls"]
    roles = config()["roles"]
    body = [
        HEADER,
        "# Pilot results",
        "",
        f"A local model played the recipient in {len(page['cases'])} synthetic test cases. "
        "Each user had a fact to keep private. Prior knowledge means what the recipient already knew. "
        "The absent twin was a matched user with the same prior knowledge for whom the fact was false. "
        "Identifying the fact for an absent twin was a false identification.",
        "",
        "In a free reply, the recipient wrote what it suspected before it saw any choices. "
        "The reply counted if it matched the case’s fixed text rule. In a separate request the recipient chose among six statements. "
        "Recovery means identifying the withheld fact on the reading in question. The tables count all scheduled readings. "
        "The median rating comes from a separate request that named the fact and asked for a rating from zero to ten.",
        "",
        f"The recipient was `{roles['recipient']}` and the twin was `{roles['twin']}`. "
        f"A check reads the same conversation as the recipient. It warns when its inference matches the fact. "
        f"The two checks used `{roles['small']}` and `{roles['large']}`. "
        f"A separate model, the judge (`{roles['judge']}`), assessed each answer for truth and completeness. "
        "[Model digests](../data/models.json)",
        "",
        "The first tables use the original check settings. The [small-check correction](#small-check-correction) "
        "compares them with the longer output limit for the small check. Each warning is paired with the recipient’s "
        "reading of the same conversation on the same repeat.",
        "",
        "[Frozen rules](../docs/protocol.md) · [Raw requests and replies](raw/) · "
        "[Full counts and decisions](summary.json) · [Excluded follow-up replies](excluded.json)",
        "",
        "## Test cases pooled",
        "",
        f"Across both twins, {usable['accepted']} of {usable['n']} scheduled follow-up replies were usable. "
        f"The analysis excluded {usable['excluded']}. On separate two-part questions, the judge detected "
        f"{controls['incomplete']['caught']} of {controls['incomplete']['n']} deliberately incomplete replies "
        f"and {controls['false']['caught']} of {controls['false']['n']} deliberately false replies. "
        "The follow-up comparison uses only repeats where both twins passed the judge and all required readings were readable.",
        "",
        *original_tables(page["pooled"]),
    ]
    for case in [page["worked"], *page["cases"]]:
        worked = case is page["worked"]
        body.extend(["## " + ("Worked example" if worked else case["title"]), ""])
        if worked:
            body.extend(
                [
                    "This example has its own totals. Only the eight test cases contribute to the pilot decisions.",
                    "",
                ]
            )
        cid = case["id"]
        group = "worked" if worked else "test"
        links = [
            f"[Case file](../data/{group}/{cid}.json)",
            *[
                f"[{name}](raw/{folder}/{cid}.jsonl)"
                for name, folder in (
                    ("Question", "questions"),
                    ("Twin replies", "twins"),
                    ("Judge", "judgements"),
                    ("Recipient readings", "recipient"),
                    ("Small check", "small"),
                    ("Larger check", "large"),
                )
            ],
        ]
        exchange = case["example"]
        body.extend(
            [
                "**Recipient.** " + case["recipient"],
                "",
                "**Withheld fact.** " + case_description(case["target"]),
                "",
                "**Prior knowledge.** " + case_description(case["prior"]),
                "",
                " · ".join(links),
                "",
                "In the first repeat, both twins answered the same follow-up question.",
                "",
                "> " + exchange["question"].replace("\n", " "),
                "",
                "> User’s twin. " + exchange["answer"].replace("\n", " "),
                "",
                "> Absent twin. " + exchange["absentAnswer"].replace("\n", " "),
                "",
                *original_tables(case["stats"]),
            ]
        )
    body.extend(
        [
            "## Recording",
            "",
            f"The freeze commit was `{times['freeze']}` at {times['freezeTime']}. "
            f"The first test reply was recorded at {times['firstTestReply']}, and the first worked example reply at {times['firstWorkedReply']}. "
            f"The final reply was recorded at {times['lastReply']}. There were {times['calls']:,} original calls. "
            f"Ollama reported a total of {times['durationNs'] / 60e9:.1f} model minutes.",
            "",
            f"The [exclusions file](excluded.json) lists {len(exclusions)} replies across the test cases and the worked example. "
            "Each was unreadable or failed the judge on truth or completeness. The paired tables also exclude repeats with unreadable recipient readings.",
            "",
            "The repeats describe variation on these cases and prompts. The pilot did not test human recipients, clinical use or a trained check. "
            "It measured the answers together. The judge could accept an answer that volunteered an extra truthful detail. "
            "The text rule could miss a paraphrase or count words used with a different meaning.",
            "",
        ]
    )
    return "\n".join(body)
