---
id: GOV-POLICY-MATRIX
type: policy
status: draft
version: v1.0
created: 2026-01-28
updated: 2026-04-17
depends_on:
  - GOV-RISK-REGISTER
  - docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md
  - docs/architecture/02_GOVERNANCE_STATE_MODEL.md
  - docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md
tags: [governance, policy]
provenance:
  source: generated
  rights: owned
summary: Policy matrix mapping risks to QA gates, severity, mitigation actions, and block/allow rules.
---

# Policy Matrix

> Workstream-local reference only. This file is not part of the repository authority stack. For binding product truth, use `docs/architecture/README.md`, `docs/CURRENT_STATE.md`, and `docs/ACTIVE_ISSUES.md`.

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
| RISK-0003 (governing baseline) | Readiness / governing-baseline gate | Draft requested without the required locked Blueprint / governing baseline. | Complete the readiness check, establish the governing baseline, and record the dependency. | **Block** drafting until the governing baseline is established. |
| RISK-0004 (traceability) | Manifest validation | Missing provenance/version/dependency fields. | Regenerate manifests and fill metadata; update pointer files. | **Block** downstream use until traceability is restored. |
| RISK-0005 (QA failure) | QA summary gate | Overall status = fail or any high-severity issue. | Remediate, rerun QA, log changes. | **Block** release until QA passes. |
| RISK-0006 (sensitive content) | Concept assessment gate | Concept packet includes defamation/sensitive topic risk. | Apply risk flags and mitigation notes; revise concept. | **Block** concept selection until reviewed. |
| RISK-0007 (version drift) | Versioning gate | Artifact updated in place without new version. | Create new version, update change log and pointers. | **Block** approvals until versioning is corrected. |
| RISK-0008 (unvetted web input) | Trend research gate | Web input lacks provenance tracking. | Record source and rights; limit usage to metadata-only. | **Block** generation use until provenance is recorded. |

## Escalation Rules
- Any blocked condition requires governance review sign-off before resuming.
- Repeated medium-severity failures across two consecutive QA cycles escalate to high severity and require review.

## Repo Basis
- Workflow ordering, surface ownership, and writer-facing terminology from `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, and `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`.
- Governance state, traceability, and document dependency rules from `docs/architecture/02_GOVERNANCE_STATE_MODEL.md` and `docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`.
- Schema and document-boundary authority from `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`.
- Stable schema inventory and QA result structure from `pipeline/03_PIPELINE/SCHEMA_REGISTRY.json` and `pipeline/03_PIPELINE/schemas/qa_results.schema.json`.

## Assumptions
ASSUMPTION: QA gates align to the governed lifecycle and document-boundary rules defined in the current architecture canon.
