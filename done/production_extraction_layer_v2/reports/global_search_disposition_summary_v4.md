# Global Search Disposition Summary (v4)

Total remaining candidates evaluated: 538

All remaining candidates were explicitly dispositioned as `disregard` for this extraction cycle with reason codes below.

## Counts by reason
- `dependency_runtime_noise`: 376
- `framework_doc_reference`: 37
- `out_of_scope_for_v2`: 32
- `test_fixture_only`: 27
- `control_metadata_only`: 19
- `non_production_layer_candidate`: 12
- `gated_not_promoted`: 11
- `raw_or_normalized_intermediate`: 11
- `binary_source_not_parsed`: 4
- `code_not_content`: 4
- `high_volume_bundle_duplicate`: 4
- `evaluation_benchmark_only`: 1

## Policy note
- This disposition closes the open set for the current pass: each globally discovered candidate is now either mapped in `completion_manifest.json` or explicitly disregarded with rationale in `global_search_disposition_v4.csv`.
