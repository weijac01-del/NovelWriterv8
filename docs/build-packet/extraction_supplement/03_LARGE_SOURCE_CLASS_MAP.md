# Large Source Class Map

## Purpose

This file maps the major non-MVP source classes to their likely normalization targets.

## A. Persona systems

### Best use
- voice-pack evidence
- character-spec enrichment
- dialogue differentiation
- consistency QA

### Normalize into
- `persona_archetype_candidate`
- `persona_trait_cluster`
- `persona_dialogue_behavior_candidate`
- `persona_conflict_style_candidate`
- `persona_relation_stance_candidate`

### Feed later into
- voice packs
- character templates
- dialogue QA

## B. Omnibus scene databases

### Best use
- scene-function analysis
- move-pattern analysis
- phrase-pattern derivation
- pacing/tension calibration

### Normalize into
- `scene_unit`
- `scene_function_candidate`
- `scene_transition_candidate`
- `scene_move_pattern_candidate`
- `scene_tension_profile_candidate`
- `scene_phrase_pattern_candidate`

### Feed later into
- scene lexicon pack expansion
- phrase-pattern packs
- scene QA

## C. Narrative graphs

### Best use
- continuity reasoning
- character interaction modeling
- event-role structure
- relationship tracking
- later QA and graph-backed planning tools

### Normalize into
- `graph_node`
- `graph_edge`
- `graph_subgraph`
- `event_role_candidate`
- `interaction_pattern_candidate`
- `continuity_signal_candidate`

### Feed later into
- continuity tools
- voice consistency checks
- relation-aware planning
- QA

## D. Voice-supporting corpora or tools

### Best use
- idiolect inference
- cadence inference
- lexical preference inference
- dialogue marker inference
- emotional leakage inference

### Normalize into
- `voice_idiolect_candidate`
- `voice_cadence_candidate`
- `voice_lexical_preference_candidate`
- `voice_dialogue_marker_candidate`
- `voice_emotional_leakage_candidate`

### Feed later into
- voice packs

## E. Phrase-pattern-supporting corpora or tools

### Best use
- structural pattern abstraction
- transition-shape mining
- scene-exit pattern mining
- escalation-shape mining

### Normalize into
- `phrase_pattern_candidate`
- `transition_pattern_candidate`
- `scene_exit_pattern_candidate`
- `escalation_pattern_candidate`
- `forbidden_form_candidate`

### Feed later into
- phrase-pattern packs

## Practical extraction rule

Every extracted source should be tagged with:
- `supplement_class`
- `target_later_wave_family`
- `normalized_record_family`
- `allowed_downstream_use`
- `requires_human_review`

## Most important warning

Do not let giant persona systems or scene databases become hidden retrieval engines.

They should feed:
- structured candidates
- graph tables
- behavioral abstractions
- QA features

not direct quote banks or hidden phrase memory.
