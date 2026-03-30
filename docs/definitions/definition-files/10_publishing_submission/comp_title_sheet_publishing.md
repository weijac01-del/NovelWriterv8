# Comp Title Sheet (Publishing Context)

## Definition summary

The Comp Title Sheet (Publishing Context) holds publishing-path comp comparisons distinct from the project-foundation Comp Titles List. In the publishing context, comps serve the agent or editor — they must include contrast rationale, sales category context, and publishability framing rather than internal planning framing.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Publishing / Submission Pack |
| **Item** | Comp Title Sheet (Publishing Context) |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Later |

## Short purpose

Hold publishing-path comp comparisons distinct from the project-foundation comp list.

## Definition boundaries

**What belongs in this item:**
- Comp title, author, year
- Comparison rationale (what makes this a valid comp)
- Contrast rationale (how the submission differs)
- Comp publisher
- Sales category notes (for nonfiction proposals)

**What does not belong in this item:**
- More than 5 comps for fiction queries (2-3 is standard)
- Comps older than 5 years without strong justification
- Internal planning rationale (that belongs in the project-foundation Comp Titles List)

**How it differs from nearby item types:**
- **Comp Title Sheet (Publishing) vs Comp Titles List (Project Foundation):** The project-foundation list serves internal planning; the publishing-context sheet serves agent/editor submission with additional contrast and publishability framing
- **Comp Title Sheet (Publishing) vs Query Letter:** The Query Letter contains a brief comp reference; the Comp Title Sheet provides detailed per-comp analysis

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| comp_title | Title of the comparison work | |
| comp_author | Author of the comp | |
| comp_year | Publication year | |
| comparison_rationale | What makes this a valid comp | |
| contrast_rationale | How the submission differs from this comp | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| comp_publisher | Publisher of the comp | |
| sales_category_notes | Sales context for nonfiction proposals | |

### Optional

None defined.

### Advanced

None defined.

### Excluded

- More than 5 comps for fiction queries (2-3 is standard)
- Comps older than 5 years without strong justification

## Relationships and dependencies

- **Depends on:** Comp Titles List (Project Foundation), Market Positioning Note
- **Informs:** Query Letter
- **Feeds downstream:** Agent/editor submission workflow

## Template eligibility

**Template eligible later**

The Comp Title Sheet is a valid document but is optional until the publishing path is active.

## Runtime-promotion note

**Needs verification**

Comp-like data exists in embedded form but standalone publishing-context document reality is not clear.

## Internal mapping note

- Current related repo file(s): Overlaps with Pack 1 comp titles; embedded comp fields exist
- Embedded or standalone status: Partial
- Known internal naming: No standalone schema

## Notes

The publishing-context Comp Title Sheet serves a different audience than the project-foundation Comp Titles List. Agents and editors evaluate comps for market positioning and publishability, not for internal project planning. The contrast rationale is especially important in this context.
