# Supplemental Extraction Target Model

## Purpose

This file defines the extraction targets agents should produce for the supplemental source classes.

## Governing model

The extraction round should produce three layers:

1. **raw normalized tables**
2. **candidate/evidence tables**
3. **synthesis-ready bundles**

## Layer 1: Raw normalized tables

These are source-facing and should preserve operational structure.

### Persona-system raw tables
- `raw_persona_record`
- `raw_persona_dialogue_record`
- `raw_persona_relation_record`
- `raw_persona_trait_record`

### Scene-database raw tables
- `raw_scene_record`
- `raw_scene_turn_record`
- `raw_scene_action_record`
- `raw_scene_metadata_record`

### Narrative-graph raw tables
- `raw_graph_node`
- `raw_graph_edge`
- `raw_graph_annotation`

### Voice-support raw tables
- `raw_voice_example_record`
- `raw_speaker_behavior_record`

### Phrase-pattern-support raw tables
- `raw_pattern_example_record`
- `raw_transition_record`
- `raw_scene_exit_record`

## Layer 2: Candidate / evidence tables

These are the main outputs agents should generate.

### Voice-pack evidence tables
- `voice_pack_candidate`
- `voice_idiolect_candidate`
- `voice_cadence_candidate`
- `voice_lexical_preference_candidate`
- `voice_taboo_phrase_candidate`
- `voice_dialogue_marker_candidate`
- `voice_interiority_marker_candidate`
- `voice_emotional_leakage_candidate`

### Phrase-pattern evidence tables
- `phrase_pattern_candidate`
- `pattern_family_candidate`
- `transition_pattern_candidate`
- `scene_exit_pattern_candidate`
- `escalation_pattern_candidate`
- `forbidden_form_candidate`
- `originality_rule_candidate`

### Persona-system evidence tables
- `persona_archetype_candidate`
- `persona_trait_cluster`
- `persona_motive_candidate`
- `persona_conflict_style_candidate`
- `persona_relation_stance_candidate`
- `persona_dialogue_behavior_candidate`

### Omnibus-scene evidence tables
- `scene_function_candidate`
- `scene_move_pattern_candidate`
- `scene_transition_candidate`
- `scene_tension_profile_candidate`
- `scene_density_signal`
- `scene_pattern_cluster`

### Narrative-graph evidence tables
- `graph_node_candidate`
- `graph_edge_candidate`
- `interaction_pattern_candidate`
- `event_role_candidate`
- `continuity_signal_candidate`

## Layer 3: Synthesis-ready bundles

These should be produced per target family.

### Voice-pack synthesis bundle
Should contain:
- candidate voice label
- candidate voice model type
- idiolect summary
- cadence summary
- lexical preference summary
- taboo phrase summary
- emotional leakage summary
- provenance notes
- risk flags
- compatibility candidates

### Phrase-pattern synthesis bundle
Should contain:
- candidate pattern family
- candidate goal
- abstracted pattern shapes
- usage notes
- forbidden forms
- originality rules
- provenance notes
- risk flags

### Persona-system synthesis bundle
Should contain:
- archetype label
- trait cluster summary
- motive profile summary
- dialogue behavior summary
- conflict-style summary
- relation stance summary
- provenance notes
- risk flags

### Scene-database synthesis bundle
Should contain:
- candidate scene family
- candidate move patterns
- transition patterns
- tension patterns
- phrase-pattern-support evidence
- provenance notes
- risk flags

### Narrative-graph synthesis bundle
Should contain:
- node/edge summary
- interaction motifs
- event-role motifs
- continuity implications
- provenance notes
- risk flags

## Universal extraction fields

Every extracted record in the supplemental layer should carry:
- `source_id`
- `source_url`
- `source_type`
- `license_status`
- `provenance_source`
- `allowed_downstream_use`
- `supplement_class`
- `target_later_wave_family`
- `target_field`
- `extraction_confidence`
- `support_count`
- `requires_human_review`
- `compatibility_candidates`

## Most important conclusion

Agents should extract data into this supplemental target model now so later-wave assets can be built without another redesign.
