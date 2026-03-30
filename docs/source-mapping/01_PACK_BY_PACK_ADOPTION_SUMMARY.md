# Pack-by-Pack Adoption Summary

> **Purpose:** For each of the 10 packs, summarize what source items feed it, what was adopted, deferred, rejected, kept as support-only, and what still needs verification.
>
> **Date:** 2026-03-30

---

## Roll-up

| Pack | Assigned source items | Destination-layer mix | Verification status |
|---|---:|---|---|
| **01 — Project Foundation** | 4 | 4 template-support sources | No unresolved verification |
| **02 — Structure Planning** | 1 | 1 template-support source | No unresolved verification |
| **03 — Character** | 1 | 1 example seed | No unresolved verification |
| **04 — World / Setting / Research** | 1 | 1 template-support source | No unresolved verification |
| **05 — Continuity Ledger** | 3 | 1 template support, 1 document support source, 1 example | No unresolved verification |
| **06 — Editorial Assessment + Revision Plan** | 5 | 3 template support, 1 document support source, 1 example | No unresolved verification |
| **07 — Series Bible** | 0 | No source inputs from the audited reservoirs | No unresolved verification |
| **08 — Workflow Mode Bundles** | 1 | 1 internal-only Library Asset | No unresolved verification |
| **09 — Framework Overlays** | 169 | 8 Definition, 86 Library Assets, 75 archive / duplicate / stale / non-adopted | Hold-2 items intentionally deferred, not ambiguous |
| **10 — Publishing / Submission** | 0 | No source inputs from the audited reservoirs | No unresolved verification |
| **Pack-unassigned process-era archive items** | 15 | 15 archive / stale / non-adopted items | No unresolved verification |

**Important repo-truth note:** the 10 pack counts sum to **185** because **15 inventoried items are intentionally pack-unassigned process-era archive material**. The gap is real and deliberate, not a counting defect.

---

## 01 — Project Foundation Pack

**Definition targets:** `seed_note.md`, `premise.md`, `logline.md`, `concept_page.md`, `theme_statement.md`, `market_positioning_note.md`, `comp_titles_list.md`, `one_page_summary.md`

**Source items assigned to this pack:** 4

**What feeds the pack:** Legacy Blueprint, concept, seed, and topic-signal schemas that directly shape the Pack 1 templates.

### Template support

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Novel Spec (Blueprint) Schema | `docs/schemas/novel_spec.md` | Use as support source | `docs/templates/01_project_foundation/concept_page.md`, `docs/templates/01_project_foundation/one_page_summary.md` |
| Concept Packet Schema | `docs/schemas/packet_concept.md` | Use as support source | `docs/templates/01_project_foundation/concept_page.md` |
| Seed Packet Schema | `docs/schemas/packet_seed.md` | Use as support source | `docs/templates/01_project_foundation/story_seed.md` |
| Topic Signal Schema | `docs/schemas/topic_signal.md` | Use as support source | `docs/templates/01_project_foundation/market_positioning.md` |

**Adopted directly:** None.

**Deferred / rejected / support-only remainder:** None beyond the template-support sources above.

**Still needs verification:** None.

---

## 02 — Structure Planning Pack

**Definition targets:** `structural_signpost_sheet.md`, `macro_beat_sheet.md`, `plotline_subplot_map.md`, `chapter_outline.md`, `scene_card.md`, `scene_brief.md`

**Source items assigned to this pack:** 1

**What feeds the pack:** The legacy chapter packet schema provides template-level structure for chapter and scene planning.

### Template support

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Chapter Packet Schema | `docs/schemas/chapter_packet.md` | Use as support source | `docs/templates/02_structure_planning/chapter_outline.md`, `docs/templates/02_structure_planning/scene_brief.md` |

**Adopted directly:** None.

**Deferred / rejected / support-only remainder:** None beyond the template-support source above.

**Still needs verification:** None.

---

## 03 — Character Pack

**Definition targets:** `character_document.md`, `relationship_profile.md`, `cast_dossier.md`

**Source items assigned to this pack:** 1

**What feeds the pack:** One extracted persona precursor bundle, retained strictly as an example seed.

### Example

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Persona System Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/persona_system_precursor_bundle.json` | Use as example seed | Example companion for `docs/templates/03_character/character_document.md` |

**Adopted directly:** None.

**Deferred / rejected / support-only remainder:** None.

**Still needs verification:** None.

---

## 04 — World / Setting / Research Pack

**Definition targets:** `world_document.md`, `world_rule_profile.md`, `location_sheet.md`, `research_packet.md`, `culture_faction_sheet.md`

**Source items assigned to this pack:** 1

**What feeds the pack:** The legacy research packet schema provides template-level structure for research notes.

### Template support

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Research Packet Schema | `docs/schemas/packet_research.md` | Use as support source | `docs/templates/04_world_setting_research/research_notes.md` |

**Adopted directly:** None.

**Deferred / rejected / support-only remainder:** None beyond the template-support source above.

**Still needs verification:** None.

---

## 05 — Continuity Ledger Pack

**Definition targets:** `continuity_ledger.md`, `timeline_tracker.md`, `setup_payoff_tracker.md`, `unresolved_thread_tracker.md`

**Source items assigned to this pack:** 3

**What feeds the pack:** One continuity template-support schema, one rewrite-required continuity support source, and one example seed.

### Template support

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Continuity Ledger Schema | `docs/schemas/continuity_ledger.md` | Use as support source | `docs/templates/05_continuity_ledger/continuity_ledger.md` |

### Document support source

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Speaker Signatures (Continuity) | `done/production_extraction_layer_v2/assets/framework_populated/continuity_qa/CQA-SPEAKER-SIGNATURES-V1.json` | Promote after rewrite | Continuity Ledger document family |

### Example

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Continuity Checkpoint Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/continuity_checkpoint_bundle.json` | Use as example seed | Example companion for `docs/templates/05_continuity_ledger/continuity_ledger.md` |

**Adopted directly:** None.

**Deferred:** The document support source requires rewrite before use.

**Rejected / support-only remainder:** None beyond the items above.

**Still needs verification:** None.

---

## 06 — Editorial Assessment + Revision Plan Pack

**Definition targets:** `editorial_assessment.md`, `beta_feedback_memo.md`, `reverse_outline.md`, `revision_plan.md`, `revision_pass_brief.md`, `scene_surgery_worksheet.md`

**Source items assigned to this pack:** 5

**What feeds the pack:** Three template-support schemas, one rewrite-required document support source, and one example seed.

### Template support

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Feedback Packet Schema | `docs/schemas/packet_feedback.md` | Use as support source | `docs/templates/06_editorial_assessment_revision_plan/editorial_assessment.md`, `docs/templates/06_editorial_assessment_revision_plan/beta_feedback.md` |
| Editorial Review Results Schema | `docs/schemas/qa_results.md` | Use as support source | `docs/templates/06_editorial_assessment_revision_plan/editorial_assessment.md` |
| Revision Packet Schema | `docs/schemas/revision_packet.md` | Use as support source | `docs/templates/06_editorial_assessment_revision_plan/revision_plan.md`, `docs/templates/06_editorial_assessment_revision_plan/revision_pass_brief.md` |

### Document support source

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Revision Precedents | `libraries/repair_precedents/revision_precedents.json` | Promote after rewrite | Revision Plan / Editorial Assessment document family |

### Example

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Editorial Evaluation Fixture Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/qa_evaluation_fixture_bundle.json` | Use as example seed | Example companion for `docs/templates/06_editorial_assessment_revision_plan/editorial_assessment.md` |

**Adopted directly:** None.

**Deferred:** The document support source requires rewrite before use.

**Rejected / support-only remainder:** None beyond the items above.

**Still needs verification:** None.

---

## 07 — Series Bible Pack

**Definition targets:** `series_bible.md`, `recurring_character_bible_entry.md`, `series_arc_outline.md`

**Source items assigned to this pack:** 0

**What feeds the pack:** No source items from the designated reservoirs directly feed this pack.

**Adopted / deferred / rejected / support-only:** None from the audited source layer.

This pack's definitions and templates are authored from first principles in the definition layer, not derived from legacy source material.

**Still needs verification:** None.

---

## 08 — Workflow Mode Bundles (Support Layer)

**Definition targets:** `mode_configuration_record.md`, `per_mode_document_stack.md`

**Source items assigned to this pack:** 1

**What feeds the pack:** One internal-only workflow prompt registry retained as support/configuration material.

### Internal-only Library Asset

| Source Item | Source Path | Promotion Action | Notes |
|---|---|---|---|
| Prompt Registry | `done/production_extraction_layer_v2/assets/runtime_prompt_assets/novelwriter_pipeline_prompt_registry_v1.json` | Keep internal only | Internal prompt registry; supports workflow mode configuration as an internal reference |

**Adopted directly:** None.

**Deferred:** Remains support/configuration only.

**Rejected / support-only remainder:** None beyond the internal-only Library Asset above.

**Still needs verification:** None.

---

## 09 — Framework Overlays (Support Layer)

**Definition targets:** `framework_overlay_configuration.md`, `per_framework_beat_mappings.md`

**Source items assigned to this pack:** 169

**What feeds the pack:** Wave 1 schema support, Wave 2 editorial packs / genre bundles / style presets, Wave 3 unique overlay assets, Wave 3 enrichment sources, and resolved duplicate-format extracts.

### Pack 9 roll-up

| Category | Count | What it covers |
|---|---:|---|
| **Definition** | 8 | Style palette schema plus 7 editorial schema skeletons supporting the framework-overlay definition |
| **Adopt now as Library Asset** | 70 | 6 editorial packs, 30 genre bundles, 34 style presets |
| **Adopt after rewrite as Library Asset** | 4 | Unique Wave 3 assets not yet present in `libraries/` |
| **Library Asset support-only sources** | 8 | Enrichment, evidence, and precursor bundles that remain upstream support for overlay assets |
| **Internal-only Library Assets** | 4 | Deferred support/config items retained for internal-only Pack 9 use |
| **Archive / duplicate / stale / non-adopted** | 75 | 5 non-adopted navigation/manifest items, 6 direct duplicate copies, 64 duplicate-format JSON extracts |
| **Total** | **169** | |

### Definition

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Style Palette Schema | `docs/schemas/style_palette.md` | Use as support source | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| Editorial Asset Base Schema | `docs/schema-skeletons/01_editorial_asset_base_schema.md` | Use as support source | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| Scene Lexicon Pack Schema | `docs/schema-skeletons/02_scene_lexicon_pack_schema.md` | Use as support source | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| Diction Pack Schema | `docs/schema-skeletons/03_diction_pack_schema.md` | Use as support source | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| Editorial Rule Pack Schema | `docs/schema-skeletons/04_editorial_rule_pack_schema.md` | Use as support source | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| Voice Pack Schema | `docs/schema-skeletons/05_voice_pack_schema.md` | Use as support source | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| Phrase Pattern Pack Schema | `docs/schema-skeletons/06_phrase_pattern_pack_schema.md` | Use as support source | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| Editorial Asset Registry Schema | `docs/schema-skeletons/07_editorial_asset_registry_schema.md` | Use as support source | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |

### Adopted now as Library Assets

| Group | Count | Primary sources |
|---|---:|---|
| Editorial packs | 6 | `libraries/editorial_packs/*` production-ready primaries |
| Genre bundles | 30 | `libraries/genre_bundles/*.md` Markdown primaries |
| Style presets | 34 | `libraries/style_presets/*.md` Markdown primaries |

### Adopt after rewrite as Library Assets

| Source Item | Source Path | Promotion Action | Specific Target |
|---|---|---|---|
| Semantic Core Diction Pack | `done/production_extraction_layer_v2/assets/framework_populated/diction_pack/DP-SEMANTIC-CORE-V1.json` | Promote after rewrite | Framework overlay Library Asset set |
| Semantic Dialogue Phrase Patterns | `done/production_extraction_layer_v2/assets/framework_populated/phrase_pattern_pack/PPP-SEMANTIC-DIALOGUE-V1.json` | Promote after rewrite | Framework overlay Library Asset set |
| Dialogue Exchange Scene Lexicon | `done/production_extraction_layer_v2/assets/framework_populated/scene_lexicon_pack/SLX-DIALOGUE-EXCHANGE-V1.json` | Promote after rewrite | Framework overlay Library Asset set |
| Semantic Voice Archetypes | `done/production_extraction_layer_v2/assets/framework_populated/voice_pack/VP-SEMANTIC-ARCHETYPE-V1.json` | Promote after rewrite | Framework overlay Library Asset set |

### Library Asset support-only sources

| Source Item | Source Path | Priority | Notes |
|---|---|---|---|
| Diction Pack Enrichment Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/diction_pack_enrichment_bundle.json` | Next | Enrichment material for diction overlay population |
| Narrative Graph Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/narrative_graph_precursor_bundle.json` | Next | Precursor data for narrative graph Library Asset development |
| Scene Lexicon Enrichment Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/scene_lexicon_pack_enrichment_bundle.json` | Next | Enrichment material for scene lexicon overlay population |
| Voice Pack Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/voice_pack_precursor_bundle.json` | Next | Precursor data for voice pack Library Asset enrichment |
| Diction Pack Evidence Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/diction_pack_evidence_bundle.json` | Later | Research-grade evidence for diction asset decisions |
| Scene Database Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/omnibus_scene_database_precursor_bundle.json` | Later | Large precursor dataset for scene lexicon enrichment |
| Phrase Pattern Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/phrase_pattern_pack_precursor_bundle.json` | Later | Precursor data for phrase-pattern asset enrichment |
| Scene Lexicon Evidence Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/scene_lexicon_evidence_bundle.json` | Later | Research-grade evidence for scene-lexicon asset decisions |

### Internal-only Library Assets

| Source Item | Source Path | Priority | Notes |
|---|---|---|---|
| Editorial Schema Blueprints | `done/production_extraction_layer_v2/assets/framework_operationalized/editorial_schema_blueprints_v1.json` | Next | Internal framework reference for how editorial schemas are built |
| Pack Build Framework | `done/production_extraction_layer_v2/assets/framework_operationalized/pack_build_framework_v1.json` | Later | Internal build-process framework |
| Story Similarity (Hold 2) | `done/production_extraction_layer_v2/assets/framework_populated/narrative_graph/NG-HOLD2-STORY-SIMILARITY-V1.json` | Later | Held for future evaluation |
| Story Similarity Evaluation (Hold 2) | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/story_similarity_evaluation_bundle__hold_2.json` | Later | Held evaluation bundle pending future review |

### Archive / duplicate / stale / non-adopted

| Group | Count | Treatment |
|---|---:|---|
| Non-adopted navigation / manifest items | 5 | Keep internal only as traceability material, not as Library Assets |
| Direct duplicate asset copies | 6 | Primary source is the corresponding `libraries/editorial_packs/*` file |
| Genre bundle JSON extracts | 30 | Secondary / archive copies of the primary Markdown genre bundles |
| Style preset JSON extracts | 34 | Secondary / archive copies of the primary Markdown style presets |

**Still needs verification:** None. Hold-2 items remain intentionally deferred, but no duplicate, primary/secondary, or pack-assignment ambiguity remains.

---

## 10 — Publishing / Submission Pack

**Definition targets:** `query_letter.md`, `synopsis.md`, `back_cover_blurb.md`, `metadata_sheet.md`, `comp_title_sheet_publishing.md`, `submission_tracker.md`, `export_package_checklist.md`, `distribution_checklist.md`

**Source items assigned to this pack:** 0

**What feeds the pack:** No source items from the designated reservoirs directly feed this pack.

**Adopted / deferred / rejected / support-only:** None from the audited source layer.

This pack's definitions and templates are authored from first principles in the definition layer, not derived from legacy source material.

**Still needs verification:** None.

---

## Pack-Unassigned Process-Era Archive Items

These **15** items are inventoried in the mapping layer but are not assigned to any pack because they are process-era or superseded archive material rather than pack inputs:

- `done/production_extraction_layer_v2/README.md`
- `done/production_extraction_layer_v2/completion_manifest.json`
- `done/production_extraction_layer_v2/assets/framework_operationalized/file_system_governance_v1.json`
- `done/production_extraction_layer_v2/assets/framework_operationalized/supplemental_extraction_framework_v1.json`
- `done/production_extraction_layer_v2/reports/*` (11 files)

They remain fully inventoried in the master matrix, queue, and archive list, but they do not feed a pack.
