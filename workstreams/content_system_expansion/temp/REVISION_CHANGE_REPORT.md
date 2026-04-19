# Canon Reset Second-Pass Revision: Change Report

**Project:** NovelWriter
**Revision date:** 2026-04-19
**Owner:** architecture canon governance
**Purpose:** document the changes between the first-pass Canon Reset package and the revised second-pass package, with rationale for each change.

## 1. Summary

The first-pass package was directionally strong. Its doctrine was largely right. Its main problem was that parts of the source-material taxonomy and the two ledgers used conceptual craft-category groupings as the primary classification axis, which produced classification that looked clean but was hard to populate honestly against actual repository reality.

This second pass preserves the doctrine, preserves the conceptual grouping work, and restructures the source-material taxonomy and ledgers onto a two-layer model: Layer A (repo-native, authoritative primary) and Layer B (conceptual overlay tags, interpretive secondary). The conceptual grouping work is retained and formalized as overlay tags; it sits on top of the repo-native backbone rather than replacing it.

A new Bucket H (Runtime Delivery Wrappers and Indexes) has been added to make wrappers explicit and prevent conflation of wrappers with the substrate they deliver. Hidden-extraction-depth is introduced as a recognized substantive depth type to name the fact that Bucket F (Working Extraction Lanes) may contain genuine source depth that is not visible in runtime bundles or simplified library names.

User-facing labels like "Compose Chapter" and "Flow Through" have been softened from frozen law to candidate labels for locked behaviors. The architecture locks behavior; writer-facing copy is not prematurely canonicalized.

The Codex Execution Prompt has been loosened from the prior twenty-commit ceremony to a pragmatic application order that judges Codex on truthfulness and repo accuracy, requires audit-notes grounding, and permits minimal corrective refinements documented in the final report.

No doctrine was removed. No conceptual work was deleted. No ambition was scaled back.

## 2. Doctrine Preserved Unchanged

The following doctrine points are preserved without modification from the first pass:

1. **NovelWriter is one unified story-to-manuscript system.** ADR 0003 Section 4.1 (Consequence A, B, C, D) is unchanged.
2. **Planning Studio is the upstream operational planning owner.** ADR 0003 Section 4.4 and Section 4.2 Action A are unchanged.
3. **Writing Studio is the sole manuscript home.** ADR 0003 Section 4.1, Section 4.2 Consequence A are unchanged.
4. **Downstream manuscript creation and refresh are explicit actions initiated from the planning/composition side, not a separate product surface.** ADR 0003 Section 3 (core decisions 3, 6), Section 4.2, Section 4.3, Section 4.4, and doc 14 Sections 6.2 and 9 are unchanged.
5. **Workflow is a guided progression surface, not the true prose-composition ontology.** ADR 0003 Section 3 (core decision 4), Section 4.3, and the Section 10 rejections are unchanged.
6. **Flow-through remains explicit and user-triggered.** Doc 14 Section 3 principle 1 and Section 9.1 are unchanged.
7. **First-pass flow-through remains regenerate/replace, not fake surgical patching.** Doc 14 Section 3 principle 5, Section 9.2, Section 9.3, Section 9.4, and Section 10 (deferred capabilities) are unchanged.
8. **Provenance and operation receipts remain core infrastructure.** All of doc 15 is unchanged structurally. The seven authorship types, the provenance block schema, the operation receipt schema, and the seven operation families are preserved.
9. **Content/resource usage remains a first-class architectural concern.** Doc 16 is preserved in intent; what changed is how it is organized (two-layer model), not whether it exists as canon.

## 3. Taxonomy Sections Reworked

### 3.1 Doc 16: Source Material Taxonomy and AI Usage Model

**Most reworked doc.** Rewritten in full to implement the two-layer model.

Changes:

- **New Section 3: The Two-Layer Architecture Model.** Formalizes Layer A (repo-native, authoritative) and Layer B (conceptual overlay, secondary). Explicit statement that Layer A is the primary inventory axis and that Layer B annotates it rather than replacing it.
- **New Bucket H.** Runtime Delivery Wrappers and Indexes is now a first-class bucket containing `content/40_runtime/` surface bundles, registries, and search indexes. This is the most significant structural change. Previously, runtime wrappers were partially folded into Bucket F (working extraction lanes), which confused infrastructure that produces content with infrastructure that delivers content.
- **Bucket B restructured.** Sub-buckets in Bucket B are now explicitly per-file, not per-craft-category. Each file in `content/20_canonical_assets/editorial_packs/fiction_bundle/` is its own sub-bucket; conceptual craft-category groupings (scene craft, dialogue craft, etc.) are applied as overlay tags per file. The canon no longer prescribes conceptual sub-bucket names like "Scene Craft Pack" as Layer A identities.
- **New Section 13: Layer B Conceptual Overlay Tags.** Formalizes the canonical overlay tag inventory (craft-category tags plus functional-role tags) and the application rules.
- **New Section 14: Substantive Depth Types.** Introduces eight depth types including the new **hidden-extraction-depth** type for source depth living in extraction lanes. This makes hidden depth explicit.
- **Directness classification, runtime readiness, surface visibility, governance status** moved to explicit canonical value lists with dedicated sections.
- **Counts block definitions** expanded to cover all required count fields: `file_count`, `entry_count`, `variant_count`, `family_count`, `domain_count`, `promoted_canonical_count`, `staged_only_count`, `wrapper_only_count`, `provenance_only_count`, `direct_runtime_eligible_count`, `unresolved_trace_count`.
- **Architecture scores block** expanded to all seven scores: `directness_score`, `runtime_readiness_score`, `provenance_quality_score`, `governance_confidence_score`, `composition_usefulness_score`, `diagnostic_usefulness_score`, `flow_through_usefulness_score`. Scores are explicitly characterized as architect judgments supported by evidence, not raw computed facts.
- **Coverage gap framework** expanded to include overlay-coverage gap flags: `overlay-coverage-absent` and `overlay-coverage-thin`, which enable craft-category gap analysis via Layer B.
- **Explicitly rejected list** expanded to include: using Layer B as primary sub-bucket identities; collapsing Layer A and Layer B; pretending architecture scores are computed facts; ignoring hidden depth in Bucket F.
- **Honest statements about substrate**. The canon no longer asserts in advance that any specific sub-bucket is rich-direct; depth is classified per file per entry per audit evidence. Bucket C named packs are explicitly described as heterogeneous and predominantly abstraction-control or diagnostic-rule.

### 3.2 Docs 13, 14, 15

Light revisions only. Preserved in substance.

Changes:

- **Doc 13 Section 1**: added the candidate-label convention establishing that user-facing labels like "Compose Chapter" and "Flow Through" are candidate labels for locked behaviors, not canonical user-facing copy.
- **Doc 13 Section 6.1**: expanded the principles of substrate to reference the two-layer model and to acknowledge Bucket H wrappers and hidden-extraction-depth explicitly. Added principle 4 ("Wrappers are not depth").
- **Doc 14**: added the candidate-label preamble referencing ADR 0003 Section 1.
- **Doc 15**: added the candidate-label preamble clarifying that operation family names are stable for schema and contracts while writer-facing copy is not.

No other changes to docs 13, 14, 15. The core doctrine, mechanics, provenance model, and operation family taxonomy are preserved intact.

## 4. How the Conceptual Overlay Was Preserved Rather Than Deleted

The conceptual groupings from the first pass (scene craft, character craft, dialogue and voice craft, description and setting support, pacing and rhythm support, editorial diagnostics, revision and repair support, structural and planning support, composition controls, provenance-only traceability support, wrapper and delivery infrastructure, staged-corpus pending promotion) are fully preserved. They now live as the canonical overlay tag inventory in doc 16 Section 13.1.

The overlay tags are:

- **Formalized**: each is listed in doc 16 Section 13.1 with a one-line semantic definition in Section 13.3.
- **Applied**: the inventory ledger includes `conceptual_overlay_tags` as a per-entry field, and Layer A sub-buckets carry provisional overlay tags with Codex refining per file at audit.
- **Queryable**: doc 16 Section 26.2 introduces overlay-coverage gap flags, so questions like "what feeds Family 5 Insert-and-Adapt for environmental description" can be answered by joining Layer A entries with Layer B tags.
- **Governed**: adding new overlay tag categories requires canon amendment; applying existing tags does not. Tag application rules are spelled out in Section 13.2.

The conceptual work is not only preserved, it is more operationally useful because it has a truthful backbone (Layer A) to annotate.

## 5. How the Ledgers Were Made Repo-Native First

### 5.1 Source Material Inventory Ledger

Rebuilt on the repo-native Layer A backbone:

- **Every sub-bucket entry has a repo-native identity**: `primary_bucket`, `primary_subbucket` (repo-native identifier), `repo_path_family` (actual paths), and where per-file enumeration applies, `file_identity`.
- **Per-file enumeration for Bucket B**: the ledger explicitly contains a structural template entry and a rule that Codex replaces it with one entry per file in the fiction bundle at audit. The canon does not enumerate fake placeholder names.
- **Per-lane enumeration for Bucket F**: similar rule for agent lanes.
- **Per-artifact enumeration for Bucket H**: similar rule for surface bundles.
- **Overlay tags are a field on each entry**, not a sub-bucket structure. The `conceptual_overlay_tags` field is a list that may be empty (at initial structural population) and is populated with evidence-based tags at audit.
- **All required fields present**: `primary_bucket`, `primary_subbucket`, `repo_path_family`, `file_identity`, `source_layer_type`, `substantive_depth_type`, `secondary_substantive_depth_types`, `directness_class`, `runtime_readiness`, `surface_visibility`, `governance_status`, `provenance_confidence`, `conceptual_overlay_tags`, `allowed_ai_operation_families`, `prohibited_or_nonprimary_usage`, `counts`, `architecture_scores`, `notes`, `unresolved_trace_gaps`, `last_audited`, `last_audited_by`.
- **All required counts present**: `file_count`, `entry_count`, `variant_count`, `family_count`, `domain_count`, `promoted_canonical_count`, `staged_only_count`, `wrapper_only_count`, `provenance_only_count`, `direct_runtime_eligible_count`, `unresolved_trace_count`.
- **All required scores present**: `directness_score`, `runtime_readiness_score`, `provenance_quality_score`, `governance_confidence_score`, `composition_usefulness_score`, `diagnostic_usefulness_score`, `flow_through_usefulness_score`.

### 5.2 AI Usage Coverage Ledger

Rebuilt to reference Layer A sub-buckets by their repo-native identities:

- **Every eligibility entry uses `primary_bucket` and `primary_subbucket`** (repo-native) as its reference, matching the inventory ledger.
- **`overlay_tags_carried`** on each eligibility entry records the Layer B tags the referenced sub-bucket carries, so overlay coverage can be computed by joining eligibility with overlay tags.
- **`overlay_coverage_summary`** per operation family records, for each craft-category overlay tag, the number of eligible sub-buckets carrying that tag and their readiness breakdown. This surfaces craft-category gaps.
- **New gap flag codes**: `overlay-coverage-absent` and `overlay-coverage-thin` enable craft-category gap tracking via Layer B.
- **Bucket B references are now per-file**: the ledger uses actual fiction_bundle file identities rather than a wildcard family placeholder.
- **Rules stay truthful**: eligibility rules, readiness matching, and gap flag lifecycle are documented in the schema header.

## 6. UI and Action Names Softened

Per the correction directive, UI and action names are not frozen in the canon.

Changes:

- **Candidate-label convention introduced in ADR 0003 Section 1.** Terms like "Compose Chapter", "Refresh Chapter", "Flow Through" are explicitly candidate labels for locked behaviors. Writer-facing copy may substitute equivalent labels without canon amendment.
- **Same convention echoed in docs 14 and 15** for continuity.
- **Canon Reset Memo Section 2.6** codifies the candidate-label convention as a memo-level principle, and per-doc rewrite instructions reference it explicitly (see Section 3.2 instruction 2, Section 3.7 instruction 4, Section 3.9 instruction 2, Section 3.12 instruction 2).
- **Architectural references (operation family names, composition snapshot, composition run, operation receipt, etc.) remain stable** for schema, contracts, and internal documentation. Only user-facing surface copy is de-frozen.

This preserves internal stability (the seven operation families still have their architectural names) without prematurely locking marketing copy.

## 7. How the Codex Prompt Was Improved

The prior Codex Execution Prompt was procedurally rigid: a mandatory twenty-commit sequence, no permission for corrective refinement, no explicit grounding in audit notes, and a tendency toward ceremony over truth.

Changes:

- **Section 0 reframing**: Codex is judged on truthfulness and repo accuracy, not on ceremonial conformance. Minimal corrective refinements are permitted where repo reality requires them, documented in the final report.
- **Section 1: Grounding Inputs**: explicitly requires reading any audit notes attached to the task. Audit notes are authoritative when they conflict with first-pass drafts.
- **Section 4: Application Order**: recommended sequence, not mandatory twenty-commit ceremony. Commit boundaries may be combined where logically equivalent. The final report must accurately describe what was done, regardless of commit structure.
- **Section 5.1**: ledger population rules are explicit about the two-layer model and the per-file / per-lane / per-artifact enumeration requirements.
- **Section 5.2**: Layer B overlay tag application rules are explicit.
- **Section 6.5: Judgment in service of truth** permits judgment where first-pass material conflicts with observed repo reality (path mismatches, count mismatches, additional agent lanes, scaled-down overlay tags) and names the kinds of judgment that are NOT permitted (doctrine change, new operation families/buckets/overlay categories, bypassing wrapper-vs-substance, closing gap flags).
- **Section 8.9: Uncertainty is a valid outcome** elevates honest uncertainty above fake precision.
- **Final report requirements** include an explicit "Deviations and corrective refinements" section.

The prompt remains protective against fake completion (Section 8 preserved) but is no longer rigid about ceremony.

## 8. What Was Not Changed

To be honest about scope:

1. Docs 13, 14, and 15 received only light revisions. Their core models (three premises, ten core decisions, two entry actions, seven AI operation families, composition snapshots, composition runs, chapter draft versions, Flow Through action, provenance blocks, operation receipts, six authorship types) are preserved intact.
2. The Canon Reset Memo Section 3 per-doc rewrite instructions are preserved in structure. Only additions were made (candidate-label convention references, two-layer model references, Bucket H acknowledgment).
3. The operation family taxonomy (seven families: Planning Acceleration, Chapter Composition, Chapter Refresh, Align-and-Rewrite, Insert-and-Adapt, Audit-and-Diagnose, Generate-Next-Options) is unchanged. No new families added. No families removed or renamed.
4. The provenance model (six authorship types, provenance blocks, operation receipts) is unchanged.
5. Surface ownership (Blueprint defines; Planning Studio operationalizes; Writing Studio writes; read-only reference in Writing Studio) is unchanged.
6. The ADR 0001 product operating model is unchanged.
7. No new buckets beyond A through H. No new overlay tag categories beyond the canonical twelve (five craft-category, seven functional-role). No new depth types beyond the eight in doc 16 Section 14.1.

## 9. Remaining Open Questions Intentionally Left Open

The following were identified during this revision and left open for future resolution:

1. **Bucket B per-file depth classification is genuinely pending audit.** The canon does not pre-declare that any specific fiction bundle file is rich-direct. Codex classifies per file with evidence.
2. **Hidden-extraction-depth quantification.** Doc 16 Section 28 open question asks whether Bucket F lanes should carry explicit `produces_depth_for` back-references to canonical entries they feed. Current ledger structure allows this via notes; formalizing as a dedicated field is deferred.
3. **Threshold values for gap flags.** Doc 16 Section 28 open question 1 proposes initial thresholds but marks them for revision after first-audit score population.
4. **Operation receipt feedback into coverage statistics.** Doc 16 Section 28 open question 4 asks whether recurring freeform receipts should feed back into ledger gap flags. Deferred to Phase 2.
5. **Bucket G promotion criteria.** Doc 16 Section 28 open question 2 asks whether promotion criteria live in doc 16 or a separate corpus-promotion policy doc. Deferred.
6. **External pack additions (third-party packs, if ever permitted) classification.** Doc 16 Section 28 open question 3. Deferred.
7. **User-authored pack interaction with overlay tag system.** Doc 16 Section 28 open question 5. Deferred.

These are tracked in the appropriate docs (doc 16 Section 28, open questions sections of docs 14 and 15) and will move to `docs/ACTIVE_ISSUES.md` when they become blocking for implementation.

## 10. Files in the Revised Package

1. `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md` (light revision)
2. `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md` (light revision)
3. `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md` (light revision)
4. `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md` (major rewrite: two-layer model, Bucket H, substantive depth types, overlay tag formalization, counts and scores expansion)
5. `CANON_RESET_MEMO.md` (revision: candidate-label convention, Bucket H acknowledgment, two-layer model references, softened rigidity)
6. `SOURCE_MATERIAL_INVENTORY_LEDGER.yaml` (rebuild: repo-native Layer A backbone, all required fields, all required counts, all required scores, Bucket H, per-file enumeration rule for Bucket B)
7. `AI_USAGE_COVERAGE_LEDGER.yaml` (rebuild: repo-native references, overlay coverage summaries, new overlay-coverage gap flag codes)
8. `CODEX_EXECUTION_PROMPT.md` (loosened: audit-notes grounding, corrective refinement permissions, judgment in service of truth, less ceremony)
9. `REVISION_CHANGE_REPORT.md` (this file)

## 11. Closing

The second-pass package preserves the doctrine, keeps the conceptual vision, fixes the taxonomy and ledger backbone to be repo-native first, preserves the conceptual grouping as a formal overlay layer, softens UI naming without losing behavioral law, and loosens the Codex prompt to judge on truthfulness rather than ceremony.

It is now safe to hand to Codex for repo-wide application without encouraging fake precision or architecture drift.
