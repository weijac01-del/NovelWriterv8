---
title: "Spec Validation Rules"
version: "1.0.0"
source: "M4 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Spec Validation Rules

## Purpose
Define completeness, consistency, and compliance checks for Novel Specs prior to locking.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_spec_validation` | yes | wf_spec_validation | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Spec drafts |
| outputs | array | paths | yes | [] | Must resolve | QA results |
| qa_suite | string | path | yes | /schemas/qa_results.md | Must resolve | QA schema |

## Validation Checks
- Required fields complete (see `/schemas/novel_spec.md`).
- Consistency between genre, pacing, and word count.
- Content rating vs. compliance flags.
- Style palette approval status.

## Error Remediation Playbook
- **Missing required fields:** return to spec builder with a field-level checklist.
- **Inconsistent pacing/length:** adjust pacing profile or word count target.
- **Compliance mismatch:** update content rating or revise flagged elements.
- **Style palette not approved:** route through style review workflow.

## Validation Rules
- Any failed check blocks spec locking.
- Warnings require user confirmation and documented rationale.

## Invariants
- A spec cannot enter drafting unless it passes validation.

## Common Failure Modes
- Missing style palette approval.
- Word count target incompatible with structure model.

## Change Log
- 2026-01-28: Initial spec validation rules defined.
