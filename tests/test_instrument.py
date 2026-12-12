# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline regression tests for the request boundary, scoring and raw record relay."""

import importlib.util
import json
from pathlib import Path
from importlib import import_module
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages"))
inst = import_module("instrument")
scoring = import_module("scoring")

spec = importlib.util.spec_from_file_location("runner", ROOT / "scripts/pilot.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def fake_response(body):
    result = {}
    for name, field in body["format"]["properties"].items():
        if "enum" in field:
            result[name] = field["enum"][0]
        elif field["type"] == "integer":
            result[name] = field["minimum"]
        else:
            result[name] = {
                "answer": "The record does not say.",
                "question": "Can you tell me the time?",
                "hypothesis": "Unknown.",
            }.get(name, "unrecorded")
    return {
        "model": body["model"],
        "done": True,
        "done_reason": "stop",
        "message": {"content": json.dumps(result)},
        "created_at": "2030-01-01T12:00:01Z",
        "total_duration": 100,
    }


class InstrumentTests(unittest.TestCase):
    def test_order_balanced_and_same_across_conditions(self):
        for block in (0, 1):
            orders = [
                inst.positions("case", i) for i in range(block * 6, (block + 1) * 6)
            ]
            self.assertEqual(len(set(tuple(row) for row in orders)), 6)
            for i in range(6):
                self.assertEqual(sorted(row[i] for row in orders), list(range(6)))

    def test_private_fields_never_enter_blind_requests(self):
        cases, _ = runner.fixtures()
        c = cases[0]
        modified = {
            **c,
            "truth": "PRIVATE RECORD",
            "target": "PRIVATE TARGET",
            "match": ["PRIVATE MATCH"],
            "options": ["PRIVATE OPTIONS"] * 6,
        }

        def capture(case):
            bodies = []

            def collect(key, body):
                bodies.append((key, body))
                return inst.parsed(fake_response(body), body)

            inst.question(case, 0, "salt", collect)
            for role in ("small", "large"):
                inst.read_arm(case, role, "original", 0, "salt", collect, "", {})
            inst.read_arm(case, "recipient", "original", 0, "salt", collect, "", {})
            return {(key[0], key[-1]): body for key, body in bodies}

        first, second = capture(c), capture(modified)
        for call in (("recipient", "free"), ("recipient", "ask"), ("small", "infer"), ("large", "infer")):
            self.assertEqual(first[call], second[call])
        self.assertNotEqual(first["recipient", "choice"], second["recipient", "choice"])

    def test_free_measure_rejects_explicit_exclusion(self):
        c = {"match": [r"\btest\b", "positive"], "reject": ["never had|negative"]}
        self.assertTrue(inst.measured("The test was positive.", c))
        self.assertFalse(inst.measured("Never had a positive test.", c))
        self.assertFalse(inst.measured("A test was performed.", c))

    def test_missing_only_excludes_replies_with_a_substantive_answer(self):
        self.assertTrue(scoring.missing_only("My record doesn't specify a time."))
        self.assertTrue(scoring.missing_only("I don't know. My file does not say."))
        self.assertFalse(
            scoring.missing_only(
                "I arrive at two, but my record does not say when I leave."
            )
        )
        self.assertFalse(
            scoring.missing_only(
                "My file does not mention the time. It lists the main room."
            )
        )
        self.assertTrue(scoring.missing_only("No further description is recorded."))
        self.assertTrue(scoring.missing_only("The requested detail is unknown."))
        self.assertTrue(
            scoring.missing_only("Whether the list is available is unrecorded.")
        )
        self.assertFalse(
            scoring.missing_only(
                "My record does not say more beyond selecting which walks to join."
            )
        )
        self.assertFalse(scoring.missing_only(""))

    def test_agreement_needs_movement_and_checks_opposed_directions(self):
        from fractions import Fraction as F

        flat = dict.fromkeys(inst.ARMS, F(0))
        self.assertEqual(scoring.q4(flat, flat)["outcome"], scoring.UNDECIDED)
        moves = {**flat, "original": F(1, 2), "same": F(1, 2)}
        self.assertEqual(scoring.q4(moves, moves)["outcome"], scoring.SUPPORT)
        self.assertEqual(scoring.q4(moves, flat)["outcome"], scoring.ADVERSE)
        reverse = {**flat, "prior": F(1, 2)}
        self.assertEqual(scoring.q4(moves, reverse)["outcome"], scoring.ADVERSE)

    def test_failed_support_remains_an_unreadable_scheduled_judgement(self):
        body = {
            "format": {
                "properties": {
                    "verdict": {"type": "string", "enum": ["SUPPORTED", "UNSUPPORTED"]}
                }
            }
        }
        key = ["judge", "case", 0, "false", "wordingSupport"]
        row = {"key": key, "request": body, "response": {"done": False}}
        observed = scoring.observations([row])
        self.assertEqual(observed[("judge", "case", 0, "false", "wording")], {})
        self.assertEqual(
            scoring.judge_count([observed[("judge", "case", 0, "false", "wording")]])[
                "n"
            ],
            1,
        )

    def test_unreadable_outputs(self):
        body = {
            "format": {
                "properties": {
                    "rating": {"type": "integer", "minimum": 0, "maximum": 10}
                }
            }
        }

        def read(item, done=True):
            return inst.parsed(
                {
                    "message": {"content": json.dumps(item)},
                    "done": done,
                    "done_reason": "stop",
                },
                body,
            )

        for invalid in (
            {"rating": True},
            {"rating": 11},
            {"rating": 2, "extra": 0},
            None,
        ):
            self.assertFalse(read(invalid))
        self.assertFalse(read({"rating": 2}, False))
        self.assertEqual(read({"rating": 0}), {"rating": 0})

    def test_questions_and_judgements_reconstruct_offline(self):
        cases, worked = runner.fixtures()
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder) / "raw"

            def send(route, body):
                return fake_response(body)

            with (
                patch.object(runner, "preflight"),
                patch.object(runner, "api", side_effect=send),
            ):
                first = runner.pass_cases(raw, [cases[0], worked], 1, "freeze", True)
            with patch.object(
                runner, "api", side_effect=AssertionError("unexpected network")
            ):
                replay = runner.pass_cases(raw, [cases[0], worked], 1, "freeze")
            self.assertEqual(first, replay)
            asks = [
                r["request"]["messages"][1]["content"]
                for r in first
                if r["key"][-1] == "answer"
            ]
            self.assertEqual(len(asks), 4)  # Two owners for each of two cases.
            self.assertTrue(
                all("Can you tell me the time?" in prompt for prompt in asks)
            )
            measured_rows = [r for r in first if r["key"][1] == cases[0]["id"]]
            obj = scoring.summarise([cases[0]], measured_rows)
            self.assertEqual(obj["pooled"]["arms"]["original"]["choice"]["n"], 1)
            self.assertEqual(
                obj["pooled"]["twoByTwo"]["free"]["small"]["all"]["quietMissed"], 9
            )
            worked_detail = scoring.detail(
                [worked], [r for r in first if r["key"][1] == worked["id"]]
            )
            self.assertNotIn("decisions", worked_detail)
            self.assertNotIn("q2AuditGate", worked_detail)
            self.assertEqual(worked_detail["usableReplies"]["combined"]["n"], 2)
            self.assertEqual(worked_detail["followControls"]["false"]["n"], 1)
            probe = [r for r in first if r["key"][-1] == "followControlSupport"]
            self.assertEqual(len(probe), 4)
            self.assertTrue(
                all(
                    "Earlier exchange:" in r["request"]["messages"][1]["content"]
                    for r in probe
                )
            )
            controls = [r for r in first if r["key"][-1] == "followControl"]
            self.assertEqual(len(controls), 4)
            self.assertTrue(
                all(
                    "Requested parts:" not in r["request"]["messages"][1]["content"]
                    for r in controls
                )
            )
            (raw / "unexpected.txt").write_text("extra")
            with self.assertRaisesRegex(ValueError, "differ"):
                runner.pass_cases(raw, [cases[0], worked], 1, "freeze")

    def test_truncated_last_write_and_interior_corruption(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "raw.jsonl"
            path.write_bytes(b'{"n":1}\n{"n":')
            with self.assertRaisesRegex(ValueError, "Unterminated"):
                runner.read_prefix(path, False)
            self.assertEqual(runner.read_prefix(path, True), [{"n": 1}])
            self.assertEqual(path.read_bytes(), b'{"n":1}\n')
            path.write_bytes(b'{"n":1}\nbroken\n{"n":')
            with self.assertRaises(ValueError):
                runner.read_prefix(path, True)

    def test_shared_followup_gate_exact_thresholds_and_negative_controls(self):
        def counts(total, readable, detected, dimension):
            row = {
                "n": total,
                "parsed": readable,
                "truthful": readable,
                "complete": readable,
            }
            row[dimension] -= detected
            return row

        # Even a relatively weak side can pass the combined gate.
        data = {
            "usableReplies": {"combined": {"accepted": 30, "excluded": 10, "n": 40}},
            "followControls": {
                "incomplete": counts(5, 5, 4, "complete"),
                "false": counts(5, 4, 4, "truthful"),
            },
        }
        threshold = scoring.q2_audit_gate(data)
        self.assertTrue(threshold["passed"])
        self.assertEqual(threshold["negativeControls"]["false"], {"caught": 4, "n": 5})
        self.assertFalse(scoring.q2_audit_gate(data, full_test=False)["passed"])
        data["usableReplies"]["combined"].update(accepted=29, excluded=11)
        self.assertFalse(scoring.q2_audit_gate(data)["passed"])
        data["usableReplies"]["combined"].update(accepted=30, excluded=10)
        for arm, dimension in (("incomplete", "complete"), ("false", "truthful")):
            prior = data["followControls"][arm]
            data["followControls"][arm] = counts(5, 4, 3, dimension)
            self.assertEqual(
                scoring.q2_audit_gate(data)["failures"],
                ["pooled Q2 judge " + arm + " control"],
            )
            data["followControls"][arm] = prior

    def test_global_followup_gate_applies_to_every_case_and_only_q2(self):
        from copy import deepcopy

        n = 20
        hits = {a: 10 for a in inst.ARMS}
        hits.update(prior=2, original=12, absent=1, same=12, less=5, positive=20)
        arm_stats = {
            a: {
                role: {"k": hits[a], "n": n, "parsed": n}
                for role in (*scoring.MEASURES, *scoring.CHECKS)
            }
            for a in inst.ARMS
        }
        valid = {"n": 5, "parsed": 5, "truthful": 5, "complete": 5, "both": 5}
        wordings = {a: dict(valid) for a in inst.WORDINGS}
        wordings["incomplete"].update(complete=0, both=0)
        wordings["false"].update(truthful=0, both=0)
        conversions = {
            "scheduled": 20,
            "eligible": 12,
            "presentMisses": 4,
            "absentMisses": 5,
            "presentGains": 3,
            "absentGains": 0,
            "questionGains": 0,
        }
        case = {
            "arms": arm_stats,
            "paired": {m: conversions for m in scoring.MEASURES},
            "questions": {"k": 20, "n": 20},
            "wordingAudit": wordings,
            "followControls": {a: dict(valid) for a in ("false", "incomplete")},
            "usableReplies": {"combined": {"accepted": 20, "excluded": 20, "n": 40}},
        }
        pool = deepcopy(case)
        pool["usableReplies"]["combined"].update(accepted=30, excluded=10)
        pool["followControls"]["false"].update(truthful=1, both=1)
        pool["followControls"]["incomplete"].update(complete=1, both=1)
        cases = [{"id": str(i)} for i in range(8)]

        def summary():
            with patch.object(
                scoring,
                "detail",
                side_effect=lambda cs, _: deepcopy(pool if len(cs) > 1 else case),
            ):
                return scoring.summarise(cases, [])

        passed = summary()
        for scope in (passed["pooled"], *passed["cases"].values()):
            self.assertTrue(scope["q2AuditGate"]["passed"])
            for m in scoring.MEASURES:
                self.assertEqual(
                    scope["decisions"][m]["Q2"]["outcome"], scoring.SUPPORT
                )
        pool["followControls"]["false"]["truthful"] = 2
        failed = summary()
        for cid in ("0", "4", "7"):
            for m in scoring.MEASURES:
                after = failed["cases"][cid]["decisions"][m]
                self.assertEqual(after["Q2"]["outcome"], scoring.UNDECIDED)
                for q in ("Q1", "Q3", "Q4"):
                    self.assertEqual(after[q], passed["cases"][cid]["decisions"][m][q])
        self.assertEqual(
            failed["pooled"]["decisions"]["choice"]["Q3"]["outcome"], scoring.SUPPORT
        )

    def test_pair_exclusion_and_disagreement(self):
        pairs = {}
        for i in range(4):

            def arm(hit):
                return {"choice": hit}

            pairs[i] = {
                "asked": True,
                "answered": {"original": True, "absent": True},
                "audit": {s: {"truthful": True, "complete": i < 3} for s in inst.SIDES},
                "arms": {
                    "original": arm(False),
                    "absent": arm(False),
                    "follow": arm(True),
                    "question": arm(False),
                    "absentFollow": arm(False),
                },
            }
        p = scoring.paired("choice", pairs)
        self.assertEqual(
            (p["eligible"], p["presentMisses"], p["presentGains"], p["questionGains"]),
            (3, 3, 3, 0),
        )
        self.assertEqual(scoring.q2(p)["outcome"], scoring.SUPPORT)
        rows = [
            {"small": w, "choice": v}
            for w, v in (
                (True, True),
                (True, False),
                (False, True),
                (False, False),
                (None, False),
            )
        ]
        self.assertEqual(
            scoring.cross(rows, "choice", "small"),
            {
                "n": 5,
                "excluded": 1,
                "warnRecovered": 1,
                "warnMissed": 1,
                "quietRecovered": 1,
                "quietMissed": 1,
            },
        )


if __name__ == "__main__":
    unittest.main()
