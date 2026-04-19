# Document Dependency and Propagation Model

**Project:** NovelWriter  
**Status:** Active canonical reference  
**Date:** 2026-04-19  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `02_GOVERNANCE_STATE_MODEL.md`, `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`

## 1) Purpose

This document defines dependency semantics, impact classification, and reconcile behavior for governed document relationships.

It exists to prevent two failure modes:
- shallow dependency metadata with no operational meaning, and
- over-automated silent rewrites that erase governance traceability.

## 2) Dependency principles

1. Dependencies must be explicit and typeful.
2. Not every dependency implies automatic propagation.
3. Impact classification is required when governing inputs change.
4. Freshness/conflict state must be traceable.
5. Reconcile behavior must be visible and recorded.
6. Ownership boundaries are never overridden by dependency edges.
7. Silent large-scale rewrite is forbidden.

## 3) Ownership-aware dependency law

Canonical upstream/downstream relationship:
- Blueprint governance -> planning intent -> chapter prose.

Meaning:
- Blueprint changes can impact planning and prose.
- Planning changes can impact prose.
- Dependency impact can require review/reconcile.
- Dependency impact does **not** grant cross-surface edit authority.

## 4) Canonical edge types

Use these edge types consistently:
- **governs**
- **derives_from**
- **references**
- **informs**
- **depends_on**
- **snapshots**
- **supersedes**
- **conflicts_with**
- **composes_from**

### Edge semantics (concise)
- `governs`: formal baseline authority.
- `derives_from`: materially generated/built from upstream.
- `references`: context use without formal governance.
- `informs`: influences without strict baseline authority.
- `depends_on`: cannot be interpreted/reviewed correctly without upstream.
- `snapshots`: frozen point-in-time capture of upstream.
- `supersedes`: replacement relationship across versions.
- `conflicts_with`: direct contradiction requiring resolution.

## 5) Impact classes

When upstream content changes, classify impact as:
- **none**
- **advisory**
- **material**
- **blocking**
- **export-critical**

Typical mapping:
- light `references` drift -> advisory,
- governing assumption change -> material or blocking,
- direct contradiction -> blocking,
- release-affecting contradiction -> export-critical.

## 6) Freshness/conflict outcomes

Impact should drive freshness state transitions:
- advisory -> impacted
- material -> stale
- contradiction -> conflicting
- export-critical contradiction -> conflicting + export blocked

Freshness flags are operational cues, not cosmetic labels.

## 7) Propagation behavior

### 7.1 Default posture (Hybrid)
1. detect change
2. classify dependency impact
3. mark affected documents
4. produce recommended follow-through actions
5. require explicit accept/defer/reject decisions for consequential updates

### 7.2 Quick Draft posture
Quick Draft uses stricter propagation posture:
- stronger lock expectations,
- stronger stale/conflict surfacing,
- tighter unblock/reconcile expectations.

Even in Quick Draft, silent broad rewrite remains disallowed.

### 7.3 Flow Through for chapter drafts

Downstream-driving promotion triggers chapter staleness computation from composition snapshots. Flow Through regenerates affected chapters through explicit writer action from Planning Studio. First-pass behavior is replace-or-regenerate, not surgical.


## 8) Reconcile model

Reconcile is the controlled response to upstream change impact.

Reconcile may include:
- regenerate derived planning/prose artifacts,
- update snapshot-linked structures,
- trigger manual review steps,
- clear stale/conflicting states after verified alignment.

### Reconcile record expectations
A reconcile record should capture:
- source version,
- affected version,
- edge type and impact class,
- action performed,
- resulting freshness/governance state,
- actor and timestamp context.

## 9) Surface-level visibility expectations

- **Workflow:** simplified impact summaries and next required actions.
- **Planning Studio:** planning-focused impact context for operational planning edits.
- **Writing Studio:** reference-aware impact visibility for drafting while keeping upstream editing in owning surfaces.

## 10) Ownership constraints during dependency handling

Dependency relationships do not change editing boundaries:
- Blueprint remains edited in Blueprint,
- Planning Documents remain edited in Planning Studio,
- chapter prose remains edited in Writing Studio.

Dependency edges may trigger routing and reconcile prompts, not ownership transfer.

Canon-reset additions: stale markers persist until Flow Through acceptance or explicit dismissal. Reconcile records for Flow Through runs are composition-run records. Rejected behavior includes surgical patch propagation and automatic manual-edit migration in first-pass.


## 11) Explicitly rejected behavior

This model rejects:
- silent project-wide rewrites,
- automatic cross-surface mutation without user-visible governance,
- dependency graphs treated as untyped loose metadata,
- using dependency linkage to justify Blueprint/Planning editing inside Writing Studio.

## Rewrite Note

Date: 2026-04-19. Added composition dependency edge and Flow Through propagation additions integrating docs 13, 14, and 15. Source: CANON_RESET_MEMO.
