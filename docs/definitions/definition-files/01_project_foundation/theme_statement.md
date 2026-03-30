# Theme Statement / Controlling Idea

## Definition summary

The Theme Statement records the core thematic spine of the project — the underlying human question the story explores and the controlling idea that emerges from the narrative. It sits in the project foundation layer and informs planning, character arc direction, and revision focus throughout the project lifecycle.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Project Foundation Pack |
| **Item** | Theme Statement / Controlling Idea |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Record the core thematic spine that informs planning and revision.

## Definition boundaries

**What belongs in this item:**
- The underlying human question the story explores
- The controlling idea statement (the story's takeaway)
- The counterforce or opposing truth
- Evidence of theme in story

**What does not belong in this item:**
- Literary-analysis paragraphs
- Moral lecture text
- Multi-page thematic essays
- Plot structure detail (that belongs in Structure Planning)

**How it differs from nearby item types:**
- **Theme Statement vs Premise:** The Premise defines the story engine (who, what, stakes); the Theme Statement defines what the story means
- **Theme Statement vs Concept Page:** The Theme Statement is a focused thematic record; the Concept Page is the broader decision-ready project document
- **Theme Statement vs Macro Beat Sheet:** The Theme Statement captures thematic intent; the Macro Beat Sheet captures structural execution

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| theme_question | The underlying human question the story explores | |
| controlling_idea_statement | The story's takeaway in one sentence | Maps to existing `StoryArchitecture.theme_statement` |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| counterforce_or_opposing_truth | The pressure or false belief the story contests | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| evidence_in_story | Where the theme is embodied in plot and character change | |

### Advanced

None defined.

### Excluded

- Literary-analysis paragraphs
- Moral lecture text
- Multi-page thematic essays

## Relationships and dependencies

- **Depends on:** Premise Statement, Concept Page
- **Informs:** Macro Beat Sheet, Character Document (arc direction), Editorial Assessment, Revision Plan
- **Feeds downstream:** Blueprint, Structure Planning

## Template eligibility

**Template eligible now**

The Theme Statement has a compact field set suitable for a simple fillable form.

## Runtime-promotion note

**Possible runtime candidate**

Currently stored as `story_architecture.theme_statement` inside `NovelSpec`. Standalone promotion is plausible but not yet implemented.

## Internal mapping note

- Current related repo file(s): Stored as `story_architecture.theme_statement` inside `NovelSpec`
- Embedded or standalone status: Exists embedded
- Known internal naming: `StoryArchitecture.theme_statement`; no standalone schema

## Notes

The Theme Statement is small but structurally important. Writers often struggle to articulate theme early; the field structure is intentionally minimal to avoid forcing premature literary analysis.
