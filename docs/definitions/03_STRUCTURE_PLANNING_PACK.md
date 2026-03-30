## Pack 2: Macro Structure + Chapter + Scene Planning Packs

**Purpose:** Shape the arc from project level down to scene level. Three distinct layers: macro structure (whole-book arc), chapter planning (chapter-level execution), and scene planning (atomic scene units).

**Pack type:** Core. Depth varies by mode.

---

### 2.1 Structural Signpost Sheet

**Writer-facing label:** Story Structure (light version)
**Internal repo mapping:** Partially embedded in `StoryArchitecture` inside `NovelSpec`. No standalone schema.
**Scope:** Project-level. The lightest useful macro structure document.

#### Required

| Field | Type | Notes |
|---|---|---|
| opening_condition | string | Where the story begins functionally. |
| catalyst_or_inciting_incident | string | What launches movement. |
| first_major_turn | string | The first irreversible commitment or doorway. |
| midpoint_shift | string | The reorientation or escalation point. |
| darkest_turn | string | The late-story collapse or ordeal. |
| climax_and_resolution | string | How the story cashes out. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| character_change_axis | string | What changes internally. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| timing_targets | object | Page or act placement percentages. Framework-dependent. |

#### Excluded

- Page percentages in the universal base (framework-dependent, optional only)
- Framework-specific beat vocabulary in the base schema

---

### 2.2 Macro Beat Sheet

**Writer-facing label:** Beat Sheet / Story Structure
**Internal repo mapping:** `StoryArchitecture` in `models.py`, stored inside `NovelSpec`. Fields: `beat_model`, `framework_id`, `framework_notes`, `act_summaries`, `midpoint_turn`, `climax_design`, `theme_statement`, `twist_budget`.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| beat_label | string | The ordered name of the beat. |
| story_function | string | What the beat accomplishes causally. |
| turn_description | string | The actual event in this project. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| stakes_shift | string | What has materially changed. |
| plotline_tags | array[string] | Which arc this beat primarily serves. |
| act_assignment | string | Which act this beat falls in. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| timing_target | string | Page or percentage placement. |
| framework_source | string | Whether this row is Save the Cat, Three-Act, Hero's Journey, Story Grid, or custom. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| linked_chapter_ids | array[string] | Which chapters service this beat. |
| value_shift | object | Story Grid-style value change tracking. |

#### Excluded

- Forcing every project to fill every beat vocabulary
- Framework-specific field names in the universal base
- Prose-level instructions inside beat rows

---

### 2.3 Plotline / Subplot Map

**Writer-facing label:** Plotline Map
**Internal repo mapping:** No standalone schema. Partially derivable from chapter/scene linkages.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| plotline_name | string | The arc being tracked. |
| plotline_type | enum | main_plot / subplot / romance / mystery / character_arc / series_arc |
| start_state | string | What is true at the beginning of this arc. |
| end_state | string | What changes across this arc. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| key_turns | array[string] | The major progression points. |
| linked_chapters_or_scenes | array[string] | Where the arc is serviced. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| resolution_type | string | How the arc closes (resolved, open, transferred). |

#### Excluded

- Separate full duplicate summaries for each plotline if those same turns exist in scene cards (prefer linkage over duplication)

---

### 2.4 Chapter Outline

**Writer-facing label:** Chapter Outline
**Internal repo mapping:** `ChapterOutline` in `models.py`; `chapter_outline.schema.json`. Fields: `chapter_id`, `chapter_number`, `title`, `summary`, `pov_character`, `word_count_target`, `key_events`, `emotional_arc`.
**Scope:** Chapter-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| chapter_id | string | Exists in current model. |
| chapter_number | integer | Exists in current model. |
| title | string | Exists in current model. |
| chapter_purpose | string | Why this chapter exists. Maps to existing `summary`. |
| major_events | array[string] | Beginning, middle, end progression. Maps to existing `key_events`. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| pov_character | string | Exists in current model. |
| word_count_target | integer | Exists in current model. |
| chapter_turn_or_cliff | string | What sends the reader onward. |
| emotional_arc | string | Exists in current model. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| linked_scene_ids | array[string] | Child scene references. |
| continuity_dependencies | array[string] | Facts that must already be true for the chapter to work. |
| plotline_tags | array[string] | Which arcs this chapter services. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| beat_plan | array[object] | Internal chapter beat progression. Heavy-planner mode. |
| escalation_steps | array[string] | How tension rises within the chapter. |
| reveal_points | array[string] | Information releases within the chapter. |

#### Excluded

- Prose-level stylistic instructions inside every chapter by default (those belong in Blueprint or Story Controls)

---

### 2.5 Scene Card

**Writer-facing label:** Scene Card
**Internal repo mapping:** No standalone schema. Scene data currently lives inside planning artifacts and chapter packets.
**Scope:** Scene-level. The atomic planning unit.

#### Required

| Field | Type | Notes |
|---|---|---|
| scene_id | string | Stable identifier. |
| scene_title | string | A fast identifier. |
| scene_summary | string | What happens in one or two lines. |
| chapter_link | string | Parent chapter reference. |
| plotline_link | array[string] | Which arc(s) the scene serves. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| pov | string | Viewpoint lens. |
| goal_conflict_outcome | object | The scene's working engine: goal, obstacle, result. |
| location_time | object | Practical continuity anchors. |
| characters_present | array[string] | Participation list. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| tags_or_attributes | array[string] | Custom filters: status, emotion, object, timeline flag. |
| scene_order | integer | Position within chapter. |
| estimated_word_count | integer | Drafting target. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| value_shift | object | Story Grid-style value change tracking. |
| crisis_or_choice | string | The scene's dilemma. |
| opening_state | string | What is true at scene entry. |
| beat_sequence | array[string] | The major mini-turns of the scene. |

#### Excluded

- Full prose notes in every scene card
- Dialogue fragments as required fields
- Every continuity fact (that belongs in the continuity ledger or scene brief)

---

### 2.6 Scene Brief

**Writer-facing label:** Scene Brief
**Internal repo mapping:** No standalone schema. Conceptually maps to the governed execution layer of scene planning.
**Scope:** Scene-level. Drafting-control document for one scene.

#### Required

| Field | Type | Notes |
|---|---|---|
| scene_id | string | Must link to corresponding scene card. |
| opening_state | string | What is true at scene entry. |
| scene_goal | string | What the POV character is trying to achieve. |
| opposition_or_obstacle | string | What resists the goal. |
| beat_sequence | array[string] | The major mini-turns of the scene. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| crisis_or_choice | string | The scene's dilemma. |
| value_shift_or_outcome | string | What changed by the end. |
| continuity_notes | array[string] | Facts affected, ledger flags, downstream consequences. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| prose_target | integer | Expected word count. |
| tone_notes | string | Desired emotional register for this scene. |

#### Excluded

- Scene briefs should not be required for every scene in minimal mode

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)