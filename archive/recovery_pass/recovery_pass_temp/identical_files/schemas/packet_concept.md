---
title: "Concept Packet Canonical Schema"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Concept Packet Canonical Schema

## Purpose
Capture a structured concept derived from a Seed Packet or Topic Signal, ready for spec building and validation.

## Scope
Concept Packets provide a bridge between ideation and the locked Novel Spec. They must remain variable-first and avoid premature locking.

## Stable ID Rules
- **id format:** `concept_<slug>_<YYYYMMDD>_<seq>`
- Must include `parent_seed_id` or `topic_signal_id`.

## Versioning Rules
Semantic versioning with full change log entries in manifests.

## Traceability Requirements
- Maintain references to all upstream sources and scoring artifacts.
- Record selection rationale and rejected alternatives.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `concept_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | SemVer format | Schema version |
| source_refs | array | URIs/paths | yes | [] | Non-empty | Provenance |
| rights_flags | array | controlled | yes | [] | Must be set | Rights controls |
| tags | array | controlled | no | [] | Must use taxonomy | Labels |
| status | string | draft/active/retired | yes | draft | Valid status | Lifecycle |
| parent_seed_id | string | `seed_*` | no | null | Required if from seed | Traceability |
| topic_signal_id | string | `topic_*` | no | null | Required if from trend | Traceability |
| logline | string | free text | yes | n/a | <= 300 chars | High-level story idea |
| genre_primary | string | controlled | yes | n/a | Must be allowed | Primary genre |
| genre_secondary | array | controlled | no | [] | Allowed list | Secondary genres |
| setting | object | structured | yes | n/a | Must include place/time | World/setting |
| protagonist | object | structured | yes | n/a | Must include goal/flaw | Lead summary |
| antagonist_force | object | structured | yes | n/a | Must include opposition | Conflict driver |
| core_conflict | string | free text | yes | n/a | <= 400 chars | Central conflict |
| stakes | string | free text | yes | n/a | <= 300 chars | Consequences |
| unique_angles | array | free text | no | [] | Each <= 120 chars | Differentiators |
| comparables | array | controlled/free | no | [] | No living-author imitation | Market comps |
| audience_positioning | string | free text | yes | n/a | <= 200 chars | Market positioning |
| vcp_score | number | 0-100 | no | null | 0-100 | Commercial score |
| risk_flags | array | controlled | no | [] | Use risk taxonomy | Compliance risks |

## Validation Rules
- Must reference either `parent_seed_id` or `topic_signal_id`.
- `genre_primary`, `logline`, `core_conflict`, and `stakes` are required.
- If `comparables` include living authors, tag `risk_flags: living_author_similarity`.

## Invariants
- Concept Packets must not lock any Novel Spec field.
- Rights flags must be inherited from all sources.

## Common Failure Modes
- Missing or conflicting genre fields.
- Over-reliance on comp titles without differentiation.
- Concept derived from unapproved sources.
