---
title: "Research Packet Canonical Schema"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Research Packet Canonical Schema

## Purpose
Define a normalized, provenance-safe unit of research material used for trend analysis, worldbuilding, or factual grounding.

## Scope
Research Packets can be derived from static corpora or run-specific inputs and must include rights flags and source evidence.

## Stable ID Rules
- **id format:** `research_<slug>_<YYYYMMDD>_<seq>`
- Must include `source_refs` with immutable pointers.

## Versioning Rules
Semantic versioning aligned with ingestion manifests.

## Traceability Requirements
- Every claim in summaries must cite `evidence_refs`.
- Include hash of original source in `source_fingerprint`.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `research_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | SemVer format | Schema version |
| source_refs | array | URIs/paths | yes | [] | Non-empty | Provenance |
| rights_flags | array | controlled | yes | [] | Must be set | Rights controls |
| tags | array | controlled | no | [] | Must use taxonomy | Labels |
| status | string | draft/active/retired | yes | draft | Valid status | Lifecycle |
| source_type | string | pdf/docx/md/txt/html | yes | n/a | Allowed types | Source format |
| source_fingerprint | string | hash | yes | n/a | 32-128 chars | Deduplication |
| title | string | free text | yes | n/a | <= 200 chars | Source title |
| author | string | free text | no | null | <= 120 chars | Source author |
| publication_date | date | ISO-8601 | no | null | Valid date | Source date |
| summary | string | free text | yes | n/a | <= 1500 chars | Extracted summary |
| key_points | array | free text | no | [] | Each <= 200 chars | Bullet highlights |
| evidence_refs | array | structured | yes | [] | Must resolve | Supporting citations |
| allowed_use | string | analysis-only/generative/blocked | yes | analysis-only | Must align with rights | Usage policy |

## Validation Rules
- `summary` must cite `evidence_refs` for factual claims.
- `allowed_use` must be consistent with `rights_flags`.

## Invariants
- No research packet can be used for generation if `allowed_use` is `blocked`.
- All packets must be hash-deduplicated before indexing.

## Common Failure Modes
- Missing source fingerprints leading to duplicates.
- Unclear rights flags causing unsafe use.
