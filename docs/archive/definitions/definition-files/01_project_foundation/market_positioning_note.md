# Market Positioning Note

## Definition summary

The Market Positioning Note captures the audience, promise, genre lane, comp strategy, and market framing for the project. It sits in the project foundation layer and provides the commercial context that informs concept evaluation, Blueprint assembly, and downstream publishing decisions.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Project Foundation Pack |
| **Item** | Market Positioning Note |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists embedded |
| **Priority** | Now |

## Short purpose

Capture audience, promise, lane, and market framing for the project.

## Definition boundaries

**What belongs in this item:**
- Genre and subgenre
- Audience segment
- Reader promise statement
- Tone/style intent as a positioning statement
- Trope bundle (must/prefer/avoid)
- Comp titles shape
- Series strategy

**What does not belong in this item:**
- Live sales metrics as required fields
- Retailer rankings
- "Must be bestseller" language
- Platform-specific pricing

**How it differs from nearby item types:**
- **Market Positioning Note vs Concept Page:** The Concept Page includes market-facing fields but is a project-level decision record; the Market Positioning Note focuses specifically and durably on market framing
- **Market Positioning Note vs Comp Titles List:** The Market Positioning Note captures the overall market context; the Comp Titles List provides detailed per-comp analysis
- **Market Positioning Note vs Metadata Sheet:** The Market Positioning Note is a planning-stage document; the Metadata Sheet is a publishing-stage document with platform-specific fields

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| genre | Primary genre classification | Exists in `CommercialPositioning` |
| subgenre | Subgenre classification | Exists in `CommercialPositioning` |
| audience_segment | Target audience band | Exists in `CommercialPositioning` |
| promise_statement | What reading experience the book promises | Exists in `CommercialPositioning`; writer-facing label: Reader Promise |
| tone_style_intent | Minimal style direction as a positioning statement | Derivable from style controls but distinct |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| trope_bundle | Must/prefer/avoid trope configuration | Exists in `CommercialPositioning` |
| comps_shape | Comparison titles as positioning context | Exists in `CommercialPositioning` |
| series_strategy | Series plan if applicable | Exists in `CommercialPositioning` |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| comp_strategy_notes | How nearby books contextualize this one | |
| red_lines_or_taboo_constraints | Content or market constraints | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| market_region | Geographic or regional market context | From topic signal schema doc |
| audience_age_band | Age-band classification | From novel spec schema doc |

### Excluded

- Live sales metrics as required fields
- Retailer rankings
- "Must be bestseller" language
- Platform-specific pricing

## Relationships and dependencies

- **Depends on:** Concept Page, Premise Statement
- **Informs:** Blueprint, Comp Titles List, Query Letter, Back Cover Blurb
- **Feeds downstream:** Publishing / Submission Pack documents

## Template eligibility

**Template eligible now**

The Market Positioning Note has a clear field set suitable for a fillable writer-facing form.

## Runtime-promotion note

**Possible runtime candidate**

Currently stored as `CommercialPositioning` inside `NovelSpec.commercial_positioning`. Standalone promotion is plausible but not yet implemented as a separate document.

## Internal mapping note

- Current related repo file(s): `CommercialPositioning` in `models.py`, stored inside `NovelSpec.commercial_positioning`
- Embedded or standalone status: Exists embedded
- Known internal naming: `CommercialPositioning`

## Notes

The Market Positioning Note bridges project-foundation planning and downstream publishing. Its field set overlaps with the Concept Page but focuses specifically on durable market context rather than greenlight decision-making.
