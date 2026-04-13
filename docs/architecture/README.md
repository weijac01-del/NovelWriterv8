# Architecture Canon

**Project:** NovelWriter  
**Status:** Active canonical index  
**Date:** 2026-04-13

This folder is the controlling architecture canon for NovelWriter.

If lower-level docs conflict with this folder on product model, ownership, taxonomy, or terminology, this folder wins.

## Canon scope

This canon defines enduring truth for:
- product operating model
- surface ownership boundaries
- governance and document-state model
- canonical document taxonomy and dependency semantics
- UI/information architecture behavior
- writer-facing terminology and internal terminology stack

This canon does **not** track current implementation status or open issue state.

## Canon files (read in order)

1. `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
2. `02_GOVERNANCE_STATE_MODEL.md`
3. `03_CANONICAL_DOCUMENT_TAXONOMY.md`
4. `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
5. `05_WORKFLOW_MODES_SPEC.md`
6. `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
7. `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
8. `08_CANONICAL_TERMINOLOGY_POLICY.md`
9. `09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`
10. `10_BLUEPRINT_REFINEMENT_SPEC.md`
11. `11_PLANNING_STUDIO_REFINEMENT_SPEC.md`
12. `12_WRITING_STUDIO_SPEC.md`

## Authority stack across repository docs

1. Architecture canon (`docs/architecture/`)
2. Current implementation truth (`docs/CURRENT_STATE.md`)
3. Open issue ledger (`docs/ACTIVE_ISSUES.md`)
4. Contributor-entry docs (`README.md`, `CONTRIBUTING.md`, surface READMEs)
5. Historical/audit materials (background only; non-authoritative)

## Controlling product law summary

- **Blueprint defines the book.**
- **Planning Studio operationalizes the book.**
- **Writing Studio writes the book.**

Surface ownership law:
- Blueprint Sections are edited only in Blueprint.
- Planning Documents are edited only in Planning Studio.
- Chapter prose is edited only in Writing Studio.
- Blueprint and Planning materials are read-only reference in Writing Studio.

Compatibility/detail routes may exist, but they must defer ownership back to Blueprint, Planning Studio, or Writing Studio as appropriate.
