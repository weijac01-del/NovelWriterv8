## Pack 5: Continuity Ledger Pack

**Purpose:** Track what the manuscript has made true. A live, persistent, append-oriented document. Not a world bible (which describes how the world works) and not a series bible (which preserves cross-book canon).

**Pack type:** Core. All modes.

---

### 5.1 Continuity Ledger

**Writer-facing label:** Continuity Ledger (writer-facing: Continuity Notes or Story Facts)
**Internal repo mapping:** `ContinuityLedger` in `models.py`; `continuity_ledger.schema.json`. Also: `ContinuityLedgerV2` in `artifacts.py` with richer entity/relationship/knowledge/custody/timeline/obligation tracking; `ContinuityProposal` in chapter packets.
**Scope:** Project-level. Live document.

#### Required

| Field | Type | Notes |
|---|---|---|
| entities | array[ContinuityEntity] | Exists. Each: entity_id, entity_type, name, details. |
| timeline | array[TimelineEvent] | Exists. Each: event_id, summary, chapter_ref. |
| setup_payoff | array[SetupPayoff] | Exists. Each: setup, payoff. |
| unresolved_threads | array[string] | Exists. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| knowledge_entries | array[object] | What characters know and when they learned it. From `ContinuityLedgerV2` patterns. |
| object_custody | array[object] | Who has what, where, and when it changed hands. From `ObjectCustodyEvaluator` patterns. |
| contradiction_flags | array[object] | Each: entry_ids, description, resolution_status. From `ContinuityProposal` pattern. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| canon_fact_sheet | array[object] | Each: fact_id, category, value, canonical_status, first_established, latest_confirmation. |
| relationship_state_log | array[object] | How character relationships have changed over the story. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| proposal_log | array[ContinuityProposal] | Structured proposals awaiting review. Exists in chapter packet schema. |
| concurrency_notes | array[object] | Tracking concurrent timelines or threads. |
| retcon_log | array[object] | Facts changed after initial canonization. |

#### Excluded

- Long prose paragraphs (entries must be queryable, not buried in narrative)
- World rules (those belong in the World Document)
- Character backstory (those belong in Character Documents)

---

### 5.2 Timeline Tracker

**Writer-facing label:** Timeline
**Internal repo mapping:** `TimelineEvent` in `models.py`, stored as `ContinuityLedger.timeline`. Also tracked in `TimelineConsistencyEvaluator`.
**Scope:** Project-level. Subview of continuity or standalone.

#### Required

| Field | Type | Notes |
|---|---|---|
| event_id | StableId | Exists. |
| summary | string | Exists. |
| chapter_ref | string | Exists. |
| story_date_or_relative_time | string | New. Absolute or relative chronology. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| duration | string | How long the event takes. |
| involved_entities | array[string] | Characters and locations involved. |
| scene_ref | string | Specific scene reference. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| preconditions | array[string] | What must be true before this event. |
| downstream_dependencies | array[string] | What this event enables or blocks. |
| concurrency_notes | string | Parallel events happening at the same time. |

#### Excluded

- Decorative timeline entries that do not affect continuity or story logic

---

### 5.3 Setup / Payoff Tracker

**Writer-facing label:** Setups & Payoffs
**Internal repo mapping:** `SetupPayoff` in `models.py`, stored in `ContinuityLedger.setup_payoff`. Also tracked by `SetupPayoffEvaluator` and `ObligationFulfillmentEvaluator`.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| setup_id | string | |
| setup_text_or_event | string | Maps to existing `setup`. |
| expected_payoff | string | Maps to existing `payoff`. |
| planted_in | string | Chapter/scene reference. |
| fulfillment_status | enum | open / fulfilled / abandoned / misdirected |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| due_by | string | When the payoff should land. |
| fulfilled_in | string | Where the payoff was delivered. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| false_payoff_or_misdirection | boolean | Whether this is a deliberate red herring. |
| stakes | string | What is at risk if the payoff is missed. |

#### Excluded

- Setups without any intended narrative consequence

---

### 5.4 Unresolved Thread Tracker

**Writer-facing label:** Open Threads
**Internal repo mapping:** `ContinuityLedger.unresolved_threads` as a flat string array.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| thread_id | string | |
| question | string | The open question or dangling thread. |
| introduced_in | string | Chapter/scene reference. |
| status | enum | open / resolved / deferred / abandoned |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| stakes | string | Why this thread matters. |
| owner_characters_or_threads | array[string] | Who or what is responsible for this thread. |
| intended_resolution | string | How the writer plans to close it. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| earliest_resolution_window | string | When the thread could plausibly be resolved. |

#### Excluded

- Threads that are actually world-bible lore questions, not manuscript-level open loops

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)