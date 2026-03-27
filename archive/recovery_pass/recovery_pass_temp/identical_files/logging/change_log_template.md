---
id: LOG-CHANGE-000001
type: log
status: draft
version: v1.0
created: YYYY-MM-DD
updated: YYYY-MM-DD
run_id: <optional RUN-...>
depends_on:
  - <LIST OF INPUT IDs>
tags: [change, log, governance]
provenance:
  source: generated
  rights: owned
summary: Change log capturing versioned updates to artifacts and approvals.
---

# Change Log Template

## Purpose
Record versioned changes to artifacts, including what changed, why, and the approval trail.

## Definitions
Definitions for versioning and immutable outputs are defined in repository guidance and are referenced here.

## Control Rules
- Every change must create a new version entry and reference the prior version.
- Change logs must reference associated QA summaries and decision logs where applicable.

## Change Entries
| Change ID | Date | Artifact ID | From Version | To Version | Change Summary | Rationale | Approved By | Related QA |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CHG-000001 | YYYY-MM-DD | <ID> | vX.Y | vX.Y | <summary> | <rationale> | <name/role> | <QA ID> |

## Escalation Rules
- Missing version entries or unapproved changes block downstream use until corrected.

## Repo Basis
- Versioning and immutability rules from `Project Instructions/File Management System (AI-Optimized).md`.
- Stable ID conventions from `M0_SCHEMA_BLUEPRINT.md`.

## Assumptions
ASSUMPTION: Introduce `LOG-CHANGE-` and `CHG-` prefixes for change logs and entries since log-specific prefixes are not defined in the schema blueprint.
