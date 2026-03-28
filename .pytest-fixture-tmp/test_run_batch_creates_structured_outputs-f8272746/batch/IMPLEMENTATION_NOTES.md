# Batch Implementation Notes

- Batch folder: `/home/runner/work/NovelWriterv2/NovelWriterv2/.pytest-fixture-tmp/test_run_batch_creates_structured_outputs-f8272746/batch`
- Rerun command: `python -m novelwriter.book_batch_normalizer --batch-dir '/home/runner/work/NovelWriterv2/NovelWriterv2/.pytest-fixture-tmp/test_run_batch_creates_structured_outputs-f8272746/batch'`
- Canonical production outputs:
  - `outputs/raw_normalized/` for source-facing normalized tables
  - `outputs/evidence/` for abstraction-only promotion candidates
  - `outputs/evaluation/` for QA-only benchmark and continuity fixtures
  - `outputs/synthesis/` for downstream-ready bundle entrypoints
- Safe-use posture: raw/evidence outputs are abstraction-only, while evaluation records and QA bundles are QA-only.
- Downstream entrypoints: use `scene_lexicon_evidence_bundle.json` and `diction_pack_evidence_bundle.json` for editorial pack authoring, and use `qa_evaluation_fixture_bundle.json` plus `continuity_checkpoint_bundle.json` only for QA/evaluation tooling.
- Intentionally excluded: `raw_inputs/` stays as copied source material for provenance only and is not part of the canonical downstream asset layer.
- Remaining integration: pack-population should consume the synthesis bundles directly after human review confirms the heuristic scene-function and diction abstractions.
- Validation: inspect `validation/validation_report.json` after every rerun.
