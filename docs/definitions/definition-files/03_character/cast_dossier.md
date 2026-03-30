# Cast Dossier

## Definition summary

The Cast Dossier provides an indexed cast-level view across all character documents in the project. It is an index document, not a container — it should not duplicate full character profiles but instead provide a compact per-character summary with role, story function, POV status, and a one-line description for quick reference.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Character Pack |
| **Item** | Cast Dossier |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Next |

## Short purpose

Provide an indexed cast-level view across character documents.

## Definition boundaries

**What belongs in this item:**
- Per-character summary entries (ID, name, role, story function, POV status, one-line summary)
- Cast size commentary
- Grouping mode (by role, faction, POV, appearance order)

**What does not belong in this item:**
- Full character profiles duplicated here (this is an index, not a container)
- Detailed character backstory
- Relationship dynamics (those belong in Relationship Profiles)

**How it differs from nearby item types:**
- **Cast Dossier vs Character Document:** The Character Document is the detailed individual profile; the Cast Dossier is the compact project-level index
- **Cast Dossier vs Relationship Profile:** The Cast Dossier indexes characters; the Relationship Profile captures dynamics between characters

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| character_entries | Per-character index entries | Each: character_id, name, role, story_function, pov_status, one-line summary |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| cast_size_note | Commentary on whether the cast is appropriate for the story scope | |
| grouping | How characters are organized in the dossier | by_role / by_faction / by_pov / by_appearance_order |

### Optional

None defined.

### Advanced

None defined.

### Excluded

- Full character profiles duplicated here (this is an index, not a container)

## Relationships and dependencies

- **Depends on:** Character Document, Relationship Profile
- **Informs:** Editorial Assessment (cast-level diagnosis), Revision Plan
- **Feeds downstream:** Planning and review workflows

## Template eligibility

**Template eligible later**

The Cast Dossier is a valid writer-facing document but is derivable from existing character data. Template priority is lower than core character documents.

## Runtime-promotion note

**Possible runtime candidate**

Derivable from the array of `CharacterProfile` objects in `NovelSpec.characters`. No standalone schema exists.

## Internal mapping note

- Current related repo file(s): Derivable from `NovelSpec.characters`
- Embedded or standalone status: Partial (no standalone form)
- Known internal naming: No standalone schema

## Notes

The Cast Dossier is most useful as a generated or assembled view rather than a manually maintained document. Template creation should consider whether this is better served as a computed view or a stored document.
