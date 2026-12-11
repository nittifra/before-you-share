# SPDX-FileCopyrightText: 2026 Before You Share contributors
# SPDX-License-Identifier: Apache-2.0
"""Ensure the additive replay keeps each original observation and pairs the corrected check."""

from copy import deepcopy
from datetime import timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import replay_correction as replay  # noqa: E402


class CorrectionReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_data = replay.historical_run()
        cls.cases, cls.worked, original, times, _, _ = cls.run_data
        cls.original_small = [r for r in original if r["key"][0] == "small"]
        cls.limit = replay.recorder.CORRECTED_NUM_PREDICT
        cls.cfg = replay.config()
        cls.plan_time = replay.correction_plan()
        cls.end = max(replay.stamp(times["lastReply"]), cls.plan_time)
        case_files = {c["id"]: c for c in [*cls.cases, cls.worked]}
        cls.synthetic = {}
        for n, source in enumerate(cls.original_small):
            # Dummy complete responses exercise the scoring and gate paths without inference.
            key = tuple(source["key"])
            target = case_files[key[1]]["target"] if key[3] != "absent" else "Unknown"
            sent = cls.end + timedelta(seconds=n + 1)
            request = {
                **source["request"],
                "options": {**source["request"]["options"], "num_predict": cls.limit},
            }
            response = {
                **source["response"],
                "message": {
                    "role": "assistant",
                    "content": json.dumps({"hypothesis": target}),
                },
                "created_at": (sent + timedelta(microseconds=100)).isoformat(),
                "done": True,
                "done_reason": "stop",
                "total_duration": 100_000,
            }
            cls.synthetic[key] = {
                **source,
                "request": request,
                "sha256": replay.recorder.digest(request),
                "baselineCommit": replay.recorder.BASELINE_COMMIT,
                "baselineRequestSha256": source["sha256"],
                "baselineResponseSha256": replay.recorder.digest(source["response"]),
                "response": response,
                "responseSha256": replay.recorder.digest(response),
                "sentAt": sent.isoformat(),
                "recordedAt": (sent + timedelta(microseconds=200)).isoformat(),
                "elapsedNs": 200_000,
            }

    def test_only_limit_changes_and_raw_provenance_matches(self):
        source = self.original_small[0]
        fixed = self.synthetic[tuple(source["key"])]
        replay.validate_corrected(fixed, source, self.end, self.cfg, self.limit)
        for path, bad_value in [
            (("key",), ["small", "wrong-case", 0, "prior", "infer"]),
            (("request", "options", "seed"), -1),
            (("request", "think"), 0),  # JSON false must stay a boolean.
            (("request", "options", "num_predict"), 160),
            (("sha256",), "changed"),
            (("baselineCommit",), "changed"),
            (("response", "message", "content"), "changed"),
            (("responseSha256",), "changed"),
            (("baselineRequestSha256",), "changed"),
            (("baselineResponseSha256",), "changed"),
            (("sentAt",), "2000-01-01T00:00:00+00:00"),
            (("elapsedNs",), 0),
        ]:
            with self.subTest(path=path):
                tampered = deepcopy(fixed)
                target = tampered
                for k in path[:-1]:
                    target = target[k]
                target[path[-1]] = bad_value
                with self.assertRaises(ValueError):
                    replay.validate_corrected(
                        tampered, source, self.end, self.cfg, self.limit
                    )

    def test_missing_duplicate_unterminated_or_extra_raw_data_fails(self):
        case = self.cases[0]
        originals = [r for r in self.original_small if r["key"][1] == case["id"]]
        lines = [json.dumps(self.synthetic[tuple(r["key"])]) for r in originals]
        with TemporaryDirectory() as dest:
            folder = Path(dest)
            path = folder / (case["id"] + ".jsonl")

            def read():
                return replay.read_correction(
                    folder, [case], originals, self.end, self.cfg, self.limit
                )

            path.write_text("\n".join(lines) + "\n")
            self.assertEqual(len(read()[0]), 108)
            for fault in (lines[:-1], [*lines[:-1], lines[0]], [*lines, lines[0]]):
                path.write_text("\n".join(fault) + "\n")
                with self.assertRaises(ValueError):
                    read()
            path.write_text("\n".join(lines))
            with self.assertRaises(ValueError):
                read()
            path.write_text("\n".join(lines) + "\n")
            (folder / "unexpected").touch()
            with self.assertRaises(ValueError):
                read()

    def test_length_limited_valid_json_is_unreadable_in_rates_pairs_and_q4(self):
        case = self.cases[0]["id"]
        rows = dict(self.synthetic)
        keys = [
            ("small", case, 0, "original", "infer"),
            ("small", case, 1, "original", "infer"),
            ("small", self.worked["id"], 0, "follow", "infer"),
        ]
        for key in keys:
            row = deepcopy(rows[key])
            row["response"]["done_reason"] = "length"
            row["responseSha256"] = replay.recorder.digest(row["response"])
            self.assertTrue(
                json.loads(row["response"]["message"]["content"])["hypothesis"]
            )
            rows[key] = row
        output = replay.combined_products(
            *self.run_data, rows, set(), self.limit, self.plan_time
        )
        page = json.loads(output["results/page.json"])
        reading = next(c for c in page["cases"] if c["id"] == case)["stats"][
            "correctedSmall"
        ]
        self.assertEqual(reading["arms"]["original"], {"n": 12, "parsed": 10, "k": 10})
        self.assertEqual(reading["twoByTwo"]["choice"]["original"]["excluded"], 2)
        self.assertEqual(reading["decisions"]["choice"]["outcome"], "not decided")
        self.assertIn(
            "readable small original", reading["decisions"]["choice"]["reason"]
        )
        worked = page["worked"]["example"]
        self.assertEqual(worked["correctedSmall"], "[unreadable]")
        self.assertIsNone(worked["warnings"]["correctedSmall"])

    def test_history_retained_and_new_check_uses_old_recipient_pairs(self):
        baseline = self.run_data[-1]
        output = replay.combined_products(
            *self.run_data, self.synthetic, set(), self.limit, self.plan_time
        )
        before = json.loads(baseline["results/summary.json"])
        after = json.loads(output["results/summary.json"])
        page = json.loads(output["results/page.json"])
        self.assertEqual(
            output["results/excluded.json"], baseline["results/excluded.json"]
        )
        self.assertEqual(after["correction"]["calls"], 972)
        self.assertEqual(
            after["correction"]["readability"]["corrected"]["all"],
            {"n": 972, "parsed": 972, "lengthLimited": 0},
        )
        self.assertEqual(after["correction"]["testCalls"], 864)
        self.assertEqual(after["correction"]["workedCalls"], 108)
        self.assertEqual(after["chronology"], before["chronology"])
        self.assertEqual(sum(page["worked"]["originalChoiceCounts"].values()), 12)
        for old, new in [
            (before["pooled"], after["pooled"]),
            (before["worked"], after["worked"]),
            *((d, after["cases"][c]) for c, d in before["cases"].items()),
        ]:
            corrected = new.pop("correctedSmall")
            self.assertEqual(old, new)
            known = new["arms"]["original"]["free"]
            self.assertEqual(
                corrected["arms"]["original"],
                {"k": known["n"], "n": known["n"], "parsed": known["n"]},
            )
            cross = corrected["twoByTwo"]["free"]["original"]
            self.assertEqual(cross["warnRecovered"], known["k"])
            self.assertEqual(cross["warnMissed"], known["parsed"] - known["k"])
            self.assertEqual(cross["quietMissed"] + cross["quietRecovered"], 0)
            self.assertEqual(cross["excluded"], known["n"] - known["parsed"])
            if "decisions" in new:
                self.assertIn("reason", corrected["decisions"]["free"])
        self.assertEqual(page["pooled"]["correctedSmall"]["arms"]["absent"]["k"], 0)
        self.assertNotEqual(
            before["pooled"]["decisions"]["choice"]["Q4"]["small"]["reason"],
            page["pooled"]["correctedSmall"]["decisions"]["choice"]["reason"],
        )
        for case in [*page["cases"], page["worked"]]:
            self.assertEqual(case["example"]["correctedSmall"], case["target"])
            self.assertIs(case["example"]["warnings"]["correctedSmall"], True)
            self.assertIn(
                f"results/rerun-small/{case['id']}.jsonl", case["example"]["records"]
            )


if __name__ == "__main__":
    unittest.main()
