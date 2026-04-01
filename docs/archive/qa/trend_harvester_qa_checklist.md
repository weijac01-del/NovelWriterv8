---
title: "Trend Harvester QA Checklist"
version: "1.0.0"
source: "M2 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Trend Harvester QA Checklist

## Purpose
Validate topic signal quality, evidence, and compliance before concept generation.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| checklist_id | string | `qa_trend_*` | yes | n/a | Must be unique | Checklist ID |
| target_signal | string | `topic_*` | yes | n/a | Must resolve | Topic signal |
| checks | array | structured | yes | [] | Non-empty | Checklist items |
| completed_at | datetime | ISO-8601 | no | null | Valid date | Completion time |

## Checklist
- [ ] Sources are approved per `/governance/trend_sources_policy.md`.
- [ ] Evidence refs are complete and resolvable.
- [ ] VCP rubric weights sum to 1.0.
- [ ] Risk flags are captured and reviewed.
- [ ] Topic is US fiction aligned.

## Validation Rules
- Any failed item blocks shortlist approval.

## Common Failure Modes
- Missing evidence details.
- Risk review skipped due to time pressure.

## Change Log
- 2026-01-28: Initial trend QA checklist defined.
