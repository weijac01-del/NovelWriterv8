# Integration Notes — voice_pack staging package

## Staged/live parity truth

All 24 live records in `libraries/editorial_packs/voice_pack/` are stale. They contain pre-rewrite content: generic `downstream_uses` guidance, shell-form `repair_implication` text, templated provenance notes, and identical linked-construct rationale across the pack. The staged `prepared_source_tree` records are materially ahead on every one of the 24 record IDs.

The central integration pass must copy `prepared_source_tree/libraries/editorial_packs/voice_pack/` into live source tree before running any promotion build. There is no partial overlap — every record must be replaced.

## Validator readiness

`src/novelwriter/library_content/voice_pack_validator.py` is implemented with all 20 rules from `validator_design.md`:
- 8 pairwise duplicate checks (stress_shift, dialogue_markers, interiority_markers, repair_implication, runtime summary, linked_construct rationale, skeleton fingerprint)
- 8 pack-wide shell reuse checks (downstream generation/diagnostics/repair guidance, repair_implication downstream/failure/guidance, provenance notes, linked rationale)
- 3 optional-field invariance checks (humor_profile, silence_behavior, generic invariance)
- 1 generic role/behavior text check with denylist

The validator is NOT yet wired into `pipeline._score_thickness()` — that wiring belongs to the central integration pass (file is blocked in this workstream scope).

## Corrective pass (2026-04-21)

Three defects in the initial validator implementation were found and corrected:

**1. Exact pack-wide shell reuse was under-detected.**
`_PACKWIDE_EXACT_MAX` was set to `2`, so the guard `count > _PACKWIDE_EXACT_MAX` silently passed any two-record exact duplicate (count=2 is not >2). Fixed: `_PACKWIDE_EXACT_MAX = 1` so any 2+ records sharing identical normalized text in a pack-wide field now fails.

**2. `optional_field_invariance_scaffold_check` covered only `interruption_behavior`.**
The code wrongly labelled `hedging_profile` and `metaphor_tendency` as "enum-like" when both are `str | None` free-text fields on `VoiceArchetypeRecord`. The threshold was also set to `> 4`, preventing detection in smaller packs. Fixed: all five optional free-text fields (`humor_profile`, `silence_behavior`, `interruption_behavior`, `metaphor_tendency`, `hedging_profile`) are now checked with threshold `> 1`.

**3. Runtime-summary path was implemented but not tested.**
The `runtime_records` branch existed but no test passed `runtime_records` to the validator. Fixed: added `_make_runtime_record()` helper, good/bad `RuntimeOptionRecord` fixtures, `test_runtime_summary_good_pair_passes`, and `test_runtime_summary_duplication_detected`.

## Test readiness

23 pack-local regression tests in `tests/test_voice_pack_validator.py` (raised from 18 in corrective pass). All 23 pass. New tests added:
- `test_packwide_exact_two_record_duplicate_detected` — verifies the 2-record exact-match fix
- `test_optional_field_metaphor_tendency_invariance_detected` — free-text optional field coverage
- `test_optional_field_hedging_profile_invariance_detected` — free-text optional field coverage
- `test_runtime_summary_good_pair_passes` — runtime records good-pair baseline
- `test_runtime_summary_duplication_detected` — runtime records near-duplicate failure

## Residual staged-record failures — confirmed post-corrective-pass (14 failures, must resolve before central integration)

The corrected validator (`_PACKWIDE_EXACT_MAX=1`, all five optional free-text fields covered) was re-run against `prepared_source_tree` on 2026-04-21. Result: **14 failures** across three check categories. The authoritative per-failure details are in `staged_pack_verification.json`.

**Failure arithmetic (corrects earlier draft that said 11+3+2=16):**
- `pack_wide_linked_construct_rationale_shell_reuse`: **9 failures** (2 exact-match groups + 7 high-similarity pairs) — not 11
- `pack_wide_provenance_note_template_reuse`: **3 failures**
- `pack_wide_repair_downstream_use_shell_reuse`: **2 failures**
- **Total: 14** ✓

### pack_wide_linked_construct_rationale_shell_reuse (9 failures)

**Two exact-match groups (each reported as 1 failure covering 4 records):**

Shell A — "the repair precedent is `__LINKEDID__` because it covers the kind of collapse this record suffers…"
- VP-CLP-DETECTIVE-V1[PREC-CONTR-MEDIUM-HOLDING-V1]
- VP-EXH-HOUSEHOLD-V1[PREC-PACE-MEDIUM-HOLDING-V1]
- VP-MSC-CULT-V1[PREC-RELN-HIGH2-CASCADE-V1]
- VP-WRM-CAREGIVER-V1[PREC-RELN-LOW-LOCAL-V1]

Shell B — "when `__VPID__` drifts the scene does not merely lose flavor it loses its governing social logic…"
- VP-CLP-DISPATCH-V1[PREC-PACE-HIGH-PUBLIC-V1]
- VP-EXH-MEDIC-V1[PREC-VOICE-CRITICAL-GLOBAL-V1]
- VP-MSC-PATRON-V1[PREC-VOICE-HIGH2-CASCADE-V1]
- VP-WRM-CREW-CHIEF-V1[PREC-PACE-HIGH-PUBLIC-V1]

**Seven high-similarity pair failures (trigram Jaccard ≥ 0.72):**

Diction-link shell "the diction link points to `__LINKEDID__` so this record can s…" (Jaccard 0.76) — 6 pair failures from a 4-record cluster:
- VP-BRT-SEMINAR-V1 vs VP-CMD-SIEGE-CAPTAIN-V1
- VP-BRT-SEMINAR-V1 vs VP-GRD-SECOND-V1
- VP-BRT-SEMINAR-V1 vs VP-SPR-VOWED-V1
- VP-CMD-SIEGE-CAPTAIN-V1 vs VP-GRD-SECOND-V1
- VP-CMD-SIEGE-CAPTAIN-V1 vs VP-SPR-VOWED-V1
- VP-GRD-SECOND-V1 vs VP-SPR-VOWED-V1

Diction-link shell "linking to `__LINKEDID__` keeps the vocabulary disciplined for…" (Jaccard 0.72) — 1 pair failure:
- VP-CHR-STAR-V1 vs VP-VOL-WARLORD-V1

### pack_wide_provenance_note_template_reuse (3 failures)

Shared "this staged source file was rewritten to survive shell level…" note text:
- VP-CMD-FIELD-LEADER-V1 vs VP-IDF-JUDGE-V1 (0.74)
- VP-CMD-FIELD-LEADER-V1 vs VP-WRM-CAREGIVER-V1 (0.76)
- VP-IDF-JUDGE-V1 vs VP-WRM-CAREGIVER-V1 (0.74)

### pack_wide_repair_downstream_use_shell_reuse (2 failures)

Shared "reach for `__VPID__` whenever a scene still knows the plot bea…" repair downstream_use text:
- VP-CHR-POLITICIAN-V1 vs VP-EVS-SURVIVOR-V1 (0.73)
- VP-EVS-SURVIVOR-V1 vs VP-VOL-GANG-V1 (0.73)

## What the central integration pass must do

1. Resolve the 14 residual staged-record failures above:
   - Rewrite the 9 affected linked_construct rationale entries (4 records × 2 exact-match shells + the 4-record diction-link cluster + the 2-record diction-link pair)
   - Rewrite 3 provenance notes
   - Rewrite 2 repair_implication.downstream_use texts
2. Wire `voice_pack_validator.py` into `pipeline._score_thickness()` (blocked in this workstream).
3. Copy corrected `prepared_source_tree/libraries/editorial_packs/voice_pack/` into live source.
4. Regenerate promotion manifest and runtime catalogs.
5. Run full validator suite; expect 0 failures.

## Static notes

- This package is staging-only and does not modify live `libraries/editorial_packs/voice_pack`.
- All 24 live record IDs are preserved for low-friction integration.
- No runtime catalogs/manifests were edited in this pass by design.
- `staged_pack_verification.json` has been updated with new validator pass results.
