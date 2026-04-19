# ADR_0002 — Schema Authority and Document Boundaries

**Project:** NovelWriter
**Status:** Accepted canonical ADR
**Date:** 2026-04-19
**Decision Type:** Architecture decision record
**Depends on:** ADR_0001 Workflow / Writing Studio / Quick Draft, Canonical Document Taxonomy

## 1. Purpose

This ADR defines:
1. which layer is authoritative for document schema truth,
2. how descriptive schema docs relate to executable schema/model reality,
3. how document-boundary evolution will be handled,
4. how compatibility is preserved while `novel_spec` becomes an aggregate shell,
5. how drift is prevented going forward.

It exists because the repo currently shows split-brain behavior across:
- root schema docs,
- runtime executable models,
- exported schemas,
- registry/index files,
- fixtures,
- and tests.

## 2. Decision Summary

NovelWriter will use this hierarchy:

1. **Executable schema/model layer is authoritative.**
2. **Generated/exported schemas and examples must be aligned to it.**
3. **Descriptive schema docs must be generated from or strictly synchronized to it.**
4. **No major document may exist as “canonical” in one authority layer and not in the others.**
5. **Document-boundary evolution must preserve compatibility for currently readable old structures, especially older `novel_spec` variants.**

## 3. Why This Decision Exists

Document canon cannot be trusted if:
- one document is described in docs but absent from runtime,
- one document exists in runtime but has no schema/example/test support,
- one document has different meanings in multiple layers,
- or compatibility is left informal.

This ADR prevents that.

## 4. Authority Model

### 4.1 Authoritative layer
The authoritative layer is the **executable schema/model layer** used by actual runtime behavior.

### 4.2 Derived layers
The following must be generated from or strictly aligned to the authoritative layer:
- exported schemas
- examples
- registry/index files
- descriptive schema docs
- fixtures where feasible
- tests and readiness expectations

### 4.3 Drift rule
No document should be considered canon if it exists only in one authority layer without clear declared status.

If a document is:
- concept-only,
- deferred,
- fixture-only,
- or experimental,

that status must be explicit.

## 5. Document Boundary Rule

Document decomposition must be handled deliberately.

### 5.1 Keep `novel_spec`
`novel_spec` remains the project-level orchestration/governance aggregate shell.

### 5.2 Move substantive content outward gradually
Substantive layers should be separated into child documents in a controlled sequence.

### 5.3 First-pass high-value separations
The first-pass promotion set is:
- character document
- beat sheet / story structure
- market positioning
- world & setting notes
- chapter outline
- revision plan
- reverse outline

### 5.4 Controlled exception
Some chapter planning structure may remain inside the aggregate shell during the first migration pass if engine contracts still depend on it.

## 6. Compatibility Policy

### 6.1 Old `novel_spec` compatibility
Older monolithic `novel_spec` forms must remain readable during migration.

### 6.2 Extraction logging
When child documents are extracted from older specs, the system should preserve:
- source record / provenance
- version history where possible
- extraction records / migration trace
- reference linkage from aggregate shell to child documents

### 6.3 Backward-compatible transition preferred
Document-boundary migration should prefer:
- additive reference-bearing evolution first,
- then staged deprecation,
- then removal only when old readers are no longer required.

## 7. Registry / Example / Test Rule

If a document is promoted to first-class:
- it must have authoritative model/schema reality,
- it must have aligned exported schema and/or equivalent readiness-check representation where appropriate,
- it must have example coverage,
- it must have testable presence,
- and it must not exist only as narrative documentation.

This is a schema-authority rule, not merely a quality-process preference.

## 8. Chapter Brief / Chapter Draft Rule

These two must not remain ambiguous.

### Chapter Brief
- control/planning/governance document
- downstream execution brief
- may contain instructions, references, state, and review/governance context

### Chapter Draft
- prose document
- the actual chapter text

The repo must not continue treating these as interchangeable.

## 9. Revision Pass Brief Rule

The governed revision-pass execution document must be treated as a real document, not merely a conceptual support object.

That means it should become fully real across:
- authoritative model/schema layer
- exported schema/example layer
- tests/fixtures
- relevant docs

Its writer-facing name may continue to evolve, but it must not remain only conceptual.

## 10. Drift Prevention Rule

The repo should not allow long-lived split-brain document definitions.

To prevent that:
- authority must be explicit,
- generated/synced layers must be refreshed intentionally,
- and new document additions must specify status in the authority hierarchy.

## 11. What This ADR Does Not Do

This ADR does **not**:
- specify exact implementation choreography,
- define sprint sequence,
- define exact file-by-file regeneration commands,
- or replace the Canonical Document Taxonomy.

It only settles authority and boundary rules.

## 12. Explicitly Rejected

This ADR rejects:
- doc-only document canon with no executable truth
- executable document truth with stale descriptive docs left ungoverned
- promoting new documents without compatibility policy
- allowing `novel_spec` to remain indefinitely as an over-bundled mega-container
- treating split-brain document definitions as acceptable technical debt

Canon-reset schema additions:
- high-value separations include composition snapshot, composition run, operation receipt, and provenance block.
- Chapter Draft is versioned with source classification and provenance map.
- AI manuscript operations without receipts and provenance blocks without executable schema are rejected.


## 13. Open Questions

1. Which executable layer will be the long-term single schema/model source of truth?
2. How much generation of docs/examples/registries should be automated versus checked manually?
3. Which first-pass promoted documents require immediate compatibility readers?
4. When can old monolithic blueprint-shell forms stop being first-class readable inputs?
5. Which current doc-only documents are concept-only versus truly intended runtime documents?

## 14. Bottom Line

Document canon only works if authority is settled.

This ADR establishes that:
- executable schema/model reality is authoritative,
- descriptive layers must align to it,
- document decomposition must preserve compatibility,
- and document boundaries must evolve deliberately rather than drift.

## Rewrite Note

Date: 2026-04-19. Added schema-boundary extensions for composition and provenance artifacts integrating docs 13, 14, and 15. Source: CANON_RESET_MEMO.
