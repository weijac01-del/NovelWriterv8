# Governance State Model

**Project:** NovelWriter
**Status:** Active canonical reference
**Date:** 2026-04-19
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`

## 1. Purpose

This document defines the canonical governance-state model for NovelWriter.

It exists because the repo already contains multiple overlapping state vocabularies:
- document lifecycle status
- blueprint lock status
- review-gate / readiness-check state
- chapter brief queue state and approval state
- export/source-record readiness

The system needs one shared model that explains:
- what kinds of state exist,
- what each state means,
- how states change,
- and how downstream consequence is handled.

## 2. Core Principles

1. **Documents carry state.**
2. **Different state families must be separated conceptually.**
3. **Lock is not the whole governance model.**
4. **Downstream changes must be impact-aware, not silently auto-rewritten.**
5. **A document may be governing without being permanently frozen.**
6. **Different modes may apply stronger or weaker lock behavior.**
7. **Quick Draft is the strongest hard-lock path.**
8. **State terms must be stable across docs, APIs, UI, and tests.**
9. **Normalize overlapping vocabularies; do not explode them.**
10. **Grow from current governance primitives; do not treat the repo as governance-empty.**

## 3. Compatibility Discipline

Governance evolution must preserve compatibility with the live system and avoid terminology drift.

That means:
- do not replace current lifecycle and lock fields in one shot,
- do not add many unrelated new status systems,
- preserve current repo-understood state concepts where possible,
- normalize overlapping vocabularies into the new model,
- map chapter-brief, approval, request, and lock concepts into the shared model rather than inventing parallel systems.

### Additive extension first
During compatibility-sensitive evolution:
- existing lifecycle and lock fields may remain in place,
- new governance/review/freshness/export layers may be introduced additively,
- backward-compatible mapping is preferred before hard replacement.

## 4. State Families

NovelWriter uses five conceptual state families.

### 4.1 Lifecycle State
This answers: where is this document in its version/lifecycle history?

Canonical lifecycle values:
- **draft** — working version in progress
- **active** — current usable version in ordinary work
- **superseded** — replaced by a newer authoritative version
- **archived** — retained for history, not current

### 4.2 Governance State
This answers: what level of review/control authority does this document currently have?

Canonical governance values:
- **unreviewed** — no formal review yet
- **reviewed** — reviewed but not yet approved
- **approved** — accepted for current use
- **governing** — designated as the current baseline for downstream work
- **locked** — governing and edit-protected unless deliberately reopened
- **unlocked** — previously locked, now reopened for change
- **rejected** — explicitly not accepted for current use

### 4.3 Freshness State
This answers: how does this document relate to changes in upstream governing documents?

Canonical freshness values:
- **fresh** — aligned with current governing inputs
- **impacted** — an upstream change may affect this document; review recommended
- **stale** — upstream change materially invalidates assumptions; update required
- **conflicting** — current content contradicts governing inputs or another governing document

### 4.4 Review-Gate / Readiness State
This answers: has the document passed required checks for the next intended use?

Canonical values:
- **not_checked**
- **in_review**
- **passed**
- **failed**
- **waived**

The writer-facing label for this family should favor **Readiness Check** and **Review Gate** language rather than technical readiness-check jargon.

### 4.5 Export / Source-Record State
This answers: is the document or downstream deliverable cleared for export/use?

Canonical values:
- **not_ready**
- **ready_with_warnings**
- **ready**
- **blocked**

### 4.6 Composition Mechanics State (Reference)

Composition snapshots, composition runs, and chapter draft versions add mechanics state tracked in doc 14. This layer is additive to the five core state families.


## 5. Canonical Meanings of Key Terms

### Reviewed
A human or system review pass has occurred. Reviewed does not automatically mean approved.

### Approved
The document has been accepted for use in the current project context.

### Governing
The document is the current baseline that downstream work should prefer.

### Locked
The document is governing and protected against ordinary direct editing. Editing it requires unlock or controlled change behavior. In some flows it may also function as the approved source for downstream compilation/generation.

### Unlocked
A previously locked document has been reopened for revision. This may create downstream impact and may invalidate compiled downstream snapshots.

### Superseded
A newer document version has replaced the old version as the current baseline.

### Stale
A downstream or related document is no longer sufficiently aligned with the current governing baseline.

### Conflicting
A document or field directly contradicts another governing source or required rule.

## 6. Scope of Governing State

A project may have **multiple governing baselines by scope**.

Examples:
- governing premise
- governing beat sheet
- governing character document for Character A
- governing chapter outline
- governing world rules
- governing chapter brief for Chapter 7

“Governing” is therefore **scoped**, not necessarily singular.

The system must not assume one giant master document is the only possible governing object.

The technical object `novel_spec` may still be the governing orchestration shell for project-level control, while subordinate documents carry their own scoped governing state.

## 7. Lock Semantics

### 7.1 Default product lock behavior
In default product behavior:
- lock means governing baseline plus edit protection
- lock does **not** mean permanent closure
- locked documents may be reopened through explicit unlock/change-control behavior
- lock may also mean “approved source for downstream compilation/generation”
- downstream consequence is handled by impact analysis and reconcile flows

### 7.2 Quick Draft lock behavior
In Quick Draft:
- lock is stronger
- downstream generation relies more aggressively on locked governing documents
- unlocks should produce stronger warnings and more aggressive stale/conflicting propagation
- the writer is intentionally choosing a more constrained path

### 7.3 Lock does not mean
- no changes can ever happen
- no upstream revision is possible
- every downstream document must be silently rewritten
- one global stage is now irreversible

## 8. State Transition Rules

### 8.1 Basic lifecycle
`draft -> active -> superseded -> archived`

### 8.2 Basic governance path
`unreviewed -> reviewed -> approved -> governing -> locked`

A document may also move:
- `locked -> unlocked`
- `unlocked -> reviewed`
- `reviewed -> rejected`
- `approved -> rejected`
- `governing -> superseded`

### 8.3 Freshness transitions
An upstream governing change may trigger:
- `fresh -> impacted`
- `fresh -> stale`
- `fresh -> conflicting`

A reconcile/update pass may return:
- `impacted -> fresh`
- `stale -> fresh`
- `conflicting -> fresh`
- or leave a document blocked

### 8.4 Review-gate / readiness transitions
`not_checked -> in_review -> passed`
`not_checked -> in_review -> failed`
`failed -> passed` after repair
`failed -> waived` only where policy allows

## 9. Downstream Impact Rules

When a governing document changes, the system must not silently rewrite all downstream documents.

The canonical response is:
1. identify affected documents
2. classify impact
3. mark freshness state
4. generate impact summary
5. propose follow-through changes where possible
6. allow explicit reconcile behavior

### Impact classes
- **none**
- **advisory**
- **material**
- **blocking**
- **export-critical**

### Typical outcomes
- advisory -> mark impacted
- material -> mark stale
- contradiction -> mark conflicting
- export-critical contradiction -> block export state

## 10. Reconcile Behavior

A reconcile action is the controlled process by which the system:
- reviews the effect of upstream changes,
- updates or regenerates affected documents,
- records what changed,
- and returns documents to fresh state where appropriate.

Reconcile may be:
- writer-driven,
- AI-assisted,
- or mixed.

Reconcile must always preserve traceability.

### Unlock and supersede require reconcile context
Unlock and supersede are not standalone state transitions where downstream governed documents already exist.

They should be accompanied by:
- impact analysis,
- stale/conflicting marking,
- and reconcile requirements where appropriate.

## 11. Change Paths

### Direct edit
For ordinary editable documents in default mode.

### Unlock and edit
For previously locked documents.

### Change request
For situations where a locked governing document should not be directly edited immediately, but a structured proposal should be made first.

Blueprint change requests already exist conceptually in the repo and should be generalized where useful.

## 12. Reuse What Is Already There

The new governance model should grow out of current repo primitives rather than treating the repo as governance-empty.

Examples of reusable current concepts include:
- chapter briefs
- governing matrices / governing records
- change requests
- continuity updates
- revision tasks
- state histories
- approval states

## 13. UI Expectations

### Workflow
- simplified state badges
- focused warnings
- next required action
- impact summaries
- reduced clutter

### Writing Studio
- full state detail
- version history
- version tree
- comparison
- change requests
- stale/conflicting queues
- export/source-record details

## 14. API / Model Expectations

The shared type layer should eventually distinguish at minimum:
- lifecycle state
- governance state
- freshness state
- review-gate/readiness state
- export state

The system should avoid collapsing all of these into a single overloaded `status` field.

Additional canon-reset governance clarifications:
- downstream-driving is a specialized subtype of governing.
- chapter staleness maps impacted, stale, and conflicting from composition snapshot lineage.
- downstream-driving promotion triggers impact analysis.
- silent staleness computation without writer visibility is explicitly rejected.


## 15. Explicitly Rejected

This model rejects:
- lock as the only governance concept
- one global monolithic state field
- silent full-project rewrite after governing changes
- using stage completion as the main source of truth
- introducing a new state vocabulary without mapping existing ones
- uncontrolled proliferation of partially overlapping status fields

## 16. Open Questions

1. Which state families should be universal across all document types?
2. Which documents need hard lock in default mode versus only in Quick Draft?
3. Which stale states are advisory versus blocking?
4. How much reconcile automation is acceptable before writer approval is required?
5. Which existing repo state fields map directly into this model?

## 17. Bottom Line

NovelWriter will use a **layered governance-state model**.

Lock survives, but as one state concept within a broader system of:
- lifecycle,
- governance,
- freshness,
- review-gate/readiness,
- and export clearance.

## Rewrite Note

Date: 2026-04-19. Added canon-reset governance and freshness semantics integrating docs 13, 14, and 15. Source: CANON_RESET_MEMO.
