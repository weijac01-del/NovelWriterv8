# Back Cover Blurb / Jacket Copy

## Definition summary

The Back Cover Blurb holds publishing-facing hook copy distinct from the synopsis. It captures the target audience, hook line, and body copy (150-300 words of reader-facing marketing copy) designed to sell the book to readers. It is primarily an indie-path document but useful for all publishing paths.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Publishing / Submission Pack |
| **Item** | Back Cover Blurb / Jacket Copy |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold publishing-facing hook copy distinct from the synopsis.

## Definition boundaries

**What belongs in this item:**
- Target audience
- Hook line (the grabber)
- Body copy (150-300 words, reader-facing marketing copy)
- Reading experience promise ("For fans of X and Y")
- Genre, tone signal
- Retailer variants

**What does not belong in this item:**
- Ending reveals (the blurb is a hook, not a synopsis)
- Auto-generation from synopsis (the logic is different enough that the result will be wrong)
- Full plot summaries

**How it differs from nearby item types:**
- **Blurb vs Synopsis:** The Synopsis reveals the full arc including the ending; the Blurb is a hook that withholds the ending
- **Blurb vs Logline:** The Logline is a 1-2 sentence pitch line; the Blurb is 150-300 words of reader-facing marketing copy
- **Blurb vs Query Letter:** The Query Letter is agent-facing; the Blurb is reader-facing

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| target_audience | Who this book is for | |
| hook_line | The grabber line | |
| body_copy | 150-300 words of reader-facing marketing copy | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| reading_experience_promise | "For fans of X and Y" comp positioning | |
| genre | Genre classification | |
| tone_signal | Tone or mood indicator | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| retailer_variants | Platform-specific versions (Amazon, etc.) | |

### Advanced

None defined.

### Excluded

- Ending reveals (the blurb is a hook, not a synopsis)
- Auto-generation from synopsis (the logic is different; flag as linked, do not generate)

## Relationships and dependencies

- **Depends on:** Logline, Market Positioning Note, Premise Statement
- **Informs:** Metadata Sheet (book description field)
- **Feeds downstream:** Publishing and distribution workflow

## Template eligibility

**Template eligible later**

The Blurb is a valid writer-facing document but is optional until the publishing path is active.

## Runtime-promotion note

**Needs verification**

No standalone schema exists. Distinct from synopsis.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Blurb and Synopsis are often confused by writers. The definition explicitly states that the Blurb is a hook that does not reveal the ending, while the Synopsis must reveal the ending. They serve different audiences and purposes and should not be auto-generated from each other.
