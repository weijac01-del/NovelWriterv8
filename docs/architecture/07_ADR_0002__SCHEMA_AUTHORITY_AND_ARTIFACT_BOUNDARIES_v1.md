# ADR_0002 — Schema Authority and Artifact Boundaries

**Project:** PMJAK/NovelWriterv3  
**Status:** Draft for canonization  
**Date:** 2026-03-29  
**Decision Type:** Architecture decision record  
**Depends on:** ADR_0001 Workflow / Workstation / Quick Draft, Canonical Artifact Taxonomy

## 1. Purpose

This ADR defines:
1. which layer is authoritative for artifact schema truth,
2. how descriptive schema docs relate to executable schema/model reality,
3. how artifact-boundary evolution will be handled,
4. how compatibility is preserved while `novel_spec` becomes an aggregate shell,
5. how drift is prevented going forward.

It exists because the repo currently shows split-brain behavior across:
- root schema docs,
- runtime executable models,
- exported JSON schemas,
- registry/index files,
- fixtures,
- and tests.

## 2. Decision Summary

NovelWriter uses this hierarchy:

1. **Executable schema/model layer is authoritative.**
2. **Generated/exported schemas and examples must be aligned to it.**
3. **Descriptive schema docs must be generated from or strictly synchronized to it.**
4. **No major artifact may exist as “canonical” in one authority layer and not in the others.**
5. **Artifact-boundary evolution must preserve compatibility for currently readable old structures, especially older `novel_spec` variants.**

## 3. Why This Decision Exists

Artifact canon cannot be trusted if:
- one artifact is described in docs but absent from runtime,
- one artifact exists in runtime but has no schema/example/test support,
- one artifact has different meanings in multiple layers,
- or compatibility is left informal.

This ADR prevents that.

## 4. Authority Model

### 4.1 Authoritative layer
The authoritative layer is the **executable schema/model layer** used by actual runtime behavior.

### 4.2 Derived layers
The following must be generated from or strictly aligned to the authoritative layer:
- exported JSON schemas
- examples
- registry/index files
- descriptive schema docs
- fixtures where feasible
- tests and validation expectations

### 4.3 Drift rule
No artifact should be considered canon if it exists only in one authority layer without clear declared status.

If an artifact is:
- concept-only,
- deferred,
- fixture-only,
- or experimental,

that status must be explicit.

## 5. Artifact Boundary Rule

Artifact decomposition must be handled deliberately.

### 5.1 Keep `novel_spec`
`novel_spec` remains the project-level orchestration/governance aggregate.

### 5.2 Move substantive content outward gradually
Substantive layers should be separated into child artifacts in a controlled sequence.

### 5.3 First-pass high-value separations
The first-pass promotion set is:
- character sheet
- beat sheet / macro structure
- genre / market note
- world / setting notes
- chapter outline
- revision plan
- reverse outline

### 5.4 Controlled exception
Some chapter planning structure may remain inside the aggregate shell during the first migration pass if engine contracts still depend on it.

## 6. Compatibility Policy

### 6.1 Old `novel_spec` compatibility
Older monolithic `novel_spec` forms must remain readable during migration.

### 6.2 Extraction logging
When child artifacts are extracted from older specs, the system should preserve:
- provenance
- version history where possible
- extraction records / migration trace
- reference linkage from aggregate shell to child artifacts

### 6.3 Backward-compatible transition preferred
Artifact-boundary migration should prefer:
- additive reference-bearing evolution first,
- then staged deprecation,
- then removal only when old readers are no longer required.

## 7. Registry / Example / Test Rule

If an artifact is promoted to first-class:
- it must have authoritative model/schema reality,
- it must have aligned exported schema and/or equivalent validation representation,
- it must have example coverage,
- it must have testable presence,
- and it must not exist only as narrative documentation.

This is a schema-authority rule, not merely a QA preference.

## 8. Chapter Packet / Chapter Draft Rule

These two must not remain ambiguous.

### Chapter Packet
- control/planning/governance artifact
- downstream execution packet
- may contain instructions, references, state, and review/governance context

### Chapter Draft
- prose artifact
- the actual chapter text

The repo must not continue treating these as interchangeable.

## 9. Revision Packet Rule

`revision_packet` is a real artifact, not merely a conceptual support object.

That means it should become fully real across:
- authoritative model/schema layer
- exported schema/example layer
- tests/fixtures
- relevant docs

## 10. Drift Prevention Rule

The repo should not allow long-lived split-brain artifact definitions.

To prevent that:
- authority must be explicit,
- generated/synced layers must be refreshed intentionally,
- and new artifact additions must specify status in the authority hierarchy.

## 11. What This ADR Does Not Do

This ADR does **not**:
- specify exact implementation choreography,
- define sprint sequence,
- define exact file-by-file regeneration commands,
- or replace the Canonical Artifact Taxonomy.

It only settles authority and boundary rules.

## 12. Explicitly Rejected

This ADR rejects:
- doc-only artifact canon with no executable truth
- executable artifact truth with stale descriptive docs left ungoverned
- promoting new artifacts without compatibility policy
- allowing `novel_spec` to remain indefinitely as an over-bundled mega-container
- treating split-brain artifact definitions as acceptable technical debt

## 13. Open Questions

1. Which executable layer will be the long-term single schema/model source of truth?
2. How much generation of docs/examples/registries should be automated versus checked manually?
3. Which first-pass promoted artifacts require immediate compatibility readers?
4. When can old monolithic spec forms stop being first-class readable inputs?
5. Which current doc-only artifacts are concept-only versus truly intended runtime artifacts?

## 14. Acceptance Criteria

This ADR is accepted when it clearly settles:
- which layer is authoritative,
- how docs/examples/tests align to that authority,
- how compatibility with older specs is preserved,
- and how artifact-boundary drift is prevented.

## 15. Bottom Line

Artifact canon only works if authority is settled.

This ADR establishes that:
- executable schema/model reality is authoritative,
- descriptive layers must align to it,
- artifact decomposition must preserve compatibility,
- and artifact boundaries must evolve deliberately rather than drift.
