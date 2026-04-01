# Macro Beat Sheet

## Definition summary

The Macro Beat Sheet holds the ordered macro beat structure for the project — the full sequence of story beats with their causal functions, turn descriptions, and arc assignments. It is the primary structural planning document and supports framework overlays (Save the Cat, Hero's Journey, Story Grid, Three-Act, Snowflake, custom) through an extensible framework model.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Structure Planning Pack |
| **Item** | Macro Beat Sheet |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Hold the ordered macro beat structure for the project.

## Definition boundaries

**What belongs in this item:**
- Ordered beat labels with story functions
- Turn descriptions (what happens at each beat)
- Stakes shifts
- Plotline tags and act assignments
- Timing targets and framework source references

**What does not belong in this item:**
- Forcing every project to fill every beat vocabulary
- Framework-specific field names in the universal base
- Prose-level instructions inside beat rows
- Scene-level or chapter-level execution detail

**How it differs from nearby item types:**
- **Macro Beat Sheet vs Structural Signpost Sheet:** The Signpost Sheet captures six essential turning points; the Macro Beat Sheet is the full ordered structural breakdown
- **Macro Beat Sheet vs Chapter Outline:** The Beat Sheet is project-level macro structure; the Chapter Outline maps execution at the chapter level
- **Macro Beat Sheet vs Scene Card:** The Beat Sheet tracks macro story beats; Scene Cards track atomic scene-level planning units
- **Macro Beat Sheet vs Framework Overlay:** The Beat Sheet is the universal structural document; Framework Overlays add framework-specific vocabulary on top of it

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| beat_label | The ordered name of the beat | |
| story_function | What the beat accomplishes causally | |
| turn_description | The actual event in this project | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| stakes_shift | What has materially changed at this beat | |
| plotline_tags | Which arc this beat primarily serves | |
| act_assignment | Which act this beat falls in | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| timing_target | Page or percentage placement | |
| framework_source | Which framework this beat comes from (Save the Cat, Three-Act, Hero's Journey, Story Grid, custom) | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| linked_chapter_ids | Which chapters service this beat | |
| value_shift | Story Grid-style value change tracking | |

### Excluded

- Forcing every project to fill every beat vocabulary
- Framework-specific field names in the universal base
- Prose-level instructions inside beat rows

## Relationships and dependencies

- **Depends on:** Premise Statement, Structural Signpost Sheet, Theme Statement
- **Informs:** Chapter Outline, Scene Card, Plotline / Subplot Map
- **Receives overlay from:** Framework Overlay Configuration
- **Feeds downstream:** Blueprint, drafting workflow

## Template eligibility

**Template eligible now**

The Macro Beat Sheet is a core structural planning document with clear per-beat field structure suitable for a fillable form.

## Runtime-promotion note

**Strong runtime candidate**

Maps to existing `StoryArchitecture` in `models.py` stored inside `NovelSpec`, with fields for `beat_model`, `framework_id`, `framework_notes`, `act_summaries`, `midpoint_turn`, `climax_design`, `theme_statement`, `twist_budget`.

## Internal mapping note

- Current related repo file(s): `StoryArchitecture` in `models.py`, stored inside `NovelSpec`
- Embedded or standalone status: Exists embedded
- Known internal naming: `StoryArchitecture`, `beat_model`, `framework_id`

## Notes

The Macro Beat Sheet is the primary touchpoint for Framework Overlays. The universal base provides a framework-neutral beat structure; overlays add framework-specific vocabulary and validation without replacing the base.
