# Hold 2 Gap Audit And Extraction Pass

## Scope

- Source folder: `Source Material/hold 2`
- Audit date: `2026-03-27`
- Purpose: identify unmapped but still-promotable material and extract the safe, structured portion into `done/production_extraction_layer_v2`

## Summary

- Files reviewed: `23`
- Promotable now: `13`
- Promotable later but blocked: `9`
- Dropped: `1`

## Classification

### P1 extracted now

- `alphebetized_story_order.csv`
- `similarity_scores_author.csv`
- `similarity_scores_character_states.csv`
- `similarity_scores_fandom_specific.csv`
- `similarity_scores_fandoms.csv`
- `similarity_scores_fanfiction_tone_and_content.csv`
- `similarity_scores_overall_fandom_agnostic.csv`
- `similarity_scores_overall_fandom_specific.csv`
- `similarity_scores_plot.csv`
- `similarity_scores_relationship_dynamics.csv`
- `similarity_scores_style.csv`
- `similarity_scores_theme.csv`
- `similarity_scores_time.csv`

Extraction outputs:

- `assets/supplemental_synthesis_bundles/story_similarity_evaluation_bundle__hold_2.json`
- `assets/framework_populated/narrative_graph/NG-HOLD2-STORY-SIMILARITY-V1.json`

### P3 held for later

- `character_states-00000-of-00001.parquet`
- `fandom_specific-00000-of-00001.parquet`
- `fandoms-00000-of-00001.parquet`
- `overall_fandom_agnostic-00000-of-00001.parquet`
- `overall_fandom_specific-00000-of-00001.parquet`
- `plot-00000-of-00001.parquet`
- `relationship_dynamics-00000-of-00001.parquet`
- `theme-00000-of-00001.parquet`
- `time-00000-of-00001.parquet`

Reason held:

- valid parquet containers but not inspectable with current local tooling
- printable string probing suggests text-bearing raw feature payloads
- likely useful later as source-to-framework enrichment inputs, but unsafe to promote directly in this pass

### DROP

- `booksummaries.txt`

Reason dropped:

- raw upstream summary corpus
- long-form IP-bearing text
- not a normalized framework asset in its current form

## Notes

- `Source Material/hold 2` does not appear in `repo_inventory_classification_v2.csv`, so this pass treated it as an unledgered hold-source audit.
- The extracted assets preserve title-level labels and numeric adjacency only.
- No parquet payloads or body-text summaries were promoted.
