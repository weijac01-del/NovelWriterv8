---
id: LOGGING-TEMPLATES-INDEX
type: policy
status: draft
version: v1.0
created: 2026-01-28
updated: 2026-01-28
depends_on:
  - GOV-RISK-REGISTER
  - GOV-POLICY-MATRIX
tags: [logging, templates, governance]
provenance:
  source: generated
  rights: owned
summary: Index of governance logging templates for run manifests, decision logs, change logs, spec locks, and QA summaries.
---

# Logging Templates Index

## Purpose
Provide a single index for the governance logging templates required to support auditability, traceability, and QA reporting.

## Definitions
Definitions for required metadata fields, stable IDs, and provenance are defined in the repository's file management and schema conventions.

## Control Rules
- Each run must use the run manifest, decision log, change log, spec lock certificate, and QA summary templates.
- Template IDs and metadata fields must remain consistent with the repository's stable ID and metadata rules.

## Templates
- `run_manifest_template.md`
- `decision_log_template.md`
- `change_log_template.md`
- `spec_lock_certificate_template.md`
- `qa_summary_template.md`

## Escalation Rules
- Missing required logs for a run block downstream approvals until logs are completed.

## Repo Basis
- Metadata template and logging expectations from `Project Instructions/File Management System (AI-Optimized).md`.
- Stable ID conventions from `M0_SCHEMA_BLUEPRINT.md`.

## Assumptions
None.
