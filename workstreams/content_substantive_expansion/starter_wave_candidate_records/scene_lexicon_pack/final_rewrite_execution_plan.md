# Final Scene-Lexicon Rewrite Execution Plan (Post-Foundation)

## Scope

This plan defines exactly how the **next PR** should execute the final 100-record rewrite.

## Files that final rewrite PR must update

1. `prepared_source_tree/libraries/editorial_packs/scene_lexicon_pack/**` (all 100 staged records)
2. `live_pack_audit.json`
3. `implementation_manifest.json`
4. `integration_notes.md`
5. `family_collision_map.md`
6. `subtype_collision_map.md`
7. `test_regression_cases.json`

No promotion/runtime manifests are in scope until staging acceptance is met.

---

## Required source artifacts to use

The final rewrite PR must consume:

1. `pair_brief_matrix.json` (100-pair structured source of truth with swap-test fields)
2. `anti_pattern_inventory.md` / `.json`
3. `field_authoring_guide.md`
4. `validator_design.md` (foundation redesign)
5. `gold_exemplars/**` as style/structure anchors

If the final rewrite does not reference all five inputs, it is incomplete.

### Pair-matrix usage rule (non-optional)

Final rewrite must consume matrix layers as follows:
- `family_only` = shared family constraints and swap operations
- `subtype_only` = shared subtype mechanics and baseline obligations
- `interaction_only` = **primary pair-level authoring source** for rewrite behavior

Required interaction fields:
- `pair_specific_operational_delta`
- `pair_specific_false_portability_test`
- `pair_specific_wrong_version`
- `pair_specific_revision_trigger`
- `pair_specific_downstream_check`
- `pair_specific_continuity_debt`
- `pair_specific_cliche_drift`
- `pair_specific_do_not_write`
- `must_not_sound_like`

Do not substitute subtype-only payload in place of `interaction_only` fields.


---

## Execution sequence (required)

1. **Preflight:** run validator baseline on current staged records and capture failures by anti-pattern family.
2. **Authoring pass:** rewrite records in controlled batches (recommended: 10–20 records per batch).
3. **In-batch validation:** run deterministic + heuristic checks for each batch.
4. **Hotspot review:** mandatory manual review of top collision pairs each batch.
5. **Global sweep:** run full pack-level validator stack.
6. **Honest status update:** update manifest/integration notes to reflect exact remaining limitations.

---

## Acceptance criteria for final rewrite PR

A final rewrite PR is merge-eligible only if:

1. 100/100 records are rewritten against `pair_brief_matrix.json` burdens.
2. Validator stack layers L1–L11 are executed with artifacts produced (including matrix anti-template and subtype-leakage reports).
3. No unresolved residue corruption findings remain.
4. No dominant macro stem families remain in high-risk fields.
5. Manual hotspot review sign-off is present for same-family and same-subtype collisions.
6. `implementation_manifest.json` and `integration_notes.md` do not overstate readiness.

---

## Anti-patterns that must be explicitly blocked in final rewrite

- Noun-swapped mold families
- Clause-system mold recurrence
- Synthetic codeword scaffolding
- Family+subtype repetition crutches
- Repeated editorial macro stem programs
- Residue/truncated fragment contamination
- Probe-gaming rewrites targeted at only one detector layer

---

## Sample review protocol before merge

Minimum manual sample review:

- 20-record random sample (stratified across all 10 families)
- 10 same-subtype cross-family pairs
- 10 same-family cross-subtype pairs
- all outliers flagged by scaffolding-register and residue detectors

For each sample record, reviewer must answer:
1. Is pair-specific causality explicit?
2. Could this text be ported to another pair with minimal edits?
3. Do cliche/repair/downstream fields provide operationally distinct guidance?
4. Are dialogue/pacing effects specific and non-formulaic?

Any “no” or “uncertain” answer blocks promotion claims.

---

## Why staged-only status remains valid until then

This foundation pass intentionally builds authoring and validation infrastructure. It does not claim the current staged 100-record pack is final or integration-ready.

