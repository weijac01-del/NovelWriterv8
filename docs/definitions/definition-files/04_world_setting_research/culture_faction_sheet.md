# Culture / Faction Sheet

## Definition summary

The Culture / Faction Sheet holds a durable culture or faction reference where the project needs it — the group's identity, type, norms, values, role in the story, power position, and key members. It is a per-group document for stories that require structured tracking of social, political, or cultural groups beyond what the World Document provides.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | World / Setting / Research Pack |
| **Item** | Culture / Faction Sheet |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Mixed |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold durable culture or faction reference where the project needs it.

## Definition boundaries

**What belongs in this item:**
- Group identity, name, type classification
- Norms and values
- Role in story
- Power position, internal tensions
- Relationship to protagonist
- Key members, customs, taboos
- Language or register notes

**What does not belong in this item:**
- Encyclopedic cultural backstory unrelated to the story
- Real-world ethnic or cultural templates used as a shortcut
- Character profiles (those belong in Character Documents)

**How it differs from nearby item types:**
- **Culture / Faction Sheet vs World Document:** The World Document captures overall world context; the Culture / Faction Sheet is a per-group detailed reference
- **Culture / Faction Sheet vs Character Document:** The Character Document profiles individuals; the Culture / Faction Sheet profiles groups
- **Culture / Faction Sheet vs Series Bible:** The Culture / Faction Sheet is single-book scope; cross-book group canon belongs in the Series Bible

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| group_id | Stable group identifier | |
| group_name | Name of the culture or faction | |
| group_type | Classification: culture / faction / institution / family / species | |
| norms_and_values | What the group believes and enforces | |
| role_in_story | What narrative function this group serves | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| power_position | Where they sit in the story's power structure | |
| internal_tensions | Conflicts within the group | |
| relationship_to_protagonist | How this group relates to the protagonist | |
| key_members | Character references for notable members | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| customs_or_rituals | Group-specific practices | |
| taboos | Group-specific prohibitions | |
| language_or_register_notes | How group members speak | |

### Advanced

None defined.

### Excluded

- Encyclopedic cultural backstory unrelated to the story
- Real-world ethnic or cultural templates used as a shortcut

## Relationships and dependencies

- **Depends on:** World Document
- **Informs:** Character Document (via faction linkages), Scene Card, Continuity Ledger
- **Feeds downstream:** Drafting workflow

## Template eligibility

**Template eligible later**

The Culture / Faction Sheet is a valid document type but has lower priority and is not needed for all projects.

## Runtime-promotion note

**Needs verification**

No standalone schema exists. Partially covered by world rules and setting fields.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema; partially covered by world rules and setting

## Notes

The Culture / Faction Sheet is most valuable for speculative fiction, historical fiction, and multi-faction political stories. For contemporary fiction with minimal group dynamics, the World Document may be sufficient.
