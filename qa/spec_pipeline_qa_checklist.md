---
title: "Spec Pipeline QA Checklist"
version: "1.0.0"
source: "M4 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Spec Pipeline QA Checklist

## Purpose
Ensure Concept-to-Spec pipeline outputs are valid and lock-ready.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| checklist_id | string | `qa_spec_*` | yes | n/a | Must be unique | Checklist ID |
| target_spec | string | `spec_*` | yes | n/a | Must resolve | Spec reference |
| checks | array | structured | yes | [] | Non-empty | Checklist items |
| completed_at | datetime | ISO-8601 | no | null | Valid date | Completion time |

## Checklist
- [ ] Concept Packet provenance verified.
- [ ] Style palette approved.
- [ ] Spec validation checks pass.
- [ ] Lock approval recorded.

## Validation Rules
- Any failed item blocks spec lock.

## Common Failure Modes
- Missing style palette approval.

## Change Log
- 2026-01-28: Initial spec pipeline QA checklist defined.
