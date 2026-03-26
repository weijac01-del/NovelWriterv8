---
title: "Style System Index"
version: "1.0.0"
source: "M3 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Style System Index

## Purpose
Index all style system components and governance rules.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| index_id | string | `index_style` | yes | index_style | Must be constant | Index ID |
| entries | array | paths | yes | [] | Must resolve | Style artifacts |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Index update |

## Index
- `/schemas/style_palette.md` — Style Palette schema.
- `/workflows/style_capture_workflow.md` — Style extraction workflow.
- `/workflows/style_wizard_flow.md` — User-facing style wizard flow.
- `/qa/style_qa_suite.md` — Style QA suite.
- `/governance/originality_safe_style_policy.md` — Originality-safe policy.

## Change Log
- 2026-01-28: Initial style system index created.
