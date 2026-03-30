# Plotline / Subplot Map

## Definition summary

The Plotline / Subplot Map tracks the major plotlines and their linked turns without duplicating scene summaries. It provides a project-level view of which arcs are running, where they start, where they end, and how they resolve. It bridges the macro beat structure and the chapter/scene-level planning layers.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Structure Planning Pack |
| **Item** | Plotline / Subplot Map |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Needs verification |
| **Priority** | Next |

## Short purpose

Track the major plotlines and their linked turns without duplicating scene summaries.

## Definition boundaries

**What belongs in this item:**
- Named plotlines with type classification
- Start state and end state per plotline
- Key turns (progression points)
- Links to chapters or scenes where the arc is serviced
- Resolution type

**What does not belong in this item:**
- Separate full duplicate summaries for each plotline if those same turns exist in scene cards (prefer linkage over duplication)
- Scene-level execution detail
- Framework-specific beat vocabulary

**How it differs from nearby item types:**
- **Plotline Map vs Macro Beat Sheet:** The Beat Sheet tracks ordered structural beats; the Plotline Map tracks named arc threads across those beats
- **Plotline Map vs Chapter Outline:** The Chapter Outline maps execution at the chapter level; the Plotline Map tracks which arcs each chapter or scene services
- **Plotline Map vs Scene Card:** Scene Cards are atomic planning units; the Plotline Map provides the arc-level view that connects them

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| plotline_name | The arc being tracked | |
| plotline_type | Classification: main_plot / subplot / romance / mystery / character_arc / series_arc | |
| start_state | What is true at the beginning of this arc | |
| end_state | What changes across this arc | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| key_turns | The major progression points of this arc | |
| linked_chapters_or_scenes | Where the arc is serviced | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| resolution_type | How the arc closes (resolved, open, transferred) | |

### Advanced

None defined.

### Excluded

- Separate full duplicate summaries for each plotline if those same turns exist in scene cards (prefer linkage over duplication)

## Relationships and dependencies

- **Depends on:** Macro Beat Sheet, Premise Statement
- **Informs:** Chapter Outline, Scene Card, Continuity Ledger
- **References:** Character Document (for character arcs)
- **Feeds downstream:** Revision Plan (arc-level diagnosis)

## Template eligibility

**Template eligible later**

The Plotline Map is a valid writer-facing document but has lower priority. Template creation should follow core structure documents.

## Runtime-promotion note

**Possible runtime candidate**

No standalone schema exists. Partially derivable from chapter/scene linkages.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Needs verification
- Known internal naming: No standalone schema; partially derivable from chapter/scene linkage fields

## Notes

The Plotline Map is most valuable for multi-arc stories. In single-arc stories, the macro beat sheet may be sufficient. The map should link to chapters and scenes rather than duplicating their content.
