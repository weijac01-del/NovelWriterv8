# Canonical Document Taxonomy

**Project:** NovelWriter
**Status:** Active canonical reference
**Date:** 2026-03-31
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`

## 1. Purpose

This document defines the canonical document set for NovelWriter.

It exists because the current repo:
- is already strongly document-first,
- but still over-bundles too much substantive writing content into `novel_spec`,
- and has drift between descriptive doc inventories and runtime/export/test document reality.

This taxonomy sets the canonical object model for the product.

## 2. Core Principles

1. **Keep `novel_spec`.**
2. **Repurpose `novel_spec` as orchestration/governance shell, not giant content container.**
3. **Promote only the most important child documents first.**
4. **Do not create document explosion without hierarchy.**
5. **Document depth varies by workflow mode.**
6. **Series-level documents are distinct from single-book documents.**
7. **Not every project needs every document.**
8. **Initial promotion of first-class documents is intentionally limited.**
9. **Schema authority and compatibility must stay aligned with this taxonomy.**

## 3. Document Scope Levels

NovelWriter documents exist at six scope levels:
1. **Series-level**
2. **Project-level**
3. **Character-level**
4. **Scene/Chapter planning level**
5. **Draft/Execution level**
6. **Editorial/Export level**

## 4. Schema Authority and Compatibility Note

This taxonomy depends on one architectural rule:

- executable schema/model reality must be authoritative,
- descriptive schema docs must be generated from or strictly aligned to that authority,
- compatibility behavior must be defined for older monolithic `novel_spec` variants,
- and no major document should exist in one authority layer but not the others.

The detailed rule set for that lives in `ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`.

## 5. Orchestration Shell and the Novel Blueprint

### `novel_spec`
**Scope:** project
**Role:** aggregate orchestration/governance shell

`novel_spec` should contain:
- project identity
- active workflow mode
- active bundles/palette references
- top-level governance state
- active child-document references
- global Editorial Review / revision / export posture
- change-control history
- project-level Story Controls posture

`novel_spec` should increasingly become an **aggregate shell** rather than a giant content container.

Illustrative reference-bearing fields may eventually include:
- `project_brief_id`
- `market_notes_id`
- `theme_statement_id`
- `story_structure_id`
- `character_document_ids`
- `world_setting_reference_id`
- `chapter_outline_id`
- `style_preset_id`
- `continuity_ledger_id`

### Writer-facing interpretation
The writer-facing governing design document should be called the **Novel Blueprint** or **Blueprint**. The technical shell `novel_spec` remains behind that visible concept.

### Current guided Blueprint editing posture
The live product now treats the Blueprint as a writer-facing guided editor rather than a schema-outline review shell.

That guided Blueprint surface is expected to cover, in writer terms:
- premise / positioning
- story structure
- cast
- world / continuity
- chapter outline
- story controls
- revision / export posture

Readiness issues for Blueprint work should route back to the concrete guided field or section whenever those controls are writer-editable. Advanced Source remains available for secondary technical inspection, not as the practical primary editing path.
Detailed section-boundary, section-semantic, landing-page, editor, and completion rules for this Blueprint model are defined in `10_BLUEPRINT_REFINEMENT_SPEC.md`.

### Compatibility Rule for `novel_spec_v1`
- older specs must remain readable during migration,
- migration to the aggregate model should log extracted child documents,
- compatibility is a planned path, not an afterthought.

## 6. Canonical Document Set

### 6.1 Series-level documents

#### Series Bible
**Purpose:** master reference for a multi-book sequence
**Modes:** Series
**First-class:** later / mode-specific

#### Character Bible
**Purpose:** persistent cross-book character canon
**Modes:** Series
**First-class:** later / mode-specific

#### World Bible
**Purpose:** persistent cross-book world canon
**Modes:** Series, world-heavy projects
**First-class:** later / mode-specific

#### Series Arc Outline
**Purpose:** multi-book structural plan
**Modes:** Series
**First-class:** later / mode-specific

### 6.2 Project-level documents

#### Premise
**Purpose:** core project premise / project hook
**Modes:** all
**First-class:** yes

#### Market Positioning
**Purpose:** target audience, comps, positioning, constraints
**Modes:** all, especially commercial modes
**First-class:** yes

#### Theme Statement / Controlling Idea
**Purpose:** central argument/question/theme spine
**Modes:** optional but recommended
**First-class:** yes

#### Beat Sheet / Story Structure
**Purpose:** high-level story architecture
**Modes:** Hybrid, Outliner, Quick Draft; optional in Discovery
**First-class:** yes

#### Chapter Outline
**Purpose:** chapter-level structural plan
**Modes:** Outliner, Hybrid, Quick Draft; optional in Discovery
**First-class:** yes, but migration may leave some chapter-planning structure inside the aggregate shell in the first pass

#### Scene Cards
**Purpose:** scene-level planning and rearrangement
**Modes:** Outliner strongly; optional elsewhere
**First-class:** later / optional

#### World & Setting Notes
**Purpose:** setting/world rules and reference
**Modes:** world-heavy projects, Series, Outliner/Hybrid
**First-class:** yes

#### Research Packet
**Purpose:** sourced inputs, findings, support material
**Modes:** all
**First-class:** existing/retain

#### Feedback Packet
**Purpose:** external or internal feedback on target document
**Modes:** all
**First-class:** existing/retain

### 6.3 Character-level documents

#### Character Document
**Purpose:** one document per major character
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

### 6.4 Draft / Execution documents

#### Chapter Brief
**Purpose:** governed downstream execution document for a chapter
**Modes:** all governed flows
**First-class:** existing/retain

**Important distinction:** `chapter_packet` is the technical object; the writer-facing meaning should increasingly be expressed as **Chapter Brief** when the product is naming the governed planning/execution document for a chapter.

#### Chapter Draft
**Purpose:** actual prose document for a chapter
**Modes:** all
**First-class:** yes / explicit distinction from chapter brief

#### Continuity Ledger
**Purpose:** live canon/reference document for facts established during drafting and revision
**Modes:** all
**First-class:** yes / retain but reframe as persistent document, not stage

#### Reverse Outline
**Purpose:** post-draft structural record of what was actually written
**Modes:** especially Hybrid and Discovery; useful elsewhere
**First-class:** yes

### 6.5 Editorial / Revision documents

#### Editorial Assessment
**Purpose:** structural/editorial diagnosis document
**Modes:** all
**First-class:** yes / retain as concept

#### Revision Plan
**Purpose:** project-level triage document translating editorial findings into ordered tasks
**Modes:** all
**First-class:** yes

#### Revision Pass Brief
**Purpose:** discrete repair-pass / revision-pass execution document
**Modes:** all governed flows
**First-class:** yes as a governed standalone document

**Canonical boundary rule:** `revision_pass_brief` is **not** a Blueprint child document. It remains governed and first-class in schema/model/example/test layers, but it is intentionally excluded from Blueprint child-document extraction registries and child-document CRUD API flows.

#### Editorial Review Results
**Purpose:** structured quality findings
**Modes:** all
**First-class:** existing/retain

#### External Editorial Memo / Inbox Item
**Purpose:** ingest beta/editor/coach feedback in richer form than generic feedback snippet
**Modes:** all
**First-class:** later, but should be planned for

### 6.6 Export / Output documents

#### Export Package
**Purpose:** assembled export bundle
**Modes:** all
**First-class:** existing/retain

#### Query / Submission Package
**Purpose:** traditional publishing output set
**Modes:** optional path
**First-class:** later

#### Publication Package
**Purpose:** self-publishing / release support output set
**Modes:** optional path
**First-class:** later

## 7. Priority Promotion Order

The highest-priority first-class document promotions are:
1. **Character Document**
2. **Beat Sheet / Story Structure**
3. **Market Positioning**
4. **World & Setting Notes**
5. **Chapter Outline**
6. **Revision Plan**
7. **Reverse Outline**

This matches the strongest synthesis across the agent outputs.

## 8. What Remains Embedded

The following should generally remain embedded metadata or submodels rather than standalone major documents:
- source-record metadata
- rights/compliance/originality controls
- lock metadata
- readiness-check expectation lists
- bundle/preset references
- workflow mode flags
- linked child-document references
- export posture metadata

## 9. Relationship to Workflow Modes

### Hybrid (default)
Minimum expected first-class documents:
- premise
- market positioning
- beat sheet
- character documents for core cast
- continuity ledger
- chapter drafts
- editorial assessment
- revision plan

### Heavy Outliner
Additional expected documents:
- chapter outline
- scene cards
- richer world notes
- fuller character stack

### Discovery
Minimum front-loaded documents:
- premise
- optional market positioning
- optional theme note

Discovery often creates:
- reverse outline later
- character documents later/refined later
- structural documents post-draft

### Series
Adds:
- series bible
- persistent world bible
- persistent character bible
- series arc outline

### Quick Draft
Uses:
- stronger lock posture
- tighter required document minimum before downstream generation
- fewer visible optional branches

## 10. Migration Notes

### Limited first-pass scope
The initial promotion of first-class documents is intentionally limited to the highest-value separations and should not expand into full document proliferation before schema authority and compatibility are stabilized.

### Chapter planning note
Chapter planning is conceptually separable, but first-pass migration may leave some chapter-planning structure within the aggregate governing shell until engine contracts are repaired.

### External feedback and reverse outline
- external feedback should support beta notes, editor letters, and critique summaries,
- reverse outline should function as a real post-draft structural document,
- revision plans should be able to cite external feedback sources.

## 11. Open Questions

1. Should scene cards be first-class or nested under chapter outline?
2. Should market positioning and premise remain separate or be linkable as a shared project-brief cluster?
3. Should theme be its own document or a structured child of beat sheet?
4. How should series-level documents be phased into the main product?
5. Which current `novel_spec` fields move first?

## 12. Bottom Line

NovelWriter’s future document model is:
- **document-first**
- **hierarchical**
- **mode-aware**
- **governed**
- **orchestration-centered via `novel_spec`**
- **compatibility-aware**
- but **not monolithic**
