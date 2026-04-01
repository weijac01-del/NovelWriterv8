---
title: "Knowledge Vault Ingestion Playbook"
version: "1.0.0"
source: "M1 Prompt Pack"
status: "active"
updated_at: "2026-01-28"
---

# Knowledge Vault Ingestion Playbook

## Purpose
Define the end-to-end ingestion workflow for building a queryable Knowledge Vault from static corpora and run-specific inputs.

## Data Dictionary
| Field | Type | Allowed Values | Required? | Default | Validation Rules | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| workflow_id | string | `wf_ingest` | yes | wf_ingest | Must be constant | Workflow ID |
| inputs | array | file types | yes | [] | Non-empty | Supported inputs |
| outputs | array | paths | yes | [] | Must resolve | Output artifacts |
| qa_checklist | string | path | yes | /qa/ingestion_qa_checklist.md | Must resolve | QA reference |

## Workflow Stages
1. **Intake** — collect inputs, assign preliminary IDs, record raw source metadata.
2. **Normalize** — convert to normalized text and structured metadata per `/workflows/normalization_rules.md`.
3. **Deduplicate** — compute hashes and near-duplicate checks.
4. **Tag** — apply controlled taxonomy tags and rights flags.
5. **Index** — write manifests and update `/indexes/VAULT_INDEX.md`.
6. **Retrieve** — expose retrieval interfaces to downstream modules.

## Deduplication Strategy
- Use content hashes for exact duplicates.
- Use similarity threshold (e.g., 0.9 cosine) for near duplicates.
- Retain the earliest provenance record as canonical.

## Inputs
- PDF, DOCX, MD, TXT, HTML, CSV (metadata only)

## Outputs
- Research Packets (`/schemas/packet_research.md`)
- Manifests (`/indexes/MANIFEST_SPEC.md`)

## Validation Rules
- Every ingested asset must have rights flags before indexing.
- Deduplication must occur before tagging and indexing.

## Invariants
- No asset enters retrieval without provenance, rights flags, and manifest entry.

## Common Failure Modes
- Missing metadata blocks ingestion.
- Conflicting versions without a resolved “current” pointer.

## Change Log
- 2026-01-28: Initial ingestion playbook defined.
