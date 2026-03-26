# Instructions for Documentation

When working on files in `workflows/`, `governance/`, `qa/`, `rubrics/`, `indexes/`, `templates/`, `schemas/`, or root-level `.md` files:

## Context
Documentation in this repository is not supplementary — it is the primary product-definition layer. The workflow definitions, governance policies, QA suites, and schema specifications define the system architecture. Code implements what the docs specify.

## Rules
- Do not weaken or dilute the pipeline architecture described in `PRODUCT_FOUNDATION.md` and `SYSTEM_WORKFLOW.md`.
- Do not merge the MVP and Perfect distinctions. Both `Development_Tracker_MVP.md` and `Development_Tracker_Perfect.md` must remain separate.
- Do not delete or archive planning documents from `Project Instructions/`. They are the original authoritative source material.
- Workflow documents must maintain their Data Dictionary tables, Validation Rules, Invariants, and Common Failure Modes sections.
- Governance policies must remain enforceable and explicit.
- QA suites must maintain their pass/fail structure with severity levels.
- All new documentation must include provenance metadata where applicable.

## Required Reading
Before editing documentation, read:
1. `PRODUCT_FOUNDATION.md` (canonical product thesis)
2. `Project Instructions/START HERE README.md` (operating rules for artifact creation)
3. `Project Instructions/File Management System (AI-Optimized).md` (metadata and governance conventions)
