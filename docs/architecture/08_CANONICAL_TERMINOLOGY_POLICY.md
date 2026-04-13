# CANONICAL_TERMINOLOGY_POLICY

**Project:** NovelWriter  
**Status:** Active canonical policy  
**Date:** 2026-03-31  
**Depends on:** `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`  
**Source Basis:** `novelwriter_ui_terminology_mapping_matrix_2026-03-28.md`

## 1. Purpose

This document sets the **binding rules for user-facing terminology** in NovelWriter.

It is not a before/after rename table.  
It is a **usage policy**.

The goal is to ensure that NovelWriter always reads like a **serious novel-development studio**, not like:
- a backend pipeline console,
- a developer tool,
- a machine-oriented schema browser,
- or a software QA dashboard.

This document governs:
- UI labels
- field labels
- button text
- tab names
- page titles
- help text
- banners
- workflow copy
- status labels
- document detail views
- onboarding language
- product documentation intended for users
- any other writer-facing text

## 2. Authority Rule

When describing a concept in user-facing language, **use the approved writer-facing term only**.

Do **not** expose internal, developer, schema, or machine-oriented terminology to writers unless there is a specific advanced-mode reason to do so.

If an internal model name and a user-facing term differ:
- the **internal model name may remain internal**,
- but the **writer-facing surface must use the approved writer-facing term**.

Example:
- internal model may remain `novel_spec`
- writer-facing text must say **Blueprint** or **Novel Blueprint**

This document governs **visible product language**.  
It does **not** require immediate renaming of internal code identifiers, model names, route names, or schema keys.

## 3. Core Naming Principle

Visible language in NovelWriter must consistently favor these umbrella terms:

- **Project**
- **Workflow**
- **Document**
- **Blueprint**
- **Planning Studio**
- **Manuscript**
- **Editorial Review**
- **Revision Plan**
- **Version**
- **Writing Studio**
- **Progress & Quality**
- **Writing Engine**

These are the preferred product-language anchors.

## 4. Binding Usage Rules

### 4.1 Project
When describing the book as a whole, only use: **Project**

Do not use:
- Run
- Pipeline Run
- Execution
- Job

### 4.2 Workflow
When describing one guided execution of the end-to-end process, only use: **Workflow**

Do not use:
- Pipeline
- Run
- Pipeline Run
- Execution Flow

### 4.3 Document
When describing any durable stored output or editable item, only use: **Document**

Do not use:
- Artifact
- Asset
- Payload
- Object

### 4.4 Blueprint
When describing the governing design document currently known internally as the Novel Spec, only use:
- **Blueprint**
- **Novel Blueprint** when full clarity is needed

Do not use:
- Spec
- Novel Spec
- Control Surface

### 4.5 Version
When describing saved revisions in document history, only use: **Version**

Do not use:
- Revision
- Revision ID
- Parent Revision

Except in strictly internal or developer-only contexts.

### 4.6 Writing Studio
When describing the governed operational workspace currently called the Workstation, only use: **Writing Studio**

Do not use:
- Workstation
- Editorial Workstation
- Studio Console

### 4.7 Planning Studio
When describing the writer-facing planning surface, only use: **Planning Studio**

Do not use:
- Planning Board
- Planning Workspace
- Planning Hub
- Planning Surface

Unless the text is purely internal documentation for routes or components.

### 4.8 Editorial Review
When describing the quality/evaluation layer for writers, prefer:
- **Editorial Review** for the overall layer
- **Editorial Assessment** for a specific assessment action or result

Do not use:
- Quality Evaluation
- QA
- Quality Assurance

When the text is intended for ordinary writers.

### 4.9 Revision Plan
When describing the writer-facing repair/revision layer, only use: **Revision Plan**

Do not use:
- Repair Plan
- Repair Recommendations
- Fix Plan

### 4.10 Readiness Check
When describing writer-facing structural or completeness checks, only use:
- **Readiness Check**
- **Readiness** where brevity is needed

Do not use:
- Validation
- Validate
- Validation Gate

Except in internal or developer-only contexts.

### 4.10a Advanced Source
When exposing raw document payload access to writers, only use:
- **Advanced Source**
- **Source** where the surrounding surface already makes the advanced posture clear

Do not use:
- JSON
- Raw JSON
- Debug JSON

Except in internal or developer-only contexts.

### 4.11 Version Tree
When describing visible version relationships, only use: **Version Tree**

Do not use:
- Lineage
- History Chain

Except in internal or developer-only contexts.

### 4.12 Story Controls
When describing writer-facing pre-draft governing inputs for structure, genre, style, and related controls, only use: **Story Controls**

Do not use:
- Runtime Controls
- Control Surface

Except in internal or developer-only contexts.

### 4.13 Blueprint Editor
When naming the main writer-facing guided Blueprint editing surface, only use:
- **Blueprint Editor**
- **Blueprint guided editor** in explanatory copy

Do not use:
- Novel Spec Guided Editor
- Guided spec editor
- Schema editor

## 5. System-Wide Usage Rules

### 5.1 Project-first rule
At front-door and top-level product entry points, describe the user’s work as a **Project**, not a run.

Use:
- New Project
- Project Overview
- Project Files

Do not use:
- New Run
- Run Dashboard
- Run Output

### 5.2 Workflow rule
Use **Workflow** whenever describing guided progression through stages.

Use:
- Workflow History
- Workflow Map
- Open Workflow
- Workflow Timeline

Do not use:
- Runs
- Pipeline Graph
- Pipeline Runs
- Node execution overview

### 5.3 Document rule
Use **Document** as the umbrella noun for stored records.

Use:
- Documents
- Document Overview
- Document Type
- Document ID
- Linked Documents

Do not use:
- Artifacts
- Artifact Overview
- Artifact ID
- Depends On when writer-facing phrasing can instead say Linked Documents

### 5.4 Blueprint rule
Use **Blueprint** for the governing planning/design document.

Use:
- Review & Lock Blueprint
- Blueprint Lock
- Pre-Draft Review
- Governing Blueprint

Do not use:
- Spec
- Spec Lock
- Validate & Lock Spec
- Review & Lock Spec

### 5.5 Version rule
Use **Version** wherever history or comparison is visible to the writer.

Use:
- Version History
- Save New Version
- Compare Versions
- Based on Version
- Current Version

Do not use:
- Revision
- Save as Revision
- Compare Revisions
- Parent Revision
- Current Revision

### 5.6 Readiness rule
Use **Readiness** or **Readiness Check** for writer-facing checks.

Use:
- Run Readiness Check
- Readiness
- Ready to Draft

Do not use:
- Validation
- Validate
- Blocking validation-and-lock gate

### 5.7 Editorial rule
Use editorial language for quality/review surfaces.

Use:
- Editorial Review
- Editorial Assessment
- Editorial Findings
- Editorial Recommendations

Do not use:
- QA
- Quality Evaluation
- Scorecard
- Findings / Recommendations without editorial framing where specificity helps

### 5.8 Revision rule
Use revision language for writer-facing change work.

Use:
- Revision Plan
- Revision Queue
- Revision Recommendations
- Revision approach

Do not use:
- Repair Plan
- Repair Queue
- Repair Recommendations
- Strategy when Revision approach is clearer

### 5.9 Writing Studio rule
Use **Writing Studio** for the advanced governed workspace.

Use:
- Open Writing Studio
- Continue in Writing Studio
- Writing Studio

Do not use:
- Workstation
- Editorial Workstation

In visible product copy.

### 5.10 Planning Studio rule
Use **Planning Studio** for the writer-facing planning surface.

Use:
- Open Planning Studio
- Planning Studio
- Chapter Planning & Drafting
- Chapter Outline

Do not use:
- Planning Workspace
- Planning Hub

In visible product copy unless a route or internal technical concept is being described.

### 5.11 Progress & Quality rule
Use **Progress & Quality** for the analytics / quality overview surface.

Do not use:
- Analytics
- Metrics Console
- Benchmark Runs

At the main writer-facing navigation level unless the view is intentionally advanced.

### 5.12 Export and readiness rule
Use **Export**, **Export Readiness**, **Ready for Export**, or **Export Package** for integrated export behavior.

Do not present **Export/Readiness** as a seventh top-level navigation label unless the product actually introduces a dedicated top-level surface. In current truth, export and readiness are integrated into project state, Workflow results, document readiness, governance readiness, and Writing Studio.

## 6. Field and Section Rules

### 6.1 Story structure language
When describing macro narrative structure, prefer:
- **Story Structure**
- **Story Structure Framework**
- **Beat Sheet**
- **Chapter Outline**

Do not use:
- Story Architecture
- Beat Model
- Chapter Plan

Unless the text is internal or schema-facing.

### 6.2 Style language
When describing writer-facing stylistic guidance, prefer:
- **Style Guide**
- **Style Preset**

Do not use:
- Style Controls
- Palette ID

In user-facing text.

### 6.3 Market language
When describing commercial positioning, prefer:
- **Market Positioning**
- **Target Audience**
- **Reader Promise**
- **Comp Titles**
- **Series Plan**

Do not use:
- Commercial Positioning
- Audience Segment
- Promise Statement
- Comps Shape
- Series Strategy

### 6.4 Setting and continuity language
When describing world or continuity material, prefer:
- **World & Setting**
- **Continuity Notes**
- **Story Facts**
- **Setups & Payoffs**
- **Open Threads**

Do not use:
- Setting Plan
- Continuity Plan
- Canonical Facts
- Setup / Payoff Pairs
- Unresolved Threads

### 6.5 Document data language
For advanced data views, prefer:
- **Writer View**
- **Raw Data**
- **Document Data**
- **Source, Rights & Details**

Do not use:
- Rendered
- Raw JSON
- Raw Payload
- Structured Payload
- Provenance & Metadata

Unless the context is explicitly developer-facing.

## 7. Surface-Specific Rules

### 7.1 Global navigation
Approved labels include:
- Project Overview
- New Project
- Workflow History
- Documents
- Writing Studio
- Progress & Quality

### 7.2 Guided workflow
Approved stage-facing labels include:
- Set Up Your Project
- Choose a Concept
- Review & Lock Blueprint
- Manuscript in Progress
- Project Files

### 7.3 Blueprint review
Approved labels include:
- Pre-Draft Review
- Review the governing blueprint
- Run the readiness check
- Lock the blueprint to begin drafting
- Ready to Draft
- Awaiting Approval

### 7.3a Surface boundary rule
Use visible language that reinforces the writer-facing surface law:

- **Blueprint defines the book**
- **Planning Studio operationalizes the book**
- **Writing Studio writes the book**

Do not use visible language that implies:

- Blueprint Sections are ordinary Writing Studio documents
- Planning Documents are edited in Writing Studio
- the real Blueprint or planning work lives in admin/source/detail screens elsewhere

### 7.4 Document detail
Approved labels include:
- Writer View
- Raw Data
- Readiness
- Version History
- Version Tree
- Compare Versions
- Source, Rights & Details
- Linked Documents

## 8. Internal vs Visible Language Rule

This document applies to **visible product language**.

It does not require immediate changes to:
- model names
- route names
- TypeScript type names
- Python class names
- schema keys
- API field names
- test fixture keys

Examples of acceptable internal-only technical terms:
- `novel_spec`
- `artifact_id`
- `revision_id`
- `qa_results`
- `WorkstationPage`
- `PlanningWorkspacePage`
- `ArtifactStatus`
- `runtime_controls`

These may remain internal if the visible product layer uses the approved writer-facing terms.

## 9. Override Rule

A different term should be used only if **all three** are true:

1. the approved term would materially confuse the writer,
2. the replacement term is more writer-native than the approved term,
3. the replacement is adopted consistently across the relevant surface and recorded back into this terminology policy.

Ad hoc drift is not allowed.

## 10. Relationship to Other Canon Docs

This terminology policy governs the visible language used by:
- `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WORKSTATION_QUICK_DRAFT_*`
- `05_WORKFLOW_MODES_SPEC_*`
- `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE_*`
- repo-level product docs
- MVP docs
- onboarding docs
- user-facing UI copy

If any of those documents use terms that conflict with this policy, this terminology policy controls **user-facing** wording.

## 11. Acceptance Criteria

This document is functioning correctly when:
- visible product language consistently sounds writer-facing rather than machine-facing,
- UI labels use the approved canonical terms,
- internal technical names remain internal unless deliberately exposed,
- new docs and surfaces stop reintroducing developer or schema language into writer-facing copy,
- and terminology remains stable across navigation, workflow steps, document views, review surfaces, and planning surfaces.

## 12. Bottom Line

NovelWriter must read like a **serious writing product for novelists**, not like an internal pipeline console.

When describing concepts to writers:
- use the approved writer-facing term,
- do not surface the older machine-oriented term,
- and keep internal technical language internal unless there is a strong reason to expose it.
