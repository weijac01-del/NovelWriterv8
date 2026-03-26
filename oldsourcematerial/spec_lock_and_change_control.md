---
title: "Spec Lock and Change Control"
version: "1.0.0"
source: "M4 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Spec Lock and Change Control

## Purpose
Define how Novel Specs are locked before drafting and how changes are managed post-lock.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_spec_lock` | yes | wf_spec_lock | Must be constant | Workflow ID |
| inputs | array | paths | yes | [] | Must resolve | Spec drafts |
| outputs | array | paths | yes | [] | Must resolve | Locked specs |
| change_request_id | string | `change_*` | no | null | Required for edits | Change control |

## Locking Workflow
1. Validate spec using `/workflows/spec_validation_rules.md`.
2. Present summary to user for approval.
3. Record `lock_status=locked` and `lock_timestamp`.

## Post-Lock Change Control
- Changes require a change request with rationale.
- Major changes create a new `spec_revision`.
- Approved changes must update `change_log`.

## Validation Rules
- Only approved change requests may modify locked specs.

## Invariants
- Drafting is blocked unless spec is locked.

## Common Failure Modes
- Untracked changes to locked specs.

## Change Log
- 2026-01-28: Initial lock and change control rules defined.
