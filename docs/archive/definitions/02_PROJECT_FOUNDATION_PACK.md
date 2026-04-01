## Pack 1: Project Foundation Pack

**Purpose:** Capture the book's identity, promise, market lane, and creative seed before planning begins. These are project-scoped, largely stable after early development, and feed downstream into the Blueprint aggregate shell.

**Pack type:** Core. All modes use some subset.

---

### 1.1 Seed Note

**Writer-facing label:** Seed Note
**Internal repo mapping:** `SeedPacket` in `models.py`; `seed_packet.schema.json`; existing fixtures and examples.
**Scope:** Project-level. Earliest input capture.

#### Required

| Field | Type | Notes |
|---|---|---|
| seed_text | string | The raw idea in plain language. Maps to existing `premise` + `content_summary` fields in current `SeedPacket`. |
| source_provenance | object | Where the seed came from. Maps to existing `provenance` in `BaseMetadata`. |
| title_working | string | Working label. Maps to existing `title`. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| core_image_or_hook | string | The image or situation that makes the idea sticky. |
| genre_hunch | string | First-pass genre/subgenre instinct. Maps loosely to existing genre routing. |
| themes | array[string] | Exists in current `SeedPacket`. Retain. |
| characters | array[string] | Exists in current `SeedPacket`. Retain. |
| setting | string | Exists in current `SeedPacket`. Retain. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| open_questions | array[string] | Unknowns that research or concepting must answer. |
| source_notes | string | Exists in current `SeedPacket`. Retain. |
| extraction_notes | string | Exists in current `SeedPacket`. Retain. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| linked_research_ids | array[StableId] | References to research packets that informed the seed. |
| seed_lineage | string | If derived from another seed or topic signal. Maps to existing `parent_seed_id` concept in schema doc. |

#### Excluded

- Moodboard galleries
- Soundtrack lists
- "Vibes only" adjective clouds
- Full character sheets at this stage
- Beat names, scene counts, chapter counts

---

### 1.2 Premise Statement

**Writer-facing label:** Premise
**Internal repo mapping:** Partially embedded in `ConceptPacket.logline` and Blueprint fields. No standalone schema exists yet.
**Scope:** Project-level. Early concept development.

#### Required

| Field | Type | Notes |
|---|---|---|
| protagonist_descriptor | string | Who the story is about in functional terms. |
| inciting_problem | string | What destabilizes the status quo. |
| central_objective | string | What the protagonist is trying to achieve. |
| stakes_or_cost_of_failure | string | What is lost if the protagonist fails. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| ironic_or_distinctive_angle | string | What makes this premise non-generic. |
| ending_logic | string | Compressed sense of where the story resolves. Separates premise from pure hook. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| tone_signal | string | Whether the same premise reads comic, dark, cozy, or epic. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| linked_concept_id | StableId | Reference to the concept packet this premise feeds. |

#### Excluded

- Beat names, scene counts, chapter counts
- Full backstory
- Framework-specific labels

---

### 1.3 Logline

**Writer-facing label:** Logline
**Internal repo mapping:** Stored as `logline` field inside `ConceptPacket`. No standalone schema.
**Scope:** Project-level. Market-facing.

#### Required

| Field | Type | Notes |
|---|---|---|
| logline_text | string | The one- or two-sentence pitch line. |
| protagonist_descriptor | string | Concise role-based protagonist description. |
| problem_goal_stakes | string | The hooky conflict triangle. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| world_or_context_cue | string | Enough world/genre context for the line to land. |
| tone_signal | string | Useful where the same premise could read multiple ways. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| market_use_case | string | Where this logline is intended to be used (query, pitch event, internal). |

#### Excluded

- Subplot detail
- Multiple POV lines
- Framework labels
- Tagline copy (distinct from logline per research)

---

### 1.4 Concept Page

**Writer-facing label:** Concept Page
**Internal repo mapping:** `ConceptPacket` in `models.py`; `concept_packet.schema.json`; existing fixtures.
**Scope:** Project-level. Decision-ready project document.

#### Required

| Field | Type | Notes |
|---|---|---|
| working_title | string | Current project label. |
| logline | string | Hook line for quick scanning. Exists in current `ConceptPacket`. |
| pitch | string | Exists in current `ConceptPacket`. |
| story_promise | string | What kind of reading experience the book promises. Maps to `reader_promise` in current model. |
| audience_target | string | Reader band and promise target. Maps to `target_audience`. |
| genre_lane | string | Market-facing genre/subgenre. Derivable from Blueprint `commercial_positioning.genre`. |
| trope_bundle | object | Must/prefer/avoid. Exists in current `ConceptPacket`. |
| differentiation | string | What makes this concept distinct. Exists in current `ConceptPacket`. |
| recommended_style_palette_id | StableId | Exists in current `ConceptPacket`. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| major_risks | array[string] | Likely craft or market vulnerabilities. Maps to `risk_flags` in current model. |
| core_conflict | string | Central conflict summary. From concept schema doc. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| greenlight_status | enum | approved / rejected / hold. Governance-facing. |
| vcp_score | number | Commercial viability score. From topic signal lineage. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| scoring_breakdown | object | Rubric sub-scores from concept evaluation. |
| rejected_alternatives | array[string] | Other concepts considered and why they were not selected. |

#### Excluded

- Framework-specific beat grids
- Full character sheets
- Scene-level planning at this stage

---

### 1.5 Theme Statement / Controlling Idea

**Writer-facing label:** Theme Statement
**Internal repo mapping:** Stored as `story_architecture.theme_statement` inside `NovelSpec`. No standalone schema.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| theme_question | string | The underlying human question the story explores. |
| controlling_idea_statement | string | The story's takeaway in one sentence. Maps to existing `theme_statement` in `StoryArchitecture`. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| counterforce_or_opposing_truth | string | The pressure or false belief the story contests. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| evidence_in_story | string | Where the theme is embodied in plot and character change. |

#### Excluded

- Literary-analysis paragraphs
- Moral lecture text
- Multi-page thematic essays

---

### 1.6 Market Positioning Note

**Writer-facing label:** Market Positioning
**Internal repo mapping:** `CommercialPositioning` in `models.py`, stored inside `NovelSpec.commercial_positioning`. Exists as embedded submodel.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| genre | string | Exists in `CommercialPositioning`. |
| subgenre | string | Exists in `CommercialPositioning`. |
| audience_segment | string | Exists in `CommercialPositioning`. |
| promise_statement | string | Exists in `CommercialPositioning`. Reader-facing label: Reader Promise. |
| tone_style_intent | string | Minimal style direction. Derivable from style controls but distinct as a positioning statement. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| trope_bundle | object | Must/prefer/avoid. Exists in `CommercialPositioning`. |
| comps_shape | array[string] | Exists in `CommercialPositioning`. |
| series_strategy | string | Exists in `CommercialPositioning`. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| comp_strategy_notes | string | How nearby books contextualize this one. |
| red_lines_or_taboo_constraints | array[string] | Content or market constraints. |

#### Advanced

| Field | Type | Notes |
|---|---|---|
| market_region | string | From topic signal schema doc. |
| audience_age_band | string | From novel spec schema doc. |

#### Excluded

- Live sales metrics as required fields
- Retailer rankings
- "Must be bestseller" language
- Platform-specific pricing

---

### 1.7 Comp Titles List

**Writer-facing label:** Comp Titles
**Internal repo mapping:** Referenced inside `CommercialPositioning.comps_shape` as a flat array of strings. No standalone schema.
**Scope:** Project-level.

#### Required

| Field | Type | Notes |
|---|---|---|
| comp_title | string | The comparison work. |
| author | string | Author of the comp. |
| year | integer | Publication year. |
| comparison_dimension | string | What the comp does: voice, audience, plot engine, tone, structure, market lane. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| why_this_comp | string | Short rationale. |
| contrast_rationale | string | How the submission differs from this comp. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| publisher | string | Publisher of the comp. |
| do_not_copy_notes | string | Guardrail for AI-assisted systems to prevent imitation drift. |

#### Excluded

- Star ratings
- Retailer links
- Fan-casting analogies
- Vague "same vibe" statements without dimension

---

### 1.8 One-Page Summary

**Writer-facing label:** One-Page Summary
**Internal repo mapping:** No standalone schema. Partially overlaps with synopsis concepts in publishing pack.
**Scope:** Project-level. Post-concept, pre-Blueprint or early planning.

#### Required

| Field | Type | Notes |
|---|---|---|
| setup | string | The opening condition. |
| inciting_incident | string | The turn that launches the story. |
| major_turns | array[string] | The main arc pivots (midpoint, escalation, pre-climax). |
| ending_resolution | string | How the arc resolves. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| primary_character_change | string | What materially changes in the protagonist. |
| full_ending_revealed | boolean | Must be true if this is used as a synopsis. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| theme_throughline | string | The governing idea as it emerges through the arc. |
| market_use_case | string | Query, proposal, internal alignment, export packet. |

#### Excluded

- Minor subplot summaries
- Every named character
- Full scene order (that is an outline, not a summary)

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)