# Workflow Modes Spec

**Project:** PMJAK/NovelWriterv3  
**Status:** Draft for canonization  
**Date:** 2026-03-29  
**Depends on:** Architecture Decision, Governance State Model, Artifact Taxonomy, Dependency and Propagation Model

## 1. Purpose

This document defines the canonical workflow modes for NovelWriter.

It exists because the accepted product direction requires:
- one default mode that fits the broadest serious-writer workflow,
- at least one more constrained governed mode,
- and clear support for different planning/dependency postures without turning the product into a shapeless free-for-all.

## 2. Design Principles

1. **Hybrid is the default mode.**
2. **Quick Draft is a constrained auxiliary mode.**
3. **Modes change defaults, emphasis, warnings, and required artifacts.**
4. **Modes do not create entirely different products.**
5. **Users may transition modes, but transitions may trigger impact/reconcile requirements.**
6. **Mode support begins as explicit metadata before it becomes deep branching behavior.**

## 3. Mode Definitions

### 3.1 Hybrid (Default)
For users who want meaningful structure and governance without maximum pre-draft rigidity.

### 3.2 Heavy Outliner
For users who want more front-loaded structure and denser planning.

### 3.3 Discovery
For users who need drafting freedom and let structure emerge through drafting.

### 3.4 Series
For projects that must preserve durable canon across multiple books.

### 3.5 Quick Draft
For users who want a fast, highly constrained, lock-first downstream generation path.

## 4. First Implementation Modes

The full target operating model includes multiple modes, but the first implementation-class split should be:

- **Hybrid** (default)
- **Quick Draft** (constrained)

Other modes may exist at the conceptual and documentation level before they become deeply implemented behavioral branches.

## 5. Mode Comparison Matrix

### Pre-Draft Artifact Expectations
- **Hybrid:** light-to-moderate artifact expectations
- **Heavy Outliner:** dense planning artifact expectations
- **Discovery:** minimal front-loaded requirements
- **Series:** additional series-level canon artifacts
- **Quick Draft:** minimum required governed set before downstream execution

### Lock Discipline
- **Hybrid:** document-level lock, revisable with reconcile
- **Heavy Outliner:** stronger early structural lock
- **Discovery:** weakest early lock posture
- **Series:** strong canon lock where needed
- **Quick Draft:** strongest lock posture

### Gating Behavior
- **Hybrid:** moderate guidance and review checkpoints
- **Heavy Outliner:** stronger planning completeness expectations
- **Discovery:** fewer early gates
- **Series:** stronger canon and continuity gating
- **Quick Draft:** strongest downstream gating

### Staleness Enforcement
- **Hybrid:** visible and important, but often not immediately blocking
- **Heavy Outliner:** stronger structural freshness pressure
- **Discovery:** more advisory early, stronger later
- **Series:** stronger cross-book freshness pressure
- **Quick Draft:** strongest stale/blocking posture

### Reconciliation Posture
- **Hybrid:** user-mediated and traceable
- **Heavy Outliner:** structured and planning-heavy
- **Discovery:** flexible and lighter early
- **Series:** more formal canon reconciliation
- **Quick Draft:** stronger refresh/reconcile expectations

## 6. Mode Selection

### 6.1 Selection point
Mode may be selected:
- at project creation,
- later in project settings,
- and eventually via recommendation logic.

### 6.2 Default mode
**Hybrid** is the default.

### 6.3 Mode switching
Mode switching should:
- record the transition
- update expected artifact requirements
- reclassify warnings/gates where necessary
- surface new missing artifacts if relevant
- trigger impact/reconcile checks where constraints differ meaningfully

### 6.4 Mode recommendation logic
Recommendation logic may eventually use:
- genre/project type
- amount of existing planning material
- project history
- series status
- user preference
- prior workflow behavior

Recommendation must remain advisory, not mandatory.

## 7. Hybrid Workflow Stages

### Purpose
For users who want meaningful structure and governance without maximum pre-draft rigidity.

### Expected behavior
- light-to-moderate planning before drafting
- governing artifacts remain revisable
- workflow provides sensible next-step guidance
- workstation remains available at all times

### Default artifact stack
- premise document
- genre/market note
- beat sheet
- character sheets for core cast
- continuity ledger
- chapter drafts
- editorial assessment
- revision plan

### Optional artifacts
- chapter outline
- scene cards
- expanded world notes
- theme statement

### Lock posture
- document-level governing state
- lock available, but not universal hard gate
- impact-aware changes if governing docs shift

### Bridge behavior
Hybrid should support:
1. flexible upstream documents,
2. approval of a governing baseline,
3. compilation of a locked downstream snapshot for current engines where needed,
4. later unlock/supersede/reconcile behavior.

### Copy expectation
Hybrid should prefer language such as:
- approve governing baseline
- compile downstream snapshot
- unlock and reconcile
- impact review

## 8. Heavy Outliner Workflow Stages

### Expected behavior
- more front-loaded planning
- richer use of beat sheet, chapter outline, scene cards, world notes, character stack
- drafting begins after a denser plan exists

### Default artifact stack
- premise
- market note
- theme statement
- beat sheet
- chapter outline
- scene cards
- character sheets
- world/setting notes
- continuity ledger
- chapter drafts
- editorial assessment
- revision plan

### Lock posture
- stronger than Hybrid, but still document-level rather than universal stage closure
- planning artifacts may be governing and locked earlier

## 9. Discovery Workflow Stages

### Expected behavior
- minimal front-loaded artifact requirements
- drafting may begin from premise plus light context
- structural artifacts may be generated later
- reverse outline becomes especially important

### Default artifact stack
- premise
- optional market note
- optional theme note
- continuity ledger
- chapter drafts
- reverse outline
- editorial assessment
- revision plan

### Optional later additions
- beat sheet
- character sheets
- chapter outline
- scene cards

### Lock posture
- weakest default lock posture
- governance still exists, but fewer early hard expectations

## 10. Series Workflow Stages

### Expected behavior
- persistent series-level references
- stronger continuity and world/character governance
- book-level work may still use Hybrid, Outliner, or Discovery style internally

### Series-level artifact stack
- series bible
- character bible
- world bible
- series arc outline
- series-level continuity ledger

### Project-level artifact stack
inherits one of:
- Hybrid
- Heavy Outliner
- Discovery

### Lock posture
- strong for series canon artifacts
- controlled change behavior critical
- reconcile requirements likely stronger than in standalone books

## 11. Quick Draft Workflow Stages

### Expected behavior
- fewer choices
- stronger pre-generation review/lock behavior
- stronger dependency enforcement
- more aggressive stale/conflict surfacing after changes
- more guided forward momentum

### Default artifact stack
- premise
- market note
- constrained beat/structure layer
- core character set
- minimal required planning payload
- continuity ledger
- chapter drafts
- QA/revision/export package

### Lock posture
- strongest in the product
- hard lock valid and expected
- unlocks produce stronger warnings and broader reconcile needs

### Bridge behavior
Quick Draft should support:
1. direct hard lock,
2. fewer choices,
3. faster downstream generation,
4. stronger stale/blocking behavior after change,
5. stronger expectation of a refreshed compiled downstream snapshot when governing inputs change.

### Copy expectation
Quick Draft may keep stronger lock-finality wording than Hybrid, but it must still be truthful:
- downstream change requires impact analysis,
- unlock is still possible,
- major changes are still visible and recorded.

Quick Draft is **not** the universal product default.  
It is a constrained auxiliary mode.

## 12. Relationship to Other Documents

This document:
- depends on state behavior from the Governance State Model,
- depends on artifact expectations from the Taxonomy,
- depends on impact/reconcile posture from Dependency and Propagation,
- and constrains surface copy and emphasis in UI/IA.

## 13. Acceptance Criteria

This spec is accepted when it clearly defines:
- all target modes,
- which mode is default,
- which modes are first implementation modes,
- how modes differ in artifacts, lock posture, gating, stale behavior, and reconcile posture,
- and how mode switching behaves.

## 14. Bottom Line

NovelWriter is **mode-aware**.

Its default behavior is **Hybrid**.  
Its strongest governed fast path is **Quick Draft**.  
Its other modes adjust artifact depth, guidance, and lock posture without abandoning the same underlying governed artifact system.
