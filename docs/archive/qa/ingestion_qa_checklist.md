---
title: "Ingestion QA Checklist"
version: "1.0.0"
source: "M1 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Ingestion QA Checklist

## Purpose
Ensure ingestion outputs are complete, deduplicated, and compliant with rights policies.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| checklist_id | string | `qa_ingest_*` | yes | n/a | Must be unique | Checklist ID |
| target_manifest | string | path/URI | yes | n/a | Must resolve | Manifest reference |
| checks | array | structured | yes | [] | Non-empty | Checklist items |
| completed_at | datetime | ISO-8601 | no | null | Valid date | Completion time |

## Checklist
- [ ] Rights flags applied to all sources.
- [ ] `source_fingerprint` present and deduplication completed.
- [ ] Normalized text preserves section ordering.
- [ ] Manifests updated with `current_pointer`.
- [ ] Tags applied from controlled taxonomy.

## Validation Rules
- Any failed item requires remediation before indexing.

## Common Failure Modes
- Missing fingerprints cause duplicates.
- Unresolved rights flags block retrieval.

## Change Log
- 2026-01-28: Initial ingestion QA checklist defined.
