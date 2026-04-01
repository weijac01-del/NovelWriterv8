# Character Document

## Definition summary

The Character Document holds the durable narrative profile for a major character — their story function, wants, needs, wound, fear, motivation, arc direction, relationships, continuity-critical traits, and voice. It is the authoritative character record in the system and feeds into planning, drafting, continuity tracking, and revision.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Character Pack |
| **Item** | Character Document |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Hold the durable narrative profile for a major character.

## Definition boundaries

**What belongs in this item:**
- Character identity, role, story function, POV status
- External want, internal need, wound, fear, motivation
- Arc direction, relationship summary, continuity-critical traits
- Current status baseline
- Lie/misconception, strengths, liabilities, voice notes
- Key secrets, pressure behavior, dialogue tendencies

**What does not belong in this item:**
- Favorite color, favorite food, coffee order, zodiac sign, playlist, pet peeves, dream vacation
- Exact height/weight/hair/eye details unless continuity-critical
- Full childhood chronology unless it drives present behavior
- Personality-test outputs (Myers-Briggs, Enneagram) as required fields
- Wardrobe inventories unless disguise, class signaling, or continuity makes them matter
- "Miscellaneous fun facts" as completion-gating fields

**How it differs from nearby item types:**
- **Character Document vs Relationship Profile:** The Character Document is the full character record; the Relationship Profile captures the dynamic between two or more characters
- **Character Document vs Cast Dossier:** The Character Document is the detailed individual profile; the Cast Dossier is an indexed overview across all characters
- **Character Document vs Recurring Character Bible Entry:** The Character Document is the single-book profile; the Recurring Character Bible Entry adds cross-book series tracking

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| character_id | Stable character identifier | Exists in current model |
| canonical_name | The character's primary name | Maps to existing `name` |
| role_in_story | Protagonist, antagonist, ally, etc. | Maps to existing `role` |
| story_function | What narrative job this character performs | Distinct from role |
| pov_status | POV character / non-POV / alternating | |
| external_want | What the character is trying to achieve | Maps to existing `wants` |
| internal_need | What the character actually needs | Maps to existing `needs` |
| wound_or_ghost | The formative damage that shapes behavior | Maps to existing `wound` |
| fear | What the character is afraid of | |
| motivation | The why behind the want | Distinct from want |
| arc_direction | How the character changes across the story | Maps to existing `arc` |
| relationship_summary | Top relationships in plain text | |
| continuity_critical_traits | Details that must stay consistent | |
| current_status_baseline | Where the character stands at the start of the story | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| lie_or_misconception | What the character wrongly believes | |
| primary_strength | The character's main asset | |
| primary_liability | The character's main vulnerability | |
| age_band_or_life_stage | Functional descriptor, not exact age | |
| occupation_or_social_function | Role in the story's social world | |
| public_mask_vs_private_self | The gap between appearance and reality | |
| core_contradiction | The central tension within the character | |
| key_secrets | What the character conceals | |
| pressure_behavior | How the character acts under stress | |
| voice_notes | Speech patterns, register, verbal tics | |
| dialogue_tendencies | How the character talks | |
| first_appearance | Chapter/scene where they enter the story | |
| plot_relevant_physical_signifiers | Only physical details that matter to continuity or story | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| key_values_or_moral_line | The character's ethical framework | |
| body_language_tells | Physical behavior cues | |
| linked_factions_or_locations | Group or place associations | |
| personal_timeline_capsule | Key backstory dates/events | |
| known_aliases_nicknames_pronouns | Alternate names and identifiers | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| formative_backstory_capsule | Only if it drives present behavior | |
| worldview | The character's operating philosophy | |
| coping_rituals_or_habits | Behavioral patterns under stress | |
| attachment_pattern | How the character forms bonds | |
| symbolic_objects | Objects associated with the character | |
| sensory_associations | Sensory details linked to the character | |
| scene_level_triggers | Situations that provoke strong responses | |
| contradiction_ladder | How the contradiction deepens over time | |
| trust_map | Who this character trusts and why | Object |
| versioned_change_log | Track changes across revisions | |
| sample_dialogue_notes | Abstract voice examples, not reusable lines | |

### Excluded

- Favorite color, favorite food, coffee order, zodiac sign, playlist, pet peeves, dream vacation
- Exact height/weight/hair/eye details unless continuity-critical
- Full childhood chronology unless it drives present behavior
- Personality-test outputs (Myers-Briggs, Enneagram) as required fields
- Wardrobe inventories unless disguise, class signaling, or continuity makes them matter
- "Miscellaneous fun facts" as completion-gating fields

## Relationships and dependencies

- **Depends on:** Premise Statement, Concept Page
- **Informs:** Relationship Profile, Cast Dossier, Scene Card, Scene Brief, Continuity Ledger
- **References:** World Document (via factions/locations)
- **Feeds downstream:** Blueprint, Drafting workflow, Revision Plan

## Template eligibility

**Template eligible now**

The Character Document is a core writer-facing document with a well-defined field set suitable for a comprehensive character creation form.

## Runtime-promotion note

**Strong runtime candidate**

Maps to existing `CharacterProfile` in `models.py`, stored inside `NovelSpec.characters`. Fields already exist in the runtime model.

## Internal mapping note

- Current related repo file(s): `CharacterProfile` in `models.py`, stored inside `NovelSpec.characters`
- Embedded or standalone status: Exists embedded
- Known internal naming: `CharacterProfile`, `character_id`, `name`, `role`, `wants`, `needs`, `wound`, `arc`

## Notes

The Character Document has the largest field set of any item type. The field tiers are designed to prevent the "RPG-sheet anti-pattern" where completionism replaces narrative usefulness. Required fields focus on narrative function; decorative details are excluded or optional.
