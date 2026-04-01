# Recurring Character Bible Entry

## Definition summary

The Recurring Character Bible Entry holds cross-book recurring-character canon without duplicating the full Character Document. It extends the single-book character profile with series-level tracking: first and last book appearances, per-installment end-of-book state, unresolved personal threads, carry-forward obligations, and voice drift notes.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Series Bible Pack |
| **Item** | Recurring Character Bible Entry |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Missing |
| **Priority** | Later |

## Short purpose

Hold cross-book recurring-character canon without duplicating the full Character Document.

## Definition boundaries

**What belongs in this item:**
- First and last book appearance
- Per-installment end-of-book state
- Unresolved personal threads carrying across books
- Carry-forward obligations
- Recurring injuries, scars, legal status
- Character age progression
- Status of secret knowledge by book
- Voice drift notes

**What does not belong in this item:**
- Full character profile duplication (link to the authoritative Character Document)
- Single-book character development detail
- Relationship dynamics (those belong in Relationship Profiles)

**How it differs from nearby item types:**
- **Recurring Character Bible Entry vs Character Document:** The Character Document is the authoritative single-book profile; the Recurring Character Bible Entry adds series-level state tracking on top
- **Recurring Character Bible Entry vs Series Bible:** The Series Bible is the parent coordination document; the Recurring Character Bible Entry is a per-character child record within it

## Field structure

### Required

Fields are in addition to the Character Document required fields, which the Recurring Character Bible Entry links to rather than duplicates.

| Field | Meaning | Usage note |
|---|---|---|
| first_book_appearance | Which installment the character first appears in | |
| last_book_appearance | Which installment the character was last active in | |
| end_of_book_state_by_installment | Per-book status summary | Each: book, status summary |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| unresolved_personal_threads | Open character threads carrying across books | |
| carry_forward_obligations | What future books must honor about this character | |
| recurring_injuries_scars_legal_status | Persistent physical or legal states | |
| character_age_progression | Age or life stage per installment | Each: book, age or life stage |

### Optional

None defined.

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| status_of_secret_knowledge_by_book | What the character knows and doesn't know, per book | |
| voice_drift_notes | How the character's voice has evolved across books | |
| retirement_death_disappearance_return_flags | Status flags for character availability | |

### Excluded

- Full character profile duplication (link to the authoritative Character Document)

## Relationships and dependencies

- **Depends on:** Character Document, Series Bible
- **Informs:** Next-book planning, Continuity Ledger (for series entries)
- **Feeds downstream:** Series consistency review

## Template eligibility

**Template eligible later**

The Recurring Character Bible Entry is a valid document but is only active for series projects with recurring characters.

## Runtime-promotion note

**Needs verification**

Extension of `CharacterProfile`. No standalone schema exists.

## Internal mapping note

- Current related repo file(s): Extension of `CharacterProfile`
- Embedded or standalone status: Missing
- Known internal naming: No standalone schema

## Notes

The Recurring Character Bible Entry explicitly links to the authoritative Character Document rather than duplicating it. This prevents content drift between the single-book profile and the series-level tracking record.
