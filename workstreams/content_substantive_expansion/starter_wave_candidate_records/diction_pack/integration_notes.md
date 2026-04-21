# Integration Notes — diction_pack staging package

- The old diction staging folder was incomplete: it contained only `candidate_records.json` plus a markdown export of those eight harvested records.
- That old folder was not a staging package because it had no gap analysis, no live-pack audit, no collision spec, no validator spec, no regression fixtures, no implementation manifest, and no prepared one-record-per-file source tree.
- The old candidate set also stopped at 8 records and did not match the governed live family shape, which requires 12 domain/subdomain records under the governed live IDs.
- This corrective pass fixes that by preserving the governed 12 live IDs, auditing the live pack against the candidates, writing an honest 12-record prepared source tree, and documenting the exact overlap failures that later integration must keep resolved.
- This pass completed established staged/live parity truth: all 12 live records are materially different and require replacement by the staged `prepared_source_tree`.
- This pass implemented pack-local validator enhancements in `src/novelwriter/library_content/diction_validator.py` and regression tests in `tests/test_diction_pack_local.py`.
- This pass updated pack-local artifacts (`live_pack_audit.json`, `implementation_manifest.json`) to be truthfully implementation-ready.
- This pass intentionally did **not** touch live `libraries/editorial_packs/diction_pack/`, promoted runtime files, the shared `pipeline.py`, or the shared `promotion_manifest.json`.

- This corrective pass (PR #12 corrective) closes the readiness overclaim from the initial PR #12 pass.
  - Added `validate_diction_staging_package()` to `src/novelwriter/library_content/diction_validator.py`, implementing `required_staging_artifact_presence` (check #2) and `governed_id_and_path_coverage` (check #3) from `validator_design.md`. These checks were described in `validator_design.md` but were **not** implemented in the initial PR #12 pass.
  - Extended `tests/test_diction_pack_local.py` with 8 new tests: 4 happy-path artifact/path-mirror checks and 4 failure-case checks (missing artifact, misplaced file, absent governed ID, duplicate governed ID). The initial pass only had `assert len(records) == 12`.
  - Updated `validator_design.md` readiness receipt to distinguish what is now implemented in code versus what still remains for the later integration pass.

## What the later integration pass must do
1. Copy `prepared_source_tree/libraries/editorial_packs/diction_pack/` into the live source lane.
2. Run repo-side library validation and the promotion build so live source, promoted runtime summaries, and runtime catalogs become coherent again.
4. Review promoted runtime summaries for seam under-specification; this pass leaves runtime untouched on purpose, so summary upgrades remain part of the later live integration.
5. Update contributor-truth docs only during that later live integration if the promoted lane changes materially.

## Human-review limitations that remain
- The staged pack is integration-ready, but human review should still confirm the cultural handling of the occult source transformation before live promotion.
- Human review should also spot-check that the academic/bureaucratic/legal trio still reads distinct after promotion summaries are regenerated, because runtime summaries are shorter than source records by design.
