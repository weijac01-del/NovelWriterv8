# Timeline Tracker

## Definition summary

The Timeline Tracker tracks dated or ordered events inside the continuity system. It is a focused view into the chronological dimension of the Continuity Ledger, providing story-date or relative-time tracking for events with their chapter/scene references and involved entities.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Continuity Ledger Pack |
| **Item** | Timeline Tracker |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Track dated or ordered events inside the continuity system.

## Definition boundaries

**What belongs in this item:**
- Event identity and summary
- Chapter/scene references
- Story date or relative chronological position
- Duration, involved entities, preconditions
- Downstream dependencies and concurrency notes

**What does not belong in this item:**
- Decorative timeline entries that do not affect continuity or story logic
- World history not relevant to the manuscript's timeline
- Prose narrative summaries

**How it differs from nearby item types:**
- **Timeline Tracker vs Continuity Ledger:** The Continuity Ledger is the parent document; the Timeline Tracker is a focused chronological view
- **Timeline Tracker vs Setup / Payoff Tracker:** The Timeline Tracker tracks when things happen; the Setup / Payoff Tracker tracks narrative obligations
- **Timeline Tracker vs Series Arc Outline:** The Timeline Tracker is single-book chronology; the Series Arc Outline tracks multi-book arc progression

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| event_id | Stable event identifier | Exists in current model |
| summary | What happened | Exists in current model |
| chapter_ref | Chapter where this event occurs | Exists in current model |
| story_date_or_relative_time | Absolute date or relative chronological position | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| duration | How long the event takes | |
| involved_entities | Characters and locations involved | |
| scene_ref | Specific scene reference | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| preconditions | What must be true before this event | |
| downstream_dependencies | What this event enables or blocks | |
| concurrency_notes | Parallel events happening at the same time | |

### Advanced

None defined.

### Excluded

- Decorative timeline entries that do not affect continuity or story logic

## Relationships and dependencies

- **Depends on:** Continuity Ledger
- **Informs:** Scene Card, Chapter Outline, Revision Plan
- **References:** Character Document, World Document, Location Sheet
- **Feeds downstream:** Continuity validation, Editorial Assessment

## Template eligibility

**Template eligible later**

The Timeline Tracker is a valid document but is typically populated through continuity tracking rather than manual template filling.

## Runtime-promotion note

**Strong runtime candidate**

Maps to existing `TimelineEvent` in `models.py`, stored as `ContinuityLedger.timeline`. Also tracked in `TimelineConsistencyEvaluator`.

## Internal mapping note

- Current related repo file(s): `TimelineEvent` in `models.py`, stored as `ContinuityLedger.timeline`; `TimelineConsistencyEvaluator`
- Embedded or standalone status: Exists embedded
- Known internal naming: `TimelineEvent`, `ContinuityLedger.timeline`

## Notes

The Timeline Tracker is especially valuable for stories with complex chronologies, multiple timelines, or time-skip structures. For linear stories with simple chronology, the basic timeline array in the Continuity Ledger may be sufficient.
