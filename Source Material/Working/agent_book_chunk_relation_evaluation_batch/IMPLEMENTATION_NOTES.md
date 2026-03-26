# Batch Implementation Notes

- Batch folder: `/home/runner/work/NovelWriterv2/NovelWriterv2/Source Material/Working/agent_book_chunk_relation_evaluation_batch`
- Rerun command: `python -m novelwriter.book_batch_normalizer --batch-dir '/home/runner/work/NovelWriterv2/NovelWriterv2/Source Material/Working/agent_book_chunk_relation_evaluation_batch'`
- Safe-use posture: raw and evidence outputs are abstraction-only; QA bundles are QA-only.
- Remaining integration: a later integration pass can fold these JSONL outputs into shared pack-population tooling once human review confirms scene-function and diction abstractions.
- Validation: inspect `validation/validation_report.json` after every rerun.
