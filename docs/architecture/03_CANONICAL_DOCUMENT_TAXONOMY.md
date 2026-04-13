# Canonical Document Taxonomy

**Project:** NovelWriter  
**Status:** Active canonical reference  
**Date:** 2026-04-13  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`

## 1) Purpose

This document defines the canonical writer-facing and system-facing document taxonomy.

It enforces a strict separation between:
- Blueprint governance truth,
- Planning execution truth,
- chapter prose truth,
- and compatibility/internal structures.

## 2) Governing model anchors

- Blueprint defines the book.
- Planning Studio operationalizes the book.
- Writing Studio writes the book.

Taxonomy must preserve these boundaries and must not collapse them into one mixed workspace model.

## 3) Canonical top-level families

### A. Blueprint family (governing upstream design)
Editable only in Blueprint.

Canonical Blueprint Sections:
1. Premise & Positioning
2. Story Structure
3. Cast
4. World & Continuity
5. Chapter Spine
6. Style & Editorial Intent
7. Revision Guardrails

### B. Planning family (downstream execution planning)
Editable only in Planning Studio.

Canonical Planning Documents:
- Chapter Packets
- Scene Cards
- Sequence Notes
- Planning Notes

### C. Prose family (chapter writing)
Editable only in Writing Studio.

Canonical prose documents:
- Chapter Draft / Chapter Prose

### D. Review/revision/export family (governed downstream)
These remain governed documents and outputs, edited in their owning surfaces and workflows, not collapsed into Blueprint/Planning ownership.
Examples:
- Editorial Assessment
- Revision Plan / revision-pass artifacts
- Export package and release artifacts

### E. Compatibility and technical family
Technical/internal forms that may back the product but do not control writer-facing ownership semantics.
Examples:
- `novel_spec` (technical persistence shell behind Blueprint)
- internal route names and compatibility editors
- metadata/source envelopes

## 4) `novel_spec` interpretation rule

`novel_spec` remains a legitimate technical object.

But canon requires:
- writer-facing truth is **Blueprint**,
- Blueprint section meaning is not reduced to raw source-object framing,
- structured design data remains preserved,
- and compatibility forms do not redefine ownership.

## 5) Ownership boundaries

- Blueprint Sections are never normal editable documents inside Writing Studio.
- Planning Documents are never normal editable documents inside Writing Studio.
- Blueprint is not a planning board and not a document browser.
- Planning Studio is not Blueprint and not a chapter prose editor.
- Writing Studio is not a generic admin/detail browser for upstream editing.

## 6) Compatibility routing classification

Legacy/compatibility routes may expose search/detail and deep-link entry, but the taxonomy owner must remain explicit:
- Blueprint-owned artifact classes -> route to Blueprint for edit authority
- planning-owned artifact classes -> route to Planning Studio for edit authority
- chapter-prose-owned artifact classes -> route to Writing Studio for edit authority

## 7) Anti-confusion constraints

Canonical taxonomy forbids presenting any of the following as active truth:
- “Foundation Documents” as the governing model name
- “Planning Board” as active surface terminology
- Blueprint-as-peer-document in Writing Studio editing flow
- planning/prose conflation through a single editable mixed-document pane
- raw artifact/admin/source terminology as default writer mental model

## 8) Practical schema alignment rule

Taxonomy is canon; implementation mappings must remain schema-safe:
- preserve compatibility readers/writers,
- preserve structured field richness,
- map technical classes to writer-facing family ownership,
- do not destructively flatten Blueprint structure to chase UI simplification.
