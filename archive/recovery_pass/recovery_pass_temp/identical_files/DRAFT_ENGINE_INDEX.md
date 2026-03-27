---
title: "Draft Engine Index"
version: "1.0.0"
source: "M5 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Draft Engine Index

## Purpose
Index all draft engine workflows and QA artifacts.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| index_id | string | `index_draft` | yes | index_draft | Must be constant | Index ID |
| entries | array | paths | yes | [] | Must resolve | Draft artifacts |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Index update |

## Index
- `/workflows/draft_engine_chapter_loop.md` — Chapter loop workflow.
- `/schemas/chapter_packet.md` — Chapter packet schema.
- `/qa/draft_engine_qa_suite.md` — Draft engine QA suite.
- `/workflows/continuity_update_rules.md` — Continuity updates.
- `/governance/drafting_logging_and_traceability.md` — Logging policy.

## Change Log
- 2026-01-28: Initial draft engine index created.
