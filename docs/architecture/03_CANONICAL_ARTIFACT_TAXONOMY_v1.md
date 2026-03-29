# Canonical Artifact Taxonomy

**Project:** PMJAK/NovelWriterv3  
**Status:** Draft for canonization  
**Date:** 2026-03-29  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WORKSTATION_QUICK_DRAFT_v4.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_ARTIFACT_BOUNDARIES_v2.md`

## 1. Purpose

This document defines the canonical artifact set for NovelWriter.

It exists because the current repo:
- is already strongly artifact-first,
- but still over-bundles too much substantive writing content into `novel_spec`,
- and has drift between canonical-doc artifact descriptions and runtime/export/test artifact reality.

This taxonomy sets the target object model for the product.

## 2. Design Principles

1. **Keep `novel_spec`.**
2. **Repurpose `novel_spec` as orchestration/governance artifact, not giant content container.**
3. **Promote only the most important child artifacts first.**
4. **Do not create artifact explosion without hierarchy.**
5. **Artifact depth varies by workflow mode.**
6. **Series-level artifacts are distinct from single-book artifacts.**
7. **Not every project needs every artifact.**
8. **Initial promotion of first-class artifacts is intentionally limited.**
9. **Schema authority and compatibility must stay aligned to this taxonomy.**
10. **Artifacts must be distinguishable by scope, purpose, and downstream role.**

## 3. Artifact Categories

NovelWriter artifacts exist at six scope-aware categories.

### Category A: Project Governance
Project-level orchestration and governing shell artifacts.

### Category B: Creative Foundation
Project-level premise, theme, market, and macro-structure artifacts.

### Category C: World and Cast
World, setting, and character artifacts.

### Category D: Planning
Chapter and scene planning artifacts plus governed execution packets.

### Category E: Drafting and Production
Actual prose and continuity production artifacts.

### Category F: Review, Revision, and Export
Assessment, revision, QA, feedback, research, and release artifacts.

## 4. Schema Authority and Compatibility Note

This taxonomy depends on one architectural rule:

- executable schema/model reality must be authoritative,
- descriptive schema docs must be generated from or strictly aligned to that authority,
- compatibility behavior must be defined for older monolithic `novel_spec` variants,
- and no major artifact should exist in one authority layer but not in the others.

The detailed rule set for that lives in `07_ADR_0002__SCHEMA_AUTHORITY_AND_ARTIFACT_BOUNDARIES_v2.md`.

## 5. Complete Artifact Inventory

### 5.1 Category A: Project Governance

#### A1. Project Spec (`novel_spec`)
**Purpose:** aggregate orchestration/governance shell for the project

`novel_spec` should contain:
- project identity
- active workflow mode
- active bundles/palette references
- top-level governance state
- active child-artifact references
- global QA/revision/export posture
- change-control history
- project-level runtime control posture

`novel_spec` should increasingly become an **aggregate shell** rather than a giant content container.

Illustrative reference-bearing fields may eventually include:
- `project_brief_id`
- `market_notes_id`
- `theme_statement_id`
- `story_architecture_id`
- `character_sheet_ids`
- `world_setting_reference_id`
- `chapter_outline_id`
- `style_palette_id`
- `continuity_ledger_id`

#### A2. Seed Packet (`seed_packet`)
**Purpose:** early project seed / intake capture  
**Modes:** all  
**First-class:** retain

#### A3. Genre Bundle Reference
**Purpose:** reference to preset genre/market structures, expectations, and helper bundles  
**Modes:** all, especially commercial flows  
**First-class:** retain as reference artifact, not as replacement for market notes

#### A4. Style Palette (`style_palette`)
**Purpose:** controlled style/voice constraint set  
**Modes:** all  
**First-class:** retain as controlled reference artifact

### 5.2 Category B: Creative Foundation

#### B1. Concept Packet (`concept_packet`)
**Purpose:** concept development artifact around premise alternatives or concept refinement  
**Modes:** all, but may be lighter outside guided flows  
**First-class:** retain

#### B2. Premise Document (`premise_doc`)
**Purpose:** core project premise / project hook  
**Modes:** all  
**First-class:** yes

#### B3. Market Notes (`market_notes`)
**Purpose:** target audience, comps, positioning, constraints  
**Modes:** all, especially commercial modes  
**First-class:** yes

#### B4. Theme Statement (`theme_statement`)
**Purpose:** central argument/question/theme spine  
**Modes:** optional but recommended  
**First-class:** yes

#### B5. Story Architecture (`story_architecture`)
**Purpose:** macro story architecture at project level  
**Modes:** all  
**First-class:** yes as umbrella structural artifact

#### B6. Beat Sheet (`beat_sheet`)
**Purpose:** high-level story beat map  
**Modes:** Hybrid, Outliner, Quick Draft; optional in Discovery  
**First-class:** yes

### 5.3 Category C: World and Cast

#### C1. Character Sheet (`character_sheet`)
**Purpose:** one artifact per major character  
**Modes:** all except minimal Discovery may defer it  
**First-class:** yes

##### High-value default fields
- name
- aliases
- story role
- external want
- internal need
- core wound
- lie / misconception
- arc direction
- key relationships
- voice / speech notes
- physical continuity notes
- greatest fear
- public self / private self

##### Low-value fluff to avoid by default
- astrology
- favorite color/food/music unless plot-relevant
- deep personality-test trivia
- over-detailed physical measurements
- decorative biography not tied to story function

#### C2. World and Setting Reference (`world_setting`)
**Purpose:** setting/world rules and reference  
**Modes:** world-heavy projects, Series, Outliner/Hybrid  
**First-class:** yes

### 5.4 Category D: Planning

#### D1. Chapter Outline (`chapter_outline`)
**Purpose:** chapter-level structural plan  
**Modes:** Outliner, Hybrid, Quick Draft; optional in Discovery  
**First-class:** yes, but migration may leave some chapter-planning structure inside the aggregate shell in the first pass

#### D2. Scene Card (`scene_card`)
**Purpose:** scene-level planning and rearrangement  
**Modes:** Outliner strongly; optional elsewhere  
**First-class:** later / optional

#### D3. Chapter Packet (`chapter_packet`)
**Purpose:** governed downstream execution artifact for a chapter  
**Modes:** all governed flows  
**First-class:** existing/retain

`chapter_packet` is the planning/control/governance artifact for chapter execution. It is **not** the prose chapter itself.

### 5.5 Category E: Drafting and Production

#### E1. Chapter Draft (`chapter_draft`)
**Purpose:** actual prose artifact for a chapter  
**Modes:** all  
**First-class:** yes / explicit distinction from `chapter_packet`

#### E2. Continuity Ledger (`continuity_ledger`)
**Purpose:** live canon/reference artifact for facts established during drafting and revision  
**Modes:** all  
**First-class:** yes / retain but reframe as persistent artifact, not stage

### 5.6 Category F: Review, Revision, and Export

#### F1. QA Results (`qa_results`)
**Purpose:** structured quality findings  
**Modes:** all  
**First-class:** existing/retain

#### F2. Editorial Assessment (`editorial_assessment`)
**Purpose:** structural/editorial diagnosis artifact  
**Modes:** all  
**First-class:** yes / retain as concept

#### F3. Reverse Outline (`reverse_outline`)
**Purpose:** post-draft structural record of what was actually written  
**Modes:** especially Hybrid and Discovery; useful elsewhere  
**First-class:** yes

#### F4. Revision Plan (`revision_plan`)
**Purpose:** project-level triage artifact translating editorial findings into ordered tasks  
**Modes:** all  
**First-class:** yes

#### F5. External Feedback Document (`external_feedback`)
**Purpose:** ingest beta/editor/coach feedback in richer form than generic feedback snippet  
**Modes:** all  
**First-class:** later, but should be planned for

#### F6. Revision Packet (`revision_packet`)
**Purpose:** discrete repair-pass artifact / execution payload for revision operations  
**Modes:** all governed flows  
**First-class:** yes conceptually; should become fully real across schema/model/example/test layers

#### F7. Research Packet (`research_packet`)
**Purpose:** sourced inputs, findings, support material  
**Modes:** all  
**First-class:** existing/retain

#### F8. Export Package (`export_package`)
**Purpose:** assembled release/export bundle  
**Modes:** all  
**First-class:** existing/retain

## 6. Novel Spec Migration Matrix

### Long-term target
`novel_spec` becomes the aggregate governing shell for the project and references child artifacts rather than storing most planning content inline.

### Compatibility rule for old specs
- older specs must remain readable during migration,
- migration to the aggregate model should log extracted child artifacts,
- compatibility is a planned path, not an afterthought.

### Controlled first-pass exception
Chapter planning is conceptually separable, but first-pass migration may leave some chapter-planning structure within the aggregate shell until engine contracts are repaired.

## 7. Canonical Source of Truth

Artifact canon only works if authority is settled.

Therefore:
- executable model/schema reality is authoritative,
- exported schemas/examples/fixtures must align to it,
- descriptive docs must be generated from or strictly synchronized to it,
- artifact status must be explicit when something is concept-only, deferred, or partial.

The governing authority rule is formalized in ADR_0002.

## 8. What Remains Embedded

The following should generally remain embedded metadata or submodels rather than standalone major creative artifacts:
- provenance metadata
- rights/compliance/originality controls
- lock metadata
- QA expectation lists
- palette/bundle references
- workflow mode flags
- active-child-artifact references
- release posture metadata

## 9. Mode-Dependent Artifact Requirements

### Hybrid (default)
Minimum expected first-class artifacts:
- premise document
- market notes
- beat sheet
- character sheets for core cast
- continuity ledger
- chapter drafts
- editorial assessment
- revision plan

### Heavy Outliner
Additional expected artifacts:
- chapter outline
- scene cards
- richer world notes
- fuller character stack

### Discovery
Minimum front-loaded artifacts:
- premise document
- optional market notes
- optional theme statement

Discovery often creates:
- reverse outline later
- character sheets later/refined later
- structural artifacts post-draft

### Series
Adds:
- series bible
- persistent world bible
- persistent character bible
- series arc outline

### Quick Draft
Uses:
- stronger lock posture
- tighter required artifact minimum before downstream generation
- fewer visible optional branches

## 10. Priority Promotion Order

The highest-priority first-class artifact promotions are:
1. **Character Sheet**
2. **Beat Sheet / Macro Structure**
3. **Genre / Market Notes**
4. **World / Setting Notes**
5. **Chapter Outline**
6. **Revision Plan**
7. **Reverse Outline**

This matches the strongest synthesis across the agent outputs.

## 11. Migration Notes

### Limited first-pass scope
The initial promotion of first-class artifacts is intentionally limited to the highest-value separations and should not expand into full artifact proliferation before schema authority and compatibility are stabilized.

### External feedback and reverse outline
- external feedback should support beta notes, editor letters, and critique summaries,
- reverse outline should function as a real post-draft structural artifact,
- revision plans should be able to cite external feedback sources.

## 12. Acceptance Criteria

This taxonomy is accepted when it clearly answers:
- which artifacts are first-class,
- which remain embedded,
- what `novel_spec` becomes,
- how `chapter_packet` differs from `chapter_draft`,
- which artifacts are mode-dependent,
- and how compatibility with older specs is preserved.

## 13. Bottom Line

NovelWriter’s future artifact model is:
- **artifact-first**
- **hierarchical**
- **mode-aware**
- **governed**
- **orchestration-centered via `novel_spec`**
- **compatibility-aware**
- but **not monolithic**
