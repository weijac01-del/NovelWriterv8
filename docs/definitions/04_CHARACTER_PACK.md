## Pack 3: Character Pack

**Purpose:** Model characters as narrative engines with motive, contradiction, pressure behavior, relationships, voice, and continuity-critical traits.

**Pack type:** Core. All modes use some form.

---

### 3.1 Character Document

**Writer-facing label:** Character Document
**Internal repo mapping:** `CharacterProfile` in `models.py`, stored inside `NovelSpec.characters`. Fields: `character_id`, `name`, `role`, `wants`, `needs`, `wound`, `arc`.
**Scope:** Character-level. One per major character.

#### Required

| Field | Type | Notes |
|---|---|---|
| character_id | StableId | Exists in current model. |
| canonical_name | string | Maps to existing `name`. |
| role_in_story | string | Maps to existing `role`. |
| story_function | string | What narrative job this character performs. New field; current model conflates with `role`. |
| pov_status | enum | pov_character / non_pov / alternating. New field. |
| external_want | string | Maps to existing `wants`. |
| internal_need | string | Maps to existing `needs`. |
| wound_or_ghost | string | Maps to existing `wound`. |
| fear | string | New field. Universally cited as high-value in research. |
| motivation | string | New field. Distinct from want: motivation is the why behind the want. |
| arc_direction | string | Maps to existing `arc`. |
| relationship_summary | string | Top relationships in plain text. New field; current model uses separate `RelationshipProfile` objects. |
| continuity_critical_traits | array[string] | Details that must stay consistent. New field. |
| current_status_baseline | string | Where the character stands at the start of the story. New field. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| lie_or_misconception | string | What the character wrongly believes. New field. |
| primary_strength | string | New field. |
| primary_liability | string | New field. |
| age_band_or_life_stage | string | Not exact age; functional descriptor. |
| occupation_or_social_function | string | |
| public_mask_vs_private_self | string | |
| core_contradiction | string | |
| key_secrets | array[string] | |
| pressure_behavior | string | How the character acts under stress. |
| voice_notes | string | Speech patterns, register, verbal tics. |
| dialogue_tendencies | string | |
| first_appearance | string | Chapter/scene where they enter the story. |
| plot_relevant_physical_signifiers | array[string] | Only physical details that matter to continuity or story. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| key_values_or_moral_line | string | |
| body_language_tells | string | |
| linked_factions_or_locations | array[string] | |
| personal_timeline_capsule | string | Key backstory dates/events. |
| known_aliases_nicknames_pronouns | array[string] | |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| formative_backstory_capsule | string | Only if it drives present behavior. |
| worldview | string | |
| coping_rituals_or_habits | string | |
| attachment_pattern | string | |
| symbolic_objects | array[string] | |
| sensory_associations | string | |
| scene_level_triggers | array[string] | |
| contradiction_ladder | string | How the contradiction deepens. |
| trust_map | object | Who this character trusts and why. |
| versioned_change_log | array[object] | Track changes across revisions. |
| sample_dialogue_notes | string | Abstract voice examples, not reusable lines. |

#### Excluded

- Favorite color, favorite food, coffee order, zodiac sign, playlist, pet peeves, dream vacation
- Exact height/weight/hair/eye details unless continuity-critical
- Full childhood chronology unless it drives present behavior
- Personality-test outputs (Myers-Briggs, Enneagram) as required fields
- Wardrobe inventories unless disguise, class signaling, or continuity makes them matter
- "Miscellaneous fun facts" as completion-gating fields

---

### 3.2 Relationship Profile

**Writer-facing label:** Relationship
**Internal repo mapping:** `RelationshipProfile` in `models.py`, stored inside `NovelSpec.relationships`. Fields: `relationship_id`, `character_ids`, `label`, `dynamic`, `public_face`, `hidden_tension`, `constraints`.
**Scope:** Character-pair or group level.

#### Required

| Field | Type | Notes |
|---|---|---|
| relationship_id | StableId | Exists in current model. |
| character_ids | array[StableId] | Exists in current model. |
| label | string | Exists in current model. Short descriptor. |
| dynamic | string | Exists in current model. How they interact. |
| public_face | string | Exists in current model. What others see. |
| hidden_tension | string | Exists in current model. What is concealed. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| constraints | array[string] | Exists in current model. Rules for how the relationship must behave. |
| evolution_direction | string | Where this relationship is heading. New field. |
| power_balance | string | Who holds leverage and why. New field. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| key_scenes | array[string] | Scenes where the relationship is most active. |
| linked_plotline | string | Which arc this relationship primarily services. |

#### Excluded

- Relationship "compatibility scores"
- Romance-novel-specific heat ratings as universal fields

---

### 3.3 Cast Dossier

**Writer-facing label:** Cast Overview
**Internal repo mapping:** No standalone schema. Derivable from the array of `CharacterProfile` objects in `NovelSpec.characters`.
**Scope:** Project-level. Grouped view of all characters.

#### Required

| Field | Type | Notes |
|---|---|---|
| character_entries | array[object] | Each entry: character_id, name, role, story_function, pov_status, one-line summary. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| cast_size_note | string | Commentary on whether the cast is appropriate for the story scope. |
| grouping | enum | by_role / by_faction / by_pov / by_appearance_order |

#### Excluded

- Full character profiles duplicated here (this is an index, not a container)

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)