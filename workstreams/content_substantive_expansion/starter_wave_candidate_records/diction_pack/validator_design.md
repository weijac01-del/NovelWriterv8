# Validator Design — diction_pack staging integration

## Scope
Validation requirements for integrating the staged `diction_pack` package into the live source and promotion lanes. The validator must inspect the staged source tree and staging docs, not only live source or promoted runtime summaries.

## Required staged-source entrypoint
1. **staged_diction_pack_source_tree_validation**  
   Parse every file under `prepared_source_tree/libraries/editorial_packs/diction_pack/**/*.json`, validate against `DictionDomainRecord`, and fail immediately on file-path or model-shape errors.

## Package-completeness checks
2. **required_staging_artifact_presence**  
   Fail if any of the required staging artifacts are missing: `README.md`, `implementation_manifest.json`, `live_pack_audit.json`, `collision_map.md`, `validator_design.md`, `integration_notes.md`, `test_regression_cases.json`, or the 12-file `prepared_source_tree/`.
3. **governed_id_and_path_coverage**  
   Fail unless all 12 governed diction IDs are present once each and live path structure is mirrored exactly.

## Record-thickness and anti-fake checks
4. **reject_word_list_only_diction_records**  
   Fail if a record looks like a harvested excerpt memo or thesaurus: high term counts but weak or generic `insider_usage_pattern`, `narrator_usage_pattern`, `dialogue_usage_pattern`, `false_note_signals`, `authenticity_rules`, or `repair_implication`.
5. **reject_interchangeable_usage_patterns**  
   Fail when insider/narrator/dialogue fields normalize to the same sentence shells or can be swapped between one another without meaning loss.
6. **reject_weak_confusable_translate_avoid_systems**  
   Fail records whose `confusable_terms`, `terms_to_translate_for_reader`, or `terms_to_avoid_or_limit` do not perform real boundary work. Exact live problem this pass corrects: several live summaries signal a boundary, but the runtime-facing distinction is too weak unless these systems stay sharp in the source record.

## Shell-reuse and boilerplate checks
7. **reject_domain_swapped_template_shells**  
   Build normalized fingerprints over `definition`, `register_scope`, usage patterns, and `reader_facing_goal`; fail when multiple records differ mainly by swapped domain nouns.
8. **reject_repair_scaffold_shell_reuse**  
   Inspect `repair_implication.*`; fail if records share the same revision-order scaffold with only record IDs, domain nouns, or sibling IDs swapped.
9. **reject_downstream_use_shell_reuse**  
   Inspect every `downstream_uses[].guidance`; fail if prompt-shaping, constraint, or repair guidance differs only by slot-substitution. This is required because the live diction pack currently repeats the same prompt/constraint/repair posture across the family.
10. **reject_linked_construct_rationale_shell_reuse**  
    Fail if `linked_constructs[].rationale` repeats the same tone-alignment or repair-route shell across multiple records. The live pack’s one-voice-link plus one-precedent-link pattern is valid structurally, but its rationale language is too standardized.
11. **reject_lazy_provenance_templates**  
    Fail if `provenance.notes` or `provenance.method` read like a pack-wide receipt template. This pass intentionally rewrote provenance to avoid the existing “corrective pass / overlap boundaries” shell.

## Seam-resolution checks
12. **resolve_legal_bureaucratic_academic_overlap**  
    Fail if these three records can be mistaken for one another after normalization. Required distinctions:
    - academic must center premises, methods, counterexamples, and interpretive boundaries
    - bureaucratic must center intake, notices, documents, queues, and eligibility state changes
    - legal must center record, burden, admissibility, witness utility, and sequence strategy
13. **resolve_medical_military_speculative_overlap**  
    Fail unless medical centers body state + provisional handoff, military centers objective-window-fallback authority, and speculative technical centers readings + thresholds + containment.
14. **resolve_occult_religious_overlap**  
    Fail unless occult centers taboo procedure / named-force sequence and religious centers witness / repentance / pastoral counsel.
15. **resolve_criminal_street_overlap**  
    Fail unless criminal centers quantity, route, contraband liability, and enforcement exposure while street-power centers names, access, callbacks, face, and brokerage.
16. **resolve_aristocratic_generic_formality_overlap**  
    Fail if the aristocratic record could survive unchanged in a legal office, bureaucratic hallway, or generic “formal” scene because permission, favor, precedence, and ornamented debt are missing.
17. **resolve_rural_plainspoken_overlap**  
    Fail if the rural record could survive as simple plain talk because tool/material/weather/bodily know-how are missing.

## Candidate-specific failure checks
18. **reject_candidate_excerpt_residue**  
    Fail if staged records still read like direct source-candidate memories instead of governed domain records. Concrete targets:
    - reject bakery-romcom banter residue in any governed slot
    - reject podcast-thriller self-surveillance residue in criminal or street slots
    - reject gothic obsession residue in occult or religious slots
    - reject high-modernist sentence worship residue in speculative or academic slots

## Failure reporting contract
- Report failing check name.
- Report exact staged file path(s) and record ID(s).
- Report offending field path(s).
- Report normalized fingerprint excerpt or overlap score.
- Classify the failure as one of: schema/model failure, missing-artifact failure, word-list failure, interchangeable-pattern failure, shell reuse, seam collision, or candidate residue.
- Fail open: no warnings-only downgrade for staged-source failures.

## Execution order
1. required staging artifact presence
2. staged source-tree parse + model validation
3. governed ID/path coverage
4. word-list / pattern-interchange checks
5. shell-reuse checks
6. seam-resolution checks
7. candidate-residue checks
8. explicit verification report emission during the later integration pass

## Readiness Receipt

### What is now implemented in code (as of this corrective pass)

The following checks are implemented in `src/novelwriter/library_content/diction_validator.py`:

- **required_staging_artifact_presence** (`validate_diction_staging_package`): Fails if any required artifact file (`README.md`, `implementation_manifest.json`, `live_pack_audit.json`, `collision_map.md`, `validator_design.md`, `integration_notes.md`, `test_regression_cases.json`) is missing from the staging root, or if the `prepared_source_tree/` directory is absent.
- **governed_id_and_path_coverage** (`validate_diction_staging_package`): Fails unless all 12 governed IDs are present exactly once and each is located at the expected live-mirror path (`<subdir>/<record_id>.json`). Fails on any absent, duplicated, or ungoverned ID.
- **staged_diction_pack_source_tree_validation** (`validate_diction_pack`): Loads every record from `prepared_source_tree/` and validates against `DictionDomainRecord`.
- **reject_word_list_only_diction_records** (Rule 5/6): Covered by usage-pattern length and control-depth checks.
- **reject_interchangeable_usage_patterns** (Rule 5): Covered by Jaccard interchange check.
- **reject_weak_confusable_translate_avoid_systems** (Rule 6): Covered by control-depth token check.
- **reject_domain_swapped_template_shells** (Rule 7): Covered by semantic-signature pair similarity check.
- **reject_repair_scaffold_shell_reuse** (Rule 2/8): Covered by normalized repair signature counter.
- **reject_downstream_use_shell_reuse** (Rule 1/9): Covered by guidance-text normalization counter.
- **reject_linked_construct_rationale_shell_reuse** (Rule 3/10): Covered by linked-rationale counter.
- **reject_lazy_provenance_templates** (Rule 4/11): Covered by template regex and note length check.
- **resolve_legal_bureaucratic_academic_overlap** (Rule 8/12): Covered by overlap boundary group check.
- **resolve_medical_military_speculative_overlap** (Rule 8/13): Covered by overlap boundary group check.
- **resolve_occult_religious_overlap** (Rule 8/14): Covered by overlap boundary group check.
- **resolve_criminal_street_overlap** (Rule 8/15): Covered by overlap boundary group check.
- **reject_candidate_excerpt_residue** (Rule 18): Covered by residue term checks.
- **resolve_aristocratic_generic_formality_overlap** and **resolve_rural_plainspoken_overlap** (Rules 16–17): Covered indirectly by the overlap boundary groups and domain-swap pair check. Not covered by dedicated seam-assertion tests; a future pass may add explicit field-level assertions for these two groups.

These checks are confirmed exercised by `tests/test_diction_pack_local.py`, which tests:
- Artifact presence (happy path and missing-artifact failure case)
- Governed 12-ID coverage (happy path and absent-ID failure case)
- Exact-one-per-ID enforcement (happy path and duplicate-ID failure case)
- Live-path-structure mirroring (happy path and misplaced-file failure case)
- Word-list-only rejection, candidate-residue rejection, and overlap-boundary failure cases

### What still remains for the later central integration pass

- Copying `prepared_source_tree/` into the live source lane (`libraries/editorial_packs/diction_pack/`).
- Running repo-side library validation and the promotion build so live source, promoted runtime summaries, and runtime catalogs become coherent.
- Reviewing promoted runtime summaries for seam under-specification (runtime summaries are shorter than source records by design).
- Updating contributor-truth docs if the promoted lane changes materially.
- Human review of cultural handling for the occult source transformation before live promotion.
- Human spot-check that the academic/bureaucratic/legal trio reads distinct after promotion summaries are regenerated.
- The explicit verification report emission specified in step 8 of the execution order belongs to the later integration pass, not this staging-readiness pass.
