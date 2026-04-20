# Integration Notes — Foundation Corrective Pass (PR #6 follow-up)

## Status

**Staging-only. Not promotion-ready. Not integration-ready.**

This corrective pass fixes foundation weaknesses from PR #6. It still does not perform the final 100-record rewrite.

## Defects confirmed from PR #6 / follow-up head

1. Gold exemplar records originally repeated near-identical core-field sentences and used placeholder linked constructs (already corrected in prior follow-up).
2. Pair matrix previously carried a matrix-wide sentence mold (already corrected in prior follow-up).
3. Pair matrix still leaked subtype templates into fields that claimed pair specificity (`bad_generic_version`, `pair_specific_revision_trigger`, `pair_specific_downstream_check`, `pair_specific_continuity_debt`, `must_not_sound_like`, `pair_specific_do_not_write`).

## What this corrective pass changed

1. Rebuilt `pair_brief_matrix.json` into explicit layers:
   - `family_only`
   - `subtype_only`
   - `interaction_only`
2. Reauthored all 100 `interaction_only` payloads so pair-level fields are no longer subtype-wide copies across families.
3. Redesigned `pair_brief_matrix.md` to surface `interaction_only` payloads per record (grouped by family).
4. Updated validator and regression artifacts to protect against subtype-template leakage in pair fields.
5. Updated manifest/rewrite plan/field-guide/collision notes to reflect this matrix-layer corrective model.

## What this pass still does **not** claim

- No claim that the staged 100-record pack is final-quality.
- No claim of promotion/runtime readiness.
- No claim that manual sample review can be skipped.

## Next required step

Proceed with the final rewrite PR using the corrected foundation artifacts:
- `pair_brief_matrix.json` (`interaction_only` as primary source)
- `anti_pattern_inventory.*`
- `field_authoring_guide.md`
- `gold_exemplars/**`
- `validator_design.md`
- `test_regression_cases.json`
- `final_rewrite_execution_plan.md`

