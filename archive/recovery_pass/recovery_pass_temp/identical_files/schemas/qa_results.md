---
title: "QA Results Canonical Schema"
version: "1.0.0"
source: "M0 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# QA Results Canonical Schema

## Purpose
Standardize how automated and human QA outcomes are recorded and linked to artifacts.

## Scope
Used by all workflows: ingestion, trend harvesting, spec validation, drafting, and revision.

## Stable ID Rules
- **id format:** `qa_<slug>_<YYYYMMDD>_<seq>`
- Each result must reference `target_ref` and `target_version`.

## Versioning Rules
Semantic versioning for schema; each result uses `run_id` and `run_timestamp`.

## Traceability Requirements
- All failed checks must map to remediation tasks.
- Store `check_suite_id` for reproducibility.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| id | string | `qa_*` | yes | n/a | Must match ID format | Stable identifier |
| created_at | datetime | ISO-8601 | yes | auto | <= updated_at | System timestamp |
| updated_at | datetime | ISO-8601 | yes | auto | >= created_at | System timestamp |
| version | string | SemVer | yes | `1.0.0` | SemVer format | Schema version |
| source_refs | array | URIs/paths | yes | [] | Non-empty | Provenance |
| rights_flags | array | controlled | yes | [] | Must be set | Rights controls |
| tags | array | controlled | no | [] | Must use taxonomy | Labels |
| status | string | draft/active/retired | yes | draft | Valid status | Lifecycle |
| target_ref | string | path/URI | yes | n/a | Must resolve | Artifact reference |
| target_version | string | SemVer | yes | n/a | Must be valid | Artifact version |
| check_suite_id | string | `suite_*` | yes | n/a | Must be set | QA suite identifier |
| run_id | string | `run_*` | yes | n/a | Must be set | Run identifier |
| run_timestamp | datetime | ISO-8601 | yes | auto | Valid date | Run time |
| outcome | string | pass/warn/fail | yes | n/a | Allowed set | Summary result |
| checks | array | structured | yes | [] | Each check required | Detailed checks |
| remediation_required | boolean | true/false | yes | false | Must be set | Action flag |

## Validation Rules
- `outcome=fail` requires `remediation_required=true`.
- `checks` must include `check_id`, `status`, `message` for each entry.

## Invariants
- QA results are immutable once recorded.

## Common Failure Modes
- Missing linkage to a target artifact.
- Incomplete check detail for failed runs.
