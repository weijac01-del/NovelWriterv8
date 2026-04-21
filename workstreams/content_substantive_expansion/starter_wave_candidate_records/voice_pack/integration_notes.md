# Integration Notes — voice_pack staging package

## Staged/live parity truth

All 24 live records in `libraries/editorial_packs/voice_pack/` remain stale relative to staged source. The staged `prepared_source_tree` records are materially ahead on every one of the 24 record IDs.

The later central integration pass must copy `prepared_source_tree/libraries/editorial_packs/voice_pack/` into the live source tree before promotion build. There is still no partial overlap — all 24 live records must be replaced.

## Validator and tests

`src/novelwriter/library_content/voice_pack_validator.py` remains implemented with all 20 rules from `validator_design.md`.

`tests/test_voice_pack_validator.py` has 23 pack-local regression tests and passes locally.

Pipeline wiring into `pipeline._score_thickness()` remains intentionally deferred to the central integration pass (blocked surface in this corrective scope).

## Targeted residual-failure corrective pass (2026-04-21)

This pass addressed the previously-blocking staged residual set (`total=14`) and performed targeted staged-record rewrites in only these field families:
- `linked_constructs[*].rationale`
- `provenance.notes`
- `repair_implication.downstream_use`

### Residual set from prior run (now cleared)
- `pack_wide_linked_construct_rationale_shell_reuse` — 9
- `pack_wide_provenance_note_template_reuse` — 3
- `pack_wide_repair_downstream_use_shell_reuse` — 2

### Post-fix validator result

Re-ran validator against staged source tree after targeted rewrites:
- `validator_passed_staged: true`
- `validator_failure_count: 0`

Authoritative evidence: `staged_pack_verification.json`.

## Central integration pass still required (unchanged scope boundaries)

1. Wire `voice_pack_validator.py` into `pipeline._score_thickness()` (blocked in this corrective pass).
2. Copy corrected `prepared_source_tree/libraries/editorial_packs/voice_pack/` into live source.
3. Regenerate promotion manifest and runtime catalogs.
4. Run full integration validation.

## Readiness statement

`voice_pack` staged records are now truthfully ready for the later central implementation/integration pass from a staged content-quality perspective (residual staged blocker set cleared to zero).
