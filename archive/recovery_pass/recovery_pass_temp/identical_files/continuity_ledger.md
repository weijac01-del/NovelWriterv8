---
title: "Continuity Ledger Canonical Schema"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Continuity Ledger Canonical Schema

## Purpose
Track evolving story facts to maintain continuity across chapters and revisions.

## Scope
Continuity entries are updated after each chapter and must remain aligned with the locked Novel Spec.

## Stable ID Rules
- **id format:** `continuity_<slug>_<YYYYMMDD>_<seq>`
- Each entry has a stable `fact_id` used across revisions.

## Versioning Rules
- Schema uses SemVer; ledger entries use `entry_version`.

## Traceability Requirements
- Each entry must include `chapter_ref` and `evidence_excerpt`.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `continuity_*` | yes | n/a | Must match ID format | Ledger identifier |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | SemVer format | Schema version |
| source_refs | array | URIs/paths | yes | [] | Non-empty | Provenance |
| rights_flags | array | controlled | yes | [] | Must be set | Rights controls |
| tags | array | controlled | no | [] | Must use taxonomy | Labels |
| status | string | active/retired | yes | active | Valid status | Lifecycle |
| fact_id | string | `fact_*` | yes | n/a | Must be stable | Fact identifier |
| entry_version | string | `v<NN>` | yes | v01 | Increment on change | Entry version |
| fact_type | string | character/world/plot/item | yes | n/a | Allowed set | Fact category |
| fact_statement | string | free text | yes | n/a | <= 300 chars | Continuity fact |
| chapter_ref | string | path/URI | yes | n/a | Must resolve | Origin chapter |
| evidence_excerpt | string | free text | yes | n/a | <= 400 chars | Supporting text |
| effective_status | string | canonical/retconned | yes | canonical | Allowed set | Canon status |
| conflicts_with | array | `fact_*` | no | [] | Must resolve | Conflict links |

## Validation Rules
- `fact_id` must persist across revisions.
- `conflicts_with` requires resolution notes in change log.

## Invariants
- Continuity ledger is updated after each chapter completion.
- Retconned facts remain stored but marked `effective_status=retconned`.

## Common Failure Modes
- Missing evidence excerpts.
- Conflicts without resolution metadata.
