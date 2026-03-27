# Trend QA Test Cases v1

## Module QA Goal
Validate topic signal payloads used for trend analysis and ranking.

## Test Case Table

| ID | Objective | Fixture | Expected Result / Failures | Severity | Remediation |
| --- | --- | --- | --- | --- | --- |
| TRD-001 | Accept a well-formed topic signal payload. | `fixtures/golden/topic_signal_valid_01.md` | Pass: all assumed fields present. | low | None required. |
| TRD-002 | Reject topic signals missing a required summary. | `fixtures/edge_cases/topic_signal_invalid_missing_summary_01.md` | Fail: missing assumed `signal_summary`. | medium | Provide a concise `signal_summary`. |
| TRD-003 | Reject topic signals with out-of-range scores. | `fixtures/edge_cases/topic_signal_invalid_score_range_01.md` | Fail: assumed `score` must be 0.0–1.0. | medium | Normalize scores to the expected range. |

## Coverage Map
- Assumed topic signal required fields: `signal_title`, `signal_summary`, `rationale`, `score`, `risk_flags`, `sources`.

## Repo Basis
- No topic signal schema exists in `03_PIPELINE/schemas/`; test coverage is based on assumed fields aligned to trend signal descriptions in project documentation.

## Assumptions
- Topic signal payloads include `metadata` plus `signal_title`, `signal_summary`, `rationale`, `score`, `risk_flags`, and `sources`.
- `score` is normalized between 0.0 and 1.0.
