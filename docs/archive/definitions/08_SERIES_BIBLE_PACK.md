## Pack 7: Series Bible Pack

**Purpose:** Preserve cross-book canon and future-book obligations. A coordination artifact, not a writing artifact. It answers: what must remain consistent and what must be established before book N+1 begins?

**Pack type:** Series-specific. Active only when project is marked as series.

---

### 7.1 Series Bible

**Writer-facing label:** Series Bible
**Internal repo mapping:** Referenced in Canonical Document Taxonomy as a series-level document. No standalone schema.
**Scope:** Series-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| series_id | string | |
| series_title | string | |
| installment_order | array[object] | Each: book_number, title, status. |
| recurring_character_registry | array[string] | References to recurring character documents. |
| recurring_location_registry | array[string] | References to recurring location/world documents. |
| macro_arc | string | The series-level arc summary. |
| unresolved_cross_book_threads | array[object] | Each: thread_id, description, introduced_in_book, status. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| chronology_baseline | string | How time flows across the series. |
| recurring_world_rule_registry | array[string] | References to world rules that persist. |
| per_book_opening_status_quo | array[object] | Where each book begins. |
| per_book_closing_status_quo | array[object] | Where each book ends. |
| carry_forward_obligations | array[string] | What each book must honor from predecessors. |
| seeded_future_payoffs | array[object] | Setups planted for later books. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| canon_exceptions_or_retcons | array[object] | Deliberate changes to previously established canon. |
| spoiler_reveal_status_by_installment | array[object] | What each book reveals and what remains hidden. |
| terminology_locks | array[object] | Pronunciation, naming, spelling that must stay consistent. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| franchise_canon_policy | string | Rules for how canon can be changed. |
| adaptation_facing_reference_fields | object | For cross-media use. |
| book_to_book_thread_tracker | array[object] | What each book opens, closes, seeds, or delays. |

#### Excluded

- Full duplicate character/world content (the bible links to authoritative child documents)
- "Worldbuilding scrapbook" material without cross-book consequence
- Everything in the single-book world bible that does not persist across books

---

### 7.2 Recurring Character Bible Entry

**Writer-facing label:** Recurring Character Record
**Internal repo mapping:** Extension of `CharacterProfile`. No standalone schema.
**Scope:** Per-character, series-level.

#### Required (in addition to Character Document required fields)

| Field | Type | Notes |
|---|---|---|
| first_book_appearance | string | |
| last_book_appearance | string | |
| end_of_book_state_by_installment | array[object] | Each: book, status summary. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| unresolved_personal_threads | array[string] | |
| carry_forward_obligations | array[string] | |
| recurring_injuries_scars_legal_status | array[string] | |
| character_age_progression | array[object] | Each: book, age or life stage. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| status_of_secret_knowledge_by_book | array[object] | |
| voice_drift_notes | string | How the character's voice has evolved. |
| retirement_death_disappearance_return_flags | array[string] | |

#### Excluded

- Full character profile duplication (link to the authoritative character document)

---

### 7.3 Series Arc Outline

**Writer-facing label:** Series Arc
**Internal repo mapping:** No standalone schema.
**Scope:** Series-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| series_arc_summary | string | The multi-book story in compressed form. |
| per_book_arc_role | array[object] | Each: book_number, arc_function (setup, escalation, pivot, resolution). |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| series_theme | string | |
| major_series_turns | array[string] | The irreversible pivot points across the series. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| future_book_notes | array[object] | Soft plans for unwritten installments. |

#### Excluded

- Treating soft future-book plans as canon (they are advisory only)

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)