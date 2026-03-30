# Setup / Payoff Tracker

## Definition summary

The Setup / Payoff Tracker tracks setups, obligations, and payoffs inside continuity governance. It records what was planted, where, what the expected payoff is, and whether it has been fulfilled, abandoned, or misdirected. It is a focused view into the narrative-obligation dimension of the Continuity Ledger.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Continuity Ledger Pack |
| **Item** | Setup / Payoff Tracker |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Track setups, obligations, and payoffs inside continuity governance.

## Definition boundaries

**What belongs in this item:**
- Setup identity and text/event
- Expected payoff
- Where the setup was planted
- Fulfillment status (open / fulfilled / abandoned / misdirected)
- Due-by guidance and fulfillment location
- False payoff/misdirection flags

**What does not belong in this item:**
- Setups without any intended narrative consequence
- General continuity facts (those belong in the Continuity Ledger entities)
- World rules (those belong in the World Document)

**How it differs from nearby item types:**
- **Setup / Payoff Tracker vs Continuity Ledger:** The Continuity Ledger is the parent document; the Setup / Payoff Tracker is a focused narrative-obligation view
- **Setup / Payoff Tracker vs Unresolved Thread Tracker:** The Setup / Payoff Tracker tracks deliberate setups with expected payoffs; the Unresolved Thread Tracker tracks open questions or dangling threads
- **Setup / Payoff Tracker vs Timeline Tracker:** The Setup / Payoff Tracker tracks narrative obligations; the Timeline Tracker tracks chronological events

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| setup_id | Stable setup identifier | |
| setup_text_or_event | The setup that was planted | Maps to existing `setup` |
| expected_payoff | What the payoff should be | Maps to existing `payoff` |
| planted_in | Chapter/scene reference where setup was planted | |
| fulfillment_status | Current status: open / fulfilled / abandoned / misdirected | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| due_by | When the payoff should land | |
| fulfilled_in | Where the payoff was delivered | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| false_payoff_or_misdirection | Whether this is a deliberate red herring | Boolean |
| stakes | What is at risk if the payoff is missed | |

### Advanced

None defined.

### Excluded

- Setups without any intended narrative consequence

## Relationships and dependencies

- **Depends on:** Continuity Ledger
- **Informs:** Revision Plan, Editorial Assessment
- **References:** Chapter Outline, Scene Card
- **Feeds downstream:** Continuity validation, revision passes

## Template eligibility

**Template eligible later**

The Setup / Payoff Tracker is typically populated incrementally during drafting rather than filled from a blank form.

## Runtime-promotion note

**Strong runtime candidate**

Maps to existing `SetupPayoff` in `models.py`, stored in `ContinuityLedger.setup_payoff`. Also tracked by `SetupPayoffEvaluator` and `ObligationFulfillmentEvaluator`.

## Internal mapping note

- Current related repo file(s): `SetupPayoff` in `models.py`, stored in `ContinuityLedger.setup_payoff`; `SetupPayoffEvaluator`; `ObligationFulfillmentEvaluator`
- Embedded or standalone status: Exists embedded
- Known internal naming: `SetupPayoff`, `ContinuityLedger.setup_payoff`

## Notes

The Setup / Payoff Tracker is critical for narrative integrity. Dropped setups and unfulfilled promises are among the most common revision issues. The tracker supports both deliberate misdirection (red herrings) and actual obligation tracking.
