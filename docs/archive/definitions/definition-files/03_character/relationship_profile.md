# Relationship Profile

## Definition summary

The Relationship Profile holds the durable profile for a key character relationship — the dynamic between two or more characters, including the public face, hidden tension, constraints, evolution direction, and power balance. It is a child document of the Character Pack, linked to Character Documents by character IDs.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Character Pack |
| **Item** | Relationship Profile |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Hold the durable profile for a key character relationship.

## Definition boundaries

**What belongs in this item:**
- Relationship identity and linked characters
- Label and dynamic
- Public face and hidden tension
- Constraints, evolution direction, power balance
- Key scenes and linked plotlines

**What does not belong in this item:**
- Relationship "compatibility scores"
- Romance-novel-specific heat ratings as universal fields
- Full character profiles duplicated here

**How it differs from nearby item types:**
- **Relationship Profile vs Character Document:** The Character Document is the full individual profile; the Relationship Profile captures the dynamic between characters
- **Relationship Profile vs Cast Dossier:** The Cast Dossier is an indexed overview of all characters; the Relationship Profile focuses on a specific relationship pair or group

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| relationship_id | Stable relationship identifier | Exists in current model |
| character_ids | Linked character references | Exists in current model; array |
| label | Short descriptor of the relationship | Exists in current model |
| dynamic | How the characters interact | Exists in current model |
| public_face | What others see about this relationship | Exists in current model |
| hidden_tension | What is concealed within the relationship | Exists in current model |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| constraints | Rules for how the relationship must behave | Exists in current model |
| evolution_direction | Where this relationship is heading | |
| power_balance | Who holds leverage and why | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| key_scenes | Scenes where the relationship is most active | |
| linked_plotline | Which arc this relationship primarily services | |

### Advanced

None defined.

### Excluded

- Relationship "compatibility scores"
- Romance-novel-specific heat ratings as universal fields

## Relationships and dependencies

- **Depends on:** Character Document (for character_ids)
- **Informs:** Scene Card, Scene Brief, Continuity Ledger, Cast Dossier
- **Feeds downstream:** Drafting workflow, Revision Plan (relationship-arc diagnosis)

## Template eligibility

**Template eligible now**

The Relationship Profile has a compact, well-defined field set suitable for a fillable form.

## Runtime-promotion note

**Strong runtime candidate**

Maps to existing `RelationshipProfile` in `models.py`, stored inside `NovelSpec.relationships`. Fields already exist.

## Internal mapping note

- Current related repo file(s): `RelationshipProfile` in `models.py`, stored inside `NovelSpec.relationships`
- Embedded or standalone status: Exists embedded
- Known internal naming: `RelationshipProfile`, `relationship_id`, `character_ids`, `label`, `dynamic`, `public_face`, `hidden_tension`, `constraints`

## Notes

The Relationship Profile is intentionally focused on narrative dynamics rather than relationship scoring or genre-specific metrics. Genre-specific extensions (romance heat levels, etc.) would belong in overlay configurations, not in the universal relationship definition.
