---
title: "IDs and Versioning Conventions"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# IDs and Versioning Conventions

## Purpose
Provide uniform rules for stable identifiers, versioning, and change logging across all artifacts.

## Stable ID Strategy
- **Prefix-based IDs:** `seed_`, `concept_`, `research_`, `spec_`, `style_`, `qa_`, etc.
- **Format:** `<type>_<slug>_<YYYYMMDD>_<seq>`
- **Slug rules:** lowercase, hyphenated, 3-40 chars, no PII.
- **Sequence:** two-digit increment per day per type.

## Versioning Model
- **Schema version:** SemVer `MAJOR.MINOR.PATCH`.
- **Artifact revision:** `r<NN>` or `v<NN>` depending on artifact type.
- **Breaking change:** increment MAJOR and update all dependent manifests.

## Change Log Requirements
- Every schema and workflow must include a `Change Log` section.
- Entries must include date, author/system, change summary, and impact.

## Data Dictionary (Common Fields)
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | prefix-based | yes | n/a | Must match type format | Stable ID |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | Creation time |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | Update time |
| version | string | SemVer | yes | n/a | SemVer format | Schema version |
| status | string | draft/active/retired | yes | draft | Allowed set | Lifecycle |

## Validation Rules
- IDs never change, even if the artifact is retired.
- Version increments must be reflected in indexes and manifests.

## Invariants
- No artifact can be published without a valid ID and version.

## Common Failure Modes
- Reusing IDs across artifacts.
- Changing schema fields without incrementing MAJOR.

## Change Log
- 2026-01-28: Initial conventions defined.
