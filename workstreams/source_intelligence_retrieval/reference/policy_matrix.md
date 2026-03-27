---
id: GOV-POLICY-MATRIX
type: policy
status: draft
version: v1.0
created: 2026-01-28
updated: 2026-01-28
depends_on:
  - GOV-RISK-REGISTER
  - DOC-PROJECT-OVERVIEW
  - DOC-FILE-MANAGEMENT
  - DOC-SAFETY-ORIGINALITY
tags: [governance, policy]
provenance:
  source: generated
  rights: owned
summary: Policy matrix mapping risks to QA gates, severity, mitigation actions, and block/allow rules.
---

# Policy Matrix

## Purpose
Provide a consistent governance decision matrix that links known risks to QA gates, severity thresholds, required mitigations, and explicit block/allow rules.

## Definitions
Definitions for QA status, severity levels, provenance/rights, and artifact versioning are defined in existing repository documentation and are referenced here without modification.

## Control Rules
- Each risk in the register must map to at least one QA gate and a block/allow rule.
- High-severity risks must be blocked until remediation is documented and QA passes.
- QA gate outcomes must be recorded in the run manifest and QA summary templates.

## Policy Matrix
| Risk ID | QA Gate | Severity Trigger | Required Mitigation | Block/Allow Rule |
| --- | --- | --- | --- | --- |
| RISK-0001 (rights/provenance) | Ingestion validation | Any input with rights `unknown` or `do_not_use_for_generation`. | Require rights classification; restrict to metadata-only if rights unclear. | **Block** generation if any input is `do_not_use_for_generation`; **allow** only after rights are explicit. |
| RISK-0002 (originality) | Style QA + Draft QA | QA summary flags high similarity or imitation risk. | Revise style palette; rerun originality checks. | **Block** release until QA passes with no high-severity originality issues. |
| RISK-0003 (spec lock) | Spec lock gate | Draft requested without locked spec certificate. | Produce spec lock certificate and record dependency. | **Block** drafting until lock certificate is issued. |
| RISK-0004 (traceability) | Manifest validation | Missing provenance/version/dependency fields. | Regenerate manifests and fill metadata; update pointer files. | **Block** downstream use until traceability is restored. |
| RISK-0005 (QA failure) | QA summary gate | Overall status = fail or any high-severity issue. | Remediate, rerun QA, log changes. | **Block** release until QA passes. |
| RISK-0006 (sensitive content) | Concept assessment gate | Concept packet includes defamation/sensitive topic risk. | Apply risk flags and mitigation notes; revise concept. | **Block** concept selection until reviewed. |
| RISK-0007 (version drift) | Versioning gate | Artifact updated in place without new version. | Create new version, update change log and pointers. | **Block** approvals until versioning is corrected. |
| RISK-0008 (unvetted web input) | Trend research gate | Web input lacks provenance tracking. | Record source and rights; limit usage to metadata-only. | **Block** generation use until provenance is recorded. |

## Escalation Rules
- Any blocked condition requires governance review sign-off before resuming.
- Repeated medium-severity failures across two consecutive QA cycles escalate to high severity and require review.

## Repo Basis
- Pipeline phases and gating expectations from `docs/project-instructions/Project Overview.md`.
- Traceability, metadata, and immutable artifact rules from `docs/project-instructions/File Management System (AI-Optimized).md`.
- Safety and originality constraints from `SAFETY_ORIGINALITY.md`.
- Stable ID conventions and QA severity levels from `docs/product/M0_SCHEMA_BLUEPRINT.md` and `pipeline/03_PIPELINE/schemas/qa_results.schema.json`.

## Assumptions
ASSUMPTION: QA gates align to the pipeline phases (ingestion, concept assessment, spec lock, drafting QA, export QA) described in the project overview.
