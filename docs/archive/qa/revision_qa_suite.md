---
title: "Revision QA Suite"
version: "1.0.0"
source: "M6 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Revision QA Suite

## Purpose
Define QA checks for each revision pass.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| suite_id | string | `suite_revision_*` | yes | n/a | Must be unique | Suite identifier |
| target_ref | string | path/URI | yes | n/a | Must resolve | Target artifact |
| checks | array | structured | yes | [] | Non-empty | Check list |
| pass_type | string | developmental/continuity/line | yes | n/a | Allowed set | Pass category |

## QA Checks
- Developmental: structure and pacing alignment.
- Continuity: ledger consistency and fact resolution.
- Line: style palette adherence and clarity.

## Validation Rules
- Any failed check blocks export packaging.

## Common Failure Modes
- Line edits drift from approved style palette.

## Change Log
- 2026-01-28: Initial revision QA suite defined.
