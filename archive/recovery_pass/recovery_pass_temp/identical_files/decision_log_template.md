---
id: LOG-DECISION-000001
type: log
status: draft
version: v1.0
created: YYYY-MM-DD
updated: YYYY-MM-DD
run_id: <optional RUN-...>
depends_on:
  - <LIST OF INPUT IDs>
tags: [decision, log, governance]
provenance:
  source: generated
  rights: owned
summary: Decision log capturing governance decisions, rationale, and approvals.
---

# Decision Log Template

## Purpose
Document key governance decisions, rationale, and approvals for auditability.

## Definitions
Definitions for metadata fields and stable IDs are defined in repository guidance; this log follows those conventions.

## Control Rules
- Every decision must record the trigger, options considered, and rationale.
- Decisions that waive policy requirements require escalation approval.

## Decision Entries
| Decision ID | Date | Trigger | Options Considered | Decision | Rationale | Approver | Related Artifacts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DEC-000001 | YYYY-MM-DD | <trigger> | <option A; option B> | <decision> | <rationale> | <name/role> | <IDs> |

## Escalation Rules
- Policy exceptions must be escalated to governance review and documented with approval.

## Repo Basis
- Decision log expectations from `Project Instructions/File Management System (AI-Optimized).md`.
- Stable ID conventions from `M0_SCHEMA_BLUEPRINT.md`.

## Assumptions
ASSUMPTION: Introduce `LOG-DECISION-` and `DEC-` prefixes for decision logs and entries since log-specific prefixes are not defined in the schema blueprint.
