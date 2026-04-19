# Blueprint Refinement Spec

**Project:** NovelWriter  
**Status:** Active canonical refinement spec  
**Date:** 2026-04-19  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, `08_CANONICAL_TERMINOLOGY_POLICY.md`, `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`

## 1) Purpose

This refinement spec defines Blueprint as a complete governing upstream design surface.

It exists to ensure contributors implement and document Blueprint as:
- a surface with clear ownership,
- a meaningful section model,
- and a structured governance source for downstream planning/drafting.

## 2) Governing law

Blueprint refinement is controlled by these settled rules:
- Blueprint defines the book.
- Planning Studio operationalizes the book.
- Writing Studio writes the book.

Surface ownership consequences:
- Blueprint Sections are edited only in Blueprint.
- Blueprint content in Writing Studio is read-only reference.
- Planning Studio consumes Blueprint authority; it does not replace Blueprint authoring.

## 3) Boundary rules

Blueprint is not:
- Planning Studio,
- Writing Studio,
- a generic artifact browser,
- a raw admin/source screen in normal writer flow,
- “Foundation Documents.”

Blueprint section editing must remain inside Blueprint using full-screen section editing behavior.

## 4) Exact Blueprint Section inventory

Canonical section inventory is fixed to seven sections:
1. Premise & Positioning
2. Story Structure
3. Cast
4. World & Continuity
5. Chapter Spine
6. Style & Editorial Intent
7. Revision Guardrails

Adding/removing default sections requires canon change, not local convenience edits.

## 5) Section-by-section refinement

### 5.1 Premise & Positioning
**Purpose:** establish the core narrative promise and external positioning.

**Belongs here:** premise, hook, audience positioning, comps, thematic promise.

**Completion meaning:** enough specificity to anchor downstream planning and drafting intent.

### 5.2 Story Structure
**Purpose:** define story architecture and progression logic.

**Belongs here:** structural framework, turning points, conflict/escalation spine, resolution posture.

**Completion meaning:** coherent structure model that can govern planning decomposition.

### 5.3 Cast
**Purpose:** govern role, arc, and relationship dynamics.

**Belongs here:** protagonist anchor, key cast roles, motivation and relationship tension.

**Completion meaning:** major character logic is clear enough to avoid planning/drafting contradiction.

### 5.4 World & Continuity
**Purpose:** establish world rules and continuity constraints.

**Belongs here:** setting baseline, world constraints, timeline anchors, continuity facts.

**Completion meaning:** continuity risks are visible and critical world rules are explicit.

### 5.5 Chapter Spine
**Purpose:** define macro chapter sequencing intent.

**Belongs here:** chapter progression, chapter purpose signals, cadence and structural pacing posture.

**Completion meaning:** downstream planning can generate actionable chapter-level operational docs.

### 5.6 Style & Editorial Intent
**Purpose:** define governing voice/style intent.

**Belongs here:** tone/voice/POV posture, stylistic constraints, reader-experience intent.

**Completion meaning:** drafting and editorial review have clear stylistic governance anchors.

### 5.7 Revision Guardrails
**Purpose:** define non-regression constraints and revision priorities.

**Belongs here:** must-preserve constraints, revision risks, priority triage rules.

**Completion meaning:** revision/reconcile work has explicit boundaries and priority guidance.

## 6) Structured field model rule

The writer-facing section model and underlying structured field model are related but not identical.

Required behaviors:
1. preserve structured design signal depth,
2. keep section semantics stable for writers,
3. avoid destructive flattening of structured data for superficial simplification,
4. allow internal persistence evolution (`novel_spec`, child docs, metadata) without changing writer-facing section truth.

## 7) Blueprint landing-page behavior

Blueprint landing should be a section browser with:
- clear section identity and state,
- concise section guidance,
- direct section-open action,
- minimal clutter.

It should avoid leading with raw IDs, envelope metadata, or admin/source-first framing.

## 8) Full-screen section-editor behavior

Opening a section should:
- remain in Blueprint context,
- use full-screen modal takeover,
- support save/cancel/close (including escape-close),
- block background interaction,
- show section-specific completeness signals.

It should not route into Writing Studio or collapse into tiny inline controls as the normal editing mode.

## 9) Completion model

Section states:
- Not started
- In progress
- Complete

Completion must be section-semantic and governance-meaningful (not shallow field-count theater).

## 10) Downstream authority

Blueprint governs downstream usage in:
- Planning Studio (operational planning),
- Writing Studio (read-only reference during prose drafting),
- readiness/reconcile flows (Blueprint-owned issues route back to Blueprint).

Composition operations addition: Blueprint is a composition input source, Blueprint versions are captured in composition snapshots, and Blueprint changes may stale downstream chapter drafts.


## 11) Anti-confusion rules

Blueprint docs and UX must avoid:
- Blueprint/Planning conflation,
- Blueprint/Writing conflation,
- Foundation Documents language,
- source/admin terminology as default writer-facing model,
- implying Blueprint is editable from compatibility/detail surfaces as normal flow.

## 12) Implementation and documentation implications

- Canon, current-state docs, and contributor docs should describe Blueprint ownership consistently.
- Compatibility routes may expose Blueprint details but should route edits back to Blueprint.
- New Blueprint-adjacent features should declare which section they reinforce and how they preserve structured field richness.
- Terminology and UI changes should be evaluated against this refinement spec before merge.

## 13) Blueprint in composition snapshots

Blueprint sections appear in composition snapshots by section identifier and version. Downstream-driving promotion follows doc 14 lifecycle semantics.

## Rewrite Note

Date: 2026-04-19. Added Blueprint composition snapshot and downstream-driving references integrating docs 13 and 14. Source: CANON_RESET_MEMO.
