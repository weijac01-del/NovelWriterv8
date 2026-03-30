# Reverse Outline

## Definition summary

The Reverse Outline holds the post-draft structural record of what the manuscript actually does — chapter by chapter or scene by scene — capturing what happened, what narrative function each unit serves, and how the actual structure compares to the planned structure. It is a diagnostic tool that informs the Editorial Assessment and Revision Plan.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Editorial Assessment + Revision Plan Pack |
| **Item** | Reverse Outline |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Missing |
| **Priority** | Next |

## Short purpose

Hold the post-draft structural record of what the manuscript actually does.

## Definition boundaries

**What belongs in this item:**
- Per-chapter or per-scene entries with summary and narrative function
- Draft version reference
- POV per entry, tension level, thread tags
- Location, word count per entry
- Color coding scheme

**What does not belong in this item:**
- Full prose content duplicated from the manuscript
- Revision instructions embedded in the reverse outline (those belong in the Revision Plan)
- Pre-draft planning (that belongs in the Chapter Outline)

**How it differs from nearby item types:**
- **Reverse Outline vs Chapter Outline:** The Chapter Outline is pre-draft planning (what should happen); the Reverse Outline is post-draft analysis (what actually happened)
- **Reverse Outline vs Editorial Assessment:** The Reverse Outline records what the manuscript does; the Editorial Assessment evaluates how well it works
- **Reverse Outline vs Revision Plan:** The Reverse Outline is diagnostic; the Revision Plan is prescriptive

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| entries | Per-unit structural entries | Each: chapter_or_scene_ref, summary, narrative_function, notes |
| draft_version | Which draft this outlines | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| pov_per_entry | Whose lens governs each unit | |
| tension_level | Per-entry tension or stakes level | |
| thread_tags | Which plotlines each entry services | |
| location | Where each unit takes place | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| color_coding_scheme | Thread-based or function-based color assignments | |
| word_count_per_entry | Word count for each unit | |

### Advanced

None defined.

### Excluded

- Full prose content duplicated from the manuscript
- Revision instructions embedded in the reverse outline (those belong in the Revision Plan)

## Relationships and dependencies

- **Depends on:** Draft Manuscript
- **Informs:** Editorial Assessment, Revision Plan
- **References:** Chapter Outline (for plan-vs-actual comparison)
- **Feeds downstream:** Revision workflow

## Template eligibility

**Template eligible later**

The Reverse Outline is a valid writer-facing document but is typically generated post-draft. Template priority follows core editorial documents.

## Runtime-promotion note

**Possible runtime candidate**

Referenced in the Canonical Document Taxonomy as a first-class document. No standalone schema exists yet.

## Internal mapping note

- Current related repo file(s): Referenced in Canonical Document Taxonomy
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Reverse Outline is a key revision tool. It allows writers to see what the manuscript actually does versus what they intended, making structural gaps and pacing issues visible before detailed revision work begins.
