# Concept Page

## Definition summary

The Concept Page is the decision-ready project record used for greenlight evaluation and downstream build. It aggregates the working title, logline, pitch, story promise, audience target, genre lane, trope bundle, differentiation, and style direction into a single document. It is the main project-foundation document that determines whether the project proceeds to Blueprint and planning.

## Canonical identity

| Field | Value |
|---|---|
| **Pack** | Project Foundation Pack |
| **Item** | Concept Page |
| **Primary Classification** | Document |
| **Writer-Facing Status** | Yes |
| **Current Repo Status** | Exists standalone |
| **Priority** | Now |

## Short purpose

Hold the decision-ready concept record used for greenlight and downstream build.

## Definition boundaries

**What belongs in this item:**
- Working title, logline, pitch
- Story promise and audience target
- Genre lane and trope bundle
- Differentiation statement
- Style palette reference
- Greenlight status and scoring

**What does not belong in this item:**
- Framework-specific beat grids
- Full character sheets
- Scene-level planning

**How it differs from nearby item types:**
- **Concept Page vs Premise:** The Premise is the distilled story engine; the Concept Page is the broader decision-ready record
- **Concept Page vs Seed Note:** The Seed Note is the earliest raw idea; the Concept Page is the evaluated, structured concept
- **Concept Page vs Market Positioning Note:** The Concept Page includes market-facing fields but is a project-level decision record; the Market Positioning Note focuses specifically on market framing
- **Concept Page vs Blueprint:** The Concept Page is the pre-greenlight concept; the Blueprint is the post-greenlight governing design document

## Field structure

### Required

| Field | Meaning | Usage note |
|---|---|---|
| working_title | Current project label | Exists in current `ConceptPacket` |
| logline | Hook line for quick scanning | Exists in current `ConceptPacket` |
| pitch | Expanded pitch statement | Exists in current `ConceptPacket` |
| story_promise | What kind of reading experience the book promises | Maps to `reader_promise` in current model |
| audience_target | Reader band and promise target | Maps to `target_audience` |
| genre_lane | Market-facing genre/subgenre | Derivable from Blueprint `commercial_positioning.genre` |
| trope_bundle | Must/prefer/avoid trope configuration | Exists in current `ConceptPacket` |
| differentiation | What makes this concept distinct | Exists in current `ConceptPacket` |
| recommended_style_palette_id | Style direction reference | Exists in current `ConceptPacket` |

### Recommended

| Field | Meaning | Usage note |
|---|---|---|
| major_risks | Likely craft or market vulnerabilities | Maps to `risk_flags` in current model |
| core_conflict | Central conflict summary | From concept schema doc |

### Optional

| Field | Meaning | Usage note |
|---|---|---|
| greenlight_status | Governance-facing approval state (approved / rejected / hold) | |
| vcp_score | Commercial viability score from topic signal lineage | |

### Advanced

| Field | Meaning | Usage note |
|---|---|---|
| scoring_breakdown | Rubric sub-scores from concept evaluation | |
| rejected_alternatives | Other concepts considered and why they were not selected | |

### Excluded

- Framework-specific beat grids
- Full character sheets
- Scene-level planning at this stage

## Relationships and dependencies

- **Depends on:** Seed Note, Premise Statement, Logline
- **Informs:** Blueprint, Market Positioning Note, Structure Planning
- **May reference:** Research Packet
- **Feeds downstream:** Greenlight decision, governing Blueprint assembly

## Template eligibility

**Template eligible now**

The Concept Page is a core writer-facing document with a well-defined field set suitable for a fillable starter form.

## Runtime-promotion note

**Strong runtime candidate**

The Concept Page maps directly to the existing `ConceptPacket` model and schema, which is already a first-class runtime document.

## Internal mapping note

- Current related repo file(s): `ConceptPacket` in `models.py`; `concept_packet.schema.json`; existing fixtures
- Embedded or standalone status: Exists standalone
- Known internal naming: `ConceptPacket`, `concept_packet`

## Notes

The Concept Page is one of the most clearly implemented items in the current repo. Its greenlight status field is governance-facing and connects to the upstream concept evaluation pipeline.
