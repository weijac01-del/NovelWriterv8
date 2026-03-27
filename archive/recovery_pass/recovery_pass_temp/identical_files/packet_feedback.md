---
title: "Feedback Packet Canonical Schema"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Feedback Packet Canonical Schema

## Purpose
Capture structured feedback from users, editors, QA systems, or beta readers for use in revision and improvement cycles.

## Scope
Feedback Packets can apply to concepts, specs, drafts, or exports and must be traceable to the exact artifact version reviewed.

## Stable ID Rules
- **id format:** `feedback_<slug>_<YYYYMMDD>_<seq>`
- Must include `target_ref` and `target_version`.

## Versioning Rules
Semantic versioning aligned with feedback lifecycle.

## Traceability Requirements
- Each feedback item must identify the artifact and version it targets.
- All actionable items must map to a QA issue or revision task.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `feedback_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | SemVer format | Schema version |
| source_refs | array | URIs/paths | yes | [] | Non-empty | Provenance |
| rights_flags | array | controlled | yes | [] | Must be set | Rights controls |
| tags | array | controlled | no | [] | Must use taxonomy | Labels |
| status | string | draft/active/retired | yes | draft | Valid status | Lifecycle |
| target_ref | string | path/URI | yes | n/a | Must resolve | Artifact reference |
| target_version | string | SemVer | yes | n/a | Must be valid | Artifact version |
| feedback_type | string | user/editor/qa/beta | yes | user | Allowed set | Feedback source |
| rating | number | 1-5 | no | null | 1-5 | Optional score |
| summary | string | free text | yes | n/a | <= 500 chars | High-level feedback |
| items | array | structured | yes | [] | Each item required | Detailed feedback |
| action_required | boolean | true/false | yes | true | Must be set | Action flag |

## Validation Rules
- `items` must include at least one actionable or informational entry.
- `target_ref` must point to a specific artifact version.

## Invariants
- Feedback cannot modify artifacts directly; it must generate tasks.

## Common Failure Modes
- Missing target versions causing ambiguous remediation.
- Feedback without actionable detail.
