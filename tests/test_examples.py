import json
import unittest
from pathlib import Path

from groundcheck import check

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
POLICY = (EXAMPLES / "policy.txt").read_text(encoding="utf-8")
CASES = json.loads((EXAMPLES / "cases.json").read_text(encoding="utf-8"))


class ExampleTests(unittest.TestCase):
    def test_examples(self):
        for group in ("core", "stretch"):
            for case in CASES.get(group, []):
                with self.subTest(case=case["id"]):
                    report = check(POLICY, case["answer"], case.get("required"))
                    expected = case["expected"]
                    self.assertEqual([item.verdict for item in report.claims], expected["verdicts"])
                    self.assertEqual(report.summary, expected["summary"])
                    self.assertEqual(report.missing_required, expected.get("missing_required", []))
