import json
from pathlib import Path
import unittest

from agent_qa import evaluate


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path("examples/checks.json").read_text())
        self.run_data = self.data["check_runs"][0]
        self.head = "a" * 40

    def check(self, **changes):
        self.run_data.update(changes)
        report = evaluate(self.head, ["unit"], self.data)
        self.assertFalse(report["verified"])
        return report["checks"]["unit"]

    def test_success(self):
        self.assertTrue(evaluate(self.head, ["unit"], self.data)["verified"])

    def test_stale(self):
        self.assertEqual(self.check(head_sha="b" * 40), "wrong_commit")

    def test_missing(self):
        report = evaluate(self.head, ["unit", "lint"], self.data)
        self.assertFalse(report["verified"])
        self.assertEqual(report["checks"]["lint"], "missing")

    def test_duplicate(self):
        self.data["check_runs"].append(self.run_data.copy())
        self.data["total_count"] = 2
        self.assertEqual(self.check(), "ambiguous")

    def test_wrong_app(self):
        for app in [None, "invalid", {"slug": "unknown"}]:
            self.assertEqual(self.check(app=app), "unexpected_app")

    def test_running(self):
        self.assertEqual(self.check(status="in_progress"), "unfinished")

    def test_unsuccessful(self):
        for result in ["skipped", "failure", "cancelled", "neutral", None]:
            self.assertEqual(self.check(conclusion=result), "unsuccessful")

    def test_incomplete(self):
        self.data["total_count"] = 2
        with self.assertRaises(ValueError):
            evaluate(self.head, ["unit"], self.data)

    def test_empty_policy(self):
        with self.assertRaises(ValueError):
            evaluate(self.head, [], self.data)

    def test_short_sha(self):
        with self.assertRaises(ValueError):
            evaluate("abc", ["unit"], self.data)
