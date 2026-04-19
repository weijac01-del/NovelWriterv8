# Planning Studio Refinement Spec

**Project:** NovelWriter  
**Status:** Active canonical refinement spec  
**Date:** 2026-04-19  
**Depends on:** `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, `10_BLUEPRINT_REFINEMENT_SPEC.md`, `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`

## 1) Purpose

This refinement spec defines Planning Studio as the downstream execution-planning surface.

It provides operational clarity for planning ownership, document semantics, and completion/readiness behavior.

## 2) Role and ownership

Planning Studio:
- operationalizes Blueprint governance,
- owns planning-document editing,
- prepares actionable drafting inputs for Writing Studio.

Planning Studio is not:
- Blueprint authoring,
- chapter prose editing,
- a generic dashboard,
- a catch-all artifact browser.

Planning Studio canon-reset ownership additions:
- initiates chapter composition and chapter refresh actions (candidate labels Compose Chapter and Flow Through)
- reviews downstream-driving version promotions
- surfaces a stale-chapters queue


## 3) Canonical planning document inventory

Planning Studio owns exactly these canonical planning document types:
1. Chapter Packets
2. Scene Cards
3. Sequence Notes
4. Planning Notes

## 4) Document-by-document semantics

### 4.1 Chapter Packets
Primary operational drafting brief per chapter.

Expected content posture:
- chapter objective,
- key beats/turns,
- continuity and dependency concerns,
- actionable drafting cues.

### 4.2 Scene Cards
Scene-level planning units for intent, ordering, and scene-level purpose.

Expected posture:
- bounded scene planning, not prose dumping.

### 4.3 Sequence Notes
Sequence-level stitching and transition planning.

Expected posture:
- sequence coherence,
- transition logic,
- grouped scene flow constraints.

### 4.4 Planning Notes
Bounded planning-layer notes for operational planning support.

Expected posture:
- planning utility,
- bounded scope,
- no drift into admin logs or unlimited junk-drawer usage.

## 5) What belongs / what does not

### Belongs
- planning decomposition,
- chapter operational readiness,
- scene/sequence sequencing intent,
- planning-layer risk and dependencies for drafting.

### Does not belong
- Blueprint section authoring,
- chapter prose drafting,
- unrestricted project administration or source-JSON authoring as primary flow.

## 6) Completion and readiness meaning

Completion must be document-type-specific:
- Chapter Packets: stronger readiness expectations for drafting handoff.
- Scene Cards / Sequence Notes / Planning Notes: purposeful operational completeness tied to planning outcomes.

Simple text-length thresholds are insufficient for planning readiness semantics.

## 7) Relationship to Blueprint

Blueprint is upstream authority.

Planning Studio should:
- consume Blueprint assumptions,
- surface conflicts/drift against Blueprint constraints,
- route Blueprint-owned corrections back to Blueprint.

Planning Studio must not redefine Blueprint section meaning.

## 8) Relationship to Writing Studio

Writing Studio is downstream prose execution.

Planning Studio should:
- provide operational inputs to prose drafting,
- keep planning edits in Planning Studio,
- allow Writing Studio to consume planning as read-only context.

No planning-edit leakage into Writing Studio editing controls.

Composed and refreshed chapter drafts land in Writing Studio as normal chapter drafts. Planning Studio never edits chapter prose.


## 9) Anti-confusion rules

Planning Studio docs/UX must avoid:
- Planning Board as active naming,
- Blueprint/Planning conflation,
- planning/prose conflation,
- positioning Planning Notes as unrestricted catch-all storage.

## 10) Implementation implications

- Planning document APIs and UI should preserve type-specific semantics.
- Compatibility routes may preview planning artifacts but should defer edits to Planning Studio.
- Planning completeness indicators should remain type-aware and operational, not cosmetic.

## 11) Composition initiation in Planning Studio

11.1 Composition-initiation action covers readiness checks and handoff to Writing Studio.
11.2 Downstream-refresh action follows downstream-driving promotion and creates snapshots and runs.
11.3 Stale chapters queue persists impacted, stale, and conflicting chapter states.
11.4 Ownership boundary preservation keeps prose editing in Writing Studio.

## Rewrite Note

Date: 2026-04-19. Added composition-initiation and stale-queue planning-surface responsibilities integrating docs 13, 14, and 15. Source: CANON_RESET_MEMO.
