# Target Record Contracts

## Scope

This document defines the target record contracts for the repo-side library families that currently need substantive expansion.

These contracts are intended to shift the unit of value from "one thin pack file" to "a library of records."

## Contract design rules

Every mature record family should satisfy the following:
- the record is the unit of value
- the record is individually identifiable and diffable
- the record is machine-usable
- the record has operational fields, not just a label and summary
- the record carries anti-pattern/negative-indicator logic where relevant
- the record carries downstream use and repair implications where relevant
- the record carries provenance/support-strength metadata

The structural benchmark is the governed `fiction_bundle` pattern: definition, construct kind, abstraction level, support strength, signals/cues, negative indicators, linked constructs, optional and required fields, repair implications, and provenance.

---

## 1. `scene_lexicon_pack`

### Purpose

This family should become a library of scene/environment intelligence records, not just scene-mode profiles.

### Unit of record

`scene_lexicon_record`

### Required fields

- `record_id`
- `scene_family`
- `subtype`
- `environment_type`
- `narrative_function`
- `emotional_pressure_profile`
- `sensory_channels`
- `action_affordances`
- `interaction_affordances`
- `continuity_risks`
- `cliche_or_taboo_signals`
- `linked_constructs`
- `repair_implication`
- `support_strength`
- `provenance`

### Optional fields

- `genre_overlays`
- `time_of_day_bias`
- `weather_bias`
- `crowding_profile`
- `class_or_institutional_signal`
- `threat_profile`
- `dialogue_effect`
- `pacing_effect`

### What the record is

A structured account of what a type of setting does to action, tension, movement, dialogue, pacing, and continuity.

### What the record is not

- not a full prose paragraph
- not a quoted descriptive sample
- not a human-facing essay about setting

### Example buckets

- train carriage under surveillance
- hospital waiting room after bad news
- suburban kitchen during marital fracture
- courthouse corridor before testimony
- luxury hotel lobby with status asymmetry
- desert roadside breakdown at dusk

---

## 2. `diction_pack`

### Purpose

This family should become a library of domain/register diction records, not just one cross-domain term-governance object.

### Unit of record

`diction_domain_record`

### Required fields

- `record_id`
- `domain`
- `subdomain`
- `register_scope`
- `reader_facing_goal`
- `core_terms`
- `support_terms`
- `confusable_terms`
- `terms_to_translate_for_reader`
- `terms_to_avoid_or_limit`
- `insider_usage_pattern`
- `narrator_usage_pattern`
- `dialogue_usage_pattern`
- `density_guidance`
- `false_note_signals`
- `authenticity_rules`
- `repair_implication`
- `support_strength`
- `provenance`

### Optional fields

- `collocations`
- `status_markers`
- `tone_variants`
- `genre_bias`
- `historical_or_period_notes`

### What the record is

A controlled vocabulary and register model for one domain/subdomain combination.

### What the record is not

- not a random word list
- not a thesaurus
- not a single global semantic core

### Example buckets

- criminal underworld / street-level dealmaking
- legal / trial-prep corridor talk
- military / command-brief language
- occult / ritual instruction
- medical / emergency triage
- aristocratic / courtly restraint

---

## 3. `voice_pack`

### Purpose

This family should become a library of voice-archetype records, not a single composite profile.

### Unit of record

`voice_archetype_record`

### Required fields

- `record_id`
- `archetype_label`
- `role_context`
- `idiolect`
- `cadence_profile`
- `lexical_preferences`
- `directness_profile`
- `status_behavior`
- `intimacy_behavior`
- `stress_shift`
- `dialogue_markers`
- `interiority_markers`
- `false_note_signals`
- `linked_constructs`
- `repair_implication`
- `support_strength`
- `provenance`

### Optional fields

- `humor_profile`
- `metaphor_tendency`
- `hedging_profile`
- `silence_behavior`
- `interruption_behavior`
- `genre_overlays`

### What the record is

A reusable voice-control object for one recognizable archetype.

### What the record is not

- not a quoted dialogue bank
- not a character biography
- not a single universal voice setting

### Example buckets

- brittle intellectual
- warm pragmatist
- clipped procedural operator
- manipulative soft-spoken controller
- wounded guarded loyalist
- charismatic performer under strain

---

## 4. `phrase_pattern_pack`

### Purpose

This family should become a library of abstract interaction-pattern records, not just a few high-level scaffolds.

### Unit of record

`phrase_pattern_record`

### Required fields

- `record_id`
- `pattern_family`
- `scene_use_case`
- `relational_dynamic`
- `abstract_shape`
- `turn_structure`
- `pressure_vector`
- `resolution_or_nonresolution_shape`
- `allowed_variations`
- `forbidden_forms`
- `negative_indicators`
- `linked_constructs`
- `repair_implication`
- `support_strength`
- `originality_rules`
- `provenance`

### Optional fields

- `tempo_bias`
- `dominance_bias`
- `disclosure_bias`
- `conflict_intensity_band`
- `nonverbal_pairings`

### What the record is

A reusable abstract move-shape for dialogue or interaction.

### What the record is not

- not a phrasebook
- not reusable wording
- not a quote template

### Example buckets

- delayed refusal after false assent
- escalating question trap
- forced reassurance with hidden resistance
- clipped instruction under urgency
- confession interrupted by procedural demand
- hostile compliance masking later rupture

---

## 5. `repair_precedents`

### Purpose

This family should become a library of defect-to-fix records, not a two-entry seed set.

### Unit of record

`repair_precedent_record`

### Required fields

- `record_id`
- `defect_category`
- `severity`
- `likely_cause`
- `detection_signals`
- `scope_of_damage`
- `repair_strategy`
- `repair_steps`
- `when_surgical_fix_is_enough`
- `when_regeneration_is_required`
- `continuity_risks`
- `validation_checks`
- `escalation_rule`
- `linked_constructs`
- `support_strength`
- `provenance`

### Optional fields

- `genre_specific_notes`
- `voice_specific_notes`
- `scene_specific_notes`
- `human_review_trigger`

### What the record is

An operational precedent for repairing a specific defect pattern.

### What the record is not

- not vague revision advice
- not just a category plus a label

---

## Shared authoring rule

A family should not be called substantive merely because a JSON file exists for it.

A mature family must consist of real records with:
- stable IDs
- actual definitions
- operational subfields
- anti-pattern logic
- machine-usable structure
- provenance and support metadata

If a family cannot be described as a record library, it is still thin.
