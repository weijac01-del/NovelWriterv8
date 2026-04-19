# Workflow Modes Spec

**Project:** NovelWriter  
**Status:** Active canonical reference  
**Date:** 2026-03-31  
**Depends on:** Architecture Decision, Governance State Model, Canonical Document Taxonomy, Document Dependency and Propagation Model

## 1. Purpose

This document defines the canonical workflow modes for NovelWriter.

It exists because the accepted product direction requires:
- one default mode that fits the broadest serious-writer workflow,
- at least one more constrained governed mode,
- and clear support for different planning/dependency postures without turning the product into a shapeless free-for-all.

## 2. Core Principles

1. **Hybrid is the default mode.**
2. **Quick Draft is a constrained auxiliary mode.**
3. **Modes change defaults, emphasis, warnings, and required documents.**
4. **Modes do not create entirely different products.**
5. **Writers may transition modes, but transitions may trigger impact/reconcile requirements.**
6. **Mode support begins as explicit metadata before it becomes deep branching behavior.**

## 3. Canonical Modes

NovelWriter will support five named modes:
1. **Hybrid** (default)
2. **Heavy Outliner**
3. **Discovery**
4. **Series**
5. **Quick Draft**

## 4. Operational mode status

Current operational status:

- **Hybrid** — operational default mode
- **Quick Draft** — operational constrained auxiliary mode
- **Heavy Outliner** — defined but deferred
- **Discovery** — defined but deferred
- **Series** — defined but deferred

Deferred modes remain part of the canonical mode set, but they should be described as deferred until they gain full operational rollout.

## 5. Persistence and visibility rule

Mode is not aspirational metadata. It is persisted project state and must remain visible in project settings, headers, context rails, and mode-aware behavior.

## 6. Hybrid Mode (Default)

### Purpose
For writers who want meaningful structure and governance without maximum pre-draft rigidity.

### Expected behavior
- light-to-moderate planning before drafting
- governing documents remain revisable
- workflow provides sensible next-step guidance
- Writing Studio remains available at all times

### Default document stack
- premise
- market positioning
- beat sheet
- character documents for core cast
- continuity ledger
- chapter drafts
- editorial assessment
- revision plan

### Optional documents
- chapter outline
- scene cards
- expanded world notes
- theme statement

### Lock posture
- document-level governing state
- lock available, but not universal hard gate
- impact-aware changes if governing documents shift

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

rather than “no changes after this point.”

### Flow Through posture

Flow Through remains explicit and writer-gated. It is initiated from Planning Studio in both Hybrid and Quick Draft postures, with stronger lock expectations in Quick Draft.


## 7. Heavy Outliner Mode

### Purpose
For writers who want full pre-draft planning and stronger structure before prose generation.

### Expected behavior
- more front-loaded planning
- richer use of beat sheet, chapter outline, scene cards, world notes, character stack
- drafting begins after a denser plan exists

### Default document stack
- premise
- market positioning
- theme statement
- beat sheet
- chapter outline
- scene cards
- character documents
- world/setting notes
- continuity ledger
- chapter drafts
- editorial assessment
- revision plan

### Lock posture
- stronger than Hybrid, but still document-level rather than universal stage closure
- planning documents may be governing and locked earlier

## 8. Discovery Mode

### Purpose
For writers who need drafting freedom and want structure to emerge during or after drafting.

### Expected behavior
- minimal front-loaded document requirements
- drafting may begin from premise plus light context
- structural documents may be generated later
- reverse outline becomes especially important

### Default document stack
- premise
- optional market positioning
- optional theme note
- continuity ledger
- chapter drafts
- reverse outline
- editorial assessment
- revision plan

### Optional later additions
- beat sheet
- character documents
- chapter outline
- scene cards

### Lock posture
- weakest default lock posture
- governance still exists, but fewer early hard expectations

## 9. Series Mode

### Purpose
For projects that must maintain durable canon across multiple books.

### Expected behavior
- persistent series-level references
- stronger continuity and world/character governance
- book-level work may still use Hybrid, Outliner, or Discovery style internally

### Series-level document stack
- series bible
- character bible
- world bible
- series arc outline
- series-level continuity ledger

### Project-level document stack
inherits one of:
- Hybrid
- Heavy Outliner
- Discovery

### Lock posture
- strong for series canon documents
- controlled change behavior critical
- reconcile requirements likely stronger than in standalone books

## 10. Quick Draft Mode

### Purpose
For writers who want a fast, highly constrained, lock-first downstream generation path.

### Expected behavior
- fewer choices
- stronger pre-generation review/lock behavior
- stronger dependency enforcement
- more aggressive stale/conflicting surfacing after changes
- more guided forward momentum

### Default document stack
- premise
- market positioning
- constrained story-structure layer
- core character set
- minimal required planning payload
- continuity ledger
- chapter drafts
- editorial review / revision / export package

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

### Important note
Quick Draft is **not** the universal product default.  
It is a constrained auxiliary mode.

## 11. Mode Transition Rules

Writers may switch modes, but mode transitions should not be silent.

Mode changes should:
- record the transition
- update expected document requirements
- reclassify warnings/gates where necessary
- surface new missing documents if relevant
- trigger impact/reconcile checks where constraints differ meaningfully

### Example transitions
Hybrid -> Quick Draft:
- stronger hard-lock expectations
- stronger required minimum document set
- stronger stale/conflicting handling
- may require a refreshed compiled governing snapshot

Discovery -> Hybrid:
- suggest creation of beat sheet, character documents, or market positioning from existing draft/reverse outline

Quick Draft -> Hybrid:
- reopen more flexible upstream change paths
- maintain impact/reconcile visibility for previously constrained downstream documents

## 12. Entry and Reentry Rules

### New project entry
The writer may select or be defaulted into a mode.

### Reentry
The project should remember:
- current mode
- last-used surface
- current blockers or next required actions

The system should not assume every resumed project always returns to Workflow by default once richer document work exists.

## 13. Mode-Specific Guidance

### Hybrid
Balanced, next-best-step guidance.

### Heavy Outliner
Planning-first emphasis.

### Discovery
Draft-first emphasis, with later structural support.

### Series
Canon and continuity-first emphasis.

### Quick Draft
Strong guided progression with constrained branching.

## 14. Explicitly Rejected

This workflow-modes document rejects:
- one universal mode pretending to fit everyone
- burying Quick Draft as if it were the only truth of the product
- adding so many modes that the product becomes incoherent
- making mode changes invisible
- treating modes as entirely separate codebases

Additional rejected framings:
- chapter composition as a distinct operational mode
- manual drafting as a distinct operational mode
- guided workflow as prose-generation mode


## 15. Deferred-mode rule

Heavy Outliner, Discovery, and Series remain valid canonical modes, but contributor-facing docs must describe them as **defined but deferred** until their operational rollout becomes real.

## 16. Open Questions

1. Should Quick Draft be selectable only at project start, or switchable later?
2. How much document auto-generation is acceptable when switching modes?
3. Should Series be a top-level mode or a project-level overlay?
4. Which mode should current MVP guided workflow map to?
5. Should Heavy Outliner and Discovery ship together or in phases?

## 17. Bottom Line

NovelWriter will be **mode-aware**.

Its default behavior is **Hybrid**.  
Its strongest governed fast path is **Quick Draft**.  
Its other modes adjust document depth, guidance, and lock posture without abandoning the same underlying governed document system.

## Rewrite Note

Date: 2026-04-19. Added action-not-mode principle and Flow Through posture clarifications integrating docs 13 and 14. Source: CANON_RESET_MEMO.
