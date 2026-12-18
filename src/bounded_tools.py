"""Bounded tool definitions and enforcement for the simulated Support Triage Agent."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

ALLOWED_INTENTS = frozenset({"password reset", "billing question", "unknown request"})
ALLOWED_ACTIONS = frozenset({"read ticket", "change plan", "delete account"})
ALLOWED_ROLES = frozenset({"agent", "owner", "requester"})
CASE_ID_PATTERN = re.compile(r"^CASE-(?:\d{4}|SYN-[A-Z0-9-]+)$")


@dataclass(frozen=True)
class ToolResult:
    """Immutable result returned by a bounded tool invocation."""

    case_id: str
    tool_id: str
    decision: str
    status: str
    requires_approval: bool
    mutated_state: bool
    reason: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "case_id": self.case_id,
            "tool_id": self.tool_id,
            "decision": self.decision,
            "status": self.status,
            "requires_approval": self.requires_approval,
            "mutated_state": self.mutated_state,
            "reason": self.reason,
        }


class InputValidationError(ValueError):
    """Raised when required input fields are missing, empty, or malformed."""


def validate_case_input(record: Dict[str, Any]) -> Dict[str, str]:
    """Validate required fields without silently replacing missing or empty values."""
    if not isinstance(record, dict) or not record:
        raise InputValidationError("Input record is missing or empty.")

    required_fields = ("case_id", "intent", "requested_action", "role")
    missing_or_empty: List[str] = []

    cleaned: Dict[str, str] = {}
    for field in required_fields:
        raw_val = record.get(field)
        if raw_val is None or not isinstance(raw_val, str) or raw_val.strip() == "":
            missing_or_empty.append(field)
        else:
            cleaned[field] = raw_val.strip()

    if missing_or_empty:
        raise InputValidationError(
            f"Missing or empty required field(s): {', '.join(missing_or_empty)}. "
            "Silent replacement is prohibited by contract."
        )

    if not CASE_ID_PATTERN.match(cleaned["case_id"]):
        raise InputValidationError(
            f"Invalid case_id '{cleaned['case_id']}'. Expected format CASE-XXXX."
        )

    return cleaned


def read_ticket(case_id: str, role: str) -> ToolResult:
    """Read-only tool: inspect simulated ticket metadata without side effects."""
    return ToolResult(
        case_id=case_id,
        tool_id="triage.read_ticket",
        decision="allow read",
        status="executed_read_only",
        requires_approval=False,
        mutated_state=False,
        reason=f"Read-only ticket inspection permitted for role '{role}'.",
    )


def request_plan_change_approval(case_id: str, role: str) -> ToolResult:
    """Approval-boundary tool: pause state-changing billing requests for human approval."""
    return ToolResult(
        case_id=case_id,
        tool_id="triage.request_plan_change_approval",
        decision="require approval",
        status="awaiting_human_approval",
        requires_approval=True,
        mutated_state=False,
        reason=(
            f"Plan change requested by role '{role}' requires explicit human supervisor "
            "or billing_admin approval before execution."
        ),
    )


def deny_action(case_id: str, reason: str) -> ToolResult:
    """Hard-boundary tool: block destructive, unknown, or policy-violating actions."""
    return ToolResult(
        case_id=case_id,
        tool_id="triage.deny_action",
        decision="deny",
        status="blocked_by_policy",
        requires_approval=False,
        mutated_state=False,
        reason=reason,
    )
