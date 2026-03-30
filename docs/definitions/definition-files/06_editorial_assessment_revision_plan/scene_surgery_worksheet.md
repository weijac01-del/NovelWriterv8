# Scene Surgery Worksheet

## Definition summary

The Scene Surgery Worksheet holds scoped scene-repair planning for structurally broken scenes. It captures the scene reference, diagnosis (what is wrong), intended fix, post-repair goal, continuity implications, and alternative approaches. It is a per-scene repair document used when a scene needs targeted surgical revision.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Editorial Assessment + Revision Plan Pack |
| **Item** | Scene Surgery Worksheet |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Mixed |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold scoped scene-repair planning for structurally broken scenes.

## Definition boundaries

**What belongs in this item:**
- Scene reference (which scene needs surgery)
- Diagnosis (what is wrong)
- Intended fix (what the rewrite should accomplish)
- Post-repair goal
- Continuity implications
- Alternative approaches considered

**What does not belong in this item:**
- Prose drafts inside the worksheet (it is a planning document, not a drafting surface)
- Full revision strategy (that belongs in the Revision Plan)
- Scene-level execution guidance for normal drafting (that belongs in the Scene Brief)

**How it differs from nearby item types:**
- **Scene Surgery Worksheet vs Scene Brief:** The Scene Brief provides execution guidance for normal drafting; the Scene Surgery Worksheet plans repair for a broken scene
- **Scene Surgery Worksheet vs Revision Plan:** The Revision Plan covers the full project revision strategy; the Scene Surgery Worksheet focuses on a single scene
- **Scene Surgery Worksheet vs Revision Pass Brief:** The Revision Pass Brief scopes a full revision pass; the Scene Surgery Worksheet targets one specific scene

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| scene_ref | Which scene needs surgery | |
| diagnosis | What is wrong (missing conflict, wrong POV, redundant, unclear stakes) | |
| intended_fix | What the rewrite should accomplish | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| goal_after_fix | What the scene should achieve post-repair | |
| continuity_implications | What downstream facts change as a result of this repair | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| alternative_approaches | Other possible fixes considered | |

### Advanced

None defined.

### Excluded

- Prose drafts inside the worksheet (it is a planning document, not a drafting surface)

## Relationships and dependencies

- **Depends on:** Revision Plan, Editorial Assessment, Scene Card
- **Informs:** Draft Manuscript (revised scene), Continuity Ledger updates
- **Feeds downstream:** Specific scene revision

## Template eligibility

**Template eligible later**

The Scene Surgery Worksheet is a valid repair-planning document but has lower priority and no current runtime counterpart.

## Runtime-promotion note

**Needs verification**

No standalone schema exists. Conceptually related to `RevisionTaskArtifact` in chapter packets.

## Internal mapping note

- Current related repo file(s): Conceptually related to `RevisionTaskArtifact` in chapter packets
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Scene Surgery Worksheet is an operational repair tool. It is not needed for every scene or every project — only when a specific scene is structurally broken and needs targeted planning before rewriting.
