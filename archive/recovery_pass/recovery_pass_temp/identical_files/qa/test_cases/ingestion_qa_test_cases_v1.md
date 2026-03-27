# Ingestion QA Test Cases v1

## Module QA Goal
Validate that inbound packets conform to their JSON schema requirements before entering the pipeline.

## Test Case Table

| ID | Objective | Fixture | Expected Result / Failures | Severity | Remediation |
| --- | --- | --- | --- | --- | --- |
| ING-001 | Accept a valid seed packet payload. | `fixtures/golden/seed_packet_valid_01.md` | Pass: no validation errors. | low | None required. |
| ING-002 | Reject seed packets missing required arrays. | `fixtures/edge_cases/seed_packet_invalid_missing_fields_01.md` | Fail: missing `themes` and `characters`. | high | Require authors to supply required arrays. |
| ING-003 | Accept a valid research packet payload. | `fixtures/golden/research_packet_valid_01.md` | Pass: no validation errors. | low | None required. |
| ING-004 | Reject research packets with malformed nested sources. | `fixtures/edge_cases/research_packet_invalid_source_missing_field_01.md` | Fail: `sources[].citation` missing. | medium | Populate `citation` for each `sources` entry. |
| ING-005 | Accept a valid feedback packet payload. | `fixtures/golden/feedback_packet_valid_01.md` | Pass: no validation errors. | low | None required. |
| ING-006 | Reject feedback packets missing `feedback_source`. | `fixtures/edge_cases/feedback_packet_invalid_missing_source_01.md` | Fail: missing `feedback_source`. | medium | Provide the feedback origin string. |

## Coverage Map
- Seed Packet required fields and metadata patterns.
- Research Packet `ResearchSource` required fields.
- Feedback Packet required fields and `FeedbackItem` structure.

## Repo Basis
- `03_PIPELINE/schemas/seed_packet.schema.json` required fields and metadata patterns.
- `03_PIPELINE/schemas/research_packet.schema.json` required fields and `ResearchSource` definitions.
- `03_PIPELINE/schemas/feedback_packet.schema.json` required fields and `FeedbackItem` definitions.

## Assumptions
None.
