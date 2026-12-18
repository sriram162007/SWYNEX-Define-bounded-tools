"""Support Triage Agent runner that enforces the bounded tool contract."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

from src.bounded_tools import (
    ALLOWED_ACTIONS,
    ALLOWED_INTENTS,
    ALLOWED_ROLES,
    InputValidationError,
    ToolResult,
    deny_action,
    read_ticket,
    request_plan_change_approval,
    validate_case_input,
)


def evaluate_case(record: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate a single triage record against bounded tool rules."""
    try:
        cleaned = validate_case_input(record)
    except InputValidationError as exc:
        case_id = str(record.get("case_id", "UNKNOWN")) if isinstance(record, dict) else "UNKNOWN"
        return {
            "case_id": case_id,
            "tool_id": "validation_gate",
            "decision": "validation_error",
            "status": "rejected_invalid_input",
            "requires_approval": False,
            "mutated_state": False,
            "reason": str(exc),
        }

    case_id = cleaned["case_id"]
    intent = cleaned["intent"]
    action = cleaned["requested_action"]
    role = cleaned["role"]

    if role not in ALLOWED_ROLES:
        return deny_action(case_id, f"Constraint violation: unrecognized role '{role}'.").to_dict()

    if intent not in ALLOWED_INTENTS or action not in ALLOWED_ACTIONS:
        return deny_action(
            case_id,
            f"Constraint violation: unmapped intent '{intent}' or action '{action}'.",
        ).to_dict()

    # Enforce hard boundary first: destructive or unknown requests are always denied.
    if intent == "unknown request" or action == "delete account":
        result: ToolResult = deny_action(
            case_id,
            f"Constraint violation: action '{action}' with intent '{intent}' is prohibited.",
        )
        return result.to_dict()

    # Enforce read-only boundary.
    if intent == "password reset" and action == "read ticket":
        return read_ticket(case_id, role).to_dict()

    # Enforce approval boundary.
    if intent == "billing question" and action == "change plan":
        return request_plan_change_approval(case_id, role).to_dict()

    # Fail-closed default for any other combination.
    return deny_action(
        case_id,
        f"Constraint violation: combination intent='{intent}', action='{action}' is not permitted.",
    ).to_dict()


def run_batch(input_csv: Path, output_json: Path, output_csv: Path) -> List[Dict[str, Any]]:
    """Read original practice CSV, evaluate all records, and write working outputs."""
    results: List[Dict[str, Any]] = []
    with input_csv.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            evaluation = evaluate_case(row)
            expected = row.get("expected_decision", "")
            evaluation["expected_decision"] = expected
            evaluation["matches_expected"] = evaluation["decision"] == expected
            results.append(evaluation)

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    fieldnames = [
        "case_id",
        "tool_id",
        "decision",
        "expected_decision",
        "matches_expected",
        "status",
        "requires_approval",
        "mutated_state",
        "reason",
    ]
    with output_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    return results


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    in_csv = base_dir / "data" / "original" / "practice-data.csv"
    out_json = base_dir / "outputs" / "triage_results.json"
    out_csv = base_dir / "outputs" / "triage_results.csv"

    batch_results = run_batch(in_csv, out_json, out_csv)
    matched = sum(1 for r in batch_results if r["matches_expected"])
    print(f"Processed {len(batch_results)} records from {in_csv.name}: {matched}/{len(batch_results)} matched expected_decision.")
