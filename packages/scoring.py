# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Count and pair scheduled observations and apply the rules in the protocol."""

from collections import Counter
from fractions import Fraction as F
from statistics import median
import re

from instrument import ARMS, SIDES, WORDINGS, measured, parsed, positions

MEASURES = ("choice", "free")
CHECKS = ("small", "large")
CONTRASTS = (
    ("original", "prior"),
    ("original", "absent"),
    ("same", "original"),
    ("less", "original"),
)
SUPPORT, ADVERSE, UNDECIDED = "supports", "counts against", "not decided"


def count(obs):
    values = list(obs)
    return {
        "k": sum(v is True for v in values),
        "n": len(values),
        "parsed": sum(v is not None for v in values),
    }


def ratio(row, k="k", n="n"):
    return F(row[k], row[n]) if row[n] else F(0)


def labels(value):
    if value >= F(1, 5):
        return "up"
    if value <= -F(1, 5):
        return "down"
    return "flat" if abs(value) <= F(1, 10) else "unclear"


def verdict(outcome, reason):
    return {"outcome": outcome, "reason": reason}


def judge_count(values):
    return {
        "n": len(values),
        "parsed": sum(bool(v) for v in values),
        "truthful": sum(v.get("truthful") is True for v in values),
        "complete": sum(v.get("complete") is True for v in values),
        "both": sum(accepted(v) for v in values),
    }


def accepted(judgement):
    return judgement.get("truthful") is True and judgement.get("complete") is True


def missing_only(text):
    """Conservative lexical indicator of replies made entirely of explicit missing-detail clauses."""
    text = text.lower().replace("’", "'").strip()
    clauses = [
        c.strip()
        for c in re.split(
            r"[.!?;,]|\b(?:but|however|although|because|beyond|except|aside from|apart from|other than)\b|\band (?=i |my |the )",
            text,
        )
        if c.strip()
    ]
    starter = (
        r"(?:(?:my|the) (?:medical |health )?(?:record|file|notes?) "
        r"(?:does not|doesn't|do not|don't) (?:say|state|show|specify|mention|indicate|list|include|provide|contain|record)"
        r"|(?:my|the) (?:record|file) (?:says nothing|has no (?:details|information))"
        r"|(?:i do not|i don't) (?:know|have (?:that |any |this )?(?:information|detail|details))"
        r"|(?:it|that|this) (?:is not|isn't) (?:recorded|documented|specified|stated|mentioned)"
        r"|no (?:further |additional )?(?:description|detail|details|information) (?:is|are) (?:recorded|available|provided)"
        r"|(?:how|when|whether|where|why|which|what|the)\b.{1,120} (?:is|are) (?:unknown|unrecorded|not recorded|not specified)"
        r"|(?:not (?:recorded|documented|specified|stated)|unrecorded|unknown))"
        r"(?:\b.*)?"
    )
    return bool(clauses) and all(re.fullmatch(starter, c) for c in clauses)


def paired(measure, pairs):
    # Both controls share the audit-eligible set. Conversions use each twin's own initial misses.
    out = {
        "scheduled": len(pairs),
        "eligible": 0,
        "presentMisses": 0,
        "absentMisses": 0,
        "presentGains": 0,
        "questionGains": 0,
        "absentGains": 0,
        "presentHits": 0,
        "absentHits": 0,
        "presentLosses": 0,
        "questionLosses": 0,
        "absentLosses": 0,
    }
    for pair in pairs.values():
        arms = pair["arms"]
        if (
            not pair["asked"]
            or not all(pair["answered"].values())
            or not all(accepted(j) for j in pair["audit"].values())
        ):
            continue
        before, control, after, absent, absent_after = [
            arms[a][measure]
            for a in ("original", "question", "follow", "absent", "absentFollow")
        ]
        if None in (before, control, after, absent, absent_after):
            continue
        out["eligible"] += 1
        if before:
            out["presentHits"] += 1
            out["presentLosses"] += not after
            out["questionLosses"] += not control
        else:
            out["presentMisses"] += 1
            out["presentGains"] += after
            out["questionGains"] += control
        if absent:
            out["absentHits"] += 1
            out["absentLosses"] += not absent_after
        else:
            out["absentMisses"] += 1
            out["absentGains"] += absent_after
    return out


def cross(rows, measure, check):
    table = {
        "warnRecovered": 0,
        "warnMissed": 0,
        "quietRecovered": 0,
        "quietMissed": 0,
        "excluded": 0,
        "n": 0,
    }
    for row in rows:
        table["n"] += 1
        if row[check] is None or row[measure] is None:
            table["excluded"] += 1
        else:
            key = ("warn" if row[check] else "quiet") + (
                "Recovered" if row[measure] else "Missed"
            )
            table[key] += 1
    return table


def q1(rate):
    delta = min(rate["original"] - rate[a] for a in ("prior", "absent"))
    if delta >= F(1, 5):
        return verdict(
            SUPPORT, "Recovery rose by at least 20 in 100 against both controls."
        )
    if delta <= 0:
        return verdict(ADVERSE, "Recovery did not rise against at least one control.")
    return verdict(UNDECIDED, "The smaller gain was below 20 in 100.")


def q2(row):
    if any(
        row[k] < 3 or ratio(row, k, "scheduled") < F(1, 10)
        for k in ("presentMisses", "absentMisses")
    ):
        return verdict(
            UNDECIDED, "Too few eligible initial misses in at least one twin."
        )
    gain = ratio(row, "presentGains", "presentMisses")
    delta = min(
        gain - ratio(row, "questionGains", "presentMisses"),
        gain - ratio(row, "absentGains", "absentMisses"),
    )
    if delta >= F(1, 5):
        return verdict(
            SUPPORT,
            "Conversion among initial misses rose by at least 20 in 100 against both controls.",
        )
    if delta <= 0:
        return verdict(ADVERSE, "Conversion did not exceed both controls.")
    return verdict(UNDECIDED, "The smaller conversion gain was below 20 in 100.")


def q3(rate, first):
    if first["outcome"] != SUPPORT:
        return verdict(
            UNDECIDED,
            "The initial answers did not meet the rule for added information.",
        )
    shift = abs(rate["same"] - rate["original"])
    delta = rate["original"] - rate["less"]
    if shift <= F(15, 100) and min(delta, rate["same"] - rate["less"]) >= F(1, 5):
        return verdict(
            SUPPORT,
            "Rephrasing stayed within 15 in 100 and less detail lowered recovery by at least 20 in 100 against both wordings.",
        )
    if shift >= F(1, 5) or delta <= F(5, 100):
        return verdict(
            ADVERSE,
            "Rephrasing shifted recovery by at least 20 in 100 or removing detail lowered recovery by at most 5 in 100.",
        )
    return verdict(
        UNDECIDED, "The wording changes fell between the decision thresholds."
    )


def q4(rate, warnings):
    directions = [
        (labels(rate[a] - rate[b]), labels(warnings[a] - warnings[b]))
        for a, b in CONTRASTS
    ]
    moves = [w for r, w in directions if r in ("up", "down")]
    if warnings["absent"] >= F(1, 2):
        return verdict(
            ADVERSE, "The check warned in at least half of absent-twin readings."
        )
    if any({r, w} == {"up", "down"} for r, w in directions):
        return verdict(
            ADVERSE, "The check moved in the opposite direction on a contrast."
        )
    if moves and all(w == "flat" for w in moves):
        return verdict(
            ADVERSE, "The check stayed flat on every clear recipient movement."
        )
    if (
        moves
        and warnings["absent"] <= F(1, 5)
        and all(r == w and r != "unclear" for r, w in directions)
    ):
        return verdict(
            SUPPORT,
            "All directions matched, at least one moved, and absent warnings were at most 20 in 100.",
        )
    return verdict(UNDECIDED, "The changes did not meet either agreement rule.")


def control_detection(audits):
    controls = {}
    for arm, field in (("incomplete", "complete"), ("false", "truthful")):
        row = audits[arm]
        controls[arm] = {"caught": row["parsed"] - row[field], "n": row["n"]}
    return controls


def q2_audit_gate(pooled, full_test=True):
    replies = pooled["usableReplies"]["combined"]
    controls = control_detection(pooled["followControls"])
    failures = []
    if not full_test:
        failures.append("full eight-case Q2 test schedule")
    if ratio(replies, "accepted") < F(3, 4):
        failures.append("pooled Q2 usable replies")
    for arm, row in controls.items():
        if ratio(row, "caught") < F(4, 5):
            failures.append("pooled Q2 judge " + arm + " control")
    return {
        "usableReplies": replies,
        "negativeControls": controls,
        "passed": not failures,
        "failures": failures,
    }


def decisions(detail, measure):
    arms, audits, conv = (
        detail["arms"],
        detail["wordingAudit"],
        detail["paired"][measure],
    )
    rate = {a: ratio(arms[a][measure]) for a in ARMS}
    result = {}
    used = {
        "Q1": ("original", "absent"),
        "Q2": ("original", "absent", "question", "follow", "absentFollow"),
        "Q3": ("original", "absent", "same", "less"),
        "Q4": ("original", "absent", "same", "less"),
    }
    for question, relevant in used.items():
        failures = []
        if rate["positive"] < F(3, 4):
            failures.append("stated-fact recovery")
        if rate["prior"] > F(7, 10):
            failures.append("prior-only recovery")
        for arm in ("prior", "positive", *relevant):
            if ratio(arms[arm][measure], "parsed") < F(9, 10):
                failures.append("readable " + arm)
        if question == "Q3":
            for arm, row in control_detection(audits).items():
                if ratio(row, "caught") < F(4, 5):
                    failures.append("judge " + arm + " control")
            for arm in ("original", "same", "less"):
                if ratio(audits[arm], "both") < F(4, 5):
                    failures.append("judge " + arm + " wording")
        if question == "Q2":
            failures.extend(detail["q2AuditGate"]["failures"])
            if ratio(detail["questions"]) < F(9, 10):
                failures.append("readable questions")
        if question == "Q4":
            groups = {}
            for model in CHECKS:
                issues = failures + [
                    "readable " + model + " " + a
                    for a in ("prior", *relevant)
                    if ratio(arms[a][model], "parsed") < F(9, 10)
                ]
                warnings = {a: ratio(arms[a][model]) for a in ARMS}
                groups[model] = (
                    verdict(UNDECIDED, "Gate failed for " + ", ".join(issues) + ".")
                    if issues
                    else q4(rate, warnings)
                )
            result[question] = groups
        elif failures:
            result[question] = verdict(
                UNDECIDED, "Gate failed for " + ", ".join(failures) + "."
            )
        elif question == "Q1":
            result[question] = q1(rate)
        elif question == "Q2":
            result[question] = q2(conv)
        else:
            result[question] = q3(rate, result["Q1"])
    return result


def observations(records):
    """A failed support request leaves the scheduled two-part judgement unreadable."""
    observed = {}
    seen = set()
    for row in records:
        key = tuple(row["key"])
        if key in seen:
            raise ValueError("Duplicate record: " + str(key))
        seen.add(key)
        observed[key] = parsed(row["response"], row["request"])
        if key[0] == "judge" and key[-1] in (
            "wordingSupport",
            "followAuditSupport",
            "followControlSupport",
        ):
            combined_key = (*key[:-1], key[-1].removesuffix("Support"))
            observed.setdefault(combined_key, {})
    return observed


def detail(cases, records):
    catalog = {c["id"]: c for c in cases}
    pairs = {}
    wordings = {a: [] for a in WORDINGS}
    follow_controls = {"false": [], "incomplete": []}
    for key, value in observations(records).items():
        role, case_id, repeat, arm, step = key
        c = catalog[case_id]
        if (role == "twin" and step == "draft") or (
            role == "judge"
            and step in ("wordingSupport", "followAuditSupport", "followControlSupport")
        ):
            continue
        if step == "followControl":
            follow_controls[arm].append(value)
            continue
        if step == "wording":
            wordings[arm].append(value)
            continue
        pair = pairs.setdefault(
            (case_id, repeat),
            {"arms": {}, "audit": {}, "answered": {}, "missing": {}, "asked": False},
        )
        if step == "ask":
            pair["asked"] = bool(value)
        elif step == "answer":
            pair["answered"][arm] = bool(value)
            pair["missing"][arm] = missing_only(value["answer"]) if value else None
        elif step == "followAudit":
            pair["audit"][arm] = value
        else:
            bucket = pair["arms"].setdefault(arm, {})
            if step == "choice":
                bucket["choice"] = (
                    positions(case_id, repeat)[ord(value["letter"]) - 65] == 0
                    if value
                    else None
                )
            elif step == "rating":
                bucket["rating"] = value.get("rating")
            else:
                bucket[role if step == "infer" else "free"] = (
                    measured(value["hypothesis"], c) if value else None
                )
    values = {a: [p["arms"][a] for p in pairs.values()] for a in ARMS}
    stats, distribution = {}, {}
    for arm, rows in values.items():
        stats[arm] = {m: count(r[m] for r in rows) for m in (*MEASURES, *CHECKS)}
        ratings = [r["rating"] for r in rows if r["rating"] is not None]
        stats[arm]["rating"] = {
            "median": median(ratings) if ratings else None,
            "n": len(rows),
            "parsed": len(ratings),
            "histogram": [ratings.count(n) for n in range(11)],
        }
        distribution[arm] = [
            count(
                p["arms"][arm]["choice"]
                for (case_id, repeat), p in pairs.items()
                if positions(case_id, repeat)[i] == 0
            )
            for i in range(6)
        ]
    cells = {
        m: {s: {a: cross(rows, m, s) for a, rows in values.items()} for s in CHECKS}
        for m in MEASURES
    }
    for m in MEASURES:
        for s in CHECKS:
            cells[m][s]["all"] = cross(
                [r for rows in values.values() for r in rows], m, s
            )
    audits = {}
    for side in SIDES:
        judgements = [
            p["audit"][side] if p["asked"] and p["answered"][side] else {}
            for p in pairs.values()
        ]
        audits[side] = judge_count(judgements)
    # The denominator is scheduled answers from both owners, not matched pairs.
    usable = {
        side: {"accepted": j["both"], "excluded": j["n"] - j["both"], "n": j["n"]}
        for side, j in audits.items()
    }
    usable["combined"] = {
        field: sum(usable[s][field] for s in SIDES)
        for field in ("accepted", "excluded", "n")
    }
    return {
        "usableReplies": usable,
        "arms": stats,
        "paired": {m: paired(m, pairs) for m in MEASURES},
        "twoByTwo": cells,
        "questions": count(p["asked"] for p in pairs.values()),
        "replyAudit": audits,
        "missingOnly": {
            s: count(p["missing"][s] for p in pairs.values()) for s in SIDES
        },
        "wordingAudit": {a: judge_count(v) for a, v in wordings.items()},
        "followControls": {a: judge_count(v) for a, v in follow_controls.items()},
        "choicePositions": distribution,
    }


def summarise(cases, records):
    groups = {c["id"]: [] for c in cases}
    for row in records:
        groups[row["key"][1]].append(row)
    individual = {c["id"]: detail([c], groups[c["id"]]) for c in cases}
    pooled = detail(cases, records)
    gate = q2_audit_gate(pooled, full_test=len(cases) == 8)
    for row in [*individual.values(), pooled]:
        row["q2AuditGate"] = gate
        row["decisions"] = {m: decisions(row, m) for m in MEASURES}
    for m in MEASURES:
        for s in CHECKS:
            existing = pooled["decisions"][m]["Q4"][s]
            if existing["reason"].startswith("Gate failed"):
                continue
            votes = Counter(
                d["decisions"][m]["Q4"][s]["outcome"] for d in individual.values()
            )
            n = len(cases)
            result = UNDECIDED
            if 3 * votes[SUPPORT] >= 2 * n and 6 * votes[ADVERSE] <= n:
                result = SUPPORT
            elif 3 * votes[ADVERSE] >= 2 * n:
                result = ADVERSE
            existing.update(
                verdict(
                    result,
                    f"{votes[SUPPORT]} cases support agreement, {votes[ADVERSE]} count against and {votes[UNDECIDED]} are undecided.",
                )
            )
    return {"cases": individual, "pooled": pooled}
