# Integration Notes — `repair_precedents`

## Current pass outcome

- pass type: pack-scoped implementation-readiness
- staged/live parity result: **identical**
- compared files: 50 prepared records vs 50 live records
- differing relative paths: 0
- live source replacement performed in this pass: 0
- live source replacement appears necessary later: **no**

This pass confirmed that `workstreams/content_substantive_expansion/starter_wave_candidate_records/repair_precedents/prepared_source_tree/libraries/repair_precedents/` already matches `libraries/repair_precedents/` record-for-record and byte-for-byte.
The later central integration pass should treat `repair_precedents` as **parity-confirmed**, not as pending source replacement work.

## Historical rewrite truth preserved

The manifest and audit still preserve the earlier family-wide rewrite history from the corrective repair pass:
- rewritten live records in the earlier corrective pass: 50
- kept unchanged in that earlier corrective pass: 0
- replaced with new IDs in that earlier corrective pass: 0

That rewrite history remains true historically, but it is **not** the operational truth for this readiness pass.
The operational truth now is parity confirmation with no further live-source replacement.

## Validator readiness truth

Pack-local validator logic is implemented in `src/novelwriter/library_content/repair_precedent_validator.py` and now truthfully covers:
- same-category cross-severity template reuse rejection
- same-severity cross-category template reuse rejection
- boilerplate escalation-rule reuse rejection
- boilerplate validation-check reuse rejection
- boilerplate repair-implication reuse rejection
- boilerplate downstream-use reuse rejection
- boilerplate provenance-template reuse rejection
- boilerplate linked-construct/rationale reuse rejection
- severity-label-changed-but-repair-posture-did-not failure
- defect-category-changed-but-repair-logic-did-not failure
- matrix-style noun-swapped pack behavior failure
- runtime summary/cue fail-open collision checks

Shared validator orchestration entrypoints were blocked and were intentionally not changed here.
The later central integration pass only needs to wire this pack-local validator into those shared entrypoints; it does **not** need to rediscover the rule set.

## Regression readiness truth

Pack-local regression coverage now lives in:
- `tests/test_repair_precedent_validator.py`
- `workstreams/content_substantive_expansion/starter_wave_candidate_records/repair_precedents/test_regression_cases.json`

The pack-local test/readiness layer now includes:
- staged/live parity verification against the prepared source tree
- live pack validator coverage with promoted runtime records
- same-category collision regressions
- same-severity collision regressions
- matrix-style noun-swapped template failures
- boilerplate scaffold reuse regressions for escalation, validation checks, repair implication, downstream uses, provenance templates, and linked-construct rationales
- unchanged repair posture under relabeling
- runtime summary/cue collision regression artifacts

Shared test surfaces were blocked and remain untouched.
The later central integration pass only needs to decide whether shared integration tests should consume these now-truthful pack-local fixtures.

## Baseline collision history preserved

The manifest and audit still preserve the original bad merged baseline from the PR merge-base:
- baseline same-category flagged pairs: 100
- baseline same-severity flagged pairs: 225

Current fixed live/staged package:
- same-category flagged pairs: 0
- same-severity flagged pairs: 0

Representative worst baseline collisions remain preserved in `live_pack_audit.json` and `implementation_manifest.json`.
Top remaining non-failing live comparisons are also still reported honestly there.

## Remaining work for the later central integration pass

1. Wire the pack-local validator into blocked shared validator orchestration entrypoints.
2. Decide whether blocked shared test surfaces need additional assertions that consume the pack-local parity/validator receipts.
3. Keep shared promotion manifests/catalogs untouched unless central wiring actually requires them.

No live source replacement is currently indicated for `repair_precedents` unless a later shared-surface change introduces a new problem.
