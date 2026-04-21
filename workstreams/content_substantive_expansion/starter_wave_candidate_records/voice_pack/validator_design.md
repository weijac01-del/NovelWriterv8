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
   Inspect `downstream_uses[use_case=controlled_generation].guidance`; fail when normalized scaffolds differ only by record IDs, linked IDs, or role-context slot substitution.
10. **pack_wide_downstream_diagnostics_shell_reuse**  
    Inspect `downstream_uses[use_case=diagnostics].guidance`; fail when diagnostics language reuses the same sentence frame with only sibling or role substitutions.
11. **pack_wide_downstream_repair_shell_reuse**  
    Inspect `downstream_uses[use_case=repair].guidance`; fail when revision guidance reuses the same repair-order shell across records.
12. **pack_wide_repair_downstream_use_shell_reuse**  
    Inspect `repair_implication.downstream_use`; fail when role-context substitution is the only substantive difference.
13. **pack_wide_repair_failure_shell_reuse**  
    Inspect `repair_implication.failure_if_ignored`; fail when collapse/failure consequences share the same scaffold across records.
14. **pack_wide_repair_guidance_shell_reuse**  
    Inspect `repair_implication.repair_guidance`; fail when records share the same repair-order sentence shell.
15. **pack_wide_provenance_note_template_reuse**  
    Inspect `provenance.notes`; fail on rewrite-receipt templates that only swap record IDs, sibling IDs, or role-context phrases.
16. **pack_wide_linked_construct_rationale_shell_reuse**  
    Inspect every `linked_constructs[].rationale`; fail when diction or repair-route rationales reuse the same scaffold across unrelated records.
17. **optional_field_humor_profile_shell_reuse**  
    Inspect `humor_profile`; fail when lead sentences or pressure clauses collapse into shared pair shells.
18. **optional_field_silence_behavior_shell_reuse**  
    Inspect `silence_behavior`; fail when pause semantics are expressed with reusable family scaffolds rather than record-specific logic.
19. **optional_field_invariance_scaffold_check**  
    For any other optional string field present across many records, fail if uniqueness ratio is low and semantic variance is weak.
20. **generic_role_context_and_behavior_text_check**  
    Fail records with generic role/status/intimacy text via denylist, low-specificity token counts, and low unique-content ratio.

## Detection rules
- Normalize with lowercase, punctuation stripping, whitespace folding, record-ID placeholder replacement, linked-ID placeholder replacement, and family-label placeholder replacement.
- Run both:
  - exact normalized collision checks
  - similarity checks over token trigrams or 4-grams with a configurable threshold
- Treat sibling-pair shell reuse and pack-wide shell reuse as separate failure classes; both must report.
- Keep check names stable so a later integration PR can wire them directly into repo validation.

## Failure reporting contract
- Report failing check name.
- Report exact staged file path(s) and record ID(s).
- Report offending field path(s) (for example `downstream_uses[1].guidance`).
- Report normalized-signature excerpt and similarity score.
- Report whether failure is:
  - pairwise duplicate
  - pack-wide shell reuse
  - optional-field invariance
  - schema/model failure
- Fail open: no silent demotion to warnings for staged-source validation failures.

## Execution order
1. parse + `VoiceArchetypeRecord` validation
2. pairwise duplicate checks
3. pack-wide shell checks
4. optional-field invariance checks
5. explicit staged-source-tree verification report emission

Run all staged-source checks before promotion manifest/runtime regeneration so weak scaffolds cannot propagate forward.

## Implementation status (2026-04-21)

**Validator**: `src/novelwriter/library_content/voice_pack_validator.py` — all 20 rules implemented. Corrective pass (2026-04-21) fixed: exact-dup detection lowered to 2-record pairs (`_PACKWIDE_EXACT_MAX=1`), optional-field invariance expanded to all five free-text optional fields (`humor_profile`, `silence_behavior`, `interruption_behavior`, `metaphor_tendency`, `hedging_profile`), runtime-summary path now exercised by real test fixtures.

**Tests**: `tests/test_voice_pack_validator.py` — 23 regression tests, all passing. (Raised from 18 in corrective pass: added two-record exact-dup test, metaphor_tendency/hedging_profile invariance tests, runtime-summary pass/fail tests.)

**Pipeline wiring**: NOT done. `pipeline._score_thickness()` in `src/novelwriter/library_content/pipeline.py` does not yet call the voice_pack validator. This is a blocked surface for this workstream; wiring belongs to the central integration pass.

**Staged source result**: Corrected validator run against `prepared_source_tree` finds **14 failures** across three check categories:
- `pack_wide_linked_construct_rationale_shell_reuse`: 9 failures (2 exact-match groups of 4 records each; 7 high-similarity pairs at trigram Jaccard ≥ 0.72)
- `pack_wide_provenance_note_template_reuse`: 3 failures (high-similarity pairs)
- `pack_wide_repair_downstream_use_shell_reuse`: 2 failures (high-similarity pairs)

These must be resolved in the staged source before central integration proceeds. See `staged_pack_verification.json` and `integration_notes.md` for full details.
