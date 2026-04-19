# CANON_RESET_REPORT

## 9.1 Summary

This report covers the canon-reset documentation package installation (PR #19) through to its reconciliation state. The canon document installation and rewrite work from the earlier passes remains intact. This report documents the full history including the Bucket B semantic count defect introduced by the codex-pr19-fix-pass and its resolution in the pr19-reconciliation-pass.

---

## 9.2 Files changed across all passes in this PR

**Canon document installation (original pass):**
- `docs/architecture/13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`
- `docs/architecture/14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`
- `docs/architecture/15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`
- `docs/architecture/16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`
- `docs/architecture/CANON_RESET_MEMO.md`
- `docs/architecture/ledgers/SOURCE_MATERIAL_INVENTORY_LEDGER.yaml` (initial install)
- `docs/architecture/ledgers/AI_USAGE_COVERAGE_LEDGER.yaml` (initial install)
- `docs/architecture/ledgers/README.md`
- Rewrites to architecture docs 01–12 and `docs/architecture/README.md`
- `docs/ACTIVE_ISSUES.md` (deferred-mechanics entry)
- `docs/status/DOC_IMPACT.yaml`
- `README.md` (one-line expansion note)

**codex-pr19-fix-pass:**
- `docs/architecture/ledgers/SOURCE_MATERIAL_INVENTORY_LEDGER.yaml` (counts and scores populated)
- `docs/architecture/ledgers/AI_USAGE_COVERAGE_LEDGER.yaml` (coverage recomputed)
- `docs/status/CANON_RESET_REPORT.md`

**pr19-reconciliation-pass:**
- `docs/architecture/ledgers/SOURCE_MATERIAL_INVENTORY_LEDGER.yaml` (Bucket B values reconciled)
- `docs/architecture/ledgers/AI_USAGE_COVERAGE_LEDGER.yaml` (audit metadata updated)
- `docs/status/CANON_RESET_REPORT.md` (rewritten)

**pr19-final-cleanup-pass (this pass):**
- `docs/ACTIVE_ISSUES.md` (stale ledger-audit pending clause removed)
- `docs/architecture/ledgers/AI_USAGE_COVERAGE_LEDGER.yaml` (per-operation-family `last_audited_by` corrected)
- `docs/status/CANON_RESET_REPORT.md` (this file updated)

---

## 9.3 Bucket B entry count defect: description and resolution

### The defect

The codex-pr19-fix-pass silently replaced all nine Bucket B fiction-bundle `entry_count` values with `1`. The temp source package (manual-correction-pass authority) carried semantic per-file entry counts: 17, 12, 12, 10, 9, 8, 6, 5, 4. A semantic entry count reflects the number of discrete structured entries (patterns, rules, constructs) within each JSON file, not the number of files. Setting each to `1` was a file-count stand-in, not a semantic count, and was not documented as a corrective refinement.

The same pass also changed associated architecture scores without documentation:
- `directness_score` was set to 4 for all eight semi-direct B entries (source: 3)
- `provenance_quality_score` was set to 3 for all B entries (source: 4)
- Several `composition_usefulness_score`, `diagnostic_usefulness_score`, and `flow_through_usefulness_score` values were changed
- `variant_count` and `domain_count` were set to 1 for all B entries (source: null)

None of these changes were documented as justified corrective refinements.

### The resolution

The pr19-reconciliation-pass restores all nine Bucket B `entry_count` values, all affected architecture scores, and `variant_count`/`domain_count` to the values carried in the temp source package. No interpretation of the source package values was required; they are restored directly.

---

## 9.4 Exact Bucket B entries corrected in this reconciliation pass

| Sub-bucket | entry_count restored | directness_score | provenance_quality_score | composition_usefulness_score | diagnostic_usefulness_score | flow_through_usefulness_score |
|---|---|---|---|---|---|---|
| B.1.discourse_presentation_ontology | 17 (was 1) | 3 (was 4) | 4 (was 3) | 3 (was 4) | 2 (unchanged) | 2 (was 4) |
| B.2.interaction_primitives | 12 (was 1) | 3 (was 4) | 4 (was 3) | 4 (unchanged) | 2 (unchanged) | 3 (was 4) |
| B.3.role_linked_speech_signatures | 12 (was 1) | 3 (was 4) | 4 (was 3) | 4 (unchanged) | 3 (was 2) | 3 (was 4) |
| B.4.concealment_secret_burden | 10 (was 1) | 3 (was 4) | 4 (was 3) | 4 (unchanged) | 3 (was 4) | 3 (was 4) |
| B.5.pressure_refusal_confrontation | 9 (was 1) | 3 (was 4) | 4 (was 3) | 4 (unchanged) | 3 (was 2) | 3 (was 4) |
| B.6.scene_structure_cycle | 8 (was 1) | 3 (was 4) | 4 (was 3) | 4 (unchanged) | 3 (was 2) | 4 (unchanged) |
| B.7.scene_qc_rules | 6 (was 1) | 1 (was 3) | 4 (was 3) | 1 (was 3) | 5 (was 4) | 4 (was 1) |
| B.8.confession_disclosure_patterns | 5 (was 1) | 3 (was 4) | 4 (was 3) | 3 (was 4) | 3 (was 2) | 3 (was 4) |
| B.9.characterisation_relational_signals | 4 (was 1) | 3 (was 4) | 4 (was 3) | 4 (unchanged) | 3 (was 2) | 3 (was 4) |

`variant_count` and `domain_count` restored to `null` for all nine B entries (were `1`).
`provenance_confidence` restored to explicit `null` for all nine B entries (was blank).
`last_audited_by` updated to `pr19-reconciliation-pass` for all nine B entries.

---

## 9.5 Values preserved from the temp source package (not changed)

All Bucket A, C, D, E, F, G, H counts and scores set by codex-pr19-fix-pass are preserved. No evidence was found that those values diverge from the source package's intent for those buckets (where the temp source had null/pending values, the fix pass populated them via repo scan; those are legitimate audit-time additions, not silent reinterpretations).

Bucket B's `file_count`, `promoted_canonical_count`, `staged_only_count`, `wrapper_only_count`, `provenance_only_count`, `direct_runtime_eligible_count`, `unresolved_trace_count`, `runtime_readiness_score`, and `governance_confidence_score` were not changed in either pass and are consistent between the installed ledger and the source package.

---

## 9.6 Bucket F lane entries and Bucket H artifact entries

Preserved from codex-pr19-fix-pass:
- Bucket F lane enumeration: `F.2.agent_3_semantic_diction_supplemental_batch`, `F.2.agent_book_chunk_relation_evaluation_batch`, `F.2.agent_character_dialogue_batch`
- Bucket H artifact entries: `H.1.blueprint_bundle`, `H.1.guided_workflow_bundle`, `H.1.planning_studio_bundle`, `H.1.reference_panels_bundle`, `H.1.writing_studio_bundle`, `H.2.asset_registry`, `H.2.runtime_bundle_registry`, `H.3.surface_search_index`

---

## 9.7 Unresolved traces

One unresolved trace remains from codex-pr19-fix-pass:
- Sub-bucket `F.3.working_schemas_validators_build_artifacts`: no files matched `repo_path_family` during audit scan; retained as unresolved rather than silently fabricated.

---

## 9.8 Coverage ledger assessment

The AI usage coverage ledger was populated by `codex-pr19-fix-pass`. The Bucket B entry_count fix does not affect coverage eligibility: coverage is tracked per sub-bucket (B.1 through B.9), not per semantic entry within a sub-bucket. All nine B.* sub-buckets remain eligible in the same operation families as before. No eligibility entries, readiness values, or overlay coverage summary counts in the coverage ledger changed as a result of the pr19-reconciliation-pass.

The pr19-final-cleanup-pass corrected the per-operation-family `last_audited_by` fields from `canon-reset-second-pass` to `codex-pr19-fix-pass`. The `canon-reset-second-pass` value was the draft-package authoring pass; actual population and audit of the coverage ledger rows was performed by `codex-pr19-fix-pass`. A field named `last_audited_by` must reflect the pass that actually performed the audit/population, not the earlier drafting pass. The correction makes all seven operation-family `last_audited_by` fields truthful and consistent with the top-level `last_updated_by` provenance chain.

---

## 9.9 Stale audit metadata corrected

**Inventory ledger `audit_history`:** The stale phrase "Numeric counts and architecture scores are null pending first evidence-based audit" was replaced with an accurate two-entry history documenting the codex-pr19-fix-pass population and the pr19-reconciliation-pass Bucket B correction.

**Coverage ledger `audit_history`:** A `metadata_only` second entry was added documenting the reconciliation pass. A third entry was not required because the final-cleanup-pass only corrected field values within existing operation-family entries (the `audit_history` block already described the relevant provenance).

**Coverage ledger per-operation-family `last_audited_by`:** Updated from `canon-reset-second-pass` to `codex-pr19-fix-pass` for all seven operation families (corrected in pr19-final-cleanup-pass).

**`last_updated_by`:** Updated to `pr19-reconciliation-pass` in both ledger files (done in pr19-reconciliation-pass; unchanged in pr19-final-cleanup-pass).

**`docs/ACTIVE_ISSUES.md` Canon Reset entry:** The clause "Ledger population awaits first Codex audit under the revised two-layer model" was removed (now false) and replaced with language reflecting that the initial ledger audit is complete and future re-audits are deferred.

---

## 9.10 What was NOT done in this reconciliation pass

- No code, schema, runtime, test, frontend, backend, or content-tree behavior changes.
- No canon doctrine rewrites.
- No changes to Bucket A, C, D, E, F, G, H entries.
- No changes to the coverage ledger's operation family eligibility entries or overlay coverage summaries.
- No fabrication of missing data.

---

## 9.11 Remaining unresolved questions

None beyond the already-tracked F.3 unresolved trace. The Bucket B semantic counts are now grounded in the temp source package authority. If those counts need further evidence-based verification against the actual JSON files in the repo, that is deferred to a future evidence-based audit pass and tracked via the active issues ledger.

