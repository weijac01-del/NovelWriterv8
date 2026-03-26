---
title: "Knowledge Vault Index"
version: "1.0.0"
source: "M1 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Knowledge Vault Index

## Purpose
Provide a single entry point to all Knowledge Vault manifests and retrieval endpoints.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| index_id | string | `index_vault` | yes | index_vault | Must be constant | Index ID |
| manifests_root | string | path | yes | /indexes/manifests | Must exist | Manifests folder |
| retrieval_interfaces | array | free text | yes | [] | Non-empty | Query endpoints |
| updated_at | datetime | ISO-8601 | yes | auto | Valid date | Index update |

## Index
- `/indexes/MANIFEST_SPEC.md` — Manifest schema and update rules.
- `/governance/tag_taxonomy.md` — Controlled vocabulary for tagging.
- `/qa/ingestion_qa_checklist.md` — QA checklist for ingestion.
- Manifests live under `/indexes/manifests/` (see spec).

## Retrieval Interfaces
- Query by `tags`, `source_type`, `rights_flags`, `allowed_use`.
- Retrieve latest version using manifest `current_pointer`.

## Validation Rules
- Each manifest must include at least one `current_pointer` entry.

## Change Log
- 2026-01-28: Initial vault index created.
