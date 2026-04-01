# Scene Card

## Definition summary

The Scene Card is the atomic planning unit in the Structure Planning Pack. It holds scene-level planning — title, summary, chapter linkage, plotline linkage, POV, goal/conflict/outcome, location/time, and characters present — for each scene in the project. Scene Cards connect chapters to beats and provide the foundation for scene-level drafting and continuity tracking.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Structure Planning Pack |
| **Item** | Scene Card |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Next |

## Short purpose

Hold scene-level planning units linked to chapters and plotlines.

## Definition boundaries

**What belongs in this item:**
- Scene identity (ID, title)
- Scene summary
- Chapter link and plotline links
- POV, goal/conflict/outcome
- Location/time and characters present
- Tags, ordering, estimated word count

**What does not belong in this item:**
- Full prose notes in every scene card
- Dialogue fragments as required fields
- Every continuity fact (that belongs in the Continuity Ledger or Scene Brief)
- Drafting-control execution guidance (that belongs in Scene Briefs)

**How it differs from nearby item types:**
- **Scene Card vs Chapter Outline:** The Chapter Outline is the parent container; Scene Cards are atomic child units within a chapter
- **Scene Card vs Scene Brief:** The Scene Card is the planning record; the Scene Brief is the execution-guidance document for drafting control
- **Scene Card vs Macro Beat Sheet:** The Beat Sheet tracks macro-level story beats; Scene Cards track atomic scene-level planning units

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| scene_id | Stable scene identifier | |
| scene_title | A fast identifier for the scene | |
| scene_summary | What happens in one or two lines | |
| chapter_link | Parent chapter reference | |
| plotline_link | Which arc(s) the scene serves | Array of strings |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| pov | Viewpoint lens for this scene | |
| goal_conflict_outcome | The scene's working engine: goal, obstacle, result | Object |
| location_time | Practical continuity anchors | Object |
| characters_present | Participation list for this scene | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| tags_or_attributes | Custom filters: status, emotion, object, timeline flag | |
| scene_order | Position within chapter | |
| estimated_word_count | Drafting target for this scene | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| value_shift | Story Grid-style value change tracking | |
| crisis_or_choice | The scene's dilemma | |
| opening_state | What is true at scene entry | |
| beat_sequence | The major mini-turns of the scene | |

### Excluded

- Full prose notes in every scene card
- Dialogue fragments as required fields
- Every continuity fact (that belongs in the Continuity Ledger or Scene Brief)

## Relationships and dependencies

- **Depends on:** Chapter Outline, Plotline / Subplot Map
- **Informs:** Scene Brief, Draft Manuscript, Continuity Ledger
- **References:** Character Document (via characters present), World Document (via location)
- **Feeds downstream:** Drafting workflow, Continuity Ledger updates

## Template eligibility

**Template eligible now**

The Scene Card is a core planning document with a clear per-scene field structure suitable for a fillable form.

## Runtime-promotion note

**Possible runtime candidate**

No standalone schema exists. Scene data currently lives inside planning artifacts and chapter packets. Standalone promotion is plausible.

## Internal mapping note

- Current related repo file(s): Scene data lives inside planning artifacts and chapter packets
- Embedded or standalone status: Partial
- Known internal naming: No standalone schema; scene-related fields exist in chapter packet structures

## Notes

Scene Cards are most valuable in Heavy Outliner mode. In Discovery or minimal modes, they may be optional. The definition preserves the distinction between the planning record (Scene Card) and the execution-guidance document (Scene Brief).
