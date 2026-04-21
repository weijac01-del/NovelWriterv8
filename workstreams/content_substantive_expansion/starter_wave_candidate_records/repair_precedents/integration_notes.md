# Integration Notes — `repair_precedents`

## Scope cleanup

Unrelated `content/` tree churn was removed from this corrective pass.
The remaining changes are limited to:
- `libraries/repair_precedents/`
- `libraries/repair_precedents/promoted_runtime/`
- `src/novelwriter/library_content/`
- `tests/test_repair_precedent_validator.py`
- staged repair-precedent handoff artifacts under `workstreams/.../repair_precedents/`
- `docs/status/DOC_IMPACT.yaml`

## Record disposition

- kept unchanged: 0
- rewritten again in this follow-up pass: 50 live records
- mirrored rewritten staged records: 50
- replaced with new IDs: 0

The follow-up rewrite targeted the fields that still carried a deeper shared shell in PR #3:
- `definition`
- `detection_signals`
- `downstream_uses`
- `repair_implication`
- `escalation_rule`
- `when_surgical_fix_is_enough`
- `when_regeneration_is_required`
- `provenance.notes`
- first linked-scene rationale

## Baseline collision history preserved

The manifest and audit still preserve the original bad merged baseline from the PR merge-base:
- baseline same-category flagged pairs: 100
- baseline same-severity flagged pairs: 225

Current fixed package:
- same-category flagged pairs: 0
- same-severity flagged pairs: 0

## Highest-risk baseline overlaps

Representative worst baseline collisions:
- same-category: `PREC-RELN-CRITICAL-GLOBAL-V1` vs `PREC-RELN-HIGH-PUBLIC-V1`
- same-severity: `PREC-EXPO-CRITICAL-GLOBAL-V1` vs `PREC-PACE-CRITICAL-GLOBAL-V1`

Those are still recorded in `live_pack_audit.json` and `implementation_manifest.json`.

## Highest remaining non-failing comparisons

The package does still have nearest-neighbor comparisons, but they are below fail and fail-open bands.
Current top remaining pairs are reported honestly in the audit rather than hidden:
- same-category: `PREC-CONT-CRITICAL-GLOBAL-V1` vs `PREC-CONT-LOW-LOCAL-V1` (`0.305`)
- same-severity: `PREC-PACE-CRITICAL-GLOBAL-V1` vs `PREC-VOICE-CRITICAL-GLOBAL-V1` (`0.499`)

## Validator rules that must land first

If integration work is split, land these in this order:
1. banned scaffold rejection
2. pack-level scaffold tuple reuse rejection
3. same-category cross-severity shell-reuse rejection
4. same-severity cross-category shell-reuse rejection
5. runtime summary / cue fail-open checks

Do not promote before steps 1-4 exist.

## What to do if integration validation still fails

1. stop promotion
2. report the exact flagged pair IDs and the triggered architecture or metric check
3. rewrite the source records first
4. regenerate promoted runtime outputs only after the source pack passes again
5. keep the manifest honest if a non-trivial collision remains

## Remaining link-target limitation

There are no known broken local link targets in this pass.
Still revalidate `linked_constructs[].record_id` if any supporting `scene_lexicon_pack`, `phrase_pattern_pack`, `voice_pack`, or `diction_pack` IDs are renamed later.

## Regression fixtures shipped with this pass

The regression artifact now includes concrete fixtures for:
- the pre-fix PR #3 same-category cross-severity shell reuse
- the pre-fix PR #3 same-severity cross-category shell reuse
- the pre-fix PR #3 manifest-era same-severity overlap class (`PREC-RELN-MEDIUM-HOLDING-V1` vs `PREC-WORLD-MEDIUM-HOLDING-V1`)
- the pre-fix PR #3 manifest-era same-category overlap class (`PREC-CONT-HIGH2-CASCADE-V1` vs `PREC-CONT-MEDIUM-HOLDING-V1`)
- shared escalation scaffold reuse
- shared validation-check scaffold reuse
- shared provenance-template scaffold reuse
- shared linked-construct rationale scaffold reuse
