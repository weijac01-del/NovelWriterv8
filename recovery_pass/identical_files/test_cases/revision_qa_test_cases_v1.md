# Revision QA Test Cases v1

## Module QA Goal
Validate feedback packets used to drive revision planning.

## Test Case Table

| ID | Objective | Fixture | Expected Result / Failures | Severity | Remediation |
| --- | --- | --- | --- | --- | --- |
| REV-001 | Accept a valid feedback packet. | `fixtures/golden/feedback_packet_valid_02.md` | Pass: no schema violations. | low | None required. |
| REV-002 | Reject feedback items missing required fields. | `fixtures/edge_cases/feedback_packet_invalid_item_missing_field_01.md` | Fail: `feedback_items[].recommendation` missing. | medium | Provide a recommendation for each feedback item. |
| REV-003 | Reject feedback packets with non-array `feedback_items`. | `fixtures/edge_cases/feedback_packet_invalid_items_type_01.md` | Fail: `feedback_items` must be an array. | medium | Wrap items in an array. |

## Coverage Map
- `FeedbackItem` required fields.
- `feedback_items` type validation.

## Repo Basis
- `03_PIPELINE/schemas/feedback_packet.schema.json` required fields and `FeedbackItem` definition.

## Assumptions
None.
