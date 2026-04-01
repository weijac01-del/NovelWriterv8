# Series Arc Outline

## Definition summary

The Series Arc Outline holds the multi-book arc record at series scope — the series-level story summary, per-book arc function, series theme, and major cross-book turning points. It provides the macro structural view for the series, parallel to how the Macro Beat Sheet provides the macro structural view for a single book.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Series Bible Pack |
| **Item** | Series Arc Outline |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold the multi-book arc record at series scope.

## Definition boundaries

**What belongs in this item:**
- Series arc summary
- Per-book arc role (setup, escalation, pivot, resolution)
- Series theme
- Major series turning points
- Future book notes (advisory only, not canon)

**What does not belong in this item:**
- Single-book beat sheets (those belong in the Macro Beat Sheet)
- Character-level detail (those belong in Character Documents)
- Treating soft future-book plans as canon (they are advisory only)

**How it differs from nearby item types:**
- **Series Arc Outline vs Macro Beat Sheet:** The Macro Beat Sheet is single-book scope; the Series Arc Outline is multi-book scope
- **Series Arc Outline vs Series Bible:** The Series Bible is the parent coordination document; the Series Arc Outline is the structural arc view within it

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| series_arc_summary | The multi-book story in compressed form | |
| per_book_arc_role | Per-installment arc function | Each: book_number, arc_function (setup, escalation, pivot, resolution) |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| series_theme | The thematic throughline across the series | |
| major_series_turns | The irreversible pivot points across the series | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| future_book_notes | Soft plans for unwritten installments | Advisory only, not canon |

### Advanced

None defined.

### Excluded

- Treating soft future-book plans as canon (they are advisory only)

## Relationships and dependencies

- **Depends on:** Series Bible
- **Informs:** Per-book Macro Beat Sheet, Revision Plan (series-level consistency)
- **Feeds downstream:** Next-book planning

## Template eligibility

**Template eligible later**

The Series Arc Outline is a valid document but is only active for series projects.

## Runtime-promotion note

**Needs verification**

No standalone schema exists. Current repo evidence remains conceptual.

## Internal mapping note

- Current related repo file(s): Needs verification
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Series Arc Outline should clearly distinguish between canon (what has been written and published) and advisory plans (what may happen in future installments). Future-book notes are explicitly not canon.
