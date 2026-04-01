# Structural Signpost Sheet

## Definition summary

The Structural Signpost Sheet captures the lightest useful macro structure for a project — the six essential story turning points that define the arc from opening to resolution. It is the minimal structural document in the Structure Planning Pack, suitable for discovery-oriented writers or early planning before a full beat sheet is warranted.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Structure Planning Pack |
| **Item** | Structural Signpost Sheet |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Now |

## Short purpose

Capture the lightest useful macro structure for the project.

## Definition boundaries

**What belongs in this item:**
- Opening condition
- Catalyst or inciting incident
- First major turn
- Midpoint shift
- Darkest turn
- Climax and resolution
- Character change axis

**What does not belong in this item:**
- Page percentages in the universal base (framework-dependent)
- Framework-specific beat vocabulary
- Chapter-level or scene-level detail

**How it differs from nearby item types:**
- **Structural Signpost Sheet vs Macro Beat Sheet:** The Signpost Sheet captures six essential turning points; the Macro Beat Sheet is an ordered, detailed structural breakdown with per-beat fields
- **Structural Signpost Sheet vs Chapter Outline:** The Signpost Sheet is project-level macro structure; the Chapter Outline is chapter-level execution planning
- **Structural Signpost Sheet vs One-Page Summary:** The One-Page Summary is a narrative prose summary; the Signpost Sheet is a structural skeleton

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| opening_condition | Where the story begins functionally | |
| catalyst_or_inciting_incident | What launches movement | |
| first_major_turn | The first irreversible commitment or doorway | |
| midpoint_shift | The reorientation or escalation point | |
| darkest_turn | The late-story collapse or ordeal | |
| climax_and_resolution | How the story cashes out | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| character_change_axis | What changes internally across the arc | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| timing_targets | Page or act placement percentages | Framework-dependent; optional only |

### Advanced

None defined.

### Excluded

- Page percentages in the universal base (framework-dependent, optional only)
- Framework-specific beat vocabulary in the base schema

## Relationships and dependencies

- **Depends on:** Premise Statement, Theme Statement
- **Informs:** Macro Beat Sheet, Chapter Outline
- **References:** Concept Page
- **Feeds downstream:** Blueprint structure sections

## Template eligibility

**Template eligible now**

The Structural Signpost Sheet has a compact, focused field set suitable for a minimal structural planning form.

## Runtime-promotion note

**Possible runtime candidate**

Currently partially embedded in `StoryArchitecture` inside `NovelSpec`. Standalone promotion is plausible but not yet implemented.

## Internal mapping note

- Current related repo file(s): Partially embedded in `StoryArchitecture` inside `NovelSpec`
- Embedded or standalone status: Partial
- Known internal naming: Related to `StoryArchitecture` fields; no standalone schema

## Notes

The Structural Signpost Sheet is intentionally minimal. It provides the lightest useful macro structure for writers who do not want a full beat sheet, particularly in Discovery mode.
