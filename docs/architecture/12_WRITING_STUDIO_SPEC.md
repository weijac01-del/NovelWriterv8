# Writing Studio Spec

**Project:** NovelWriter  
**Status:** Active canonical refinement spec  
**Date:** 2026-04-19  
**Depends on:** `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, `10_BLUEPRINT_REFINEMENT_SPEC.md`, `11_PLANNING_STUDIO_REFINEMENT_SPEC.md`, `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`, `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`

## 1) Purpose

Defines Writing Studio as the canonical chapter-prose writing surface.

This spec clarifies ownership, workspace behavior, and reference-pane expectations so implementation remains aligned with settled surface law.

## 2) Ownership

Writing Studio owns chapter prose editing only.

It does not own editing for:
- Blueprint Sections,
- Planning Documents.

Blueprint and Planning materials are reference context here, not editable content.

Writing Studio is the home of all chapter drafts regardless of source. AI-composed and AI-refreshed drafts land here and are edited like manual drafts. The difference is provenance.


## 3) Two-panel workspace model

Writing Studio follows a two-panel model:
- **Left panel:** chapter list + active chapter prose editor
- **Right panel:** optional, resizable, read-only Blueprint/Planning reference pane

The left panel is primary writing focus. The right panel is supportive context.

## 4) Chapter list and editor flow

Expected flow:
1. select active chapter from chapter list,
2. open/edit chapter prose in the active editor lane,
3. optionally consult right-pane reference,
4. continue drafting without cross-surface edit detours.

Chapter switching should preserve stable context and avoid reference-pane confusion.

Chapter list entries show staleness markers and provenance summary indicators.


## 5) Reference-pane behavior

Reference pane should support:
- selecting Blueprint section or planning document references,
- clear source identity labels,
- read-only rendering,
- explicit “edit in owning surface” cues,
- optional resizing without breaking prose focus.

Reference pane must not expose hidden mutation controls for Blueprint or planning materials.

Reference pane may surface governed pack references for Families 4, 5, and 7 operations initiated in Writing Studio.


## 6) Local navigation expectations

Writing Studio should provide efficient local navigation for:
- chapter switching,
- reference switching,
- quick route-outs to Blueprint or Planning Studio when upstream edits are required.

It should not force users through generic artifact/admin routes for normal chapter writing flow.

## 7) Empty/error-state expectations

### Empty states
- explain missing prerequisites (for example Blueprint/planning context),
- provide concrete next actions,
- avoid fake completeness language.

### Error states
- provide retry pathways,
- fail closed on invalid/missing required contracts,
- avoid speculative fallback states that imply editable certainty.

## 8) Anti-clutter and anti-confusion rules

Writing Studio must avoid:
- governance/admin/source clutter in normal writing flow,
- Blueprint-as-peer-editable-document framing,
- planning-editing-in-writing-surface behavior,
- stale writer-facing naming (Workstation, Planning Board).

## 9) Relationship to adjacent surfaces

- Blueprint remains upstream design governance owner.
- Planning Studio remains upstream operational planning owner.
- Writing Studio remains downstream prose execution owner.

Dependency/reconcile prompts may appear, but edit authority remains with owning surfaces.

## 10) Implementation implications

- Compatibility/document-detail routes may deep-link into Writing Studio for chapter prose.
- Blueprint/planning compatibility detail pages should redirect editing actions to owning surfaces.
- Future Writing Studio enhancements should protect chapter-focus and read-only reference boundaries.

## 11) AI operations available in Writing Studio

Families 4, 5, 6, and 7 are available in writer-gated flows with explicit acceptance and rejection. Provenance and operation receipts are recorded per doc 15.

## 12) Provenance visibility

Default posture is unobtrusive with per-chapter summary, selectable provenance view, and operation-receipt detail panel.

## 13) Compare and revert

Version history supports compare and revert for composition and refresh outputs per doc 14.

## Rewrite Note

Date: 2026-04-19. Added chapter-source unification, staleness and provenance visibility, and AI operation sections integrating docs 13 through 16. Source: CANON_RESET_MEMO.
