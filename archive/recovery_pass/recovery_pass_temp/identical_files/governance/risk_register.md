---
id: GOV-RISK-REGISTER
type: policy
status: draft
version: v1.0
created: 2026-01-28
updated: 2026-01-28
depends_on:
  - DOC-PROJECT-OVERVIEW
  - DOC-FILE-MANAGEMENT
  - DOC-SAFETY-ORIGINALITY
  - DOC-START-HERE
tags: [governance, risk]
provenance:
  source: generated
  rights: owned
summary: Risk register for the NovelWriter governance layer aligned to repo scope, provenance, and originality guardrails.
---

# Risk Register

## Purpose
Define the core governance risks, triggers, detectors, mitigations, and escalation paths for the variable-first novel generation pipeline described in the repository sources.

## Definitions
Definitions for commercial/viral potential, provenance/rights, versioning, and stable IDs are defined in the repository overview and schema guidance; this register relies on those existing definitions without redefining them.

## Control Rules
- Every run must log provenance and rights for all corpus inputs and packets before generation begins.
- No draft generation may proceed without a locked Novel Spec and a recorded spec lock certificate.
- QA checks must be recorded with severity and remediation notes for each relevant artifact.
- Outputs must be traceable to inputs, versions, and overrides as documented in run manifests and change logs.

## Risk Register
| Risk ID | Risk | Trigger | Detector | Mitigation | Escalation |
| --- | --- | --- | --- | --- | --- |
| RISK-0001 | Ingesting source material without clear rights clearance. | New corpus input lacks rights metadata or is flagged as unknown. | Ingestion checklist shows missing provenance/rights fields; run manifest input section incomplete. | Require provenance/rights metadata before use; if rights are unknown, mark as metadata-only and exclude from generation. | Escalate to governance review; block run if any input is marked do_not_use_for_generation. |
| RISK-0002 | Originality breach (living-author imitation or copying). | Style palette references an identifiable living author or draft contains near-copy phrasing. | Style QA checks and originality review fail; QA summary flags high similarity. | Enforce anonymized style palettes and originality QA checks; revise outputs until QA passes. | Block release of affected outputs; escalate to safety review. |
| RISK-0003 | Unlocked spec used for drafting. | Draft is generated without a locked spec or without spec lock certificate. | Run manifest missing spec lock certificate ID; draft metadata lacks dependency on locked spec ID. | Require spec lock certificate before drafting; validate dependencies in manifests. | Block drafting and require spec lock approval. |
| RISK-0004 | Missing traceability across artifacts. | Output artifact lacks provenance, version, or dependency links. | Manifest validation shows missing metadata fields; pointer files not updated. | Enforce metadata validation and manifest regeneration before approvals. | Escalate to governance review; pause downstream use until traceability restored. |
| RISK-0005 | QA failures not remediated before release. | QA summary shows high-severity failures or overall fail. | QA results schema indicates fail status or high severity issues. | Require remediation plan and re-run QA; record changes in change log. | Block release until QA passes. |
| RISK-0006 | Trend/market inputs introduce defamation or sensitive-topic risk. | Concept packet includes real-person references or sensitive topics without safeguards. | Concept assessment checklist flags defamation/sensitive content. | Apply risk flags in concept packet; enforce mitigation notes and revisions. | Escalate to governance review; block concept from selection. |
| RISK-0007 | Version drift or silent edits to immutable artifacts. | Artifacts updated in place without version bump. | Change log missing entry for update; pointer files inconsistent. | Enforce write-once policy; require new version for edits. | Escalate to governance review; lock downstream dependencies until resolved. |
| RISK-0008 | Unvetted external web inputs in trend research. | Trend research pulls web content without provenance tracking. | Run manifest shows web sources without provenance/rights entries. | Require source tracking and rights classification; limit to metadata-only if rights unclear. | Escalate to governance review; block use in generation. |

## Escalation Rules
- **Blocker (high severity):** rights violations, originality violations, missing spec lock, or failed QA with high severity must block the run until resolved.
- **Governance review required:** any traceability gaps or provenance gaps trigger a governance review before proceeding.
- **Documentation update required:** any approved mitigation must be recorded in decision log, change log, and QA summary before release.

## Repo Basis
- Project scope, pipeline phases, and corpus governance expectations from `Project Instructions/Project Overview.md`.
- Safety and originality guardrails from `SAFETY_ORIGINALITY.md`.
- Traceability, metadata, and versioning requirements from `Project Instructions/File Management System (AI-Optimized).md`.
- Stable ID and metadata conventions from `M0_SCHEMA_BLUEPRINT.md`.
- QA result structure and severity fields from `03_PIPELINE/schemas/qa_results.schema.json`.

## Assumptions
ASSUMPTION: Severity levels map to `low|medium|high` as used in the QA results schema when categorizing risks.
