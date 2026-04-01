# done/ Folder Removal (2026-03-31)

The `done/` directory was removed from the repository per user request.

## Removed scope
- `done/production_extraction_layer_v1/**`
- `done/production_extraction_layer_v2/**`

## Validation performed
- `rg -n "\\bdone/" src tests | head` (no runtime/test path usage found)
- `pytest -q tests/test_semantic_diction_batch.py tests/test_character_dialogue_batch_normalizer.py` (6 passed)
