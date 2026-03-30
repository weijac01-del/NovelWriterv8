# Chapter Outline

## Definition summary

The Chapter Outline holds chapter-level planning for downstream drafting — the purpose, major events, POV character, emotional arc, and execution guidance for each chapter. It is one of the most clearly implemented document types in the current repo and serves as the primary bridge between macro structure planning and scene-level or draft-level execution.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Structure Planning Pack |
| **Item** | Chapter Outline |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists standalone |
| **Priority** | Now |

## Short purpose

Hold chapter-level planning for downstream drafting.

## Definition boundaries

**What belongs in this item:**
- Chapter identity (ID, number, title)
- Chapter purpose and major events
- POV character and emotional arc
- Word count target
- Chapter turn or cliffhanger
- Links to child scenes, continuity dependencies, plotline tags

**What does not belong in this item:**
- Prose-level stylistic instructions inside every chapter by default (those belong in Blueprint or Story Controls)
- Scene-level execution detail (that belongs in Scene Cards or Scene Briefs)
- Full beat-by-beat prose guidance (that belongs in Scene Briefs)

**How it differs from nearby item types:**
- **Chapter Outline vs Macro Beat Sheet:** The Beat Sheet maps project-level macro structure; the Chapter Outline maps execution at the chapter level
- **Chapter Outline vs Scene Card:** The Chapter Outline is the parent container; Scene Cards are atomic child units within a chapter
- **Chapter Outline vs Scene Brief:** The Chapter Outline captures chapter-level planning; the Scene Brief captures scene-level execution guidance for drafting control

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| chapter_id | Stable chapter identifier | Exists in current model |
| chapter_number | Ordered chapter position | Exists in current model |
| title | Chapter title | Exists in current model |
| chapter_purpose | Why this chapter exists | Maps to existing `summary` |
| major_events | Beginning, middle, end progression | Maps to existing `key_events` |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| pov_character | Viewpoint character for this chapter | Exists in current model |
| word_count_target | Drafting word count target | Exists in current model |
| chapter_turn_or_cliff | What sends the reader onward | |
| emotional_arc | Emotional trajectory of the chapter | Exists in current model |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| linked_scene_ids | Child scene references | |
| continuity_dependencies | Facts that must already be true for the chapter to work | |
| plotline_tags | Which arcs this chapter services | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| beat_plan | Internal chapter beat progression | Heavy-planner mode |
| escalation_steps | How tension rises within the chapter | |
| reveal_points | Information releases within the chapter | |

### Excluded

- Prose-level stylistic instructions inside every chapter by default (those belong in Blueprint or Story Controls)

## Relationships and dependencies

- **Depends on:** Macro Beat Sheet, Plotline / Subplot Map
- **Informs:** Scene Card, Scene Brief, Draft Manuscript
- **References:** Character Document (via POV), Continuity Ledger
- **Feeds downstream:** Drafting workflow, Continuity Ledger updates

## Template eligibility

**Template eligible now**

The Chapter Outline is a core writer-facing planning document with a well-defined field set and strong runtime backing.

## Runtime-promotion note

**Strong runtime candidate**

Maps directly to existing `ChapterOutline` in `models.py` and `chapter_outline.schema.json`. Already a first-class runtime document.

## Internal mapping note

- Current related repo file(s): `ChapterOutline` in `models.py`; `chapter_outline.schema.json`
- Embedded or standalone status: Exists standalone
- Known internal naming: `ChapterOutline`, `chapter_outline`

## Notes

The Chapter Outline is one of the most clearly implemented items in the current repo. Its definition-file role is to formalize the field tiers and establish boundary clarity against Scene Cards, Scene Briefs, and the Macro Beat Sheet.
