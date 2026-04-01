# Series Bible

## Definition summary

The Series Bible holds cross-book canon, obligations, and coordination rules for a series. It is a coordination document — not a writing document — that answers what must remain consistent across installments and what must be established before the next book begins. It is distinct from the single-book World Document and from the single-book Continuity Ledger.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Series Bible Pack |
| **Item** | Series Bible |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold cross-book canon, obligations, and coordination rules for a series.

## Definition boundaries

**What belongs in this item:**
- Series identity and installment order
- Recurring character and location registries (references, not duplicates)
- Macro arc summary
- Unresolved cross-book threads
- Chronology baseline and per-book status quo
- Carry-forward obligations and seeded future payoffs
- Canon exceptions or retcons
- Terminology locks

**What does not belong in this item:**
- Full duplicate character/world content (the bible links to authoritative child documents)
- "Worldbuilding scrapbook" material without cross-book consequence
- Everything in the single-book world bible that does not persist across books
- Single-book continuity tracking (that belongs in the Continuity Ledger)

**How it differs from nearby item types:**
- **Series Bible vs Continuity Ledger:** The Continuity Ledger is single-book scope; the Series Bible preserves cross-book canon
- **Series Bible vs World Document:** The World Document captures single-book world reference; the Series Bible captures world elements that persist across installments
- **Series Bible vs Character Document:** The Series Bible links to character records with cross-book state tracking; it does not duplicate full profiles

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| series_id | Stable series identifier | |
| series_title | Title of the series | |
| installment_order | Ordered list of installments | Each: book_number, title, status |
| recurring_character_registry | References to recurring character documents | Links, not duplicates |
| recurring_location_registry | References to recurring location/world documents | Links, not duplicates |
| macro_arc | The series-level arc summary | |
| unresolved_cross_book_threads | Threads carrying across installments | Each: thread_id, description, introduced_in_book, status |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| chronology_baseline | How time flows across the series | |
| recurring_world_rule_registry | References to world rules that persist | |
| per_book_opening_status_quo | Where each book begins | |
| per_book_closing_status_quo | Where each book ends | |
| carry_forward_obligations | What each book must honor from predecessors | |
| seeded_future_payoffs | Setups planted for later books | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| canon_exceptions_or_retcons | Deliberate changes to previously established canon | |
| spoiler_reveal_status_by_installment | What each book reveals and what remains hidden | |
| terminology_locks | Pronunciation, naming, spelling that must stay consistent | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| franchise_canon_policy | Rules for how canon can be changed | |
| adaptation_facing_reference_fields | For cross-media use | |
| book_to_book_thread_tracker | What each book opens, closes, seeds, or delays | |

### Excluded

- Full duplicate character/world content (the bible links to authoritative child documents)
- "Worldbuilding scrapbook" material without cross-book consequence
- Everything in the single-book world bible that does not persist across books

## Relationships and dependencies

- **Depends on:** Character Document, World Document, Continuity Ledger (per-book)
- **Informs:** Recurring Character Bible Entry, Series Arc Outline
- **References:** Plotline / Subplot Map (for cross-book arcs)
- **Feeds downstream:** Next-book planning, revision for series consistency

## Template eligibility

**Template eligible later**

The Series Bible is a valid writer-facing document but is only active for series projects. Template priority is lower than single-book core documents.

## Runtime-promotion note

**Possible runtime candidate**

Referenced in the Canonical Document Taxonomy as a series-level document. No standalone schema exists.

## Internal mapping note

- Current related repo file(s): Referenced in Canonical Document Taxonomy
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Series Bible is only activated when a project is marked as a series. It is a coordination document that links to authoritative child documents rather than duplicating their content. The per-book status quo fields are especially important for maintaining consistency across installments.
