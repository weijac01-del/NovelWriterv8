# Comp Titles List

## Definition summary

The Comp Titles List records project comparison titles with structured rationale — not just "same vibe" statements but specific comparison dimensions (voice, audience, plot engine, tone, structure, market lane) and contrast logic. It sits in the project foundation layer and supports concept evaluation, query preparation, and market positioning.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Project Foundation Pack |
| **Item** | Comp Titles List |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Partial |
| **Priority** | Next |

## Short purpose

Record project comps and contrast logic in durable project context.

## Definition boundaries

**What belongs in this item:**
- Individual comp titles with author, year, and comparison dimension
- Why each comp was chosen
- How the project contrasts with each comp
- Publisher information where relevant
- Guardrails for AI systems to prevent imitation drift

**What does not belong in this item:**
- Star ratings
- Retailer links
- Fan-casting analogies
- Vague "same vibe" statements without dimension

**How it differs from nearby item types:**
- **Comp Titles List vs Market Positioning Note:** The Market Positioning Note captures overall market framing; the Comp Titles List provides per-comp detailed analysis
- **Comp Titles List vs Comp Title Sheet (Publishing Context):** The project-foundation Comp Titles List serves internal planning; the publishing-context Comp Title Sheet serves agent/editor submission with additional contrast and sales notes

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| comp_title | The comparison work | |
| author | Author of the comp | |
| year | Publication year | |
| comparison_dimension | What the comp illustrates: voice, audience, plot engine, tone, structure, market lane | |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| why_this_comp | Short rationale for selecting this comp | |
| contrast_rationale | How the submission differs from this comp | |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| publisher | Publisher of the comp | |
| do_not_copy_notes | Guardrail for AI-assisted systems to prevent imitation drift | |

### Advanced

None defined.

### Excluded

- Star ratings
- Retailer links
- Fan-casting analogies
- Vague "same vibe" statements without dimension

## Relationships and dependencies

- **Depends on:** Concept Page, Market Positioning Note
- **Informs:** Query Letter, Comp Title Sheet (Publishing Context)
- **Feeds downstream:** Blueprint, Publishing / Submission Pack

## Template eligibility

**Template eligible now**

The Comp Titles List has a repeating-entry field structure suitable for a fillable form.

## Runtime-promotion note

**Possible runtime candidate**

Currently referenced inside `CommercialPositioning.comps_shape` as a flat array of strings. Standalone promotion to a structured document type is plausible.

## Internal mapping note

- Current related repo file(s): Referenced inside `CommercialPositioning.comps_shape` as a flat string array
- Embedded or standalone status: Partial (embedded in flat form)
- Known internal naming: `comps_shape`; no standalone schema

## Notes

The distinction between the project-foundation Comp Titles List and the publishing-context Comp Title Sheet is important. The former serves internal planning and concept evaluation; the latter serves agent/editor submission with a different framing and audience.
