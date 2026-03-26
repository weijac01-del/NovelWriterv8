---
id: LOG-SPEC-LOCK-000001
type: log
status: draft
version: v1.0
created: YYYY-MM-DD
updated: YYYY-MM-DD
run_id: <RUN-...>
depends_on:
  - <SPEC-ID>
tags: [spec, lock, certificate, governance]
provenance:
  source: generated
  rights: owned
summary: Certificate documenting that a Novel Spec is locked and approved for drafting.
---

# Spec Lock Certificate Template

## Purpose
Certify that a Novel Spec is locked, approved, and ready for drafting, with a recorded approval trail.

## Definitions
Definitions for locked specs, versioning, and stable IDs are defined in repository guidance.

## Control Rules
- A spec lock certificate is required before any draft generation.
- The certificate must reference the exact spec ID and version and list approvals.

## Certificate Details
- Spec ID:
- Spec version:
- Concept packet ID:
- Lock date (UTC):
- Locked by:
- Approved by:
- Approval notes:

## Validation Checks
- Spec status = locked:
- Provenance/rights present:
- QA summary ID for spec validation:

## Escalation Rules
- Missing or incomplete spec lock certificates block drafting.

## Repo Basis
- Spec locking and versioning requirements from `Project Instructions/Project Overview.md`.
- Metadata and stable ID requirements from `Project Instructions/File Management System (AI-Optimized).md` and `M0_SCHEMA_BLUEPRINT.md`.

## Assumptions
ASSUMPTION: Introduce `LOG-SPEC-LOCK-` prefix for spec lock certificates since log-specific prefixes are not defined in the schema blueprint.
