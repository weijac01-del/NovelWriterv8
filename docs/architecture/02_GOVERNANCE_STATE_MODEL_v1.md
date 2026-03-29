# Governance State Model

**Project:** PMJAK/NovelWriterv3  
**Status:** Draft for canonization  
**Date:** 2026-03-29  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WORKSTATION_QUICK_DRAFT_v4.md`

## 1. Purpose

This document defines the canonical governance-state model for NovelWriter.

It exists because the repo already contains multiple overlapping state vocabularies:
- artifact lifecycle status
- spec lock status
- checkpoint review/validation state
- chapter packet queue state and approval state
- release/provenance readiness

The system needs one shared model that explains:
- what kinds of state exist,
- what each state means,
- how states change,
- and how downstream consequence is handled.

## 2. Design Principles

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

## 3. Migration Discipline

The future governance model must be introduced with discipline.

That means:
- do not replace current lifecycle and lock fields in one shot,
- do not add many unrelated new status systems,
- preserve current repo-understood state concepts where possible,
- normalize overlapping vocabularies into the new model,
- map chapter-packet, approval, request, and lock concepts into the shared model rather than inventing parallel systems.

### 3.1 Additive extension first
During migration:
- existing lifecycle and lock fields may remain in place,
- new governance/review/freshness/release layers may be introduced additively,
- backward-compatible mapping is preferred before hard replacement.

## 4. State Layers

NovelWriter uses five conceptual state layers.

### 4.1 Lifecycle State
This answers: where is this document in its version/lifecycle history?

Canonical lifecycle values:
- **draft** — working version in progress
- **active** — current usable version in ordinary work
- **superseded** — replaced by a newer authoritative version
- **archived** — retained for history, not current

### 4.2 Editability / Governance State
This answers: what level of edit restriction and governing authority does this document currently have?

Canonical governance values:
- **unreviewed** — no formal review yet
- **reviewed** — reviewed but not yet approved
- **approved** — accepted for current use
- **governing** — designated as the current baseline for downstream work
- **locked** — governing and edit-protected unless deliberately reopened
- **unlocked** — previously locked, now reopened for change
- **rejected** — explicitly not accepted for current use

### 4.3 Dependency Freshness
This answers: how does this document relate to changes in upstream governing documents?

Canonical freshness values:
- **fresh** — aligned with current governing inputs
- **impacted** — an upstream change may affect this document; review recommended
- **stale** — upstream change materially invalidates assumptions; update required
- **conflicting** — current content contradicts governing inputs or another governing artifact

### 4.4 Review State
This answers: has the document passed required checks for the next intended use?

Canonical review/gate values:
- **not_checked**
- **in_review**
- **passed**
- **failed**
- **waived**

### 4.5 Release Readiness
This answers: is the document or downstream deliverable cleared for release/export/use?

Canonical release values:
- **not_ready**
- **ready_with_warnings**
- **ready**
- **blocked**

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

## 6. State Transitions

### 6.1 Lifecycle transitions
`draft -> active -> superseded -> archived`

### 6.2 Editability / governance transitions
`unreviewed -> reviewed -> approved -> governing -> locked`

A document may also move:
- `locked -> unlocked`
- `unlocked -> reviewed`
- `reviewed -> rejected`
- `approved -> rejected`
- `governing -> superseded`

### 6.3 Dependency freshness transitions
An upstream governing change may trigger:
- `fresh -> impacted`
- `fresh -> stale`
- `fresh -> conflicting`

A reconcile/update pass may return:
- `impacted -> fresh`
- `stale -> fresh`
- `conflicting -> fresh`
- or leave a document blocked

### 6.4 Review state transitions
`not_checked -> in_review -> passed`  
`not_checked -> in_review -> failed`  
`failed -> passed` after repair  
`failed -> waived` only where policy allows

## 7. Lock Semantics

### 7.1 What lock means
In default product behavior:
- lock means governing baseline plus edit protection
- lock does **not** mean permanent closure
- locked documents may be reopened through explicit unlock/change-control behavior
- lock may also mean “approved source for downstream compilation/generation”
- downstream consequence is handled by impact analysis and reconcile flows

### 7.2 What unlock means
Unlock means:
- the artifact is reopened for change,
- downstream reliance on the locked version may need reevaluation,
- compiled downstream snapshots may become stale,
- impact analysis and reconcile should accompany the event.

### 7.3 What supersede means
Supersede means:
- a new version replaces the prior governing or locked version as the current baseline,
- history remains intact,
- downstream consumers should now prefer the new baseline,
- reconcile may still be required for already-derived artifacts.

### 7.4 Lock behavior by mode
- **Hybrid:** lock is document-level and controlled, but revision remains expected.
- **Heavy Outliner:** lock may be used earlier on structural artifacts.
- **Discovery:** lock is less emphasized early.
- **Series:** lock is especially important for canon-heavy reference artifacts.
- **Quick Draft:** lock is strongest and downstream conformity is highest.

## 8. Governing Baseline Resolution

A project may have **multiple governing baselines by scope**.

Examples:
- governing premise
- governing beat sheet
- governing character sheet for Character A
- governing chapter outline
- governing world rule set
- governing chapter packet for Chapter 7

“Governing” is therefore **scoped**, not necessarily singular.

The system must not assume one giant master document is the only possible governing object.

`novel_spec` may still be the governing orchestration artifact for project-level control, while subordinate artifacts carry their own scoped governing state.

### 8.1 Compiled downstream snapshots
A governing baseline may be compiled into a locked downstream snapshot for current engines. That compiled snapshot is not the same thing as the full upstream artifact graph.

## 9. Downstream Impact and Reconciliation

When a governing document changes, the system must not silently rewrite all downstream artifacts.

The canonical response is:
1. identify affected artifacts
2. classify impact
3. mark freshness state
4. generate impact summary
5. propose follow-through changes where possible
6. allow explicit reconcile behavior

### 9.1 Impact detection
Impact classes:
- **none**
- **advisory**
- **material**
- **blocking**
- **release-critical**

### 9.2 Staleness marking
Typical outcomes:
- advisory -> mark impacted
- material -> mark stale
- contradiction -> mark conflicting
- release-critical contradiction -> block release state

### 9.3 Conflict detection
Conflict may arise from:
- contradiction with governing source,
- contradiction with compiled downstream snapshot,
- contradiction between sibling governing artifacts,
- contradiction with release/provenance requirements.

### 9.4 Reconciliation actions
Reconcile may:
- regenerate a derived artifact
- refresh a compiled snapshot
- create a revision task
- require manual review
- clear stale/conflict flags after confirmation

### 9.5 Reconciliation behavior by mode
- **Default modes:** user-mediated and traceable.
- **Quick Draft:** stronger warnings, more required refresh behavior, more blocking consequences when downstream governed artifacts already exist.

## 10. State History

Every important governance event should be historically recoverable.

State history should record:
- prior state
- new state
- reason
- actor
- timestamp
- affected downstream summaries where relevant

## 11. Existing Repo Primitives and Alignment

The new governance model should grow out of current repo primitives rather than treating the repo as governance-empty.

Examples of reusable current concepts include:
- chapter packets
- governing matrices
- change requests
- continuity proposals
- revision tasks
- state histories
- approval states

These are evidence that the repo already has the raw material for a normalized governance model.

## 12. Relationship to Other Documents

This document:
- formalizes the “documents carry state” rule from ADR_0001,
- informs typed dependency handling in the Dependency and Propagation Model,
- constrains how modes differ in the Workflow Modes Spec,
- and constrains how state is communicated in UI/IA.

## 13. API / Model Expectations

The shared type layer should eventually distinguish at minimum:
- lifecycle state
- governance/editability state
- freshness state
- review/gate state
- release state

The system should avoid collapsing all of these into a single overloaded `status` field.

## 14. Explicitly Rejected

This model rejects:
- lock as the only governance concept
- one global monolithic state field
- silent full-project rewrite after governing changes
- using stage completion as the main source of truth
- introducing a new state vocabulary without mapping existing ones
- uncontrolled proliferation of partially overlapping status fields

## 15. Acceptance Criteria

This model is accepted when it answers:
- what kinds of state exist,
- what lock means,
- what unlock means,
- what supersede means,
- how stale/conflict states arise,
- how downstream impact is handled,
- and how current repo primitives map forward without state explosion.

## 16. Bottom Line

NovelWriter uses a **layered governance-state model**.

Lock survives, but as one state concept within a broader system of:
- lifecycle,
- governance/editability,
- dependency freshness,
- review/gate state,
- and release readiness.
