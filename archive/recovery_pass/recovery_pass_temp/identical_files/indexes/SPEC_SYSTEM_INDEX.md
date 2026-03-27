---
title: "Spec System Index"
version: "1.0.0"
source: "M4 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Spec System Index

## Purpose
Index spec building, validation, and locking artifacts.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| index_id | string | `index_spec` | yes | index_spec | Must be constant | Index ID |
| entries | array | paths | yes | [] | Must resolve | Spec artifacts |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Index update |

## Index
- `/workflows/concept_pipeline.md` — Concept pipeline.
- `/workflows/spec_builder_rules.md` — Spec builder mapping rules.
- `/workflows/spec_validation_rules.md` — Validation checks.
- `/workflows/spec_lock_and_change_control.md` — Locking workflow.
- `/qa/spec_pipeline_qa_checklist.md` — QA checklist.

## Change Log
- 2026-01-28: Initial spec system index created.
