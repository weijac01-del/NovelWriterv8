# UI Behavior and Information Architecture

**Project:** NovelWriter  
**Status:** Active canonical reference  
**Date:** 2026-04-19  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`, `08_CANONICAL_TERMINOLOGY_POLICY.md`

## 1) Purpose

This file defines how NovelWriter should feel and behave at the surface layer while enforcing settled ownership boundaries.

It is both:
- an information architecture canon, and
- a behavioral guidance document for surface implementation decisions.

## 2) Primary surface model

NovelWriter’s governing work surfaces are:
1. **Blueprint** — upstream design governance
2. **Planning Studio** — downstream planning execution
3. **Writing Studio** — chapter prose drafting

Workflow remains the guided progression surface that helps users traverse these surfaces based on project state.

## 3) Governing IA law

- **Blueprint defines the book.**
- **Planning Studio operationalizes the book.**
- **Writing Studio writes the book.**

This law controls ownership, routing, copy, and interaction expectations.

## 4) Surface ownership boundaries

### 4.1 Blueprint
Blueprint owns:
- Blueprint Section browsing,
- Blueprint Section editing,
- section-specific completeness/readiness guidance.

Blueprint must not degrade into a generic artifact/source browser in normal writer flow.

### 4.2 Planning Studio
Planning Studio owns editable planning documents:
- Chapter Packets
- Scene Cards
- Sequence Notes
- Planning Notes

Planning Studio is planning-focused and operational. It does not own Blueprint editing or chapter prose editing.

#### Composition initiation

Planning Studio surfaces composition-initiation and downstream-refresh actions (candidate labels Compose Chapter and Flow Through), a stale-chapters queue, and routing of outcomes into Writing Studio without changing edit ownership.


### 4.3 Writing Studio
Writing Studio owns:
- chapter list navigation,
- active chapter prose editing,
- chapter drafting flow.

Writing Studio may display Blueprint/Planning context only as read-only reference.

#### Composed chapter landing and provenance

Composed chapters arrive in Writing Studio as normal chapter drafts. Provenance views are available per chapter. Stale, impacted, and conflicting markers appear in chapter lists with compare and revert access.


## 5) Two-level navigation expectations

Expected model:
- **global context** (project selection and application-wide actions), then
- **project context** (Workflow + owning surfaces + supporting project views).

Navigation should reduce clutter while preserving governance clarity.

## 6) Compatibility routing behavior

Compatibility routes (document browser/detail/editor) may exist for:
- search,
- deep links,
- legacy paths,
- inspection.

When ownership is clear, compatibility routes must defer edits back to owning surfaces:
- Blueprint-owned -> Blueprint
- planning-owned -> Planning Studio
- chapter-prose-owned -> Writing Studio

Compatibility convenience must not become ownership truth.

## 7) Local navigation and surface flow expectations

### 7.1 Blueprint flow
- section browser first
- open section into dedicated full-screen editing context
- preserve Blueprint context while editing

### 7.2 Planning Studio flow
- list-plus-editor planning workflow
- fast switching among planning doc types
- clear guidance on planning completeness/readiness signals

### 7.3 Writing Studio flow
- chapter list selection on the left
- active chapter prose editor on the left workflow column
- optional reference-pane interactions on the right
- maintain draft momentum with minimal governance clutter in the primary prose lane

## 8) Writing Studio reference-pane behavior

Reference pane should provide:
- optional resizable read-only panel,
- clear reference-type identity (Blueprint section vs planning document),
- explicit owner-aware “edit in owning surface” cues,
- no hidden write/mutate actions for Blueprint or Planning material,
- stable behavior during chapter switching.

## 9) Empty/error/fail-closed expectations

### Empty states
- explain what is missing,
- show next actionable step,
- avoid implying invisible default data.

### Error states
- show clear retry affordances,
- avoid silent fallback to guessed governance state,
- avoid rendering untrusted or invalid source as editable truth.

### Fail-closed behavior
If required data contracts are missing/invalid, prefer blocked guidance over speculative editable state.

## 10) Copy and naming expectations

IA behavior and visible labels must align with terminology canon:
- Planning Studio (not Planning Board)
- Writing Studio (not Workstation)
- Blueprint (not Foundation Documents / spec-facing language in normal writer flow)

## 11) Anti-confusion rules

The surface layer must not imply:
- Blueprint/Planning conflation,
- Blueprint/Writing conflation,
- planning/prose conflation,
- Blueprint as editable peer document inside Writing Studio,
- planning documents editable inside Writing Studio,
- governance/admin/source detours as the default writer journey.

## 12) Implementation guidance posture

Contributors should treat this doc as behavioral canon for:
- navigation and route architecture decisions,
- surface ownership and UX boundary decisions,
- compatibility route handling,
- reference-pane UX and fail-closed behavior decisions.

## 13) Composition UI Affordances

Planning Studio owns composition-initiation entry and refresh review surfaces. Writing Studio provides comparison, provenance inspection, staleness markers, and operation-receipt detail panels. Labels in this section are candidate labels.

## Rewrite Note

Date: 2026-04-19. Added composition-initiation and provenance IA sections integrating docs 13, 14, and 15. Source: CANON_RESET_MEMO.
