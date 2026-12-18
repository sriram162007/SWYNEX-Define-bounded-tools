# Original-to-Output Workflow & Changes Explanation

1. **Original Inputs Preserved (`data/original/`)**:
   - `practice-data.csv`, `practice-data.json`, `data-dictionary.csv`, and `validation-template.csv` were saved untouched in `data/original/`.
2. **Formal Tool Contract (`contracts/tool_contract.json`)**:
   - Defined three bounded tools (`triage.read_ticket`, `triage.request_plan_change_approval`, `triage.deny_action`), explicit field constraints, and fail-closed defaults.
3. **Synthetic Edge Cases (`data/synthetic/edge-cases.json`)**:
   - Added clearly labeled synthetic test cases (`T01` Normal input, `T02` Missing/empty input, `T03` Constraint violation) without modifying the original 24 practice records.
4. **Working Implementation (`src/bounded_tools.py`, `src/triage_agent.py`)**:
   - Built a zero-dependency Python 3.10 evaluator that validates inputs without silent replacement, enforces read-only vs. approval vs. deny boundaries, and writes working outputs to `outputs/triage_results.json` and `outputs/triage_results.csv`.
5. **Validation Evidence (`outputs/validation_results.csv`, `outputs/validation_evidence.log`)**:
   - Executed `python -m src.triage_agent` (24/24 matched `expected_decision`) and `python -m unittest discover -s tests -v` (5/5 tests passed).
