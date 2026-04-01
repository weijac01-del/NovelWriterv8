# Beta Feedback Memo

## Definition summary

The Beta Feedback Memo holds beta-reader or critique feedback in durable document form. It captures the feedback source, structured feedback items (with category, severity, note, and recommendation), reader type, genre familiarity, and pattern frequency across multiple readers. It is distinct from the Editorial Assessment, which is a formal diagnostic document.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Editorial Assessment + Revision Plan Pack |
| **Item** | Beta Feedback Memo |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists standalone |
| **Priority** | Next |

## Short purpose

Hold beta-reader or critique feedback in durable document form.

## Definition boundaries

**What belongs in this item:**
- Feedback source
- Structured feedback items with category, severity, note, recommendation
- Reader type and genre familiarity
- Pattern frequency across readers
- Conflicting feedback notes

**What does not belong in this item:**
- Editorial assessment content (that belongs in the Editorial Assessment)
- Revision instructions (those belong in the Revision Plan)
- Mandatory numeric scoring from beta readers

**How it differs from nearby item types:**
- **Beta Feedback Memo vs Editorial Assessment:** The Beta Feedback Memo captures raw reader feedback; the Editorial Assessment is a structured diagnostic document
- **Beta Feedback Memo vs Revision Plan:** The Beta Feedback Memo records feedback; the Revision Plan translates assessment into action

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| feedback_source | Who provided the feedback | Exists in current model |
| feedback_items | Structured feedback entries | Each: category, severity, note, recommendation. Exists in current model |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| reader_type | Classification of the reader | beta_reader / critique_partner / sensitivity_reader / writing_group |
| reader_genre_familiarity | How well-matched the reader is to the genre | |
| pattern_frequency | How many readers flagged each issue | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| reader_reading_date | When the reader read the manuscript | |
| conflicting_feedback_notes | Where readers disagreed | |

### Advanced

None defined.

### Excluded

- Merging beta notes with editorial notes (they answer different questions)
- Mandatory numeric scoring from beta readers

## Relationships and dependencies

- **Depends on:** Draft Manuscript
- **Informs:** Editorial Assessment, Revision Plan
- **Feeds downstream:** Revision workflow

## Template eligibility

**Template eligible now**

The Beta Feedback Memo has a clear field set suitable for a structured feedback capture form.

## Runtime-promotion note

**Strong runtime candidate**

Maps directly to existing `FeedbackPacket` in `models.py` and `feedback_packet.schema.json`. Already a first-class runtime document.

## Internal mapping note

- Current related repo file(s): `FeedbackPacket` in `models.py`; `feedback_packet.schema.json`
- Embedded or standalone status: Exists standalone
- Known internal naming: `FeedbackPacket`, `feedback_packet`

## Notes

The Beta Feedback Memo is intentionally kept separate from the Editorial Assessment. Beta readers and professional editors answer different questions; merging their feedback into one document conflates diagnostic approaches.
