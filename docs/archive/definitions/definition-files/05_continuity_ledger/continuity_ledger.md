# Continuity Ledger

## Definition summary

The Continuity Ledger is the live canonical continuity record for the project. It tracks what the manuscript has made true — entities, timeline events, setups and payoffs, unresolved threads, knowledge states, and object custody — across drafting and revision. It is a persistent, append-oriented document distinct from the World Document (which describes how the world works) and the Series Bible (which preserves cross-book canon).

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Continuity Ledger Pack |
| **Item** | Continuity Ledger |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists standalone |
| **Priority** | Now |

## Short purpose

Hold the live canonical continuity record across drafting and revision.

## Definition boundaries

**What belongs in this item:**
- Tracked entities (characters, objects, locations with continuity implications)
- Timeline events with chapter references
- Setups and payoffs with fulfillment status
- Unresolved threads
- Knowledge entries (what characters know and when)
- Object custody tracking
- Contradiction flags

**What does not belong in this item:**
- Long prose paragraphs (entries must be queryable, not buried in narrative)
- World rules (those belong in the World Document)
- Character backstory (those belong in Character Documents)
- Cross-book canon (that belongs in the Series Bible)

**How it differs from nearby item types:**
- **Continuity Ledger vs World Document:** The World Document describes how the world works; the Continuity Ledger tracks what the manuscript has made true
- **Continuity Ledger vs Series Bible:** The Continuity Ledger is single-book scope; the Series Bible preserves cross-book canon
- **Continuity Ledger vs Timeline Tracker:** The Continuity Ledger is the parent document; the Timeline Tracker is a focused view of chronological events within it
- **Continuity Ledger vs Setup / Payoff Tracker:** The Continuity Ledger is the parent document; the Setup / Payoff Tracker is a focused view of narrative obligations within it

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| entities | Tracked entities in the continuity system | Each: entity_id, entity_type, name, details. Exists in current model |
| timeline | Chronological events with chapter references | Each: event_id, summary, chapter_ref. Exists in current model |
| setup_payoff | Tracked setups and their expected payoffs | Each: setup, payoff. Exists in current model |
| unresolved_threads | Open threads requiring resolution | Exists in current model |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| knowledge_entries | What characters know and when they learned it | From `ContinuityLedgerV2` patterns |
| object_custody | Who has what, where, and when it changed hands | From `ObjectCustodyEvaluator` patterns |
| contradiction_flags | Identified contradictions with resolution status | Each: entry_ids, description, resolution_status |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| canon_fact_sheet | Canonized facts with status and provenance | Each: fact_id, category, value, canonical_status, first_established, latest_confirmation |
| relationship_state_log | How character relationships have changed over the story | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| proposal_log | Structured continuity proposals awaiting review | Exists in chapter packet schema |
| concurrency_notes | Tracking concurrent timelines or threads | |
| retcon_log | Facts changed after initial canonization | |

### Excluded

- Long prose paragraphs (entries must be queryable, not buried in narrative)
- World rules (those belong in the World Document)
- Character backstory (those belong in Character Documents)

## Relationships and dependencies

- **Depends on:** Chapter Outline, Scene Card, Character Document, World Document
- **Informs:** Timeline Tracker, Setup / Payoff Tracker, Unresolved Thread Tracker, Editorial Assessment, Revision Plan
- **Updated by:** Drafting workflow, Revision passes
- **Feeds downstream:** All downstream planning and revision

## Template eligibility

**Template eligible now**

The Continuity Ledger is a core document with a well-defined structure suitable for an initialized starter form.

## Runtime-promotion note

**Strong runtime candidate**

Maps directly to existing `ContinuityLedger` and `ContinuityLedgerV2` in the runtime. Already a first-class runtime document.

## Internal mapping note

- Current related repo file(s): `ContinuityLedger` in `models.py`; `continuity_ledger.schema.json`; `ContinuityLedgerV2` in `artifacts.py`; `ContinuityProposal` in chapter packets
- Embedded or standalone status: Exists standalone
- Known internal naming: `ContinuityLedger`, `ContinuityLedgerV2`, `continuity_ledger`

## Notes

The Continuity Ledger is one of the most architecturally important documents in the system. It is live and append-oriented — entries accumulate during drafting and revision rather than being replaced. The sub-trackers (Timeline, Setup/Payoff, Unresolved Thread) are focused views into specific aspects of the ledger.
