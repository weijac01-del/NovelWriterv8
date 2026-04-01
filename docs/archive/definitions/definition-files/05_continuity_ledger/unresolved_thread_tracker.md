# Unresolved Thread Tracker

## Definition summary

The Unresolved Thread Tracker tracks open threads that drafting or revision must resolve. It records dangling questions, their introduction points, stakes, ownership, intended resolution, and current status. It is a focused view into the open-loop dimension of the Continuity Ledger.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Continuity Ledger Pack |
| **Item** | Unresolved Thread Tracker |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Track open threads that drafting or revision must resolve.

## Definition boundaries

**What belongs in this item:**
- Thread identity and open question
- Where the thread was introduced
- Current status (open / resolved / deferred / abandoned)
- Stakes, ownership (characters or plotlines), intended resolution
- Earliest resolution window

**What does not belong in this item:**
- Threads that are actually world-bible lore questions, not manuscript-level open loops
- General continuity facts (those belong in the Continuity Ledger entities)
- Setups with expected payoffs (those belong in the Setup / Payoff Tracker)

**How it differs from nearby item types:**
- **Unresolved Thread Tracker vs Setup / Payoff Tracker:** The Setup / Payoff Tracker tracks deliberate setups with expected payoffs; the Unresolved Thread Tracker tracks open questions or dangling threads that may not have a planned payoff
- **Unresolved Thread Tracker vs Continuity Ledger:** The Continuity Ledger is the parent document; the Unresolved Thread Tracker is a focused open-loop view

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| thread_id | Stable thread identifier | |
| question | The open question or dangling thread | |
| introduced_in | Chapter/scene reference where thread was introduced | |
| status | Current status: open / resolved / deferred / abandoned | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| stakes | Why this thread matters | |
| owner_characters_or_threads | Who or what is responsible for this thread | |
| intended_resolution | How the writer plans to close it | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| earliest_resolution_window | When the thread could plausibly be resolved | |

### Advanced

None defined.

### Excluded

- Threads that are actually world-bible lore questions, not manuscript-level open loops

## Relationships and dependencies

- **Depends on:** Continuity Ledger
- **Informs:** Revision Plan, Editorial Assessment
- **References:** Chapter Outline, Scene Card, Plotline / Subplot Map
- **Feeds downstream:** Revision passes, continuity validation

## Template eligibility

**Template eligible later**

The Unresolved Thread Tracker is typically populated incrementally during drafting rather than filled from a blank form.

## Runtime-promotion note

**Strong runtime candidate**

Maps to existing `ContinuityLedger.unresolved_threads` as a flat string array. Structured promotion with per-thread fields is plausible.

## Internal mapping note

- Current related repo file(s): `ContinuityLedger.unresolved_threads` as flat string array
- Embedded or standalone status: Exists embedded
- Known internal naming: `ContinuityLedger.unresolved_threads`

## Notes

The current repo implementation stores unresolved threads as a flat string array. The definition enriches this with structured per-thread fields (ID, status, stakes, ownership) that would support better tracking and resolution workflow.
