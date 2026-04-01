---
title: "Manifest Specification"
version: "1.0.0"
source: "M1 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Manifest Specification

## Purpose
Define how ingestion manifests track artifact versions and current aliases.

## Manifest Structure
- `manifest_id`
- `artifact_type`
- `entries[]` with versioned records
- `current_pointer` referencing the latest approved entry

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| manifest_id | string | `manifest_*` | yes | n/a | Must be unique | Manifest ID |
| artifact_type | string | controlled | yes | n/a | Must map to schema | Artifact type |
| entries | array | structured | yes | [] | Non-empty | Version list |
| current_pointer | string | entry ID | yes | n/a | Must match entries | Latest approved |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Last update |

## Validation Rules
- `current_pointer` must always reference a valid entry.
- New entries must include `source_hash` and `rights_flags`.

## Invariants
- Manifests are append-only; entries are never deleted.

## Common Failure Modes
- Broken current pointers after manual edits.
- Missing rights flags in entries.

## Change Log
- 2026-01-28: Initial manifest specification defined.
