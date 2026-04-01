# Location Sheet

## Definition summary

The Location Sheet holds a durable location reference for planning, drafting, and continuity. It captures the location name, narrative function, sensory anchor, access rules, associated characters, and state changes. It is a per-location child document distinct from the broader World Document.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | World / Setting / Research Pack |
| **Item** | Location Sheet |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Next |

## Short purpose

Hold a durable location reference for planning, drafting, and continuity.

## Definition boundaries

**What belongs in this item:**
- Location identity and name
- Function in story (narrative job)
- Sensory anchor (dominant sensory impression)
- Access rules, associated characters, first appearance
- State changes (damage, transformation over time)
- Concealment notes

**What does not belong in this item:**
- Floorplan pixel coordinates
- Exact dimensions unless plot-critical
- Atmospheric lore without functional narrative purpose

**How it differs from nearby item types:**
- **Location Sheet vs World Document:** The World Document captures the overall world context; the Location Sheet is a per-location detailed reference
- **Location Sheet vs Continuity Ledger:** The Location Sheet describes the location; the Continuity Ledger tracks what has happened there

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| location_id | Stable location identifier | |
| location_name | Name of the location | |
| function_in_story | What narrative job this location performs | |
| sensory_anchor | Dominant sensory impression | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| access_rules | Who can enter, when, how | |
| associated_characters | Who is usually here | |
| first_appearance | Chapter/scene where the location first appears | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| state_changes | Damage, destruction, transformation over time | Array of objects |
| concealment_notes | Hidden areas, secret routes | |

### Advanced

None defined.

### Excluded

- Floorplan pixel coordinates
- Exact dimensions unless plot-critical

## Relationships and dependencies

- **Depends on:** World Document
- **Informs:** Scene Card (via location), Continuity Ledger, Character Document (via linked locations)
- **Feeds downstream:** Drafting workflow

## Template eligibility

**Template eligible later**

The Location Sheet is a valid writer-facing document but has lower priority than the core World Document.

## Runtime-promotion note

**Possible runtime candidate**

Location data is currently a flat string array in `SettingPlan.locations`. Standalone promotion to a structured per-location document is plausible.

## Internal mapping note

- Current related repo file(s): Location data in `SettingPlan.locations` as flat string array
- Embedded or standalone status: Partial
- Known internal naming: `SettingPlan.locations`; no standalone schema

## Notes

The Location Sheet is most valuable for stories with strong location-based narrative (mystery, thriller, fantasy settings, multi-location stories). For stories with few significant locations, the World Document locations array may be sufficient.
