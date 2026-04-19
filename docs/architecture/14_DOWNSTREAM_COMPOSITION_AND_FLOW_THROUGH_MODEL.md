# Downstream Composition and Flow-Through Model

**Project:** NovelWriter
**Status:** Active canonical reference
**Date:** 2026-04-19
**Depends on:** `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `02_GOVERNANCE_STATE_MODEL.md`, `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`

## 1. Purpose

This document defines the canonical mechanics of downstream chapter composition and flow-through regeneration.

It specifies:

- how upstream document versions become downstream-driving
- how composition snapshots are formed
- how composition runs produce chapter drafts
- how chapter drafts acquire stale status after upstream changes
- how the Flow Through action regenerates affected chapters
- how compare-and-revert works after regeneration
- what the first-pass implementation guarantees and what it explicitly defers

It exists to prevent the two failure modes identified in ADR 0003 Section 3 and Document Dependency and Propagation Model Section 11: silent downstream rewrite, and fake surgical propagation that claims precision it cannot deliver.

### Convention on candidate labels

Per ADR 0003 Section 1, terms such as "Compose Chapter", "Refresh Chapter", "Flow Through", "downstream-driving version", "stale chapter", and "refreshed draft" appear in this doc as **candidate labels** for locked behaviors. The architecture locks the behavior and the ownership rules. Writer-facing copy may substitute an equivalent label without canon amendment, provided the behavior is preserved. Architectural references inside contracts, schema, and internal documentation should continue to use these terms for stability.

## 2. Scope

This doc covers the mechanics of producing chapter prose from upstream governed documents, and the mechanics of keeping that prose coherent when upstream documents change.

It does not cover:

- the seven AI operation families in detail (see `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`)
- the classification of substrate content families (see `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`)
- surface-layer information architecture for flow-through actions (see `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md` post-rewrite)
- implementation sequencing (see roadmap and CURRENT_STATE)

## 3. Governing Principles

1. **The writer initiates every composition and every Flow Through action.** There is no background composition, no background refresh, no automatic rewrite.
2. **Every composition run has a snapshot.** A composition run is defined against a specific set of upstream document versions captured as a composition snapshot.
3. **Every composition run produces a provenance-tagged chapter draft version.** The resulting chapter draft carries a reference to its snapshot and to its run.
4. **Upstream changes mark downstream chapters stale, not rewritten.** The system classifies impact, marks affected chapters, and offers the writer explicit refresh actions. It never performs silent rewrite.
5. **First-pass Flow Through is replace-or-regenerate.** The first-pass implementation produces a new chapter draft version for the affected chapter. Surgical patch-level propagation is explicitly deferred.
6. **Compare-and-revert is a first-class capability.** After regeneration, the writer can compare the new draft version to the prior version and revert.
7. **User edits to generated prose are preserved in their own spans.** Any span within a generated chapter that has been manually edited carries a human-authored provenance marker. Subsequent refresh operations must handle these spans explicitly rather than overwriting silently.
8. **Ownership boundaries are not overridden.** Planning Studio initiates composition and Flow Through. The resulting chapter drafts are edited in Writing Studio. This does not change.

## 4. Document Version States (Upstream)

Upstream documents (Blueprint sections, Planning Studio documents) carry versioned governance states compatible with the Governance State Model. This section adds the concept of **downstream-driving version**.

### 4.1 Version lifecycle

Upstream document versions move through lifecycle states:

1. **Draft.** The writer has started a new version but has not yet reviewed it for downstream use.
2. **Approved.** The writer has reviewed and approved the version. It is eligible to drive downstream composition.
3. **Downstream-driving.** The approved version is the one that downstream composition operations reference by default. At any time, exactly one version of a given upstream document is downstream-driving, except when the document has no approved version yet.
4. **Superseded.** A newer version has replaced this version as downstream-driving.

These states are additive to, and compatible with, the governance state family defined in the Governance State Model. Downstream-driving is a subtype of the `governing` governance state, specialized for composition mechanics.

### 4.2 Promotion to downstream-driving

A writer promotes an approved version to downstream-driving through an explicit action. Promotion may occur:

- at the time of approval, as a combined approve-and-promote step
- later, as a separate promotion action after review

Promotion to downstream-driving triggers impact analysis (see Section 8).

### 4.3 Demotion and replacement

The previous downstream-driving version is automatically demoted to superseded when a new version is promoted.

The downstream-driving version may not be demoted to draft. To change the downstream-driving target, the writer must promote a different approved version.

### 4.4 Version identity

Every upstream document version has a stable identifier that does not change across lifecycle transitions. Composition snapshots, composition runs, and provenance records reference upstream content by version identifier, not by document identifier alone.

## 5. Composition Snapshots

A **composition snapshot** is a frozen, immutable collection of upstream document version identifiers used as the input basis for one or more composition runs.

### 5.1 Purpose

Composition snapshots exist because:

1. Composition must be reproducible. Given the same snapshot, the same prompt construction, and the same model configuration, the system must be able to describe what was used to produce a chapter draft.
2. Stale detection depends on version references. Without a snapshot, there is no way to say "this chapter was composed against Blueprint Story Structure version 3, Planning Chapter Packet version 7, and Planning Scene Cards versions 12, 13, 14."
3. Flow Through requires knowing what changed. A chapter composed against snapshot S-014 that now has upstream versions different from S-014 is stale. The system needs the snapshot to make that comparison.

### 5.2 Snapshot contents

A composition snapshot records:

- a stable snapshot identifier
- the project identifier
- creation timestamp
- the writer who triggered its creation
- Blueprint version references (by section and version identifier)
- Planning Studio document version references (by document identifier and version identifier)
- relevant pack references (by pack identifier and version, where packs are versioned)
- mode context (Hybrid, Quick Draft, or other operational mode at the time of snapshot)
- an optional description or label

Snapshots are immutable after creation. Modifying an upstream document does not modify existing snapshots that reference the old version.

### 5.3 Snapshot scope

A snapshot may be **chapter-scoped** or **project-scoped**.

**Chapter-scoped snapshot:** references the upstream material directly relevant to one chapter (its Chapter Packet, its Scene Cards, and the Blueprint sections and Planning documents that bear on that chapter).

**Project-scoped snapshot:** references the full upstream stack used for a multi-chapter composition run.

Both scopes are first-class. The scope determines which chapters a composition run can target.

### 5.4 Snapshot creation

Snapshots are created automatically when a composition run is initiated. The system does not require the writer to manually construct snapshots. The writer may, however, view a snapshot's contents and verify what upstream material was captured.

## 6. Composition Runs

A **composition run** is one invocation of an AI composition operation (Chapter Composition or Chapter Refresh from the AI operation families in ADR 0003 Section 5) that produces at least one chapter draft.

### 6.1 Composition run record

A composition run records:

- a stable run identifier
- the snapshot identifier the run was executed against
- the operation family (Chapter Composition or Chapter Refresh)
- the target chapter identifier or identifiers
- the model identifier and configuration (provider, model name, temperature, other relevant parameters)
- the prompt version identifier for the prompt template used
- the pack reference set used (which packs contributed to context or substrate)
- the writer who initiated the run
- start and end timestamps
- final status (succeeded, failed, partially completed, cancelled)
- error details if applicable

Composition run records are immutable once the run has terminated. They serve as the audit trail for every AI-produced chapter draft.

### 6.2 Run initiation

A composition run is initiated by the writer through one of two Planning Studio actions:

**Compose Chapter:** produces a new chapter draft for a target chapter that either has no existing draft or has a draft the writer wishes to replace. This corresponds to AI operation family 2 (Chapter Composition) in ADR 0003.

**Refresh Chapter (Flow Through):** regenerates an existing chapter draft whose snapshot is no longer consistent with current downstream-driving upstream versions. This corresponds to AI operation family 3 (Chapter Refresh) in ADR 0003.

No other surface may initiate a composition run. Workflow may route the writer to Planning Studio to initiate one, but does not execute the action itself.

### 6.3 Run output

A composition run outputs one or more new **chapter draft versions** (see Section 7). The writer may subsequently:

- accept the new version as the current version of the affected chapter draft
- compare the new version to the prior version
- revert to the prior version
- selectively accept parts of the new version (future capability; see Section 10)

In the first-pass implementation, the default is to present the new version as a comparison against the prior version, with explicit accept and revert actions.

### 6.4 Failure handling

If a composition run fails, the system records the failure in the run record and does not modify the existing chapter draft. The writer is notified. The target chapter's staleness status is not affected by a failed run.

If a composition run partially completes (for example, three chapters composed, one failed), the succeeded outputs are preserved as new chapter draft versions; the failed target retains its prior version and remains stale. The run record reflects the partial completion.

## 7. Chapter Draft Versions (Downstream)

Chapter drafts in Writing Studio are versioned. This is an extension of the chapter prose family in the Canonical Document Taxonomy.

### 7.1 Chapter draft version record

A chapter draft version carries:

- a stable chapter draft version identifier
- the parent chapter identifier
- creation source: `manual_authoring`, `ai_composition`, `ai_refresh`
- the composition run identifier (if source is `ai_composition` or `ai_refresh`)
- the snapshot identifier (if source is `ai_composition` or `ai_refresh`)
- provenance map (see `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`)
- creation timestamp
- status: `current`, `superseded`, `archived`
- staleness state (see Section 8)
- optional label or description

Exactly one chapter draft version is `current` per chapter at any time. When a new version is accepted, the previous current version moves to `superseded`.

### 7.2 Version history

All chapter draft versions are retained as version history. The writer may:

- view any prior version
- compare any two versions
- revert to any prior version (which produces a new current version that is a copy of the prior, not a state rewind)

This extends the compare-and-revert capability mentioned in the Writing Studio Spec.

### 7.3 Manually authored chapter drafts

A manually authored chapter draft is still a chapter draft version. Its source is `manual_authoring`. It has no snapshot reference and no composition run reference. Its provenance map records all spans as human-authored.

Subsequent manual edits produce new chapter draft versions with source `manual_authoring` as needed. The system may accumulate many interim draft versions during manual authoring; the exact checkpoint granularity is an implementation decision, but the data model supports fine-grained versioning.

### 7.4 Mixed-authorship versions

A chapter draft may contain a mix of AI-generated and manually edited spans. Such a chapter draft is still a single version. The provenance map records authorship per span or per block. Mixed authorship is the expected common case after the writer edits an AI-composed draft.

## 8. Staleness and Impact

When an upstream document is promoted to a new downstream-driving version, the system must determine which chapter drafts are affected.

### 8.1 Staleness definition

A chapter draft version is **stale** if:

- its source is `ai_composition` or `ai_refresh`, AND
- any upstream document version referenced by its composition snapshot has been superseded, AND
- the change from the old version to the new downstream-driving version is classified as `advisory`, `material`, `blocking`, or `export-critical` under the impact classification in the Document Dependency and Propagation Model.

A manually authored chapter draft is never stale in this technical sense. It may, however, be marked by the writer as inconsistent with current planning; that is a manual annotation, not a system-generated staleness state.

### 8.2 Staleness states

Chapter draft staleness values:

- **fresh:** snapshot is consistent with current downstream-driving upstream versions.
- **impacted:** at least one upstream change is advisory; refresh is recommended but not required.
- **stale:** at least one upstream change is material; refresh is strongly recommended.
- **conflicting:** at least one upstream change directly contradicts the chapter's content; refresh is required before export readiness.

These map directly onto the freshness family in the Governance State Model and the impact classes in the Document Dependency and Propagation Model.

### 8.3 Staleness computation

When an upstream document version is promoted:

1. The system identifies all composition snapshots that reference the old version.
2. For each such snapshot, it identifies the chapter draft versions produced from runs against that snapshot.
3. For each such chapter draft version, it classifies the impact of the upstream change.
4. It marks the chapter draft version with the resulting staleness state.

The system does not alter the chapter draft version's content. It only annotates.

### 8.4 Staleness visibility

Staleness state is visible to the writer in:

- the chapter list in Writing Studio
- the affected chapter in Planning Studio (where Flow Through is initiated)
- Workflow (as a blocker or next-action indicator, consistent with the Workflow Modes Spec)
- any cross-document audit surfaces

Staleness indicators are mode-sensitive. In Hybrid, a stale chapter produces a recommendation. In Quick Draft, a stale chapter produces a stronger warning and may block export readiness, consistent with Quick Draft's stricter posture in the Workflow Modes Spec.

## 9. The Flow Through Action

### 9.1 Definition

**Flow Through** is the writer-initiated action that triggers chapter refresh for one or more chapters whose current draft is stale, impacted, or conflicting.

Flow Through is initiated in Planning Studio, typically from the review surface shown after a downstream-driving version promotion, or from a persistent stale-chapters queue.

### 9.2 First-pass behavior

In the first-pass implementation, Flow Through for a chapter performs the following:

1. Creates a new composition snapshot referencing the current downstream-driving upstream versions relevant to that chapter.
2. Initiates a composition run with operation family Chapter Refresh against that snapshot.
3. Produces a new chapter draft version.
4. Presents the new version to the writer as a comparison against the prior current version.
5. Records the full composition run and snapshot metadata.
6. Does not modify the prior version. Prior version remains accessible through version history.

The writer then:

- accepts the new version, which becomes current
- rejects the new version, in which case the prior version remains current and the new version is retained in version history
- archives the new version without accepting

### 9.3 What first-pass Flow Through does not do

First-pass Flow Through does not:

- attempt to patch only the spans affected by the upstream change
- attempt to preserve specific manual edits within the prior draft automatically
- perform partial-chapter rewrites at the span or block level

These capabilities are deferred to later implementation phases (see Section 10). In first-pass behavior, the output of Flow Through is a full alternative chapter draft version. The writer chooses whether to adopt it.

### 9.4 Handling manual edits in prior versions

When a prior chapter draft contains manually edited spans within an otherwise AI-generated version, first-pass Flow Through does not attempt to migrate those edits automatically. The writer is responsible for manually re-applying edits to the refreshed version if desired, using the comparison view.

This limitation is explicit. It is why first-pass Flow Through is full-chapter regenerate and not surgical propagation. Pretending to do surgical migration without the provenance-aware infrastructure would violate the rejection of fake functionality in ADR 0003 Section 3.

### 9.5 Multiple chapters

Flow Through may be initiated for multiple chapters at once. In that case, the system creates one project-scoped snapshot and initiates one composition run that produces new chapter draft versions for all target chapters. The writer reviews each chapter independently (accept, compare, revert).

### 9.6 Cancellation

The writer may cancel a Flow Through operation in progress. Cancellation terminates the composition run. Any chapter drafts already produced in the run remain as new versions but are not automatically accepted.

## 10. Deferred Capabilities

The first-pass implementation explicitly defers the following capabilities. Each is a valid future extension, but none is required for first-pass correctness.

### 10.1 Surgical patch propagation

Given a specific upstream change (for example, renaming a character from "Alex" to "Alexei"), the system could in principle produce a minimal patch to affected chapter drafts that modifies only the affected spans. This requires:

- span-level provenance mapping from upstream content to chapter content
- reliable diff-and-patch behavior at the span level
- user confirmation for each patch

This is deferred. First-pass Flow Through is whole-chapter regenerate.

### 10.2 Automated edit migration

Given a prior chapter draft with manual edits and a refreshed chapter draft, the system could in principle migrate the manual edits automatically. This requires:

- robust alignment between prior-version spans and refreshed-version spans
- conflict resolution when edits and regeneration overlap
- user review of migrated edits

This is deferred. First-pass Flow Through does not automatically migrate edits.

### 10.3 Partial-chapter composition

Composition could in principle produce a specific scene or span rather than a whole chapter. This is deferred. First-pass Chapter Composition produces a whole chapter draft.

### 10.4 Cross-chapter coherence regeneration

A change to (for example) a character's backstory could in principle trigger coherent refresh across all chapters that reference that character. The first-pass Flow Through handles each affected chapter individually. Coherent cross-chapter refresh is deferred.

### 10.5 Review of deferred capabilities

Each deferred capability is a candidate for later phased implementation. Nothing in this model precludes them. They are deferred to avoid shipping fake functionality before the provenance and snapshot infrastructure is battle-tested.

## 11. Interactions with Modes

### 11.1 Hybrid mode

In Hybrid mode (the default per ADR 0001 and the Workflow Modes Spec):

- Flow Through is recommended for material and conflicting staleness, optional for impacted.
- Stale chapters produce recommendations, not hard blocks.
- Export readiness tolerates impacted chapters with a warning. Stale and conflicting chapters block export readiness.

### 11.2 Quick Draft mode

In Quick Draft mode:

- Flow Through is strongly recommended for any staleness above fresh.
- Stale and conflicting chapters produce stronger warnings.
- Export readiness is stricter: any non-fresh chapter blocks export.
- Downstream-driving promotion may be configured to automatically queue Flow Through for affected chapters (still writer-approved, but pre-queued).

### 11.3 Deferred modes

Heavy Outliner, Discovery, and Series modes remain deferred per the Workflow Modes Spec. When they become operational, their Flow Through posture will be specified.

## 12. Compare and Revert

### 12.1 Compare

The writer may compare any two versions of a chapter draft. Compare shows:

- structural differences (scene order, major content changes)
- prose-level differences (added, removed, and modified text)
- provenance differences (which spans changed authorship type between versions)

Compare is available in Writing Studio and in the Flow Through review surface in Planning Studio.

### 12.2 Revert

The writer may revert to any prior chapter draft version. Revert creates a new chapter draft version that is a copy of the prior version's content, with:

- source: `manual_authoring` or `ai_composition` or `ai_refresh` (matching the reverted version's original source)
- a reference to the reverted-from version
- a note indicating this is a revert action
- the writer's identity and timestamp

Revert does not mutate history. The reverted-from version remains accessible in version history.

## 13. Interactions with Other Canon

### 13.1 Governance State Model

Composition snapshots, composition runs, chapter draft versions, and staleness states are additive to the five existing state families. Lifecycle state applies to chapter draft versions (draft, active, superseded, archived). Governance state applies to upstream document versions. Freshness state applies to chapter draft versions via the staleness mapping in Section 8.

### 13.2 Canonical Document Taxonomy

Composition snapshots, composition runs, and chapter draft versions are new internal classes under the Compatibility and Technical Persistence family or a new Composition Infrastructure family, as determined in the updated taxonomy (see canon reset memo).

### 13.3 Document Dependency and Propagation Model

The Flow Through action is a concrete implementation of the controlled reconcile behavior described in the Document Dependency and Propagation Model Section 7. The edge types in that model (governs, derives from, snapshots, supersedes) are used by composition snapshot and run records.

### 13.4 ADR 0002 (Schema Authority and Document Boundaries)

Composition snapshots, composition runs, chapter draft versions, and provenance maps are new first-class documents under ADR 0002. They require executable schema realization, not just narrative description.

### 13.5 UI Behavior and Information Architecture

The updated UI canon (see canon reset memo) specifies where Flow Through buttons appear, how stale markers render, how compare-and-revert surfaces, and how provenance becomes inspectable.

## 14. Explicitly Rejected

This model rejects:

1. Silent downstream rewrite on upstream change.
2. Surgical patch-level propagation in the first-pass implementation.
3. Automatic manual-edit migration in the first-pass implementation.
4. Composition runs without snapshot records.
5. Chapter draft versions without provenance.
6. Flow Through initiated from surfaces other than Planning Studio.
7. Chapter composition initiated from surfaces other than Planning Studio.
8. Composition runs that modify existing chapter draft versions rather than producing new versions.
9. Version history pruning or content mutation.
10. Staleness states assigned by AI or by background processes without writer visibility.

## 15. Open Questions

1. What is the minimum Planning Studio completeness required for Compose Chapter to be available?
2. Should Flow Through support an "auto-accept" mode for Quick Draft, or should writer review always be required?
3. How are pack version changes handled? Are packs first-class in the staleness model, or are pack changes handled separately?
4. What is the snapshot retention policy? Are all snapshots retained indefinitely, or do they age out?
5. How does export readiness compute across a project with mixed staleness states?

Open questions are tracked in the active issues ledger when they become blocking for implementation.

## 16. Bottom Line

Chapter prose is produced by one of two actions: Compose Chapter or manual authoring. Both produce normal chapter drafts in Writing Studio. Every AI composition run is snapshot-backed and provenance-tagged. Upstream changes mark affected chapters stale; the writer initiates Flow Through to refresh; Flow Through produces new chapter draft versions; the writer accepts, compares, or reverts.

There is no silent rewrite. There is no fake surgical patch. There is no separate generator surface. There is no loss of version history.

This is what downstream composition and flow-through mean in NovelWriter.
