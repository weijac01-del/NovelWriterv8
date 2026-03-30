# World Rule Profile

## Definition summary

The World Rule Profile holds a discrete world-rule record with narrative consequences — the rule statement, domain, cost of invocation or violation, known exceptions, and enforcement notes. It is a child document of the World Document, used where individual rules need structured tracking for continuity and scene-construction governance.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | World / Setting / Research Pack |
| **Item** | World Rule Profile |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Hold a discrete world-rule record with narrative consequences.

## Definition boundaries

**What belongs in this item:**
- Rule identity and domain
- Rule statement
- Cost of invocation, violation, or circumvention
- Known exceptions
- Enforcement notes for scene construction and Editorial Review

**What does not belong in this item:**
- Rules without narrative consequence
- Rules that duplicate Continuity Ledger entries
- Atmospheric world-building without rule structure

**How it differs from nearby item types:**
- **World Rule Profile vs World Document:** The World Document is the broad setting reference; the World Rule Profile is a discrete per-rule record
- **World Rule Profile vs Continuity Ledger:** The World Rule Profile describes how the world works; the Continuity Ledger tracks what the manuscript has made true

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| rule_id | Stable rule identifier | Exists in current model |
| domain | What system the rule governs | Exists in current model |
| rule | The rule statement | Exists in current model |
| cost | What it costs to invoke, break, or circumvent | Exists in current model |
| exception | Known exceptions to the rule | Exists in current model |
| enforcement_notes | How scenes and Editorial Review should enforce the rule | Exists in current model |

### Recommended

None defined.

### Optional

None defined.

### Advanced

None defined.

### Excluded

- Rules without narrative consequence
- Rules that duplicate Continuity Ledger entries

## Relationships and dependencies

- **Depends on:** World Document
- **Informs:** Scene Card, Scene Brief, Continuity Ledger, Editorial Assessment
- **Feeds downstream:** Drafting workflow, Revision Plan (rule violations)

## Template eligibility

**Template eligible now**

The World Rule Profile has a compact, well-defined field set suitable for a per-rule fillable form.

## Runtime-promotion note

**Strong runtime candidate**

Maps directly to existing `WorldRuleProfile` in `models.py` with all fields present.

## Internal mapping note

- Current related repo file(s): `WorldRuleProfile` in `models.py`
- Embedded or standalone status: Exists embedded (stored as part of broader structures)
- Known internal naming: `WorldRuleProfile`, `rule_id`, `domain`, `rule`, `cost`, `exception`, `enforcement_notes`

## Notes

The World Rule Profile is one of the more tightly defined item types. Its field set is small and entirely at the required tier, reflecting the principle that every world rule should have a cost, exception, and enforcement note to be useful for continuity and review.
