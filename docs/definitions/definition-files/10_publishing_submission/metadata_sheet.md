# Metadata Sheet

## Definition summary

The Metadata Sheet holds publishing metadata needed for packaging and platform submission. It captures the title, author name, genre/BISAC codes, keywords, book description, publication date, ISBNs, pricing, and series information. It is primarily an indie-path document where the writer is responsible for platform-level metadata.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Publishing / Submission Pack |
| **Item** | Metadata Sheet |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Later |

## Short purpose

Hold publishing metadata needed for packaging and platform submission.

## Definition boundaries

**What belongs in this item:**
- Title, author name
- Genre/BISAC classification
- Keywords (up to 7 for KDP)
- Book description (platform-ready, formatted)
- Publication date
- ISBNs, pricing, series information
- Platform-specific overrides
- Territory and language strategy

**What does not belong in this item:**
- Platform-specific pricing as schema-locked required fields (prices change frequently)
- Fields requiring information not yet available (ISBN before purchase, pub date before decision)
- Manuscript content or synopsis text

**How it differs from nearby item types:**
- **Metadata Sheet vs Market Positioning Note:** The Market Positioning Note is a planning-stage document about market framing; the Metadata Sheet is a publishing-stage document with platform-specific fields
- **Metadata Sheet vs Export Package Checklist:** The Metadata Sheet holds the metadata content; the Export Package Checklist tracks whether metadata is included and verified

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| title | Book title | |
| author_name | Author name as it will appear | |
| genre_or_bisac_primary | Primary genre/BISAC classification | |
| keywords | Discovery keywords | Up to 7 for KDP |
| book_description | Platform-ready, formatted book description | |
| publication_date | Planned or actual publication date | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| isbn_ebook | Ebook ISBN | |
| isbn_print | Print ISBN | |
| bisac_secondary | Secondary BISAC classification | |
| price_ebook | Ebook price | |
| price_print | Print price | |
| series_name | Series name if applicable | |
| series_number | Series installment number if applicable | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| subtitle | Book subtitle | |
| expanded_distribution | Whether expanded distribution is enabled | |
| kdp_select_enrollment | Whether enrolled in KDP Select | |
| trim_size | Print trim size | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| platform_specific_overrides | Per-platform metadata differences | |
| territory_language_strategy | Territory and language distribution strategy | |

### Excluded

- Platform-specific pricing as schema-locked required fields (prices change frequently)
- Fields requiring information not yet available (ISBN before purchase, pub date before decision)

## Relationships and dependencies

- **Depends on:** Market Positioning Note, Back Cover Blurb (for book description)
- **Informs:** Export Package Checklist, Distribution Checklist
- **Feeds downstream:** Platform submission workflow

## Template eligibility

**Template eligible later**

The Metadata Sheet is a valid writer-facing document but is optional until the publishing path is active.

## Runtime-promotion note

**Needs verification**

No standalone schema exists. Related to export bundle fields.

## Internal mapping note

- Current related repo file(s): Related to export bundle fields
- Embedded or standalone status: Partial
- Known internal naming: No standalone metadata-sheet document

## Notes

The Metadata Sheet is platform-sensitive. Different platforms (KDP, IngramSpark, Draft2Digital) have slightly different metadata requirements. The advanced `platform_specific_overrides` field accommodates this without forcing platform-specific fields into the required tier.
