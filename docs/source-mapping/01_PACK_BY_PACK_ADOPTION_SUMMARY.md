# Pack-by-Pack Adoption Summary

> **Purpose:** For each of the 10 packs, summarize what source items feed it, what was adopted, deferred, rejected, kept as support only, and what still needs verification.
>
> **Date:** 2026-03-30

---

## 01 — Project Foundation Pack

**Definition targets:** `seed_note.md`, `premise.md`, `logline.md`, `concept_page.md`, `theme_statement.md`, `market_positioning_note.md`, `comp_titles_list.md`, `one_page_summary.md`

**Source items feeding this pack:** 4

### Support Only (support source or example seed)

| Source Item | Source Path | Action | Target |
|-----------|-----------|--------|--------|
| Novel Spec (Blueprint) Schema | `docs/schemas/novel_spec.md` | Use as support source | concept_page.md, one_page_summary.md |
| Concept Packet Schema | `docs/schemas/packet_concept.md` | Use as support source | concept_page.md |
| Seed Packet Schema | `docs/schemas/packet_seed.md` | Use as support source | seed_note.md |
| Topic Signal Schema | `docs/schemas/topic_signal.md` | Use as support source | market_positioning_note.md |

---

## 02 — Structure Planning Pack

**Definition targets:** `structural_signpost_sheet.md`, `macro_beat_sheet.md`, `plotline_subplot_map.md`, `chapter_outline.md`, `scene_card.md`, `scene_brief.md`

**Source items feeding this pack:** 1

### Support Only (support source or example seed)

| Source Item | Source Path | Action | Target |
|-----------|-----------|--------|--------|
| Chapter Packet Schema | `docs/schemas/chapter_packet.md` | Use as support source | chapter_outline.md, scene_brief.md |

---

## 03 — Character Pack

**Definition targets:** `character_document.md`, `relationship_profile.md`, `cast_dossier.md`

**Source items feeding this pack:** 1

### Support Only (support source or example seed)

| Source Item | Source Path | Action | Target |
|-----------|-----------|--------|--------|
| Persona System Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/persona_system_precursor_bundle.json` | Use as example seed | character_document.md |

---

## 04 — World / Setting / Research Pack

**Definition targets:** `world_document.md`, `world_rule_profile.md`, `location_sheet.md`, `research_packet.md`, `culture_faction_sheet.md`

**Source items feeding this pack:** 1

### Support Only (support source or example seed)

| Source Item | Source Path | Action | Target |
|-----------|-----------|--------|--------|
| Research Packet Schema | `docs/schemas/packet_research.md` | Use as support source | research_packet.md |

---

## 05 — Continuity Ledger Pack

**Definition targets:** `continuity_ledger.md`, `timeline_tracker.md`, `setup_payoff_tracker.md`, `unresolved_thread_tracker.md`

**Source items feeding this pack:** 3

### Adopted (Promote directly or after rewrite)

| Source Item | Source Path | Promotion Action | Target |
|-----------|-----------|-----------------|--------|
| Speaker Signatures (Continuity) | `done/production_extraction_layer_v2/assets/framework_populated/continuity_qa/CQA-SPEAKER-SIGNATURES-V1.json` | Promote after rewrite | continuity_ledger.md |

### Support Only (support source or example seed)

| Source Item | Source Path | Action | Target |
|-----------|-----------|--------|--------|
| Continuity Ledger Schema | `docs/schemas/continuity_ledger.md` | Use as support source | continuity_ledger.md |
| Continuity Checkpoint Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/continuity_checkpoint_bundle.json` | Use as example seed | continuity_ledger.md |

---

## 06 — Editorial Assessment + Revision Plan Pack

**Definition targets:** `editorial_assessment.md`, `beta_feedback_memo.md`, `reverse_outline.md`, `revision_plan.md`, `revision_pass_brief.md`, `scene_surgery_worksheet.md`

**Source items feeding this pack:** 5

### Adopted (Promote directly or after rewrite)

| Source Item | Source Path | Promotion Action | Target |
|-----------|-----------|-----------------|--------|
| Revision Precedents | `libraries/repair_precedents/revision_precedents.json` | Promote after rewrite | revision_plan.md, editorial_assessment.md |

### Support Only (support source or example seed)

| Source Item | Source Path | Action | Target |
|-----------|-----------|--------|--------|
| Feedback Packet Schema | `docs/schemas/packet_feedback.md` | Use as support source | editorial_assessment.md, beta_feedback_memo.md |
| Editorial Review Results Schema | `docs/schemas/qa_results.md` | Use as support source | editorial_assessment.md |
| Revision Packet Schema | `docs/schemas/revision_packet.md` | Use as support source | revision_plan.md, revision_pass_brief.md |
| Editorial Evaluation Fixture Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/qa_evaluation_fixture_bundle.json` | Use as example seed | editorial_assessment.md |

---

## 07 — Series Bible Pack

**Definition targets:** `series_bible.md`, `recurring_character_bible_entry.md`, `series_arc_outline.md`

**Source items feeding this pack:** 0

**No source items from the designated reservoirs directly feed this pack.**

This pack's definitions and templates are authored from first principles in the definition layer, not derived from legacy source material.

---

## 08 — Workflow Mode Bundles (Support Layer)

**Definition targets:** `mode_configuration_record.md`, `per_mode_document_stack.md`

**Source items feeding this pack:** 1

### Deferred (Keep internal only)

| Source Item | Source Path | Notes |
|-----------|-----------|-------|
| Prompt Registry | `done/production_extraction_layer_v2/assets/runtime_prompt_assets/novelwriter_pipeline_prompt_registry_v1.json` | Internal prompt registry; supports workflow mode configuration as engine-layer reference |

---

## 09 — Framework Overlays (Support Layer)

**Definition targets:** `framework_overlay_configuration.md`, `per_framework_beat_mappings.md`

**Source items feeding this pack:** 169

### Adopted (Promote directly or after rewrite)

| Source Item | Source Path | Promotion Action | Target |
|-----------|-----------|-----------------|--------|
| Global Diction Signals | `libraries/editorial_packs/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | Promote directly | framework_overlay_configuration.md |
| Semantic Gating Editorial Rules | `libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | Promote directly | framework_overlay_configuration.md |
| Narrative Interaction Motifs | `libraries/editorial_packs/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | Promote directly | framework_overlay_configuration.md |
| Scene Move Phrase Patterns | `libraries/editorial_packs/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | Promote directly | framework_overlay_configuration.md |
| Global Scene Signals | `libraries/editorial_packs/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | Promote directly | framework_overlay_configuration.md |
| Dialogue Behavior Voice Pack | `libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | Promote directly | framework_overlay_configuration.md |
| Adventure Action Genre Bundle | `libraries/genre_bundles/gb_adventure_action_v1.md` | Promote directly | framework_overlay_configuration.md |
| Crime Police Procedural Genre Bundle | `libraries/genre_bundles/gb_crime_police_procedural_v1.md` | Promote directly | framework_overlay_configuration.md |
| Fantasy Dark Genre Bundle | `libraries/genre_bundles/gb_fantasy_dark_v1.md` | Promote directly | framework_overlay_configuration.md |
| Fantasy Epic Genre Bundle | `libraries/genre_bundles/gb_fantasy_epic_v1.md` | Promote directly | framework_overlay_configuration.md |
| Fantasy Fairytale Genre Bundle | `libraries/genre_bundles/gb_fantasy_fairytale_v1.md` | Promote directly | framework_overlay_configuration.md |
| Fantasy Romantic Genre Bundle | `libraries/genre_bundles/gb_fantasy_romantic_v1.md` | Promote directly | framework_overlay_configuration.md |
| Fantasy Sword Sorcery Genre Bundle | `libraries/genre_bundles/gb_fantasy_sword_sorcery_v1.md` | Promote directly | framework_overlay_configuration.md |
| Fantasy Urban Genre Bundle | `libraries/genre_bundles/gb_fantasy_urban_v1.md` | Promote directly | framework_overlay_configuration.md |
| Historical Saga Genre Bundle | `libraries/genre_bundles/gb_historical_saga_v1.md` | Promote directly | framework_overlay_configuration.md |
| Horror Gothic Genre Bundle | `libraries/genre_bundles/gb_horror_gothic_v1.md` | Promote directly | framework_overlay_configuration.md |
| Horror Supernatural Genre Bundle | `libraries/genre_bundles/gb_horror_supernatural_v1.md` | Promote directly | framework_overlay_configuration.md |
| Literary Character Genre Bundle | `libraries/genre_bundles/gb_literary_character_v1.md` | Promote directly | framework_overlay_configuration.md |
| Mystery Classical Whodunit Genre Bundle | `libraries/genre_bundles/gb_mystery_classical_whodunit_v1.md` | Promote directly | framework_overlay_configuration.md |
| Mystery Cozy Genre Bundle | `libraries/genre_bundles/gb_mystery_cozy_v1.md` | Promote directly | framework_overlay_configuration.md |
| Mystery Noir Genre Bundle | `libraries/genre_bundles/gb_mystery_noir_v1.md` | Promote directly | framework_overlay_configuration.md |
| Romance Contemporary Genre Bundle | `libraries/genre_bundles/gb_romance_contemporary_v1.md` | Promote directly | framework_overlay_configuration.md |
| Romance Historical Genre Bundle | `libraries/genre_bundles/gb_romance_historical_v1.md` | Promote directly | framework_overlay_configuration.md |
| Romance Paranormal Genre Bundle | `libraries/genre_bundles/gb_romance_paranormal_v1.md` | Promote directly | framework_overlay_configuration.md |
| Romance Romcom Genre Bundle | `libraries/genre_bundles/gb_romance_romcom_v1.md` | Promote directly | framework_overlay_configuration.md |
| Romance Suspense Genre Bundle | `libraries/genre_bundles/gb_romance_suspense_v1.md` | Promote directly | framework_overlay_configuration.md |
| Scifi Dystopian Genre Bundle | `libraries/genre_bundles/gb_scifi_dystopian_v1.md` | Promote directly | framework_overlay_configuration.md |
| Scifi First Contact Genre Bundle | `libraries/genre_bundles/gb_scifi_first_contact_v1.md` | Promote directly | framework_overlay_configuration.md |
| Scifi Hard Genre Bundle | `libraries/genre_bundles/gb_scifi_hard_v1.md` | Promote directly | framework_overlay_configuration.md |
| Scifi Military Genre Bundle | `libraries/genre_bundles/gb_scifi_military_v1.md` | Promote directly | framework_overlay_configuration.md |
| Scifi Near Future Genre Bundle | `libraries/genre_bundles/gb_scifi_near_future_v1.md` | Promote directly | framework_overlay_configuration.md |
| Scifi Space Opera Genre Bundle | `libraries/genre_bundles/gb_scifi_space_opera_v1.md` | Promote directly | framework_overlay_configuration.md |
| Thriller Domestic Genre Bundle | `libraries/genre_bundles/gb_thriller_domestic_v1.md` | Promote directly | framework_overlay_configuration.md |
| Thriller Espionage Genre Bundle | `libraries/genre_bundles/gb_thriller_espionage_v1.md` | Promote directly | framework_overlay_configuration.md |
| Thriller Psychological Genre Bundle | `libraries/genre_bundles/gb_thriller_psychological_v1.md` | Promote directly | framework_overlay_configuration.md |
| Ya Fantasy Genre Bundle | `libraries/genre_bundles/gb_ya_fantasy_v1.md` | Promote directly | framework_overlay_configuration.md |
| Adventurous Swift Style Preset | `libraries/style_presets/sp_adventurous_swift_v1.md` | Promote directly | framework_overlay_configuration.md |
| Bleak Stark Style Preset | `libraries/style_presets/sp_bleak_stark_v1.md` | Promote directly | framework_overlay_configuration.md |
| Calm Assured Style Preset | `libraries/style_presets/sp_calm_assured_v1.md` | Promote directly | framework_overlay_configuration.md |
| Cinematic Fast Style Preset | `libraries/style_presets/sp_cinematic_fast_v1.md` | Promote directly | framework_overlay_configuration.md |
| Cozy Warm Style Preset | `libraries/style_presets/sp_cozy_warm_v1.md` | Promote directly | framework_overlay_configuration.md |
| Dark Elegant Style Preset | `libraries/style_presets/sp_dark_elegant_v1.md` | Promote directly | framework_overlay_configuration.md |
| Deep Pov Intimate Style Preset | `libraries/style_presets/sp_deep_pov_intimate_v1.md` | Promote directly | framework_overlay_configuration.md |
| Dialogue Forward Style Preset | `libraries/style_presets/sp_dialogue_forward_v1.md` | Promote directly | framework_overlay_configuration.md |
| Distant Observational Style Preset | `libraries/style_presets/sp_distant_observational_v1.md` | Promote directly | framework_overlay_configuration.md |
| Epic Lyrical Style Preset | `libraries/style_presets/sp_epic_lyrical_v1.md` | Promote directly | framework_overlay_configuration.md |
| Genteel Precise Style Preset | `libraries/style_presets/sp_genteel_precise_v1.md` | Promote directly | framework_overlay_configuration.md |
| Heroic Classic Style Preset | `libraries/style_presets/sp_heroic_classic_v1.md` | Promote directly | framework_overlay_configuration.md |
| Highstakes Pulsing Style Preset | `libraries/style_presets/sp_highstakes_pulsing_v1.md` | Promote directly | framework_overlay_configuration.md |
| Historical Formal Style Preset | `libraries/style_presets/sp_historical_formal_v1.md` | Promote directly | framework_overlay_configuration.md |
| Hopeful Inspiring Style Preset | `libraries/style_presets/sp_hopeful_inspiring_v1.md` | Promote directly | framework_overlay_configuration.md |
| Introspective Literary Style Preset | `libraries/style_presets/sp_introspective_literary_v1.md` | Promote directly | framework_overlay_configuration.md |
| Lively Conversational Style Preset | `libraries/style_presets/sp_lively_conversational_v1.md` | Promote directly | framework_overlay_configuration.md |
| Meditative Poetic Style Preset | `libraries/style_presets/sp_meditative_poetic_v1.md` | Promote directly | framework_overlay_configuration.md |
| Moody Gothic Style Preset | `libraries/style_presets/sp_moody_gothic_v1.md` | Promote directly | framework_overlay_configuration.md |
| Mystic Shimmering Style Preset | `libraries/style_presets/sp_mystic_shimmering_v1.md` | Promote directly | framework_overlay_configuration.md |
| Noir Gritty Style Preset | `libraries/style_presets/sp_noir_gritty_v1.md` | Promote directly | framework_overlay_configuration.md |
| Occult Eerie Style Preset | `libraries/style_presets/sp_occult_eerie_v1.md` | Promote directly | framework_overlay_configuration.md |
| Reportorial Clear Style Preset | `libraries/style_presets/sp_reportorial_clear_v1.md` | Promote directly | framework_overlay_configuration.md |
| Rich Barroque Style Preset | `libraries/style_presets/sp_rich_barroque_v1.md` | Promote directly | framework_overlay_configuration.md |
| Romcom Bright Style Preset | `libraries/style_presets/sp_romcom_bright_v1.md` | Promote directly | framework_overlay_configuration.md |
| Rugged Pragmatic Style Preset | `libraries/style_presets/sp_rugged_pragmatic_v1.md` | Promote directly | framework_overlay_configuration.md |
| Satirical Breezy Style Preset | `libraries/style_presets/sp_satirical_breezy_v1.md` | Promote directly | framework_overlay_configuration.md |
| Sparse Minimal Style Preset | `libraries/style_presets/sp_sparse_minimal_v1.md` | Promote directly | framework_overlay_configuration.md |
| Speculative Precise Style Preset | `libraries/style_presets/sp_speculative_precise_v1.md` | Promote directly | framework_overlay_configuration.md |
| Sultry Intimate Style Preset | `libraries/style_presets/sp_sultry_intimate_v1.md` | Promote directly | framework_overlay_configuration.md |
| Suspense Clipped Style Preset | `libraries/style_presets/sp_suspense_clipped_v1.md` | Promote directly | framework_overlay_configuration.md |
| Tense Lean Style Preset | `libraries/style_presets/sp_tense_lean_v1.md` | Promote directly | framework_overlay_configuration.md |
| Whimsical Singsong Style Preset | `libraries/style_presets/sp_whimsical_singsong_v1.md` | Promote directly | framework_overlay_configuration.md |
| Wonder Bright Style Preset | `libraries/style_presets/sp_wonder_bright_v1.md` | Promote directly | framework_overlay_configuration.md |
| Semantic Core Diction Pack | `done/production_extraction_layer_v2/assets/framework_populated/diction_pack/DP-SEMANTIC-CORE-V1.json` | Promote after rewrite | framework_overlay_configuration.md |
| Semantic Dialogue Phrase Patterns | `done/production_extraction_layer_v2/assets/framework_populated/phrase_pattern_pack/PPP-SEMANTIC-DIALOGUE-V1.json` | Promote after rewrite | framework_overlay_configuration.md |
| Dialogue Exchange Scene Lexicon | `done/production_extraction_layer_v2/assets/framework_populated/scene_lexicon_pack/SLX-DIALOGUE-EXCHANGE-V1.json` | Promote after rewrite | framework_overlay_configuration.md |
| Semantic Voice Archetypes | `done/production_extraction_layer_v2/assets/framework_populated/voice_pack/VP-SEMANTIC-ARCHETYPE-V1.json` | Promote after rewrite | framework_overlay_configuration.md |

### Support Only (support source or example seed)

| Source Item | Source Path | Action | Target |
|-----------|-----------|--------|--------|
| Style Palette Schema | `docs/schemas/style_palette.md` | Use as support source | framework_overlay_configuration.md |
| Editorial Asset Base Schema | `docs/schema-skeletons/01_editorial_asset_base_schema.md` | Use as support source | framework_overlay_configuration.md |
| Scene Lexicon Pack Schema | `docs/schema-skeletons/02_scene_lexicon_pack_schema.md` | Use as support source | framework_overlay_configuration.md |
| Diction Pack Schema | `docs/schema-skeletons/03_diction_pack_schema.md` | Use as support source | framework_overlay_configuration.md |
| Editorial Rule Pack Schema | `docs/schema-skeletons/04_editorial_rule_pack_schema.md` | Use as support source | framework_overlay_configuration.md |
| Voice Pack Schema | `docs/schema-skeletons/05_voice_pack_schema.md` | Use as support source | framework_overlay_configuration.md |
| Phrase Pattern Pack Schema | `docs/schema-skeletons/06_phrase_pattern_pack_schema.md` | Use as support source | framework_overlay_configuration.md |
| Editorial Asset Registry Schema | `docs/schema-skeletons/07_editorial_asset_registry_schema.md` | Use as support source | framework_overlay_configuration.md |
| Adventure Action Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_adventure_action_v1.json` | Use as support source | framework_overlay_configuration.md |
| Crime Police Procedural Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_crime_police_procedural_v1.json` | Use as support source | framework_overlay_configuration.md |
| Fantasy Dark Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_dark_v1.json` | Use as support source | framework_overlay_configuration.md |
| Fantasy Epic Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_epic_v1.json` | Use as support source | framework_overlay_configuration.md |
| Fantasy Fairytale Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_fairytale_v1.json` | Use as support source | framework_overlay_configuration.md |
| Fantasy Romantic Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_romantic_v1.json` | Use as support source | framework_overlay_configuration.md |
| Fantasy Sword Sorcery Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_sword_sorcery_v1.json` | Use as support source | framework_overlay_configuration.md |
| Fantasy Urban Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_urban_v1.json` | Use as support source | framework_overlay_configuration.md |
| Historical Saga Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_historical_saga_v1.json` | Use as support source | framework_overlay_configuration.md |
| Horror Gothic Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_horror_gothic_v1.json` | Use as support source | framework_overlay_configuration.md |
| Horror Supernatural Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_horror_supernatural_v1.json` | Use as support source | framework_overlay_configuration.md |
| Literary Character Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_literary_character_v1.json` | Use as support source | framework_overlay_configuration.md |
| Mystery Classical Whodunit Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_classical_whodunit_v1.json` | Use as support source | framework_overlay_configuration.md |
| Mystery Cozy Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_cozy_v1.json` | Use as support source | framework_overlay_configuration.md |
| Mystery Noir Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_noir_v1.json` | Use as support source | framework_overlay_configuration.md |
| Romance Contemporary Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_contemporary_v1.json` | Use as support source | framework_overlay_configuration.md |
| Romance Historical Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_historical_v1.json` | Use as support source | framework_overlay_configuration.md |
| Romance Paranormal Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_paranormal_v1.json` | Use as support source | framework_overlay_configuration.md |
| Romance Romcom Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_romcom_v1.json` | Use as support source | framework_overlay_configuration.md |
| Romance Suspense Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_suspense_v1.json` | Use as support source | framework_overlay_configuration.md |
| Scifi Dystopian Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_dystopian_v1.json` | Use as support source | framework_overlay_configuration.md |
| Scifi First Contact Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_first_contact_v1.json` | Use as support source | framework_overlay_configuration.md |
| Scifi Hard Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_hard_v1.json` | Use as support source | framework_overlay_configuration.md |
| Scifi Military Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_military_v1.json` | Use as support source | framework_overlay_configuration.md |
| Scifi Near Future Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_near_future_v1.json` | Use as support source | framework_overlay_configuration.md |
| Scifi Space Opera Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_space_opera_v1.json` | Use as support source | framework_overlay_configuration.md |
| Thriller Domestic Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_domestic_v1.json` | Use as support source | framework_overlay_configuration.md |
| Thriller Espionage Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_espionage_v1.json` | Use as support source | framework_overlay_configuration.md |
| Thriller Psychological Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_psychological_v1.json` | Use as support source | framework_overlay_configuration.md |
| Ya Fantasy Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_ya_fantasy_v1.json` | Use as support source | framework_overlay_configuration.md |
| Adventurous Swift Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_adventurous_swift_v1.json` | Use as support source | framework_overlay_configuration.md |
| Bleak Stark Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_bleak_stark_v1.json` | Use as support source | framework_overlay_configuration.md |
| Calm Assured Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_calm_assured_v1.json` | Use as support source | framework_overlay_configuration.md |
| Cinematic Fast Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_cinematic_fast_v1.json` | Use as support source | framework_overlay_configuration.md |
| Cozy Warm Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_cozy_warm_v1.json` | Use as support source | framework_overlay_configuration.md |
| Dark Elegant Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_dark_elegant_v1.json` | Use as support source | framework_overlay_configuration.md |
| Deep Pov Intimate Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_deep_pov_intimate_v1.json` | Use as support source | framework_overlay_configuration.md |
| Dialogue Forward Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_dialogue_forward_v1.json` | Use as support source | framework_overlay_configuration.md |
| Distant Observational Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_distant_observational_v1.json` | Use as support source | framework_overlay_configuration.md |
| Epic Lyrical Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_epic_lyrical_v1.json` | Use as support source | framework_overlay_configuration.md |
| Genteel Precise Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_genteel_precise_v1.json` | Use as support source | framework_overlay_configuration.md |
| Heroic Classic Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_heroic_classic_v1.json` | Use as support source | framework_overlay_configuration.md |
| Highstakes Pulsing Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_highstakes_pulsing_v1.json` | Use as support source | framework_overlay_configuration.md |
| Historical Formal Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_historical_formal_v1.json` | Use as support source | framework_overlay_configuration.md |
| Hopeful Inspiring Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_hopeful_inspiring_v1.json` | Use as support source | framework_overlay_configuration.md |
| Introspective Literary Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_introspective_literary_v1.json` | Use as support source | framework_overlay_configuration.md |
| Lively Conversational Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_lively_conversational_v1.json` | Use as support source | framework_overlay_configuration.md |
| Meditative Poetic Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_meditative_poetic_v1.json` | Use as support source | framework_overlay_configuration.md |
| Moody Gothic Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_moody_gothic_v1.json` | Use as support source | framework_overlay_configuration.md |
| Mystic Shimmering Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_mystic_shimmering_v1.json` | Use as support source | framework_overlay_configuration.md |
| Noir Gritty Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_noir_gritty_v1.json` | Use as support source | framework_overlay_configuration.md |
| Occult Eerie Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_occult_eerie_v1.json` | Use as support source | framework_overlay_configuration.md |
| Reportorial Clear Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_reportorial_clear_v1.json` | Use as support source | framework_overlay_configuration.md |
| Rich Barroque Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_rich_barroque_v1.json` | Use as support source | framework_overlay_configuration.md |
| Romcom Bright Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_romcom_bright_v1.json` | Use as support source | framework_overlay_configuration.md |
| Rugged Pragmatic Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_rugged_pragmatic_v1.json` | Use as support source | framework_overlay_configuration.md |
| Satirical Breezy Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_satirical_breezy_v1.json` | Use as support source | framework_overlay_configuration.md |
| Sparse Minimal Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_sparse_minimal_v1.json` | Use as support source | framework_overlay_configuration.md |
| Speculative Precise Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_speculative_precise_v1.json` | Use as support source | framework_overlay_configuration.md |
| Sultry Intimate Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_sultry_intimate_v1.json` | Use as support source | framework_overlay_configuration.md |
| Suspense Clipped Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_suspense_clipped_v1.json` | Use as support source | framework_overlay_configuration.md |
| Tense Lean Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_tense_lean_v1.json` | Use as support source | framework_overlay_configuration.md |
| Whimsical Singsong Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_whimsical_singsong_v1.json` | Use as support source | framework_overlay_configuration.md |
| Wonder Bright Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_wonder_bright_v1.json` | Use as support source | framework_overlay_configuration.md |
| Diction Pack Enrichment Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/diction_pack_enrichment_bundle.json` | Use as support source | framework_overlay_configuration.md |
| Diction Pack Evidence Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/diction_pack_evidence_bundle.json` | Use as support source | framework_overlay_configuration.md |
| Narrative Graph Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/narrative_graph_precursor_bundle.json` | Use as support source | framework_overlay_configuration.md |
| Scene Database Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/omnibus_scene_database_precursor_bundle.json` | Use as support source | framework_overlay_configuration.md |
| Phrase Pattern Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/phrase_pattern_pack_precursor_bundle.json` | Use as support source | framework_overlay_configuration.md |
| Scene Lexicon Evidence Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/scene_lexicon_evidence_bundle.json` | Use as support source | framework_overlay_configuration.md |
| Scene Lexicon Enrichment Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/scene_lexicon_pack_enrichment_bundle.json` | Use as support source | framework_overlay_configuration.md |
| Voice Pack Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/voice_pack_precursor_bundle.json` | Use as support source | framework_overlay_configuration.md |

### Deferred (Keep internal only)

| Source Item | Source Path | Notes |
|-----------|-----------|-------|
| Editorial Intelligence Schema Index | `docs/schema-skeletons/00_INDEX.md` | Navigation document for schema skeletons; value is archival once skeletons mapped |
| Editorial Packs README | `libraries/editorial_packs/README.md` | Internal documentation; value is navigational only |
| Editorial Pack Promotion Manifest | `libraries/editorial_packs/promotion_manifest.json` | Internal tracking manifest; not a durable Library Asset |
| Genre Bundles Index | `libraries/genre_bundles/INDEX.md` | Navigation index; superseded by definition-layer INDEX |
| Style Presets Index | `libraries/style_presets/INDEX.md` | Navigation index; superseded by definition-layer INDEX |
| Editorial Schema Blueprints | `done/production_extraction_layer_v2/assets/framework_operationalized/editorial_schema_blueprints_v1.json` | Internal framework reference; defines how editorial schemas are built |
| Pack Build Framework | `done/production_extraction_layer_v2/assets/framework_operationalized/pack_build_framework_v1.json` | Internal build process framework; not a durable asset |
| Story Similarity (Hold 2) | `done/production_extraction_layer_v2/assets/framework_populated/narrative_graph/NG-HOLD2-STORY-SIMILARITY-V1.json` | Held (hold-2) asset; deferred for future evaluation and potential promotion |
| Story Similarity Evaluation (Hold 2) | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/story_similarity_evaluation_bundle__hold_2.json` | Held (hold-2) evaluation bundle; deferred pending future review |

### Rejected / Archive / Duplicate

| Source Item | Source Path | Action | Notes |
|-----------|-----------|--------|-------|
| Global Diction Signals (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | Duplicate | Duplicate of libraries/editorial_packs/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json; libraries/ is primary |
| Semantic Gating Rules (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | Duplicate | Duplicate of libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json |
| Interaction Motifs (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | Duplicate | Duplicate of libraries/editorial_packs/narrative_graph/NG-INTERACTION-MOTIFS-V1.json |
| Scene Move Patterns (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | Duplicate | Duplicate of libraries/editorial_packs/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json |
| Global Scene Signals (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | Duplicate | Duplicate of libraries/editorial_packs/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json |
| Dialogue Behavior (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | Duplicate | Duplicate of libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json |

---

## 10 — Publishing / Submission Pack

**Definition targets:** `query_letter.md`, `synopsis.md`, `back_cover_blurb.md`, `metadata_sheet.md`, `comp_title_sheet_publishing.md`, `submission_tracker.md`, `export_package_checklist.md`, `distribution_checklist.md`

**Source items feeding this pack:** 0

**No source items from the designated reservoirs directly feed this pack.**

This pack's definitions and templates are authored from first principles in the definition layer, not derived from legacy source material.

---

