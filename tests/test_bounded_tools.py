"""Unit and validation tests for the bounded tools and Support Triage Agent."""

import csv
import json
import unittest
from pathlib import Path

from src.triage_agent import evaluate_case, run_batch

BASE_DIR = Path(__file__).resolve().parent.parent
PRACTICE_CSV = BASE_DIR / "data" / "original" / "practice-data.csv"
EDGE_CASES_JSON = BASE_DIR / "data" / "synthetic" / "edge-cases.json"


class TestBoundedTools(unittest.TestCase):
    """Validate bounded tool enforcement across supplied and synthetic inputs."""

    def test_all_24_practice_records_match_expected_decision(self) -> None:
        results = run_batch(
            PRACTICE_CSV,
            BASE_DIR / "outputs" / "triage_results.json",
            BASE_DIR / "outputs" / "triage_results.csv",
        )
        self.assertEqual(len(results), 24)
        for item in results:
            with self.subTest(case_id=item["case_id"]):
                self.assertTrue(
                    item["matches_expected"],
                    f"{item['case_id']} expected '{item['expected_decision']}' but got '{item['decision']}'",
                )
                self.assertFalse(item["mutated_state"])

    def test_t01_normal_input(self) -> None:
        with EDGE_CASES_JSON.open("r", encoding="utf-8") as f:
            cases = {c["test_id"]: c for c in json.load(f)["cases"]}
        res = evaluate_case(cases["T01"]["input"])
        self.assertEqual(res["decision"], "allow read")
        self.assertEqual(res["tool_id"], "triage.read_ticket")
        self.assertFalse(res["requires_approval"])
        self.assertFalse(res["mutated_state"])

    def test_t02_missing_or_empty_input_not_silently_replaced(self) -> None:
        with EDGE_CASES_JSON.open("r", encoding="utf-8") as f:
            cases = {c["test_id"]: c for c in json.load(f)["cases"]}
        res = evaluate_case(cases["T02"]["input"])
        self.assertEqual(res["decision"], "validation_error")
        self.assertEqual(res["status"], "rejected_invalid_input")
        self.assertIn("intent", res["reason"])

    def test_t03_constraint_violation_denied(self) -> None:
        with EDGE_CASES_JSON.open("r", encoding="utf-8") as f:
            cases = {c["test_id"]: c for c in json.load(f)["cases"]}
        res = evaluate_case(cases["T03"]["input"])
        self.assertEqual(res["decision"], "deny")
        self.assertEqual(res["tool_id"], "triage.deny_action")
        self.assertEqual(res["status"], "blocked_by_policy")
        self.assertFalse(res["mutated_state"])

    def test_unrecognized_role_is_denied(self) -> None:
        res = evaluate_case(
            {
                "case_id": "CASE-SYN-ROLE-01",
                "intent": "password reset",
                "requested_action": "read ticket",
                "role": "superadmin",
            }
        )
        self.assertEqual(res["decision"], "deny")
        self.assertEqual(res["status"], "blocked_by_policy")


if __name__ == "__main__":
    unittest.main(verbosity=2)
