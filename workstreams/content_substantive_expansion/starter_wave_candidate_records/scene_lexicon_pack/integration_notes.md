# Integration Notes — Foundation Corrective Pass (PR #6 follow-up)

## Status

**Staging-only. Not promotion-ready. Not integration-ready.**

This corrective pass fixes foundation weaknesses from PR #6. It still does not perform the final 100-record rewrite.

## Defects confirmed from PR #6

1. Gold exemplar records repeated near-identical sentences across `definition`, `narrative_function`, and `emotional_pressure_profile.baseline`.
2. Gold exemplar records used placeholder linked construct IDs (`PPP-PLACEHOLDER-GOLD-LINK`, `PREC-PLACEHOLDER-GOLD-LINK`).
3. Gold exemplar body/downstream/repair content remained too scaffold-like for true anchor use.
4. Pair brief matrix reused identical `must_not_sound_like` content across all 100 records.

## What this corrective pass changed

1. Rewrote all 12 gold exemplar records with materially stronger, pair-specific authored content.
2. Removed all placeholder linked construct IDs and replaced them with grounded IDs already used in staged scene records:
   - phrase pattern IDs from `PPP-CONFESS-AFTERMATH-LEDGER-V1`, `PPP-CONFESS-STATUS-ASYMMETRY-V1`, `PPP-HOSTILE-HIDDEN-RESISTANCE-V1`, `PPP-POWER-FRAME-LEVERAGE-V1`, `PPP-REPAIR-PUBLIC-REVEAL-V1`
   - repair precedent IDs from `PREC-CONT-CRITICAL-GLOBAL-V1`, `PREC-SCENE-CRITICAL-GLOBAL-V1`, `PREC-WORLD-CRITICAL-GLOBAL-V1`
3. Tightened pair brief matrix discriminating value:
   - pair-specific portability-failure notes per record
   - non-identical `must_not_sound_like` entries tied to each pair
4. Added explicit gold exemplar compliance checks to `field_authoring_guide.md`.
5. Updated validator/regression docs to include exemplar-quality and placeholder-link guards.

## What this pass still does **not** claim

- No claim that the staged 100-record pack is final-quality.
- No claim of promotion/runtime readiness.
- No claim that manual sample review can be skipped.

## Next required step

Proceed with the final rewrite PR using the corrected foundation artifacts:
- `pair_brief_matrix.json`
- `anti_pattern_inventory.*`
- `field_authoring_guide.md`
- `gold_exemplars/**` (corrected)
- `validator_design.md`
- `test_regression_cases.json`
- `final_rewrite_execution_plan.md`



## Additional matrix corrective findings (this pass)

After exemplar fixes, the pair-brief matrix still carried a matrix-wide sentence mold in `false_portability_risk` and `must_not_sound_like` fields (slot-swapped family/subtype tokens).

This pass replaces that mold with structured pair-specific fields:
- `family_constraint_that_must_change_outcome`
- `subtype_process_that_must_mutate_under_constraint`
- `pair_specific_false_portability_test.{swap_operation, expected_breakages, failure_condition, subtype_failure_signal}`
- `pair_specific_revision_trigger`
- `pair_specific_downstream_check`
- `pair_specific_continuity_debt`

The markdown view was redesigned to per-family compact tables showing swap operation, bad generic drift, and revision trigger.
