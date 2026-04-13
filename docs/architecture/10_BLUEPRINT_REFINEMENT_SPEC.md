# Blueprint Refinement Spec

**Project:** NovelWriter  
**Status:** Active canonical refinement spec  
**Date:** 2026-04-13  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`

## 1) Purpose

Defines the authoritative Blueprint model, boundaries, and behavior.

## 2) Governing law

- Blueprint defines the book.
- Blueprint is upstream of Planning Studio and Writing Studio.
- Blueprint Section editing occurs only in Blueprint.

## 3) Boundary rules

Blueprint is not:
- Planning Studio,
- Writing Studio,
- a generic document browser,
- or a raw artifact/admin/source surface in normal writer flow.

Blueprint section editing stays inside Blueprint via a full-screen modal editor.

## 4) Exact Blueprint Section inventory

1. Premise & Positioning
2. Story Structure
3. Cast
4. World & Continuity
5. Chapter Spine
6. Style & Editorial Intent
7. Revision Guardrails

## 5) Section semantics (condensed)

- **Premise & Positioning:** core promise, hook, audience/positioning.
- **Story Structure:** structural frame, turning points, escalation logic.
- **Cast:** character roles, arcs, relationships, motivation continuity.
- **World & Continuity:** setting rules, timeline and canon constraints.
- **Chapter Spine:** chapter-level macro sequencing intent.
- **Style & Editorial Intent:** tone, voice, POV, style constraints.
- **Revision Guardrails:** non-regression constraints and revision priorities.

## 6) Structured field model rule

Writer-facing sections and underlying structured fields are related but not identical.

Canon requires preserving meaningful structured design truth; section UX simplification must not destructively narrow Blueprint structure.

## 7) Landing-page behavior

Blueprint landing page is a section browser:
- section cards with state and clear open/edit action,
- no default raw source/admin clutter,
- no rerouting section edit authority to Writing Studio.

## 8) Full-screen section editor behavior

Opening a section launches full-screen modal editing that:
- preserves Blueprint context,
- blocks background interaction,
- supports save/cancel/close,
- supports escape-close,
- uses section-semantic completion/validation cues.

## 9) Completion model

Completion states are section-semantic governance states:
- Not started,
- In progress,
- Complete.

Completion must reflect substantive readiness, not shallow field-count heuristics.

## 10) Downstream authority

- Planning Studio consumes Blueprint authority for planning execution.
- Writing Studio consumes Blueprint authority as read-only drafting reference.
- Readiness routing must send Blueprint-owned issues back to Blueprint sections.

## 11) Anti-confusion rules

Blueprint docs and UX must avoid:
- Blueprint/Planning conflation,
- Blueprint/Writing conflation,
- Foundation Documents framing,
- raw source/admin terminology as default writer mental model.
