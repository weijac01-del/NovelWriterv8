# Integration Notes — diction_pack staging package

- The old diction staging folder was incomplete: it contained only `candidate_records.json` plus a markdown export of those eight harvested records.
- That old folder was not a staging package because it had no gap analysis, no live-pack audit, no collision spec, no validator spec, no regression fixtures, no implementation manifest, and no prepared one-record-per-file source tree.
- The old candidate set also stopped at 8 records and did not match the governed live family shape, which requires 12 domain/subdomain records under the governed live IDs.
- This corrective pass fixes that by preserving the governed 12 live IDs, auditing the live pack against the candidates, writing an honest 12-record prepared source tree, and documenting the exact overlap failures that later integration must keep resolved.
- This pass intentionally does **not** touch live `libraries/editorial_packs/diction_pack/`, promoted runtime files, tests, the live promotion manifest, `docs/CURRENT_STATE.md`, or `docs/content_pipeline.md`.

## What the later integration pass must do
1. Copy `prepared_source_tree/libraries/editorial_packs/diction_pack/` into the live source lane.
2. Implement the validator checks described in `validator_design.md` before accepting the copy.
3. Run repo-side library validation and the promotion build so live source, promoted runtime summaries, and runtime catalogs become coherent again.
4. Review promoted runtime summaries for seam under-specification; this pass leaves runtime untouched on purpose, so summary upgrades remain part of the later live integration.
5. Update contributor-truth docs only during that later live integration if the promoted lane changes materially.

## Human-review limitations that remain
- The staged pack is integration-ready, but human review should still confirm the cultural handling of the occult source transformation before live promotion.
- Human review should also spot-check that the academic/bureaucratic/legal trio still reads distinct after promotion summaries are regenerated, because runtime summaries are shorter than source records by design.
