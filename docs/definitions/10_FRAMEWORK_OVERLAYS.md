## Pack 9: Framework Overlays

**Purpose:** Overlays add framework-specific field sets to universal planning documents without replacing the base mode stack. They are configuration additions, not separate modes or document types.

**Pack type:** Overlay. Optional. Applied on top of any mode.

---

### 9.1 Framework Overlay Configuration

**Writer-facing label:** Story Structure Framework (in Story Controls)
**Internal repo mapping:** `StoryArchitecture.framework_id` and `framework_notes` in `NovelSpec`. `GoverningMatrix.framework_id` in chapter packets.
**Scope:** Project-level overlay on macro beat sheet and scene cards.

#### Required

| Field | Type | Notes |
|---|---|---|
| framework_id | string | Which framework: save_the_cat / snowflake / story_grid / heros_journey / three_act / custom. Exists in `StoryArchitecture`. |
| framework_label | string | Writer-facing name. |

#### Recommended

| Field | Type | Notes |
|---|---|---|
| beat_vocabulary | array[object] | Each: beat_name, beat_function, position_guidance. The framework's specific beat labels mapped onto the universal macro beat sheet. |
| framework_notes | string | Exists. How the framework is being applied. |
| validation_additions | array[string] | Additional checks the framework requires. |

#### Optional

| Field | Type | Notes |
|---|---|---|
| genre_taxonomy | object | Framework-specific genre classification (e.g., Save the Cat genre types). |
| diagnostic_fields | array[object] | Framework-specific diagnostic fields added to scene cards (e.g., Story Grid value shifts). |

#### Excluded

- Standalone framework-specific schemas that duplicate the universal beat sheet
- Framework-specific modes (each framework is an overlay, not its own mode)
- Requiring every project to fill every beat vocabulary from every framework

---

### 9.2 Per-Framework Beat Mappings

Not separate documents. These are preset configurations that populate the universal macro beat sheet with framework-specific labels.

**Three-Act (default preset):** Opening, catalyst/inciting incident, first plot point, midpoint, second plot point, climax, resolution.

**Save the Cat:** Opening Image, Theme Stated, Setup, Catalyst, Debate, Break into Two, B Story, Fun and Games, Midpoint, Bad Guys Close In, All Is Lost, Dark Night of the Soul, Break into Three, Finale, Final Image.

**Hero's Journey:** Ordinary World, Call to Adventure, Refusal of the Call, Meeting the Mentor, Crossing the Threshold, Tests/Allies/Enemies, Approach to Inmost Cave, Ordeal, Reward, The Road Back, Resurrection, Return with the Elixir.

**Story Grid:** Adds Foolscap Global Story Grid fields, controlling idea, genre classification, value shifts per scene, and five commandments of storytelling per unit.

**Snowflake:** Not a beat map but a multi-step generation sequence. Functions more like a planning mode overlay: one-sentence summary, one-paragraph summary, per-character synopsis, one-page plot summary, per-character page, four-page synopsis, per-scene expansion.

---


## See also

- [Field Definition Package Index](00_FIELD_DEFINITION_PACKAGE_INDEX.md)
- [Shared Field Governance](01_SHARED_FIELD_GOVERNANCE.md)