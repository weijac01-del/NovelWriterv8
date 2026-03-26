# Spec QA Test Cases v1

## Module QA Goal
Validate concept packet payloads used to generate novel specifications.

## Test Case Table

| ID | Objective | Fixture | Expected Result / Failures | Severity | Remediation |
| --- | --- | --- | --- | --- | --- |
| SPC-001 | Accept a valid concept packet. | `fixtures/golden/concept_packet_valid_01.md` | Pass: no schema violations. | low | None required. |
| SPC-002 | Reject concept packets missing the trope bundle. | `fixtures/edge_cases/concept_packet_invalid_missing_trope_bundle_01.md` | Fail: missing `trope_bundle`. | high | Provide a complete `trope_bundle` with `must`, `prefer`, `avoid`. |
| SPC-003 | Reject concept packets with invalid style palette IDs. | `fixtures/edge_cases/concept_packet_invalid_style_id_01.md` | Fail: `recommended_style_palette_id` pattern violation. | medium | Use uppercase, hyphenated IDs (e.g., `STYLE-000001`). |

## Coverage Map
- `trope_bundle` required object.
- `recommended_style_palette_id` pattern.

## Repo Basis
- `03_PIPELINE/schemas/concept_packet.schema.json` required fields and patterns.

## Assumptions
None.
