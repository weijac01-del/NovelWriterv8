# Canon Reset Memo

**Project:** NovelWriter
**Status:** Active rewrite directive (revised second-pass)
**Date:** 2026-04-19
**Owner of this memo:** architecture canon governance

## 1. Purpose

This memo specifies how each existing canon document in `docs/architecture/` must be revised to integrate the four new canon documents added in the Canon Reset:

- `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`
- `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`
- `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`
- `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`

This memo is normative. It is also pragmatic: Codex may make minimal corrective refinements where the first-pass memo overstates or misstates what the repository actually holds, provided any deviation is documented in the final report per the Codex Execution Prompt. Substantive deviations from the doctrine require a canon amendment proposal, not a memo override.

## 2. Global Rewrite Principles

### 2.1 Preserve existing surface ownership claims

Nothing in the Canon Reset changes existing surface ownership. ADR 0001 Section 5, the Blueprint Refinement Spec Section 4, the Planning Studio Refinement Spec Section 2, and the Writing Studio Spec Section 2 remain in force. The reset extends them.

### 2.2 Scoped changes only

This memo is a closed list. Each doc's rewrite instructions are exhaustive for that doc. Codex must not make unlisted stylistic or structural changes during the rewrite, other than the minimal corrective refinements permitted in Section 1 when repository reality requires it.

### 2.3 Date and version stamping

Every rewritten canon doc receives an updated Date line of `2026-04-19` and a new `Rewrite Note` section at the bottom. The Rewrite Note records: which sections were added or revised; which new companion docs the rewrite integrates; what deferred mechanics still apply; and a reference to this memo.

### 2.4 Cross-reference propagation

Every rewritten canon doc must update its `Depends on` line (or `Primary follow-on docs` line) to reflect the new canon docs where relevant.

### 2.5 Terminology discipline

**New approved architectural terminology** introduced by the Canon Reset (stable for contracts, schema, and internal documentation; writer-facing copy may substitute equivalent labels per the candidate-label convention):

- Compose Chapter (candidate writer-facing label)
- Refresh Chapter (candidate writer-facing label)
- Flow Through (candidate writer-facing label)
- downstream-driving version
- composition snapshot
- composition run
- operation receipt
- provenance block
- authorship type
- stale chapter
- refreshed draft
- regenerated draft
- AI operation family
- pack-backed
- freeform rescue
- rich-direct substrate
- semi-structured substrate
- abstraction-control content
- diagnostic-rule content
- runtime-wrapper content
- provenance-only content
- staged-corpus content
- hidden-extraction-depth content
- conceptual overlay tag
- Layer A (repo-native)
- Layer B (conceptual overlay)

**Prohibited stale terms** (additions to the Phase 1 prohibition list; these may not be presented as active writer-facing truth or as active architectural descriptors of NovelWriter's behavior):

- "chapter generator surface"
- "prose generation mode"
- "guided workflow prose mode"
- "auto-refresh" (when used to describe background rewrite)
- "silent rewrite" (except as an explicitly-rejected pattern)

### 2.6 Candidate-label convention

User-facing labels such as "Compose Chapter", "Refresh Chapter", and "Flow Through" are **candidate labels** for locked behaviors. The architecture locks the behavior, the surface ownership, the operation family identity, and the provenance requirements. Writer-facing copy may substitute equivalent labels without canon amendment, provided the behavior is preserved. Architectural references inside contracts, schema, and this canon should continue to use these terms for stability.

### 2.7 Hyphen discipline in new prose written during the rewrite

All new prose added to existing canon docs during this rewrite must avoid em dashes and en dashes. Use regular hyphens, colons, parentheses, and sentence restructuring. Contractions are not used in new canon prose. This is a writing-style constraint for new output and is not a retroactive rewrite of existing canon text.

### 2.8 The two-layer source-material model

Doc 16 establishes a two-layer source-material model: Layer A (repo-native taxonomy, authoritative primary) and Layer B (conceptual overlay tags, interpretive secondary). Where existing canon docs reference source material, the rewrite must prefer Layer A language (buckets, sub-buckets, repo paths) as primary, with Layer B tags as secondary annotations. Conceptual craft-category names (scene craft, dialogue craft, etc.) are overlay tags, not primary sub-bucket names.

## 3. Per-Document Rewrite Instructions

### 3.1 `README.md` (Architecture Canon index)

**Scope:** update the canon file list, update the controlling product law summary, and reference the ledgers.

**Changes to apply:**

1. Update the canon file list to include entries 13, 14, 15, and 16 in order.
2. Add a new sub-section under "Canon scope" titled "Story-to-manuscript composition" with two sentences: NovelWriter is one unified story-to-manuscript system; chapter composition and chapter refresh are initiated from Planning Studio and produce chapter drafts in Writing Studio with full provenance.
3. Append one new sentence to the "Controlling product law summary" section: "All chapter drafts, whether composed from planning or written manually, live in Writing Studio as the same class of document, distinguished only by authorship provenance."
4. Add a new sub-section titled "Source material and ledgers" that states: doc 16 establishes a two-layer source-material model (Layer A repo-native, Layer B conceptual overlay); the Source Material Inventory Ledger and AI Usage Coverage Ledger under `docs/architecture/ledgers/` are derived artifacts under doc 16.

**Sections unchanged:** authority stack and compatibility routes rule remain as written.

### 3.2 `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`

**Scope:** targeted additions. Core claims unchanged.

**Changes to apply:**

1. Update Primary follow-on docs line to add: `13_ADR_0003`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL`.
2. In Section 5, add a new subsection "5.5 Chapter composition and refresh are actions, not surfaces" with three paragraphs: (a) Chapter composition and chapter refresh are actions initiated from Planning Studio, not new surfaces; (b) resulting chapter drafts live in Writing Studio; (c) Workflow is a guided progression surface, not a composition surface. Reference ADR 0003 Section 4. Note that writer-facing labels for these actions (candidate labels "Compose Chapter" and "Flow Through") are not canonically frozen.
3. In Section 8, add a closing paragraph clarifying that the guided MVP workflow is not a prose-generation surface.
4. In Section 14 (Explicitly Rejected), add two items:
 - "A separate chapter-generator surface distinct from Blueprint, Planning Studio, and Writing Studio."
 - "A guided-workflow mode whose purpose is to generate chapter prose."
5. Append a Rewrite Note section.

**Sections unchanged:** 1 through 4, 6, 7, 9 through 13, 15, 17, 18.

### 3.3 `02_GOVERNANCE_STATE_MODEL.md`

**Scope:** moderate additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14, 15.
2. In Section 4.2, add `downstream-driving` as a specialized subtype of `governing`, per doc 14 Section 4.
3. In Section 4.3, add a paragraph: chapter draft staleness is computed from composition snapshot references per doc 14 Section 8; staleness values `impacted`, `stale`, `conflicting` map to freshness family values.
4. Add Section 4.6 "Composition Mechanics State (Reference)" with two paragraphs noting that composition snapshots, composition runs, and chapter draft versions introduce mechanics state tracked in doc 14, additive to the five existing state families.
5. In Section 6, add: downstream-driving is the scoped governing subtype used for composition mechanics.
6. In Section 7.1, add: downstream-driving promotion triggers impact analysis which drives chapter staleness classification per doc 14.
7. In Section 15, add:
 - "Silent computation of staleness without writer visibility."
 - "Any state family that bypasses composition snapshot references for stale detection."
8. Append a Rewrite Note.

**Sections unchanged:** 1 through 3, 4.1, 4.4, 4.5, 5, 8 through 14, 16, 17.

### 3.4 `03_CANONICAL_DOCUMENT_TAXONOMY.md`

**Scope:** moderate additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14, 15, 16.
2. Add subsection 5.6 "Composition Infrastructure Family (internal)": composition snapshots, composition runs, operation receipts, provenance blocks, chapter draft versions. Owner: internal infrastructure; not writer-facing.
3. In Section 5.3, update the Canonical prose documents list: "Chapter Draft (versioned); each chapter draft has versions produced either by AI composition, AI refresh, or manual authoring." Add semantics bullet: "Chapter drafts carry authorship provenance per doc 15; they are the same class regardless of source."
4. In Section 6, add: `novel_spec` does not own composition mechanics; composition snapshots and runs live in the new Composition Infrastructure Family.
5. In Section 8, add two enumerations:
 - "7. Chapter draft versions, with source classification."
 - "8. Composition-mechanics artifacts (snapshots, runs, operation receipts, provenance blocks)."
6. In Section 10, add:
 - "Composition snapshots or runs are editable documents inside any writer-facing surface."
 - "Operation receipts or provenance blocks are writer-facing documents."
7. Add a short cross-reference paragraph stating that source-material classification (Buckets A through H per doc 16) is a separate taxonomy from this document's family taxonomy; the two do not conflict but address different questions.
8. Append a Rewrite Note.

**Sections unchanged:** 1 through 4, 5.1, 5.2, 5.4, 5.5, 7, 9, 11.

### 3.5 `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`

**Scope:** significant additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14, 15.
2. In Section 4, add edge type `composes_from`: a chapter draft version composes from a composition snapshot which snapshots specific upstream versions.
3. Add Section 7.3 "Flow Through for chapter drafts" with three paragraphs: downstream-driving promotion triggers staleness computation per doc 14 Section 8; the Flow Through action (candidate writer-facing label) regenerates affected chapters per doc 14 Section 9; first-pass behavior is replace-or-regenerate, not surgical.
4. In Section 7.1, add: stale markers on chapter drafts persist until Flow Through is accepted or the marker is explicitly dismissed.
5. In Section 8, add a paragraph: Flow Through is a concrete reconcile implementation for chapter drafts; reconcile records for Flow Through runs are composition run records per doc 14 Section 6.
6. In Section 11, add:
 - "Surgical patch-level propagation presented as first-pass behavior without provenance-aware infrastructure."
 - "Automatic manual-edit migration during Flow Through in first-pass implementation."
 - "Flow Through initiated from surfaces other than Planning Studio."
7. Append a Rewrite Note.

**Sections unchanged:** 1 through 3, 4 original edge list, 5, 6, 9, 10.

### 3.6 `05_WORKFLOW_MODES_SPEC.md`

**Scope:** moderate additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14.
2. In Section 2, add principle 7: "Chapter composition and chapter refresh are actions, not modes. Both operational modes support both entry actions."
3. In Section 6 (Hybrid), add subsection "Flow Through posture" per doc 14 Section 11.1.
4. In Section 10 (Quick Draft), add subsection "Flow Through posture" per doc 14 Section 11.2.
5. In Section 14, add:
 - "Framing chapter composition as a distinct operational mode."
 - "Framing manual drafting as a distinct operational mode."
 - "A guided workflow mode whose purpose is prose generation."
6. Append a Rewrite Note.

**Sections unchanged:** 1, 3, 4, 5, 7 through 9, 11 through 13, 15 through 17.

### 3.7 `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`

**Scope:** significant additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14, 15.
2. In Section 4.2 (Planning Studio), add subsection "Composition initiation":
 - Planning Studio surfaces a composition-initiation action for chapters that meet composition readiness. Candidate writer-facing label: "Compose Chapter".
 - Planning Studio surfaces a downstream-refresh action on planning-document approval pages when downstream chapter drafts are affected. Candidate writer-facing label: "Flow Through".
 - Planning Studio surfaces a persistent stale-chapters queue.
 - These actions route outcomes into Writing Studio but do not transfer editing authority.
3. In Section 4.3 (Writing Studio), add subsection "Composed chapter landing and provenance":
 - Composed chapters arrive in Writing Studio as normal chapter drafts.
 - Provenance is accessible through a per-chapter summary and a selectable provenance view per doc 15 Section 8.
 - Stale, impacted, and conflicting markers appear in the chapter list.
 - Compare and revert are accessible from version history.
4. Add Section 13 "Composition UI Affordances" with subsections covering: composition-initiation entry, refresh review surface, comparison view, provenance inspection panel, staleness markers, operation-receipt detail panel. Note that all user-facing labels are candidate labels subject to product-copy refinement. Reference docs 14 and 15.
5. In Section 11, add:
 - "Any framing that places composition-initiation or refresh inside Workflow as the owning surface."
 - "Any framing that places provenance editing inside the writer-facing flow."
6. Append a Rewrite Note.

**Sections unchanged:** 1 through 3, 4.1, 5 through 10, 12.

### 3.8 `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`

**Scope:** moderate additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14, 15.
2. In Section 5.3 (First-pass high-value separations), add:
 - composition snapshot
 - composition run
 - operation receipt
 - provenance block
3. In Section 7, add: composition snapshot, composition run, operation receipt, provenance block each require executable model reality, exported schema coverage, example fixtures, and test presence in first-pass rollout.
4. In Section 8, add: "Chapter Draft is versioned. Each chapter draft version carries a source classification (ai_composition, ai_refresh, manual_authoring) and a provenance map. Version records and provenance maps are first-class schema entities."
5. In Section 12, add:
 - "AI manuscript operations without operation receipts."
 - "Provenance blocks without executable schema."
 - "Composition runs without immutable run records."
6. Append a Rewrite Note.

**Sections unchanged:** 1 through 4, 5.1, 5.2, 5.4, 6, 9 through 11, 13, 14.

### 3.9 `08_CANONICAL_TERMINOLOGY_POLICY.md`

**Scope:** additions only.

**Changes to apply:**

1. Update Depends on line to add 13, 14, 15, 16.
2. In Section 3, append the approved terminology list from Section 2.5 of this memo. Note explicitly that writer-facing labels like "Compose Chapter" and "Flow Through" are candidate labels per Section 2.6 of this memo.
3. In Section 4, append the prohibited stale terms list from Section 2.5 of this memo.
4. In Section 5, add:
 - Composition-initiation is initiated in Planning Studio.
 - Downstream-refresh is initiated in Planning Studio.
 - Composed chapter drafts live in Writing Studio.
5. Add a new Section 10 "Candidate Labels" stating the convention from Section 2.6 of this memo.
6. Append a Rewrite Note.

**Sections unchanged:** 1, 2, 6 through 9.

### 3.10 `09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`

**Scope:** additions only.

**Changes to apply:**

1. Update Date line; add Depends on line referencing 13, 14, 15, 16.
2. In Section 3, append rows to the table:
 - Composition infrastructure / **Composition Run** / An invocation of an AI composition operation producing one or more chapter draft versions.
 - Composition input snapshot / **Composition Snapshot** / An immutable frozen reference set of upstream document versions used as input to a composition run.
 - AI operation audit record / **Operation Receipt** / An immutable record of one AI operation that produced or modified manuscript text.
 - Per-span authorship record / **Provenance Block** / An immutable record associating a range of manuscript text with authorship type and origin metadata.
3. Add Section 10 "Source material stack terminology" defining: rich-direct, semi-structured, abstraction-control, diagnostic-rule, runtime-wrapper, provenance-only, staged-corpus, hidden-extraction-depth. Reference doc 16.
4. Add Section 11 "Two-layer source-material model (reference)": Layer A is repo-native taxonomy; Layer B is conceptual overlay. Reference doc 16.
5. Append a Rewrite Note.

**Sections unchanged:** 1, 2, 4 through 9.

### 3.11 `10_BLUEPRINT_REFINEMENT_SPEC.md`

**Scope:** targeted additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14.
2. In Section 10, append: "Composition operations (per doc 14): Blueprint is a composition input source; Blueprint version references are captured in composition snapshots; Blueprint changes may produce stale downstream chapter drafts."
3. Add Section 13 "Blueprint in composition snapshots": Blueprint sections appear in composition snapshots by section identifier and version; Blueprint section promotion to downstream-driving follows the upstream version lifecycle in doc 14 Section 4.
4. Append a Rewrite Note.

**Sections unchanged:** 1 through 9, 11, 12.

### 3.12 `11_PLANNING_STUDIO_REFINEMENT_SPEC.md`

**Scope:** significant additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14, 15.
2. In Section 2, add bullets under "Planning Studio:":
 - "initiates chapter composition and chapter refresh actions (candidate labels: Compose Chapter, Flow Through) per doc 14"
 - "reviews and approves downstream-driving version promotions for planning documents"
 - "surfaces the stale-chapters queue"
3. Add Section 11 "Composition initiation in Planning Studio":
 - 11.1 Composition-initiation action: preconditions, handoff to Writing Studio.
 - 11.2 Downstream-refresh action: follows downstream-driving promotion, creates snapshots and runs, produces new chapter draft versions.
 - 11.3 Stale chapters queue: persistent surface for non-fresh chapters.
 - 11.4 Ownership boundary preservation: Planning Studio does not edit chapter prose; outcomes land in Writing Studio.
4. In Section 8, add: "Composed chapter drafts and refreshed chapter drafts land in Writing Studio as normal chapter drafts. Planning Studio never edits chapter prose."
5. In Section 9, append:
 - "Implying that Planning Studio edits chapter prose for composed or refreshed chapters."
 - "Implying that composition runs happen anywhere other than Planning Studio initiation."
6. Append a Rewrite Note.

**Sections unchanged:** 1, 3 through 7, 10.

### 3.13 `12_WRITING_STUDIO_SPEC.md`

**Scope:** significant additions.

**Changes to apply:**

1. Update Depends on line to add 13, 14, 15, 16.
2. In Section 2, add a paragraph: "Writing Studio is the home of all chapter drafts regardless of source. Chapter drafts produced by AI composition and by AI refresh land here and are edited identically to manually authored chapter drafts. The only difference is authorship provenance, recorded per doc 15."
3. In Section 4, add:
 - "chapter list entries show staleness markers per doc 14 Section 8.4"
 - "chapter list entries show a provenance summary indicator"
4. In Section 5, add: "reference pane may surface pack references for AI operations initiated in Writing Studio (Align-and-Rewrite, Insert-and-Adapt, Generate-Next-Options). These operations use governed packs per doc 16."
5. Add Section 11 "AI operations available in Writing Studio" with subsections for Families 4, 5, 6, 7; acceptance and rejection; provenance handling. Reference doc 15 Section 6.
6. Add Section 12 "Provenance visibility" with subsections: default unobtrusive posture; per-chapter summary; selectable provenance view; operation-receipt detail panel. Reference doc 15 Section 8.
7. Add Section 13 "Compare and revert" with subsections: version history access; compare; revert. Reference doc 14 Section 12.
8. In Section 8, append:
 - "any framing where Writing Studio initiates chapter composition or downstream-refresh"
 - "any framing where provenance is editable as though it were a writer-owned document"
9. Append a Rewrite Note.

**Sections unchanged:** 1, 3, 6, 7, 9, 10.

## 4. Cross-Cutting Integration Requirements

### 4.1 Ledgers integration

A new directory `docs/architecture/ledgers/` must be created (if it does not exist) containing:

- `SOURCE_MATERIAL_INVENTORY_LEDGER.yaml` (populated per doc 16 and the ledger template)
- `AI_USAGE_COVERAGE_LEDGER.yaml` (populated per doc 16 and the ledger template)
- `README.md` (index referencing doc 16 as schema authority and this memo plus the Codex Execution Prompt as population procedures)

### 4.2 CURRENT_STATE.md update posture

`docs/CURRENT_STATE.md` should **not** be updated as part of this canon reset. Canon reset is documentation-only and does not reflect implemented code.

### 4.3 ACTIVE_ISSUES.md update posture

One new entry tracking: "Canon Reset rollout; deferred mechanics (surgical Flow Through propagation, automated edit migration, partial-chapter composition, cross-chapter coherence regeneration) remain open for future phases. Ledger population awaits first Codex audit under the revised two-layer model."

### 4.4 docs/status/DOC_IMPACT.yaml

- `result: doc_impact`
- `current_state_updated: false`
- `active_issues_updated: true`
- `active_issues_changes: ["Added Canon Reset deferred-mechanics tracking item"]`
- `current_state_sections: []`
- `justification: "Canon Reset adds four new architecture canon documents (13, 14, 15, 16), two ledgers under docs/architecture/ledgers/, and rewrite updates to all twelve existing canon documents. Doc 16 establishes a two-layer source-material model (Layer A repo-native, Layer B conceptual overlay) with eight repo-native buckets (A through H). No implementation behavior is introduced."`
- `related_code_paths: ["docs/architecture/", "docs/architecture/ledgers/", "docs/ACTIVE_ISSUES.md"]`
- `verification_summary: ["canon cross-references consistent", "ledgers populated with Layer A repo-native evidence", "Layer B overlay tags applied without replacing Layer A", "no writer-facing code or schema changes"]`

### 4.5 README.md at repo root

One-line update noting that the architecture canon includes docs 13 through 16, if the README contains an architecture reference block. If no such block exists, no change; note in the final report.

## 5. Application Order

A recommended sequence (not ceremonially rigid):

1. Create branch.
2. Place new canon docs 13, 14, 15, 16 in `docs/architecture/`.
3. Create `docs/architecture/ledgers/` with the two ledger files and the README.
4. Copy this memo to `docs/architecture/CANON_RESET_MEMO.md`.
5. Apply per-doc rewrites in order: README, 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12. Dependency direction is preserved.
6. Perform the first evidence-based ledger audit populating Layer A counts, scores, and overlay tags.
7. Add the new ACTIVE_ISSUES entry.
8. Update DOC_IMPACT.yaml.
9. Run cross-reference consistency validation.
10. Produce the final Codex Rewrite Report per the Codex Execution Prompt.

Codex may combine or reorder steps where the result is equivalent, provided each logical group of changes is on a defensible commit and the final report accurately describes what was done.

## 6. What This Memo Does Not Authorize

This memo authorizes documentation rewrite only. It does not authorize:

1. Implementation of composition mechanics in code.
2. Schema changes.
3. Frontend or backend behavior changes.
4. Retirement or deletion of existing canon docs.
5. Consolidation or merging of existing canon docs.
6. Changes to `docs/CURRENT_STATE.md` or `docs/content_pipeline.md`.
7. Pack promotions or ingestion changes.
8. Runtime bundle changes.
9. Test additions or deletions.

## 7. Acceptance Criteria

Complete when:

1. Four new canon docs (13, 14, 15, 16) are present in `docs/architecture/`.
2. Two ledger files plus a README are present in `docs/architecture/ledgers/`.
3. All twelve existing canon docs carry the updates specified in Section 3.
4. architecture canon README lists all sixteen canon docs and references the ledgers.
5. ACTIVE_ISSUES contains the new deferred-mechanics tracking item.
6. DOC_IMPACT.yaml reflects the documentation-only change.
7. No code, schema, or runtime bundle is modified.
8. Ledger population is Layer A first, with Layer B overlay tags applied as annotations; counts and scores are evidence-supported.
9. Unresolved traces are recorded.
10. The final Codex Rewrite Report cites all of the above.

## 8. Bottom Line

This memo turns the Canon Reset from concept into executable rewrite instructions. The twelve existing canon docs receive scoped named changes. The four new canon docs are added. Two ledgers are populated on a repo-native Layer A backbone with Layer B conceptual overlay tags. Nothing in Phase 1 scope is silently updated, overstated, or inflated into fake precision.
