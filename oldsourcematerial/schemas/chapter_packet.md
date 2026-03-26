---
title: "Chapter Packet Canonical Schema"
version: "1.0.0"
source: "M5 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Chapter Packet Canonical Schema

## Purpose
Provide the structured inputs required for each chapter draft iteration.

## Scope
Chapter Packets are created per chapter and must reference the locked Novel Spec and current Continuity Ledger.

## Stable ID Rules
- **id format:** `chapter_packet_<slug>_<YYYYMMDD>_<seq>`

## Versioning Rules
Semantic versioning for schema; chapter packets use `packet_version`.

## Traceability Requirements
- Must reference `spec_id`, `spec_revision`, and `continuity_ledger_id`.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `chapter_packet_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | SemVer format | Schema version |
| source_refs | array | URIs/paths | yes | [] | Non-empty | Provenance |
| rights_flags | array | controlled | yes | [] | Must be set | Rights controls |
| tags | array | controlled | no | [] | Must use taxonomy | Labels |
| status | string | draft/active/retired | yes | draft | Valid status | Lifecycle |
| packet_version | string | `v<NN>` | yes | v01 | Increment on change | Packet version |
| spec_id | string | `spec_*` | yes | n/a | Must resolve | Locked spec |
| spec_revision | string | `r<NN>` | yes | n/a | Must match spec | Spec revision |
| continuity_ledger_id | string | `continuity_*` | yes | n/a | Must resolve | Continuity reference |
| chapter_number | integer | 1-200 | yes | n/a | Positive integer | Chapter index |
| chapter_goal | string | free text | yes | n/a | <= 300 chars | Intent |
| scene_outline | array | structured | yes | [] | Non-empty | Scene list |
| constraints | object | structured | no | {} | Must align with spec | Chapter constraints |

## Validation Rules
- `scene_outline` must include opening and closing beats.

## Invariants
- Chapter packets must not modify spec fields.

## Common Failure Modes
- Missing continuity references.
