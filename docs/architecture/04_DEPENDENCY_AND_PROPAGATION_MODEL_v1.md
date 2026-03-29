# Dependency and Propagation Model

**Project:** PMJAK/NovelWriterv3  
**Status:** Draft for canonization  
**Date:** 2026-03-29  
**Depends on:** Architecture Decision, Governance State Model, Canonical Artifact Taxonomy

## 1. Purpose

This document defines how artifacts relate to each other and what happens when governing artifacts change.

It exists because the accepted direction requires:
- strong linking between artifacts,
- explicit downstream awareness,
- and controlled follow-through behavior,

without creating:
- silent project-wide auto-rewrite,
- graph ambiguity,
- or unmanageable state chaos.

## 2. Design Principles

1. **Everything important may link; not everything should auto-propagate.**
2. **Propagation is advisory and traceable by default.**
3. **Harder propagation rules may apply in Quick Draft.**
4. **Dependency types must be explicit.**
5. **Impact must be classified.**
6. **Impact reports must be first-class.**
7. **Reconcile must be visible, recordable, and stateful.**
8. **No silent major rewrite.**
9. **Do not leave dependency semantics as loose metadata blobs.**

## 3. Dependency Relationship Types

### 3.1 Governs
The upstream artifact is the formal baseline for downstream work.

### 3.2 Informs
The upstream artifact influences downstream work, but does not strictly govern it.

### 3.3 Derives From
The downstream artifact was generated or materially built from the upstream artifact.

### 3.4 Depends On
The downstream artifact cannot be interpreted or validated properly without the upstream artifact.

### 3.5 References
The downstream artifact cites or uses the upstream artifact as a source of context, but is not formally governed by it.

### 3.6 Conflicts With
The artifact materially contradicts another artifact or governing rule.

## 4. The Dependency Graph

### 4.1 Graph structure
The system should be able to answer:
- What governs this artifact?
- What does this artifact derive from?
- Which artifacts depend on this one?
- Which artifacts are likely impacted if this changes?
- Which artifacts conflict with this one?

### 4.2 Canonical governing hierarchy
A typical hierarchy is:
- project-level orchestration / premise / structure
- cast and world references
- planning artifacts
- chapter packets
- chapter drafts
- post-draft/revision/export artifacts

This hierarchy is conceptual and mode-dependent, not a claim that one rigid chain always exists.

### 4.3 Dependency registration
Dependency relationships should not remain only as:
- ad hoc arrays,
- freeform metadata blobs,
- or human-memory-only assumptions,
if safe propagation and stale/conflict handling are expected.

## 5. Impact Analysis

When an upstream artifact changes, the system must classify downstream impact as:
- **none**
- **advisory**
- **material**
- **blocking**
- **release-critical**

### 5.1 Triggering conditions
Impact may be triggered by:
- lock/unlock
- supersede
- baseline refresh
- content changes in governing artifacts
- changes to compiled downstream snapshots
- runtime-control changes that affect chapter execution

### 5.2 Impact report contents
An **impact report** should conceptually identify:
- source artifact
- affected artifacts
- dependency type
- severity
- resulting freshness states
- suggested reconcile actions

### 5.3 Impact severity classification
Typical mapping:
- references/informs changes often -> advisory
- governs changes often -> material or blocking
- conflicts_with -> blocking or release-critical
- snapshot drift may become stale but not always blocking

## 6. Staleness Cascading Rules

### 6.1 Direct staleness
Direct dependents of a materially changed governing artifact may become impacted, stale, or conflicting.

### 6.2 Transitive staleness
Derived or dependent artifacts downstream of stale artifacts may inherit degraded freshness.

### 6.3 Cascade depth limit
The system may need practical limits for automatically surfaced cascades, but those limits should not conceal material downstream risk.

### 6.4 Staleness clearing
Staleness clears only when:
- the affected artifact is updated,
- or an explicit reconcile/waive/accept decision is recorded where policy allows.

## 7. Conflict Detection

### 7.1 Automated conflict detection
Automated conflict detection should focus on:
- contradiction with governing source,
- contradiction with compiled downstream snapshot,
- contradiction between sibling governing artifacts,
- contradiction with release/provenance obligations.

### 7.2 Conflict types
- factual/canon contradiction
- scope/authority contradiction
- release/provenance contradiction
- continuity contradiction
- style/runtime-control contradiction where those controls are binding

### 7.3 Conflict resolution
Resolution may require:
- update,
- regenerate,
- create revision task,
- reject changed baseline,
- or deliberate waiver where policy allows.

## 8. Reconciliation Workflows

### 8.1 Single-artifact reconciliation
Used where one stale/conflicting artifact can be individually repaired.

### 8.2 Batch reconciliation
Used where one governing change affects many downstream artifacts.

### 8.3 Reconciliation in Quick Draft Mode
Quick Draft uses stronger warnings, stronger blocking behavior, and stronger expectation of downstream conformity and snapshot refresh.

### 8.4 Reconciliation in Discovery Mode
Discovery may tolerate more advisory and non-blocking structural drift early, while still surfacing material conflicts.

## 9. The Governing-Change Decision Matrix

### When a Premise Document changes:
- beat sheet, chapter outline, chapter packets, and related drafts may become impacted or stale.

### When a Story Architecture changes:
- beat sheet, chapter outline, chapter packets, reverse outline, and revision plan are likely affected.

### When a Character Sheet changes:
- chapter packets, chapter drafts, continuity ledger, and revision tasks may be affected.

### When a Chapter Outline changes:
- related chapter packets, chapter drafts, and planning summaries may be affected.

### When a Style Palette changes:
- chapter packets, chapter drafts, QA checks, and editorial assessment expectations may be affected.

### When a Continuity Ledger is updated:
- chapter packets, chapter drafts, release readiness, and revision tasks may be affected depending on severity.

## 10. Chapter-Packet-Centered Dependency Example

The chapter packet is the main downstream governed production unit.

A canonical dependency example is:
- premise / market note / structure / character / world / continuity references govern or inform chapter packets,
- chapter packets derive chapter drafts,
- chapter drafts derive reverse outlines,
- revision packets and continuity proposals reconnect back into the graph,
- release and export depend on the governed downstream record.

## 11. Existing Repo Primitives and Alignment

The repo already hints at these patterns through:
- governing matrices
- runtime-control snapshots
- predraft revision references
- continuity proposals
- chapter QA gates
- revision tasks
- release/provenance checks

The future model should formalize this rather than invent an entirely new dependency universe.

## 12. Relationship to Other Documents

This document:
- depends on the state-layer model in Governance,
- depends on artifact boundaries from the Taxonomy,
- constrains mode posture in the Workflow Modes Spec,
- and constrains how impact and warnings are surfaced in UI/IA.

## 13. Data / Type Expectations

The eventual schema/type layer should support:
- edge type
- source artifact id/version
- target artifact id/version
- impact level
- freshness state
- reconcile requirement
- reconcile status
- human-readable explanation

## 14. Explicitly Rejected

This model rejects:
- one untyped generic “linked_to” relation for everything
- silent full-project synchronization
- dependency handling only through human memory
- burying all impact inside one generic warning banner
- pretending all link types behave the same way

## 15. Acceptance Criteria

This model is accepted when it clearly specifies:
- dependency types,
- impact classes,
- impact reports,
- freshness outcomes,
- conflict handling,
- and reconcile behavior by mode.

## 16. Bottom Line

NovelWriter uses:
- **typed dependencies**
- **classified impact**
- **impact reports**
- **freshness states**
- **visible reconcile behavior**
- **recorded reconciliation outcomes**

This preserves strong artifact linking without collapsing into silent auto-rewrite.
