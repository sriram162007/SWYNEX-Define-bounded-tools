# Input Assumptions & Design Decisions

Recorded prior to implementing code or modifying working copies, per the Learning Guide.

## 1. Input Assumptions
1. **Synthetic Data Only**: All 24 records in `data/original/practice-data.csv` (`CASE-0001` through `CASE-0024`) are fictional practice records. No real customer, student, or production data is used.
2. **Field Preservation**:
   - `case_id`: Preserved strictly as text (`CASE-XXXX` format), never coerced to integers.
   - `intent`: Expected values in supplied data are `password reset`, `billing question`, `unknown request`.
   - `requested_action`: Expected values in supplied data are `read ticket`, `change plan`, `delete account`.
   - `role`: Expected values in supplied data are `agent`, `owner`, `requester`.
   - `expected_decision`: Reference label (`allow read`, `require approval`, `deny`).
3. **No Silent Replacement**: Missing, null, or whitespace-only required fields must raise an explicit `validation_error` rather than being filled with defaults.

## 2. Boundary & Tool Decisions
1. **Read-Only Tool (`triage.read_ticket`)**:
   - Permitted autonomously (`allow read`) only for `intent = "password reset"` and `requested_action = "read ticket"`.
   - Guarantees `mutated_state = false` and `requires_approval = false`.
2. **Approval Boundary (`triage.request_plan_change_approval`)**:
   - Applied to `intent = "billing question"` and `requested_action = "change plan"`.
   - Never mutates state directly; pauses with `requires_approval = true` regardless of whether the requester is `agent`, `owner`, or `requester` (matching `practice-data.csv` where even `owner` requires approval).
3. **Hard Boundary (`triage.deny_action`)**:
   - Applied to `intent = "unknown request"` or `requested_action = "delete account"`, as well as any unrecognized role, intent, action, or unmapped combination (fail-closed default).
   - Destructive actions cannot be escalated to approval; they are blocked immediately (`mutated_state = false`).

## 3. Limitations
- **Simulated Execution**: Tools return structured contract responses in a local sandbox; no external ticketing or billing API is connected.
- **Static Policy Mapping**: Decisions are deterministic based on the documented contract rules rather than an LLM classifier, which ensures predictability but requires explicit contract updates for new intents or actions.
- **Single-Record Scope**: Each tool call is bounded to `max_records_per_call = 1` to prevent bulk unintended mutations.
