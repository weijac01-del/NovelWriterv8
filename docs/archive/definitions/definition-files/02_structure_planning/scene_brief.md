# Scene Brief

## Definition summary

The Scene Brief holds scene-level execution guidance for drafting-control use. Unlike the Scene Card (which is a planning record), the Scene Brief provides the operational detail a writer or AI drafter needs to execute a specific scene: opening state, scene goal, opposition, beat sequence, crisis, outcome, and continuity notes. Scene Briefs are not mandatory in minimal mode.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Structure Planning Pack |
| **Item** | Scene Brief |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Mixed |
| **Current Repo Status** | Missing |
| **Priority** | Next |

## Short purpose

Hold scene-level execution guidance for drafting-control use.

## Definition boundaries

**What belongs in this item:**
- Link to corresponding Scene Card
- Opening state (what is true at scene entry)
- Scene goal and opposition/obstacle
- Beat sequence (major mini-turns)
- Crisis or choice
- Value shift or outcome
- Continuity notes for this scene

**What does not belong in this item:**
- Full prose drafts
- Dialogue fragments as required content
- Planning-level scene metadata (that belongs in the Scene Card)
- Chapter-level structure (that belongs in the Chapter Outline)

**How it differs from nearby item types:**
- **Scene Brief vs Scene Card:** The Scene Card is the planning record (what this scene is); the Scene Brief is the execution-guidance document (how to draft this scene)
- **Scene Brief vs Chapter Outline:** The Chapter Outline captures chapter-level planning; the Scene Brief provides scene-level drafting control
- **Scene Brief vs Revision Pass Brief:** The Scene Brief guides initial drafting; the Revision Pass Brief guides revision passes

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| scene_id | Link to corresponding Scene Card | Must match a Scene Card scene_id |
| opening_state | What is true at scene entry | |
| scene_goal | What the POV character is trying to achieve | |
| opposition_or_obstacle | What resists the goal | |
| beat_sequence | The major mini-turns of the scene | Array of strings |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| crisis_or_choice | The scene's dilemma | |
| value_shift_or_outcome | What changed by the end of the scene | |
| continuity_notes | Facts affected, ledger flags, downstream consequences | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| prose_target | Expected word count for this scene | |
| tone_notes | Desired emotional register for this scene | |

### Advanced

None defined.

### Excluded

- Scene Briefs should not be required for every scene in minimal mode

## Relationships and dependencies

- **Depends on:** Scene Card, Chapter Outline
- **Informs:** Draft Manuscript
- **References:** Continuity Ledger, Character Document
- **Feeds downstream:** Drafting workflow, Continuity Ledger updates

## Template eligibility

**Template eligible later**

The Scene Brief is a valid document type but has lower priority. It is not present in current repo implementation and is not mandatory in minimal mode.

## Runtime-promotion note

**Possible runtime candidate**

No standalone schema exists. Conceptually maps to the governed execution layer of scene planning.

## Internal mapping note

- Current related repo file(s): Missing
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema; conceptual mapping only

## Notes

Scene Briefs are an execution-layer document. They should not be mandatory in Discovery mode or minimal planning workflows. The distinction between planning (Scene Card) and execution guidance (Scene Brief) is important for workflow flexibility.
