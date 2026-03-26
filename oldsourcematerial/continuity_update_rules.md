---
title: "Continuity Update Rules"
version: "1.0.0"
source: "M5 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Continuity Update Rules

## Purpose
Define when and how to update the Continuity Ledger after each chapter.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_continuity_update` | yes | wf_continuity_update | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Chapter outputs |
| outputs | array | paths | yes | [] | Must resolve | Ledger updates |
| qa_suite | string | path | yes | /qa/draft_engine_qa_suite.md | Must resolve | QA reference |

## Rules
- Extract new facts and update `fact_id` entries.
- If a fact changes, mark previous entry as `retconned` and create a new version.
- Link every update to `chapter_ref` and `evidence_excerpt`.

## Validation Rules
- Conflicts must be flagged and resolved within the same revision cycle.

## Invariants
- Ledger updates cannot modify locked spec values.

## Common Failure Modes
- Missing evidence excerpts for new facts.

## Change Log
- 2026-01-28: Initial continuity update rules defined.
