# Validator Design — voice_pack staging integration

## Scope
Validation requirements for integrating staged `voice_pack` records into live source and promotion lanes. The validator must inspect the staged source tree itself, not only live source or promoted runtime summaries.

## Required entrypoint
1. **staged_voice_pack_source_tree_validation**  
   Run over `prepared_source_tree/libraries/editorial_packs/voice_pack/**/*.json` before any copy into live source. Parse every staged file, validate against `VoiceArchetypeRecord`, and stop immediately on parse/model failure with explicit file-path diagnostics.

## Pairwise distinctness checks
2. **pairwise_runtime_summary_duplication**  
   Fail if sibling records within the same archetype family share identical normalized runtime summaries.
3. **pairwise_stress_shift_duplication**  
   Fail if sibling `stress_shift` values normalize to the same string.
4. **pairwise_repair_implication_duplication**  
   Fail if sibling `repair_implication` objects are materially identical after normalization.
5. **pairwise_dialogue_marker_duplication**  
   Fail if sibling `dialogue_markers` sets are equivalent.
6. **pairwise_interiority_marker_duplication**  
   Fail if sibling `interiority_markers` sets are equivalent.
7. **pairwise_linked_construct_rationale_duplication**  
   Fail if sibling records share both linked target IDs and near-identical rationale text.
8. **archetype_same_skeleton_fingerprint**  
   Build fingerprint over role_context + status_behavior + intimacy_behavior + stress_shift + cadence + preferred_terms; fail on sibling fingerprint collision.

## Pack-wide shell and boilerplate checks
9. **pack_wide_downstream_generation_shell_reuse**
10. **pack_wide_downstream_diagnostics_shell_reuse**
11. **pack_wide_downstream_repair_shell_reuse**
12. **pack_wide_repair_downstream_use_shell_reuse**
13. **pack_wide_repair_failure_shell_reuse**
14. **pack_wide_repair_guidance_shell_reuse**
15. **pack_wide_provenance_note_template_reuse**
16. **pack_wide_linked_construct_rationale_shell_reuse**
17. **optional_field_humor_profile_shell_reuse**
18. **optional_field_silence_behavior_shell_reuse**
19. **optional_field_invariance_scaffold_check**
20. **generic_role_context_and_behavior_text_check**

## Detection rules
- Normalize with lowercase, punctuation stripping, whitespace folding, record-ID placeholder replacement, linked-ID placeholder replacement, and family-label placeholder replacement.
- Run both exact normalized collision checks and trigram similarity checks.
- Treat sibling-pair shell reuse and pack-wide shell reuse as separate failure classes; both must report.
- Keep check names stable so the central integration PR can wire them directly into repo validation.

## Failure reporting contract
- Report failing check name.
- Report exact staged file path(s) and record ID(s).
- Report offending field path(s).
- Report normalized-signature excerpt and similarity score.
- Report failure class (pairwise duplicate, pack-wide shell reuse, optional-field invariance, or schema/model failure).
- Fail open: no silent demotion to warnings for staged-source validation failures.

## Execution order
1. parse + `VoiceArchetypeRecord` validation
2. pairwise duplicate checks
3. pack-wide shell checks
4. optional-field invariance checks
5. explicit staged-source-tree verification report emission

## Implementation status (2026-04-21)

**Validator**: `src/novelwriter/library_content/voice_pack_validator.py` — all 20 rules implemented (including corrected two-record exact-duplicate detection and full optional free-text coverage).

**Tests**: `tests/test_voice_pack_validator.py` — 23 regression tests, passing.

**Pipeline wiring**: NOT done. `pipeline._score_thickness()` in `src/novelwriter/library_content/pipeline.py` does not yet call the voice_pack validator. This remains a central-pass task.

**Current staged source result**: Post-targeted corrective pass validator run against `prepared_source_tree` reports **0 failures**. The prior residual set (9 linked-construct rationale + 3 provenance + 2 repair downstream-use) is cleared. See `staged_pack_verification.json` for current evidence.
