# Synopsis

## Definition summary

The Synopsis holds the full-arc submission synopsis with the ending revealed. It is a publishing-path document that provides 1-2 pages of complete arc coverage for agent/editor submission. A synopsis that does not reveal the ending is a blurb, not a synopsis.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Publishing / Submission Pack |
| **Item** | Synopsis |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold the full-arc submission synopsis with ending revealed.

## Definition boundaries

**What belongs in this item:**
- Full synopsis text (1-2 pages)
- Length version (one-page or two-page)
- Protagonist name and central conflict
- Major plot beats with act structure
- Ending revealed (must be true)
- Genre, word count, main character labels

**What does not belong in this item:**
- Cliffhanger blurbs
- Back-cover tone
- "Spoiler-free" logic (the synopsis must reveal the ending)
- Detailed scene-level breakdowns

**How it differs from nearby item types:**
- **Synopsis vs One-Page Summary:** The One-Page Summary is an internal planning document; the Synopsis is a submission-ready publishing document with specific format requirements
- **Synopsis vs Back Cover Blurb:** The Synopsis reveals the ending; the Blurb is a hook that does not reveal the ending
- **Synopsis vs Query Letter:** The Synopsis is a standalone full-arc document; the Query Letter is a pitch letter that references but does not contain the full synopsis

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| synopsis_text | Full arc synopsis (1-2 pages) | |
| length_version | One-page or two-page version | one_page / two_page |
| protagonist_name | Name of the protagonist | |
| central_conflict | The central story conflict | |
| major_plot_beats | Act-level or beat-level plot progression | |
| ending_revealed | Whether the ending is revealed | Must be true for a real synopsis |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| main_character_labels | Principal cast labels | Keep attention on principal cast only |
| genre | Genre classification | |
| word_count | Synopsis word count | |

### Optional

None defined.

### Advanced

None defined.

### Excluded

- Cliffhanger blurbs
- Back-cover tone
- "Spoiler-free" logic (the synopsis must reveal the ending)

## Relationships and dependencies

- **Depends on:** One-Page Summary, Premise Statement, Macro Beat Sheet
- **Informs:** Query Letter
- **References:** Character Document (for protagonist name)
- **Feeds downstream:** Agent/editor submission workflow

## Template eligibility

**Template eligible later**

The Synopsis is a valid writer-facing document but is optional until the publishing path is active.

## Runtime-promotion note

**Needs verification**

No standalone schema exists.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Synopsis is one of the most misunderstood publishing documents. The definition explicitly requires `ending_revealed = true` because a synopsis that withholds the ending is not a synopsis — it is a blurb or a pitch, which serve different purposes.
