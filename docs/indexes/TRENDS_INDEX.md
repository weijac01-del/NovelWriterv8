---
title: "Trends System Index"
version: "1.0.0"
source: "M2 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Trends System Index

## Purpose
Index all trend harvesting artifacts and how they connect to concept generation.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| index_id | string | `index_trends` | yes | index_trends | Must be constant | Index ID |
| entries | array | paths | yes | [] | Must resolve | Trend artifacts |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Index update |

## Index
- `/schemas/topic_signal.md` — Topic Signal schema.
- `/rubrics/vcp_scoring_rubric.md` — VCP scoring rubric.
- `/workflows/trend_harvester_workflow.md` — Trend harvesting workflow.
- `/governance/trend_sources_policy.md` — Approved source policy.
- `/qa/trend_harvester_qa_checklist.md` — QA checklist.

## Change Log
- 2026-01-28: Initial trends index created.
