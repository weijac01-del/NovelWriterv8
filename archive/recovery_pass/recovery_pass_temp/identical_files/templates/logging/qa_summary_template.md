---
id: QA-000001
type: qa
status: draft
version: v1.0
created: YYYY-MM-DD
updated: YYYY-MM-DD
run_id: <optional RUN-...>
depends_on:
  - <TARGET ARTIFACT ID>
tags: [qa, summary, governance]
provenance:
  source: generated
  rights: owned
summary: QA summary capturing checks, severity, and remediation actions for a target artifact.
---

# QA Summary Template

## Purpose
Record QA results for a target artifact with severity, remediation, and overall status.

## Definitions
QA check structure, severity levels, and status values follow the QA results schema definitions.

## Control Rules
- Each QA summary must list checks with status, severity, notes, and remediation.
- High-severity failures block downstream use until remediation and re-QA.

## QA Metadata
- Target artifact ID:
- QA run date:
- Reviewer:
- Overall status (pass/fail):

## QA Checks
| Check | Status (pass/fail) | Severity (low/medium/high) | Notes | Remediation |
| --- | --- | --- | --- | --- |
| <check name> | <status> | <severity> | <notes> | <remediation> |

## Escalation Rules
- Any high-severity failure escalates to governance review and blocks downstream use.

## Repo Basis
- QA schema definitions from `03_PIPELINE/schemas/qa_results.schema.json`.
- Metadata requirements from `Project Instructions/File Management System (AI-Optimized).md`.

## Assumptions
None.
