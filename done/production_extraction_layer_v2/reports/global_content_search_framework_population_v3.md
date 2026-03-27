# Global Content Search → Framework Population (v3 pass)

## Scope
- Repo-wide search outside `done/` for content-like files (`bundle`, `preset`, `pack`, `evidence`, `synthesis`, `manifest`, etc.).
- Prioritized high-signal files under `Source Material/Working/*` not yet used in framework-populated outputs.

## Newly mapped sources (global pass)
- `agent_character_dialogue_batch/evidence/character_voice_candidate.jsonl.gz` + `dialogue_behavior_candidate.jsonl.gz` → `voice_pack` (`VP-DIALOGUE-BEHAVIOR-AGG-V1.json`)
- `agent_book_chunk_relation_evaluation_batch/outputs/evidence/scene_move_pattern_candidate.jsonl` → `phrase_pattern_pack` (`PPP-SCENE-MOVE-AGG-V1.json`)
- `agent_character_dialogue_batch/evidence/scene_diction_signal.jsonl.gz` + `agent_book_chunk_relation_evaluation_batch/outputs/evidence/scene_diction_signal.jsonl` → `diction_pack` (`DP-GLOBAL-DICTION-SIGNALS-V1.json`)
- `agent_character_dialogue_batch/evidence/scene_function_candidate.jsonl.gz` + `scene_syntax_signal.jsonl.gz` + `agent_book_chunk_relation_evaluation_batch/outputs/evidence/scene_function_candidate.jsonl` + `scene_sensory_signal.jsonl` + `scene_move_pattern_candidate.jsonl` → `scene_lexicon_pack` (`SLX-GLOBAL-SCENE-SIGNALS-V1.json`)

## Safety posture
- Kept transformations abstraction-first.
- Excluded raw scenario excerpts and expressive direct text reuse.
- Preserved source trace in each generated framework-populated asset.
