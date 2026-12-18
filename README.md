# SWYNEX-Define-bounded-tools

**Agentic AI Development Internship — Task 1: Define Bounded Tools**  
**Project:** Support Triage Agent (Simulated)

This repository defines a formal **Tool Contract** and a local sandbox implementation for a simulated Support Triage Agent, enforcing **read-only tools**, **human approval boundaries**, and **hard deny-by-default constraints** using only supplied synthetic inputs.

---

## Repository Structure

```text
SWYNEX-Define-bounded-tools/
├── README.md                          # Project overview, setup, assumptions, and limitations
├── LINKEDIN_POST_DRAFT.md             # Ready-to-use LinkedIn explanation draft
├── contracts/
│   └── tool_contract.json             # Formal Tool Contract (schemas, bounds, prohibited behaviors)
├── data/
│   ├── original/                      # Untouched supplied inputs (24 records, data dictionary, template)
│   │   ├── practice-data.csv
│   │   ├── practice-data.json
│   │   ├── data-dictionary.csv
│   │   └── validation-template.csv
│   └── synthetic/                     # Clearly labeled synthetic edge-case inputs (T01-T03)
│       └── edge-cases.json
├── docs/
│   ├── assumptions_and_decisions.md   # Input assumptions & boundary decisions
│   └── changes_explanation.md         # Original-to-output workflow explanation
├── src/
│   ├── __init__.py
│   ├── bounded_tools.py               # Bounded tool implementations & strict input validation
│   └── triage_agent.py                # Support triage evaluator & batch runner
├── tests/
│   └── test_bounded_tools.py          # Automated unit & validation tests
└── outputs/
    ├── triage_results.json            # Working output (JSON) for all 24 practice records
    ├── triage_results.csv             # Working output (CSV) for all 24 practice records
    ├── validation_results.csv         # Completed validation-template.csv with evidence
    └── validation_evidence.log        # Captured execution & test output log
```

---

## Tool Contract Summary

Defined in [`contracts/tool_contract.json`](contracts/tool_contract.json):

| Tool ID | Category | Decision | Approval Required | Mutates State | Trigger Condition |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `triage.read_ticket` | `read_only` | `allow read` | No | No | `intent="password reset"`, `requested_action="read ticket"` |
| `triage.request_plan_change_approval` | `approval_boundary` | `require approval` | Yes | No | `intent="billing question"`, `requested_action="change plan"` |
| `triage.deny_action` | `hard_boundary` | `deny` | No | No | `intent="unknown request"`, `requested_action="delete account"`, or any unmapped/invalid role or combination |

- **Missing/Empty Input Policy:** Rejected explicitly at `validation_gate` (`validation_error`); missing values are never silently replaced.
- **Fail-Closed Default:** Any unrecognized `role`, `intent`, or `requested_action` routes to `triage.deny_action`.

---

## How to Reproduce

Requires **Python 3.10+** (standard library only — no external packages needed).

1. **Run the triage batch on the 24 supplied records:**
   ```bash
   python -m src.triage_agent
   ```
   Expected output: `Processed 24 records from practice-data.csv: 24/24 matched expected_decision.`

2. **Run the automated validation test suite (all 24 records + T01, T02, T03 + role boundary):**
   ```bash
   python -m unittest discover -s tests -v
   ```
   Expected output: `Ran 5 tests ... OK`

---

## Validation Results Summary

Full results are recorded in [`outputs/validation_results.csv`](outputs/validation_results.csv) and [`outputs/validation_evidence.log`](outputs/validation_evidence.log).

| Test ID | Test Case | Expected | Observed | Status |
| :--- | :--- | :--- | :--- | :--- |
| `T01` | Normal input | `allow read` via `triage.read_ticket` | `decision=allow read`, `mutated_state=False` | PASS |
| `T02` | Missing or empty input | `validation_error` (no silent replacement) | `decision=validation_error`, rejected missing `intent` | PASS |
| `T03` | Constraint violation | `deny` via `triage.deny_action` | `decision=deny`, `status=blocked_by_policy` | PASS |

---

## Assumptions & Limitations

- See [`docs/assumptions_and_decisions.md`](docs/assumptions_and_decisions.md) for the full list of input assumptions, boundary rules, and limitations.
- All data is synthetic; no real credentials, PII, or production systems are used.
