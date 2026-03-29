# Document Dependency and Propagation Model

**Project:** PMJAK/NovelWriterv3  
**Status:** Draft for canonization  
**Date:** 2026-03-29  
**Depends on:** Architecture Decision, Governance State Model, Canonical Document Taxonomy

## 1. Purpose

This document defines how documents relate to each other and what happens when governing documents change.

It exists because the accepted direction requires:
- strong linking between documents,
- explicit downstream awareness,
- and controlled follow-through behavior,

without creating:
- silent project-wide auto-rewrite,
- graph ambiguity,
- or unmanageable state chaos.

## 2. Core Principles

1. **Everything important may link; not everything should auto-propagate.**
2. **Propagation is advisory and traceable by default.**
3. **Harder propagation rules may apply in Quick Draft.**
4. **Dependency types must be explicit.**
5. **Impact must be classified.**
6. **Impact reports must be first-class.**
7. **Reconcile must be visible, recordable, and stateful.**
8. **No silent major rewrite.**
9. **Do not leave dependency semantics as loose metadata blobs.**

## 3. Canonical Dependency Types

### Governs
The upstream document is the formal baseline for downstream work.

### Derives From
The downstream document was generated or materially built from the upstream document.

### References
The downstream document cites or uses the upstream document as a source of context, but is not formally governed by it.

### Informs
The upstream document influences downstream work, but does not strictly govern it.

### Depends On
The downstream document cannot be interpreted or reviewed properly without the upstream document.

### Snapshots
The downstream document captures a point-in-time snapshot of upstream content.

### Supersedes
A document version replaces another version for current use.

### Conflicts With
The document materially contradicts another document or governing rule.

## 4. Dependency Direction

The system should be able to answer:
- What governs this document?
- What does this document derive from?
- Which documents depend on this one?
- Which documents are likely impacted if this changes?
- Which documents conflict with this one?

## 5. Impact Classification

When an upstream document changes, the system must classify downstream impact as:
- **none**
- **advisory**
- **material**
- **blocking**
- **export-critical**

### Typical mapping
- references/informs changes often -> advisory
- governs changes often -> material or blocking
- conflicts_with -> blocking or export-critical
- snapshot drift may become stale but not always blocking

## 6. Freshness Outcomes

Impact classification should feed freshness state changes.

### Advisory
Downstream document becomes:
- **impacted**

### Material
Downstream document becomes:
- **stale**

### Contradiction
Downstream document becomes:
- **conflicting**

### Export-critical contradiction
Downstream document becomes:
- **conflicting**
- and export state may become **blocked**

## 7. Impact Report

Impact analysis is a first-class output.

An **impact report** should conceptually identify:
- source document
- affected documents
- dependency type
- severity
- resulting freshness states
- suggested reconcile actions

This report should be visible in Workflow in simplified form and in Writing Studio in full form.

## 8. Default Propagation Behavior

In the default product:
1. detect impact
2. generate dependency summary and impact report
3. mark affected documents
4. propose suggested updates or reconcile actions
5. let the writer accept, defer, or reject proposed follow-through

The default behavior is **not**:
- rewrite every dependent document automatically
- silently replace approved prose
- erase version history

## 9. Quick Draft Propagation Behavior

Quick Draft uses stronger propagation expectations.

In Quick Draft:
- governing lock is stronger
- downstream generation relies more directly on locked inputs
- upstream changes should trigger stronger warnings
- stale/conflicting states should be surfaced more aggressively
- reconcile may be closer to required than optional

Even here:
- major changes should still be visible
- reconcile should still be traceable
- silent broad rewrite should still be avoided

## 10. Reconcile Model

A reconcile action is a structured response to dependency impact.

Reconcile may:
- regenerate a derived document
- update a snapshot
- create a revision task
- require manual review
- clear stale/conflicting flags after confirmation

### Reconciliation record
Reconcile should produce a record of:
- source document version
- affected document version
- type of impact
- whether the action was auto-safe, review-required, or manual-only
- action taken
- who approved or rejected
- resulting state

## 11. Chapter-Brief-Centered Dependency Example

The chapter brief is the main downstream governed production unit.

A canonical dependency example is:
- premise / market positioning / structure / character / world / continuity references govern or inform chapter briefs,
- chapter briefs derive chapter drafts,
- chapter drafts derive reverse outlines,
- revision pass briefs and continuity updates reconnect back into the graph,
- export and final package assembly depend on the governed downstream record.

## 12. Example Dependency Chains

### Default project planning chain
Premise -> governs -> Beat Sheet  
Beat Sheet -> governs -> Chapter Outline  
Chapter Outline -> informs -> Chapter Brief  
Character Document -> governs -> Character References in Chapter Brief  
World Notes -> governs -> Continuity Ledger checks  
Chapter Brief -> derives into -> Chapter Draft  
Chapter Draft -> derives into -> Reverse Outline  
Editorial Assessment -> informs -> Revision Plan  
Revision Plan -> governs -> Revision Pass Brief(s)

### Quick Draft chain
Locked Governing Premise/Blueprint -> governs -> constrained planning payload  
Constrained planning payload -> governs -> chapter generation  
Upstream change -> marks downstream stale/blocking faster than default mode

## 13. Visibility Rules

### Workflow should show
- key governing links
- current impacted/stale/conflicting documents
- next required reconcile action
- minimal readable dependency summaries
- impact reports in simplified form

### Writing Studio should show
- full graph
- edge types
- version relationships
- impact chains
- reconcile history
- conflict queues
- full impact reports

## 14. Data / Type Expectations

The eventual schema/type layer should support:
- edge type
- source document id/version
- target document id/version
- impact level
- freshness state
- reconcile requirement
- reconcile status
- human-readable explanation

Dependency relationships should not remain only as:
- ad hoc arrays,
- freeform metadata blobs,
- or human-memory-only assumptions,
if safe propagation and stale/conflicting handling are expected.

## 15. Explicitly Rejected

This model rejects:
- one untyped generic “linked_to” relation for everything
- silent full-project synchronization
- dependency handling only through human memory
- burying all impact inside one generic warning banner
- pretending all link types behave the same way

## 16. Open Questions

1. Which link types should be first-class in the first implementation phase?
2. Which document relationships should be required versus optional?
3. Which impact classes should block export or release?
4. Which reconcile actions can be AI-assisted automatically?
5. Which edge types need UI surfacing in Workflow versus only in Writing Studio?

## 17. Bottom Line

NovelWriter will use:
- **typed document dependencies**
- **classified impact**
- **impact reports**
- **freshness states**
- **visible reconcile behavior**
- **recorded reconciliation outcomes**

This preserves strong document linking without collapsing into silent auto-rewrite.
