# diction_pack staging preparation (one-shot)

Deliverables in this folder complete the missing staging package for `diction_pack` without touching the live source, promoted runtime outputs, tests, or pipeline docs.

## Part 0 — live-to-staging gap analysis (initial state at start of pass)

| required staging artifact | exists now? | if missing, what exact work product must be created | dependency on candidate_records.json? | dependency on live pack audit? |
|---|---|---|---|---|
| README.md | no | Create staging package overview plus initial gap table and deliverable inventory. | yes | yes |
| implementation_manifest.json | no | Create final staging manifest with record decisions, candidate dispositions, overlap resolutions, validator requirements, and link-target status. | yes | yes |
| live_pack_audit.json | no | Create combined live/candidate audit table with per-record disposition decisions and runtime-summary/link review. | yes | no |
| collision_map.md | no | Create seam-by-seam distinction map covering all mandatory overlap fields. | yes | yes |
| validator_design.md | no | Create integration validator spec keyed to actual live/candidate collision and boilerplate failures. | yes | yes |
| integration_notes.md | no | Create honest package notes describing prior incompleteness, this corrective pass, and the later integration steps. | yes | yes |
| test_regression_cases.json | no | Create negative fixtures for word-list failures, shell reuse, linked-construct reuse, and unresolved seam collisions. | no | yes |
| prepared_source_tree/ | no | Create one-record-per-file staged source tree mirroring libraries/editorial_packs/diction_pack with all 12 governed IDs. | yes | yes |

## Deliverables now present

- `README.md`
- `implementation_manifest.json`
- `live_pack_audit.json`
- `collision_map.md`
- `validator_design.md`
- `integration_notes.md`
- `test_regression_cases.json`
- `prepared_source_tree/libraries/editorial_packs/diction_pack/...`

## Staged pack shape

- Governed live IDs preserved: 12/12
- Live record disposition: rewrite all 12, preserve IDs and subdirectory paths
- Candidate disposition: 4 transformed, 4 dropped, 0 force-fit
- Runtime or promoted files touched: none
