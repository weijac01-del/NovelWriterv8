---
title: "Seed Packet Canonical Schema"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Seed Packet Canonical Schema

## Purpose
Define the minimal, variable-first seed inputs that initialize the ideation pipeline before any concept expansion. The packet captures constraints, market intent, and high-level hooks without locking the Novel Spec.

## Scope
Seed Packets are created from user inputs or curated briefs and are used to generate Concept Packets. They must be provenance-safe and fully traceable.

## Stable ID Rules
- **id format:** `seed_<slug>_<YYYYMMDD>_<seq>`
- **id immutability:** IDs never change after creation.
- **source_refs:** required for every external input.

## Versioning Rules
- Semantic versioning `MAJOR.MINOR.PATCH`.
- Increment **MAJOR** for breaking field changes, **MINOR** for additive fields, **PATCH** for clarifications.

## Traceability Requirements
- Each Seed Packet must reference its ingestion manifest and source rights flags.
- All downstream packets must include `parent_seed_id`.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `seed_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | Must be <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | Must be >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | Must follow MAJOR.MINOR.PATCH | Schema version |
| source_refs | array | URIs/paths | yes | [] | Each entry must resolve | Provenance pointers |
| rights_flags | array | controlled | yes | [] | Must align with rights policy | Rights/compliance flags |
| tags | array | controlled | no | [] | Must use tag taxonomy | Topical labels |
| status | string | draft/active/retired | yes | draft | Must be valid status | Lifecycle state |
| parent_seed_id | string | `seed_*` | no | null | Required if derived | Traceability chain |
| market_region | string | US/UK/Global | yes | US | Must be supported | Market intent |
| genre_targets | array | controlled | yes | [] | At least one genre | Genre orientation |
| audience_age_band | string | MG/YA/NA/Adult | yes | Adult | Must be allowed | Audience target |
| content_safety_level | string | low/medium/high | yes | medium | Must be allowed | Safety posture |
| hook_sentence | string | free text | yes | n/a | <= 300 chars | One-sentence hook |
| tropes_included | array | controlled | no | [] | Use taxonomy | Optional tropes |
| tropes_excluded | array | controlled | no | [] | Use taxonomy | Avoidance list |
| constraints | object | key/value | no | {} | Keys must be defined | Constraint bundle |
| success_criteria | array | free text | no | [] | Each <= 200 chars | Measures of success |

## Validation Rules
- `hook_sentence` is required and must be concise.
- `genre_targets` must include at least one primary genre.
- `rights_flags` must be set before any downstream processing.

## Invariants
- Seed Packets cannot lock or alter the Novel Spec.
- Every Seed Packet must have a provenance trail.

## Common Failure Modes
- Missing provenance for user-supplied briefs.
- Overly broad hooks that prevent concept differentiation.
- Invalid or missing rights flags.
