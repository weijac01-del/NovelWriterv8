# Canonical Document Taxonomy

**Project:** NovelWriter  
**Status:** Active canonical reference  
**Date:** 2026-04-19  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`, `10_BLUEPRINT_REFINEMENT_SPEC.md`, `11_PLANNING_STUDIO_REFINEMENT_SPEC.md`, `12_WRITING_STUDIO_SPEC.md`, `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`, `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`

## 1) Purpose

This document defines the canonical document model for NovelWriter.

It must do two things at once:
1. keep writer-facing ownership clear (Blueprint / Planning Studio / Writing Studio), and
2. preserve enough technical taxonomy detail for implementation, migration, and compatibility work.

## 2) Governing product law encoded by taxonomy

- **Blueprint defines the book.**
- **Planning Studio operationalizes the book.**
- **Writing Studio writes the book.**

Taxonomy is not neutral bookkeeping. It encodes ownership boundaries and prevents surface conflation.

## 3) Core taxonomy principles

1. Documents carry durable state and relationships.
2. Writer-facing ownership boundaries are non-negotiable.
3. `novel_spec` remains valid as a technical persistence shell.
4. Writer-facing section models and internal persistence structures are related but not identical.
5. Compatibility layers may exist, but cannot redefine ownership truth.
6. High-value downstream governed classes (planning, prose, review, revision, export) must remain explicitly represented.
7. Taxonomy must remain schema-authority compatible (ADR 0002).

## 4) Scope levels

NovelWriter documents can exist across these scope levels:
- Series scope (future/deferred modes)
- Project/book scope
- Character scope
- Planning scope (chapter/scene/sequence)
- Prose execution scope
- Editorial/revision/export scope
- Compatibility/internal support scope

Scope level does not override ownership surface.

## 5) Canonical top-level families

### 5.1 Blueprint family (governing upstream design)
**Owner surface:** Blueprint only.

Canonical Blueprint Sections:
1. Premise & Positioning
2. Story Structure
3. Cast
4. World & Continuity
5. Chapter Spine
6. Style & Editorial Intent
7. Revision Guardrails

Blueprint family semantics:
- governs planning and drafting intent,
- remains structurally rich,
- is edited via Blueprint section UX (not Writing Studio, not Planning Studio).

### 5.2 Planning family (downstream execution planning)
**Owner surface:** Planning Studio only.

Canonical planning documents:
- Chapter Packets
- Scene Cards
- Sequence Notes
- Planning Notes

Planning family semantics:
- operationalizes Blueprint design into actionable drafting preparation,
- remains bounded to planning-layer truth,
- is not chapter prose and not upstream Blueprint governance authoring.

### 5.3 Prose execution family
**Owner surface:** Writing Studio only.

Canonical prose documents:
- Chapter Draft / chapter prose

Prose family semantics:
- represents actual manuscript drafting output,
- may reference Blueprint/Planning context,
- does not absorb upstream editing authority.

### 5.4 Editorial / revision / release family
**Owner surface:** governed workflow and dedicated release/review flows.

Typical classes:
- Editorial Assessment
- Revision Plan and revision-pass artifacts
- Continuity/consistency checks
- Export/release artifacts

These are first-class governed outcomes, not optional side notes.

### 5.5 Compatibility and technical persistence family
**Owner surface:** internal/compatibility layers.

Examples:
- `novel_spec` (technical shell backing Blueprint)
- artifact envelopes and provenance metadata
- internal route-compatible document forms
- support/control metadata used by runtime services

This family is real but cannot be presented as primary writer-facing ownership truth.

### 5.6 Composition Infrastructure Family (internal)

Composition snapshots, composition runs, operation receipts, provenance blocks, and chapter draft versions are internal infrastructure artifacts and are not writer-facing documents.


## 6) `novel_spec` role and interpretation

`novel_spec` remains a technical persistence object and orchestration shell.

Canon requirements:
- writer-facing concept remains **Blueprint**,
- Blueprint section semantics remain stable even when internal persistence evolves,
- section model richness must not be destructively narrowed for UI convenience,
- compatibility with older `novel_spec` forms remains deliberate and traceable.

## 7) Writer-facing section model vs. internal model

The writer-facing model (seven Blueprint sections) is a usability and governance abstraction.
The internal model may include:
- nested structured fields,
- child-document references,
- additional technical metadata,
- compatibility-era storage shapes.

These layers must map coherently. They must not be conflated or collapsed.

## 8) Downstream governed classes (implementation reasoning layer)

To keep implementation decisions coherent, contributors should reason about at least these downstream classes:

1. **Operational planning briefs** (especially Chapter Packets)
2. **Scene/sequence planning context** (Scene Cards + Sequence Notes)
3. **Planning-layer scratch boundedness** (Planning Notes are bounded, not a junk drawer)
4. **Chapter prose outputs** (chapter drafts)
5. **Quality/revision outputs** (Editorial Assessment + Revision Plan)
6. **Release artifacts** (export packages and release readiness outputs)

This provides enough model granularity for dependency and ownership routing decisions.

## 9) Compatibility routing classification

Compatibility routes (document browser/detail/editor) may expose many classes, but edit authority should defer by ownership:
- Blueprint-owned classes -> Blueprint
- Planning-owned classes -> Planning Studio
- chapter-prose-owned classes -> Writing Studio
- quality/revision/export classes -> their owning workflow surface

## 10) Anti-confusion constraints

Taxonomy canon explicitly forbids active framing that implies:
- Blueprint is “Foundation Documents”
- Planning Studio is “Planning Board”
- Blueprint is an ordinary peer editable document inside Writing Studio
- Planning documents are editable in Writing Studio
- compatibility/internal persistence nouns are the default writer-facing product ontology

Taxonomy canon-reset additions:
- Chapter Draft is versioned and includes source classification (ai_composition, ai_refresh, manual_authoring).
- Chapter drafts carry authorship provenance while remaining one document class.
- Source-material buckets A through H (doc 16) are separate from family taxonomy and do not conflict.


## 11) Practical implementation implications

- Schema and docs must remain aligned for promoted document classes.
- New document classes should declare family, owner surface, and dependency role.
- Migration work must preserve old-read compatibility while moving toward cleaner ownership behavior.
- Taxonomy additions should not bypass terminology policy or UI boundary canon.

## Rewrite Note

Date: 2026-04-19. Added composition infrastructure family, chapter draft version semantics, and source-material taxonomy cross-reference for docs 13 through 16. Source: CANON_RESET_MEMO.
