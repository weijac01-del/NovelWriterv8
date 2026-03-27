# Unused Content → Framework Mapping (v2)

This report maps previously unused but content-classified files into explicit framework targets and records populated outputs.

## Explicit mappings

- `.../lexicon_band_candidate.jsonl.gz` + `.../support_term_candidate.jsonl.gz` + `.../taboo_or_confusable_term_candidate.jsonl.gz` + `.../term_cluster_candidate.jsonl.gz` + `.../semantic_relation_candidate.jsonl.gz` → `diction_pack` (`DP-SEMANTIC-CORE-V1.json`)
- `.../qa_check_candidate.jsonl.gz` → `editorial_rule_pack` (`ERP-SEMANTIC-GATING-V1.json`)
- `voice_pack_precursor_bundle.json` + `agent_character_dialogue_batch/production_manifest.json` → `voice_pack` (`VP-SEMANTIC-ARCHETYPE-V1.json`)
- `phrase_pattern_pack_precursor_bundle.json` + `agent_character_dialogue_batch/production_manifest.json` → `phrase_pattern_pack` (`PPP-SEMANTIC-DIALOGUE-V1.json`)
- `scene_lexicon_pack_enrichment_bundle.json` + `phrase_pattern_pack_precursor_bundle.json` → `scene_lexicon_pack` (`SLX-DIALOGUE-EXCHANGE-V1.json`)
- `narrative_graph_candidate.jsonl.gz` + supplemental production manifest → `narrative_graph` (`NG-INTERACTION-MOTIFS-V1.json`)

## Notes
- All outputs are abstraction-first and provenance-linked.
- Text-bearing source material remains non-verbatim and structurally transformed.
