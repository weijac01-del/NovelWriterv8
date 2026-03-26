---
title: "Drafting Logging and Traceability"
version: "1.0.0"
source: "M5 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Drafting Logging and Traceability

## Purpose
Define logging requirements to trace chapter decisions back to spec variables and inputs.

## Logging Requirements
- Record `spec_id`, `spec_revision`, and `style_palette_id` for each chapter.
- Store `chapter_packet_id` and QA results IDs.
- Maintain generation parameters and regeneration attempts.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| log_id | string | `log_*` | yes | n/a | Must be unique | Log ID |
| chapter_ref | string | path/URI | yes | n/a | Must resolve | Chapter file |
| spec_id | string | `spec_*` | yes | n/a | Must resolve | Spec reference |
| spec_revision | string | `r<NN>` | yes | n/a | Must match | Spec revision |
| qa_result_id | string | `qa_*` | yes | n/a | Must resolve | QA reference |
| regeneration_count | integer | 0-5 | yes | 0 | Range 0-5 | Retry count |

## Validation Rules
- Logs are append-only and immutable.

## Invariants
- Every chapter must have a log entry before export.

## Common Failure Modes
- Missing QA references in logs.

## Change Log
- 2026-01-28: Initial drafting logging policy defined.
