# Draft QA Test Cases v1

## Module QA Goal
Validate draft chapter packets and their linkage to QA results outputs.

## Test Case Table

| ID | Objective | Fixture | Expected Result / Failures | Severity | Remediation |
| --- | --- | --- | --- | --- | --- |
| DRF-001 | Accept a well-formed chapter packet. | `fixtures/golden/chapter_packet_valid_01.md` | Pass: assumed chapter packet schema valid. | low | None required. |
| DRF-002 | Reject chapter packets missing chapter content. | `fixtures/edge_cases/chapter_packet_invalid_missing_content_01.md` | Fail: missing assumed `content`. | high | Provide chapter `content`. |
| DRF-003 | Reject chapter packets with malformed QA results IDs. | `fixtures/edge_cases/chapter_packet_invalid_qa_id_pattern_01.md` | Fail: `qa_results_id` fails assumed ID pattern. | medium | Use uppercase, hyphenated IDs (e.g., `QA-000001`). |
| DRF-004 | Accept QA results that correspond to a chapter draft. | `fixtures/golden/qa_results_valid_01.md` | Pass: QA results schema valid for chapter link. | low | None required. |

## Coverage Map
- Assumed chapter packet required fields (`content`, `chapter_number`, `qa_results_id`).
- QA results schema validation for draft outputs.

## Repo Basis
- `03_PIPELINE/schemas/qa_results.schema.json` for QA results structure.
- No chapter packet schema exists in `03_PIPELINE/schemas/`; coverage uses assumed fields.

## Assumptions
- Chapter packets include `metadata`, `chapter_number`, `chapter_title`, `pov`, `summary`, `content`, `continuity_updates`, and `qa_results_id`.
- `qa_results_id` follows the base ID pattern from other schemas.
