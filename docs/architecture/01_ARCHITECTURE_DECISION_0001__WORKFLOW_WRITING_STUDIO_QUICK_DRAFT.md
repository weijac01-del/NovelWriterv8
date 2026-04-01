# ARCHITECTURE_DECISION_0001 — Workflow, Writing Studio, Quick Draft

**Project:** NovelWriter  
**Status:** Active canonical decision  
**Date:** 2026-03-31  
**Decision Type:** Product operating model / architecture decision  
**Primary follow-on docs:** Governance State Model, Canonical Document Taxonomy, Document Dependency and Propagation Model, Workflow Modes Spec, UI Behavior and Information Architecture, ADR_0002 Schema Authority and Document Boundaries

## 1. Purpose

This document defines the canonical relationship among:

- **Workflow**
- **Writing Studio**
- **Quick Draft**

It defines the lasting relationship among the product’s guided surface, full-control surface, and constrained auxiliary mode.

This file is a controlling source-of-truth document for architecture, schema, UI, and terminology work.

## 2. Decision Summary

NovelWriter will be defined as a **governed, document-first writing system** with:
- **Workflow** as the guided focus surface
- **Writing Studio** as the full document-graph and full-control surface
- **Quick Draft** as a constrained auxiliary mode with stronger hard-lock behavior

The system does **not** abandon governing baselines, continuity, Editorial Review, revision, or downstream control.

The system **does** abandon the idea that one universal stage-gated, lock-first pipeline is the only valid operating model for the whole product.

### Core decision statements

1. **Workflow is a guided focus system, not the ontology of the book.**
2. **Writing Studio is the canonical full-control environment for project documents and their relationships.**
3. **Documents, not stages, carry state.**
4. **Default NovelWriter does not use universal hard stage-locking.**
5. **Hard lock remains valid as document-level governing behavior and is strongest in Quick Draft.**
6. **Hybrid becomes the default operating mode.**
7. **The current MVP guided workflow remains a valid governed path, but it is no longer treated as the universal truth of the entire product.**

## 3. Historical Rationale

This decision exists because NovelWriter needed one stable product-model statement that keeps contributors from collapsing the entire product into a single guided pipeline. The decision preserves the seriousness of lock, governance, continuity, Editorial Review, and revision while making the surface hierarchy explicit.

## 4. Final Operating Model

- **Workflow** is the guided focus surface.
- **Writing Studio** is the canonical full-control environment for project documents and their relationships.
- **Quick Draft** is the constrained auxiliary mode with stronger hard-lock behavior.
- **Documents carry state.** Stages shape focus and order; documents remain the durable governed units.
- **Hybrid** is the default operating mode.
- **Hard lock remains valid** at the document level and is strongest in Quick Draft.
- **The guided MVP Workflow remains preserved** as the official compatibility path without being treated as the whole product ontology.

## 5. Definitions

### Workflow
A guided product surface that narrows the writer’s attention to the most relevant document set in the most sensible order for the current project state and operating mode.

Workflow is:
- guided
- stage-shaped
- reduced-clutter
- task-progressive
- context-aware

Workflow is **not**:
- the total truth of the project
- the only valid way to work
- the only place where documents may be edited
- a claim that the real writing process is universally linear

### Writing Studio
The full document-governed project environment. It exposes the project graph, document states, version history, version tree, comparisons, review gates, Planning Board structures, Story Controls, chapter briefs, revision surfaces, export readiness, and export behavior.

Writing Studio is:
- full-control
- graph-aware
- state-aware
- override-capable
- review/governance-heavy

### Quick Draft
A constrained auxiliary operating mode optimized for speed, downstream consistency, and strong control over generation. Quick Draft deliberately keeps stronger hard-lock behavior and reduced branching freedom.

Quick Draft is:
- fast
- constrained
- governance-heavy
- suitable for writers who want a strongly guided, lock-first experience

Quick Draft is **not** the universal default model of all serious writing.

### Document
Any durable record the system stores and tracks over time. This includes blueprints, chapter outlines, chapter drafts, revision plans, editorial reports, export packages, and related governed records.

### Novel Blueprint
The writer-facing governing design document for the book as a whole. The technical object `novel_spec` remains in the system, but the visible product language should consistently use **Novel Blueprint** or **Blueprint**.

### Planning Board
The dedicated planning surface for binder, outliner, and corkboard views over the project’s planning documents.

## 6. Product Surface Model

NovelWriter has **two primary surfaces**:
1. **Workflow**
2. **Writing Studio**

And **one constrained auxiliary mode**:
3. **Quick Draft**

Quick Draft is not a third equal surface. It is a **mode** that changes the behavior of the guided/governed experience.

### Workflow
- Best for guided progression
- Best for writers who want structure and reduced clutter
- Best for moving through the likely next document set
- May call out blockers, stale documents, and required follow-ups
- May route into Planning Board and Writing Studio where necessary

### Writing Studio
- Best for full project control
- Best for writers working across many documents
- Best for review, comparison, change-control, dependency inspection, and chapter-level governance
- Must remain fully capable even when workflow views exist

### Quick Draft
- May begin from Workflow
- Uses stronger constraints
- Uses stronger hard-lock semantics
- Uses more aggressive downstream use of locked governing documents
- Surfaces impact and reconcile steps when locked documents change

## 7. Default Product Behavior

### Default mode
**Hybrid** is the default operating mode.

That means the default product should assume:
- meaningful guidance is useful,
- some planning is normal,
- drafting may begin without full maximal pre-structuring,
- and upstream documents remain revisable through governed change behavior.

### Default lock posture
In the default product:
- lock is **document-level governing baseline**, not universal stage closure
- review-gate behavior remains important
- downstream generation should prefer governing documents
- changes to governing documents should trigger impact analysis, stale/conflicting marking, and reconcile flows

The default product does **not** claim:
- no changes after this point
- no drafting without one giant universal locked master document
- one universal writing path for all writers

## 8. Relationship to Current MVP Guided Workflow

The current MVP guided workflow remains valid as a governed path.

It should be treated as:
- the current MVP demonstration path,
- one strongly governed operating path,
- a useful basis for Quick Draft and other constrained flows,
- but **not** as the eternal universal product ontology.

### Compatibility Preservation Rule
The current MVP guided workflow remains the protected compatibility baseline during migration.

That means:
- preserve current MVP demo viability,
- preserve the governed proof path,
- reframe its role in the product hierarchy,
- and do not remove or destabilize it before replacement behavior is fully defined and verified.

## 9. Transitional Bridge Pattern — Compiled Governing Blueprint Snapshot

NovelWriter needs a bridge between:
- flexible upstream, document-governed authoring,
- and current engines that expect locked downstream control surfaces.

The bridge pattern is:

1. the writer works in multiple upstream documents,
2. the writer reviews and approves a governing baseline,
3. the system compiles that baseline into a locked downstream snapshot for current engines,
4. planning and drafting engines use that locked compiled snapshot,
5. if upstream documents change, the compiled snapshot becomes stale and requires reconcile or refresh behavior.

### Interim-state interpretation
- This bridge is the **current compatibility model** for engines that still expect locked downstream control surfaces.
- It does **not** demote upstream documents; Blueprint governance and upstream document editing still remain authoritative in Writing Studio.
- The compiled snapshot is an implementation bridge for planning, drafting, and export engines during migration, not the long-term product truth for all governed authoring behavior.
- Reconcile, refresh, and reopen behavior exist because the upstream document graph remains real even while downstream engines still consume compiled state.

### Mode relationship
- **Hybrid** may approve a governing baseline, then compile a locked downstream snapshot for current engines.
- **Quick Draft** may hard-lock more directly and with fewer upstream degrees of freedom.
- **Writing Studio** remains the place where governing upstream documents can be reopened, edited, versioned, superseded, and reconciled.

This is a **transitional architectural bridge**, not a claim that the final product must always operate through one monolithic downstream snapshot model forever.

## 10. Stages Versus Documents

### Stages
Stages remain useful.

But stages are redefined as:
- focus views,
- recommended operating sequence,
- context and task shaping,
- guidance for likely next work.

Stages do **not** carry final truth.

### Documents
Documents carry state.

Documents are the units that can be:
- drafted
- reviewed
- approved
- made governing
- locked
- unlocked
- superseded
- flagged stale
- flagged conflicting
- archived

This decision is foundational and will be formalized in the Governance State Model.

## 11. `novel_spec` and the Novel Blueprint

The technical object `novel_spec` remains part of the architecture.

It is **not** deleted.

Its future role is:
- project orchestration object
- governance/control shell
- reference-bearing parent object
- home of project-level metadata, bundle/palette references, governance state, linked child-document references, and high-level control posture

Its writer-facing meaning should increasingly be expressed as:
- **Novel Blueprint** for the governing book-level design document,
- supported by linked project documents such as market positioning notes, theme statements, chapter outlines, character documents, world documents, revision plans, and related records.

`novel_spec` should stop functioning as the single giant substantive container for:
- market positioning
- theme
- structure
- cast
- world notes
- chapter outline
- and every other major writing layer

Those layers will be addressed in the Canonical Document Taxonomy and ADR_0002.

## 12. What This Decision Does Not Weaken

This decision does **not** weaken:
- concept greenlight
- document version history
- version tree / comparison behavior
- downstream drafting reliance on governed control surfaces where appropriate
- continuity as a first-class system
- Editorial Review and revision as first-class systems
- the current MVP guided workflow
- the validity of Quick Draft as the most constrained path

This decision changes the **product model**, not the product’s seriousness.

## 13. Architecture-Level Guardrails

Do not:
1. reintroduce universal lock-first language as if it were the whole product truth,
2. collapse Workflow and Writing Studio into one muddy surface,
3. destabilize the MVP compatibility path while broadening the product model,
4. let historical migration framing masquerade as current truth,
5. weaken governance, continuity, Editorial Review, or revision while clarifying surface semantics.

## 14. What Is Explicitly Rejected

This architecture decision rejects the following as universal repo-wide truths:

1. **One universal user-facing pipeline is the product ontology.**
2. **All serious work must follow one hard stage-locked sequence.**
3. **Lock always means permanent closure.**
4. **Workflow is more real than Writing Studio.**
5. **The current MVP guided workflow should remain the unqualified default explanation of the full product forever.**
6. **The correct response to flexibility is to discard governance.**

## 15. Companion Canon Documents

This decision is elaborated by the following active companion docs:

1. `02_GOVERNANCE_STATE_MODEL.md`
2. `03_CANONICAL_DOCUMENT_TAXONOMY.md`
3. `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
4. `05_WORKFLOW_MODES_SPEC.md`
5. `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
6. `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
7. `08_CANONICAL_TERMINOLOGY_POLICY.md`

## 17. Acceptance Criteria

This decision memo is accepted when it answers all of the following unambiguously:

- What is Workflow?
- What is Writing Studio?
- What is Quick Draft?
- Which is default?
- Is hard lock universal?
- Does `novel_spec` survive?
- Do stages carry truth or do documents carry state?
- What happens to the MVP guided workflow in the broader canon?
- How does the current implementation preserve compatibility while following this product model?

## 18. Bottom Line

NovelWriter remains governed and document-first.

But from this point forward, the product will be described as:
- a **guided workflow system**,
- a **full document-governed Writing Studio**,
- and a **mode-aware writing platform**,

not as one universal lock-first stage pipeline.
