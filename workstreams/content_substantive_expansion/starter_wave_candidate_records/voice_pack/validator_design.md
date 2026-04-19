# Validator Design — voice_pack staging integration

## Scope
Validation requirements for integrating staged `voice_pack` records into live source and promotion lanes, with both pairwise and pack-wide anti-boilerplate enforcement.

## Pairwise distinctness checks
1. **pairwise_runtime_summary_duplication**  
   Fail if sibling records within the same archetype family share identical normalized runtime summaries.
2. **pairwise_stress_shift_duplication**  
   Fail if sibling `stress_shift` values normalize to the same string.
3. **pairwise_repair_implication_duplication**  
   Fail if sibling `repair_implication` objects are materially identical after normalization.
4. **pairwise_dialogue_marker_duplication**  
   Fail if sibling `dialogue_markers` sets are equivalent.
5. **pairwise_interiority_marker_duplication**  
   Fail if sibling `interiority_markers` sets are equivalent.
6. **pairwise_linked_construct_rationale_duplication**  
   Fail if sibling records share both linked target IDs and near-identical rationale text.
7. **archetype_same_skeleton_fingerprint**  
   Build fingerprint over role_context + status_behavior + intimacy_behavior + stress_shift + cadence + preferred_terms; fail on sibling fingerprint collision.

## Pack-wide richness and anti-boilerplate checks
8. **pack_wide_repair_implication_boilerplate_reuse**  
   Fail when normalized `repair_implication.downstream_use` or `repair_implication.failure_if_ignored` repeats above threshold across dissimilar records.
9. **pack_wide_downstream_use_guidance_boilerplate_reuse**  
   Fail when `downstream_uses[].guidance` strings show high n-gram overlap and differ only by record IDs/placeholders.
10. **pack_wide_provenance_note_template_reuse**  
   Fail on provenance methods/notes matching template signatures (e.g., single method value and role-ID-substituted note shells).
11. **pack_wide_linked_construct_rationale_shell_reuse**  
   Fail when linked-construct rationales are repeated scaffold text across unrelated archetype families.
12. **optional_field_invariance_scaffold_check**  
   For optional fields present in many records (`humor_profile`, `silence_behavior`, others), fail if uniqueness ratio is below threshold and semantic variance is weak.
13. **generic_role_context_and_behavior_text_check**  
   Fail records with generic role/status/intimacy text via denylist, low-specificity token counts, and low unique-content ratio.

## Implementation notes
- Normalize by lowercasing, punctuation stripping, whitespace folding, and record-id placeholder replacement.
- Report all failing record IDs with offending field excerpts and similarity scores.
- Fail open: parse/model errors must stop promotion with explicit diagnostics.
- Run pack-wide checks before promotion manifest/runtime regeneration to avoid propagating weak scaffolds.
