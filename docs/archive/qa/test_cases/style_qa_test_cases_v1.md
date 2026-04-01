# Style QA Test Cases v1

## Module QA Goal
Ensure style-related QA outputs conform to the QA Results schema so downstream consumers can trust pass/fail signals.

## Test Case Table

| ID | Objective | Fixture | Expected Result / Failures | Severity | Remediation |
| --- | --- | --- | --- | --- | --- |
| STY-001 | Accept a QA results payload with mixed pass/fail checks. | `fixtures/golden/qa_results_valid_02.md` | Pass: QA results schema valid. | low | None required. |
| STY-002 | Reject QA results with invalid overall status values. | `fixtures/edge_cases/qa_results_invalid_overall_status_01.md` | Fail: `overall_status` must be `pass` or `fail`. | high | Normalize `overall_status` to the enum values. |
| STY-003 | Reject QA results missing required check fields. | `fixtures/edge_cases/qa_results_invalid_check_missing_field_01.md` | Fail: `checks[].remediation` missing. | medium | Provide remediation text for each check. |

## Coverage Map
- `QaCheckResult` required fields (`check`, `status`, `severity`, `notes`, `remediation`).
- `overall_status` enum validation.

## Repo Basis
- `03_PIPELINE/schemas/qa_results.schema.json` required fields and enums for QA outputs.

## Assumptions
None.
