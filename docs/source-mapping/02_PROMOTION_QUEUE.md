# Promotion Queue

> **Purpose:** Practical, priority-ordered queue of all mapped actions divided into Now, Next, and Later buckets.
>
> **Date:** 2026-03-30

---

## Queue Summary

| Bucket | Count | Description |
|--------|-------|-------------|
| **Now** | 78 | Direct promotion candidates and production-ready Library Assets |
| **Next** | 24 | Rewrite-required candidates, example seeds, and enrichment sources |
| **Later** | 98 | Archive, duplicate cleanup, deferred assets, and internal-only items |
| **Total** | 200 | |

---

## Now — Immediate Promotion Candidates

These items are production-ready or close to it. They should be adopted into the system as the next downstream work begins.

### Direct Promotion

| # | Source Item | Source Path | Pack | Target | Destination Layer |
|---|-----------|-----------|------|--------|------------------|
| 1 | Global Diction Signals | `libraries/editorial_packs/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 2 | Semantic Gating Editorial Rules | `libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 3 | Narrative Interaction Motifs | `libraries/editorial_packs/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 4 | Scene Move Phrase Patterns | `libraries/editorial_packs/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 5 | Global Scene Signals | `libraries/editorial_packs/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 6 | Dialogue Behavior Voice Pack | `libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 7 | Adventure Action Genre Bundle | `libraries/genre_bundles/gb_adventure_action_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 8 | Crime Police Procedural Genre Bundle | `libraries/genre_bundles/gb_crime_police_procedural_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 9 | Fantasy Dark Genre Bundle | `libraries/genre_bundles/gb_fantasy_dark_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 10 | Fantasy Epic Genre Bundle | `libraries/genre_bundles/gb_fantasy_epic_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 11 | Fantasy Fairytale Genre Bundle | `libraries/genre_bundles/gb_fantasy_fairytale_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 12 | Fantasy Romantic Genre Bundle | `libraries/genre_bundles/gb_fantasy_romantic_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 13 | Fantasy Sword Sorcery Genre Bundle | `libraries/genre_bundles/gb_fantasy_sword_sorcery_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 14 | Fantasy Urban Genre Bundle | `libraries/genre_bundles/gb_fantasy_urban_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 15 | Historical Saga Genre Bundle | `libraries/genre_bundles/gb_historical_saga_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 16 | Horror Gothic Genre Bundle | `libraries/genre_bundles/gb_horror_gothic_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 17 | Horror Supernatural Genre Bundle | `libraries/genre_bundles/gb_horror_supernatural_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 18 | Literary Character Genre Bundle | `libraries/genre_bundles/gb_literary_character_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 19 | Mystery Classical Whodunit Genre Bundle | `libraries/genre_bundles/gb_mystery_classical_whodunit_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 20 | Mystery Cozy Genre Bundle | `libraries/genre_bundles/gb_mystery_cozy_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 21 | Mystery Noir Genre Bundle | `libraries/genre_bundles/gb_mystery_noir_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 22 | Romance Contemporary Genre Bundle | `libraries/genre_bundles/gb_romance_contemporary_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 23 | Romance Historical Genre Bundle | `libraries/genre_bundles/gb_romance_historical_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 24 | Romance Paranormal Genre Bundle | `libraries/genre_bundles/gb_romance_paranormal_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 25 | Romance Romcom Genre Bundle | `libraries/genre_bundles/gb_romance_romcom_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 26 | Romance Suspense Genre Bundle | `libraries/genre_bundles/gb_romance_suspense_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 27 | Scifi Dystopian Genre Bundle | `libraries/genre_bundles/gb_scifi_dystopian_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 28 | Scifi First Contact Genre Bundle | `libraries/genre_bundles/gb_scifi_first_contact_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 29 | Scifi Hard Genre Bundle | `libraries/genre_bundles/gb_scifi_hard_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 30 | Scifi Military Genre Bundle | `libraries/genre_bundles/gb_scifi_military_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 31 | Scifi Near Future Genre Bundle | `libraries/genre_bundles/gb_scifi_near_future_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 32 | Scifi Space Opera Genre Bundle | `libraries/genre_bundles/gb_scifi_space_opera_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 33 | Thriller Domestic Genre Bundle | `libraries/genre_bundles/gb_thriller_domestic_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 34 | Thriller Espionage Genre Bundle | `libraries/genre_bundles/gb_thriller_espionage_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 35 | Thriller Psychological Genre Bundle | `libraries/genre_bundles/gb_thriller_psychological_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 36 | Ya Fantasy Genre Bundle | `libraries/genre_bundles/gb_ya_fantasy_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 37 | Adventurous Swift Style Preset | `libraries/style_presets/sp_adventurous_swift_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 38 | Bleak Stark Style Preset | `libraries/style_presets/sp_bleak_stark_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 39 | Calm Assured Style Preset | `libraries/style_presets/sp_calm_assured_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 40 | Cinematic Fast Style Preset | `libraries/style_presets/sp_cinematic_fast_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 41 | Cozy Warm Style Preset | `libraries/style_presets/sp_cozy_warm_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 42 | Dark Elegant Style Preset | `libraries/style_presets/sp_dark_elegant_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 43 | Deep Pov Intimate Style Preset | `libraries/style_presets/sp_deep_pov_intimate_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 44 | Dialogue Forward Style Preset | `libraries/style_presets/sp_dialogue_forward_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 45 | Distant Observational Style Preset | `libraries/style_presets/sp_distant_observational_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 46 | Epic Lyrical Style Preset | `libraries/style_presets/sp_epic_lyrical_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 47 | Genteel Precise Style Preset | `libraries/style_presets/sp_genteel_precise_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 48 | Heroic Classic Style Preset | `libraries/style_presets/sp_heroic_classic_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 49 | Highstakes Pulsing Style Preset | `libraries/style_presets/sp_highstakes_pulsing_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 50 | Historical Formal Style Preset | `libraries/style_presets/sp_historical_formal_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 51 | Hopeful Inspiring Style Preset | `libraries/style_presets/sp_hopeful_inspiring_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 52 | Introspective Literary Style Preset | `libraries/style_presets/sp_introspective_literary_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 53 | Lively Conversational Style Preset | `libraries/style_presets/sp_lively_conversational_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 54 | Meditative Poetic Style Preset | `libraries/style_presets/sp_meditative_poetic_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 55 | Moody Gothic Style Preset | `libraries/style_presets/sp_moody_gothic_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 56 | Mystic Shimmering Style Preset | `libraries/style_presets/sp_mystic_shimmering_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 57 | Noir Gritty Style Preset | `libraries/style_presets/sp_noir_gritty_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 58 | Occult Eerie Style Preset | `libraries/style_presets/sp_occult_eerie_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 59 | Reportorial Clear Style Preset | `libraries/style_presets/sp_reportorial_clear_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 60 | Rich Barroque Style Preset | `libraries/style_presets/sp_rich_barroque_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 61 | Romcom Bright Style Preset | `libraries/style_presets/sp_romcom_bright_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 62 | Rugged Pragmatic Style Preset | `libraries/style_presets/sp_rugged_pragmatic_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 63 | Satirical Breezy Style Preset | `libraries/style_presets/sp_satirical_breezy_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 64 | Sparse Minimal Style Preset | `libraries/style_presets/sp_sparse_minimal_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 65 | Speculative Precise Style Preset | `libraries/style_presets/sp_speculative_precise_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 66 | Sultry Intimate Style Preset | `libraries/style_presets/sp_sultry_intimate_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 67 | Suspense Clipped Style Preset | `libraries/style_presets/sp_suspense_clipped_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 68 | Tense Lean Style Preset | `libraries/style_presets/sp_tense_lean_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 69 | Whimsical Singsong Style Preset | `libraries/style_presets/sp_whimsical_singsong_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |
| 70 | Wonder Bright Style Preset | `libraries/style_presets/sp_wonder_bright_v1.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Library Asset |

### Support Source (adopt as definition/template input)

| # | Source Item | Source Path | Pack | Target | Destination Layer |
|---|-----------|-----------|------|--------|------------------|
| 1 | Continuity Ledger Schema | `docs/schemas/continuity_ledger.md` | Pack 5 — Continuity Ledger | continuity_ledger.md | Definition |
| 2 | Novel Spec (Blueprint) Schema | `docs/schemas/novel_spec.md` | Pack 1 — Project Foundation | concept_page.md, one_page_summary.md | Definition |
| 3 | Concept Packet Schema | `docs/schemas/packet_concept.md` | Pack 1 — Project Foundation | concept_page.md | Definition |
| 4 | Feedback Packet Schema | `docs/schemas/packet_feedback.md` | Pack 6 — Editorial Assessment + Revision Plan | editorial_assessment.md, beta_feedback_memo.md | Definition |
| 5 | Research Packet Schema | `docs/schemas/packet_research.md` | Pack 4 — World / Setting / Research | research_packet.md | Definition |
| 6 | Seed Packet Schema | `docs/schemas/packet_seed.md` | Pack 1 — Project Foundation | seed_note.md | Definition |
| 7 | Editorial Review Results Schema | `docs/schemas/qa_results.md` | Pack 6 — Editorial Assessment + Revision Plan | editorial_assessment.md | Definition |
| 8 | Revision Packet Schema | `docs/schemas/revision_packet.md` | Pack 6 — Editorial Assessment + Revision Plan | revision_plan.md, revision_pass_brief.md | Definition |

---

## Next — Rewrite, Example Seeds, and Enrichment

These items require some transformation before adoption. They should be queued after the Now bucket is processed.

### Rewrite-Required Candidates

| # | Source Item | Source Path | Pack | Target | Notes |
|---|-----------|-----------|------|--------|-------|
| 1 | Revision Precedents | `libraries/repair_precedents/revision_precedents.json` | Pack 6 — Editorial Assessment + Revision Plan | revision_plan.md, editorial_assessment.md | Machine-formatted revision precedent data; needs rewrite to align with writer-facing revision plan language |
| 2 | Speaker Signatures (Continuity) | `done/production_extraction_layer_v2/assets/framework_populated/continuity_qa/CQA-SPEAKER-SIGNATURES-V1.json` | Pack 5 — Continuity Ledger | continuity_ledger.md | Unique asset; needs alignment with continuity ledger definition before adoption |
| 3 | Semantic Core Diction Pack | `done/production_extraction_layer_v2/assets/framework_populated/diction_pack/DP-SEMANTIC-CORE-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Unique asset; candidate for promotion to libraries/editorial_packs/ after review |
| 4 | Semantic Dialogue Phrase Patterns | `done/production_extraction_layer_v2/assets/framework_populated/phrase_pattern_pack/PPP-SEMANTIC-DIALOGUE-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Unique asset; candidate for promotion to libraries/editorial_packs/ after review |
| 5 | Dialogue Exchange Scene Lexicon | `done/production_extraction_layer_v2/assets/framework_populated/scene_lexicon_pack/SLX-DIALOGUE-EXCHANGE-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Unique asset; candidate for promotion to libraries/editorial_packs/ after review |
| 6 | Semantic Voice Archetypes | `done/production_extraction_layer_v2/assets/framework_populated/voice_pack/VP-SEMANTIC-ARCHETYPE-V1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Unique asset; candidate for promotion to libraries/editorial_packs/ after review |

### Example Seeds

| # | Source Item | Source Path | Pack | Target | Notes |
|---|-----------|-----------|------|--------|-------|
| 1 | Continuity Checkpoint Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/continuity_checkpoint_bundle.json` | Pack 5 — Continuity Ledger | continuity_ledger.md | Useful as example seed for continuity ledger population |
| 2 | Persona System Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/persona_system_precursor_bundle.json` | Pack 3 — Character | character_document.md | Persona data usable as example seed for character document templates |
| 3 | Editorial Evaluation Fixture Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/qa_evaluation_fixture_bundle.json` | Pack 6 — Editorial Assessment + Revision Plan | editorial_assessment.md | Test fixture data usable as example seeds for editorial assessment templates |

### Support Sources

| # | Source Item | Source Path | Pack | Target | Notes |
|---|-----------|-----------|------|--------|-------|
| 1 | Chapter Packet Schema | `docs/schemas/chapter_packet.md` | Pack 2 — Structure Planning | chapter_outline.md, scene_brief.md | Provides structural field reference for chapter and scene definitions |
| 2 | Style Palette Schema | `docs/schemas/style_palette.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Defines style parameters; maps to framework overlay configuration as support layer |
| 3 | Topic Signal Schema | `docs/schemas/topic_signal.md` | Pack 1 — Project Foundation | market_positioning_note.md | Provides structural reference for market positioning definition |
| 4 | Editorial Asset Base Schema | `docs/schema-skeletons/01_editorial_asset_base_schema.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Defines reusable $defs (AssetId, Provenance, ContentLevel) for framework overlay assets |
| 5 | Scene Lexicon Pack Schema | `docs/schema-skeletons/02_scene_lexicon_pack_schema.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Defines scene lexicon pack structure for framework overlay system |
| 6 | Diction Pack Schema | `docs/schema-skeletons/03_diction_pack_schema.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Defines diction pack structure for framework overlay system |
| 7 | Editorial Rule Pack Schema | `docs/schema-skeletons/04_editorial_rule_pack_schema.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Defines editorial rule pack structure for framework overlay system |
| 8 | Voice Pack Schema | `docs/schema-skeletons/05_voice_pack_schema.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Defines voice pack structure for framework overlay system |
| 9 | Phrase Pattern Pack Schema | `docs/schema-skeletons/06_phrase_pattern_pack_schema.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Defines phrase pattern pack structure for framework overlay system |
| 10 | Editorial Asset Registry Schema | `docs/schema-skeletons/07_editorial_asset_registry_schema.md` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Defines asset registry structure; meta-schema for all editorial assets |
| 11 | Diction Pack Enrichment Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/diction_pack_enrichment_bundle.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Enrichment material for diction overlay population |
| 12 | Narrative Graph Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/narrative_graph_precursor_bundle.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Precursor data for narrative graph Library Asset development |
| 13 | Scene Lexicon Enrichment Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/scene_lexicon_pack_enrichment_bundle.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Enrichment material for scene lexicon overlay population |
| 14 | Voice Pack Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/voice_pack_precursor_bundle.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Precursor data for voice pack Library Asset enrichment |

### Other Next Actions

| # | Source Item | Source Path | Action | Notes |
|---|-----------|-----------|--------|-------|
| 1 | Editorial Schema Blueprints | `done/production_extraction_layer_v2/assets/framework_operationalized/editorial_schema_blueprints_v1.json` | Keep internal only | Internal framework reference; defines how editorial schemas are built |

---

## Later — Archive, Duplicate Cleanup, and Deferred Items

These items are low-priority. They include duplicates to clean up, stale content to archive, deferred assets, and internal-only references.

### Archive Candidates

| # | Source Item | Source Path | Notes |
|---|-----------|-----------|-------|
| 1 | Production Extraction Layer v2 README | `done/production_extraction_layer_v2/README.md` | Process documentation; archival after mapping is complete |
| 2 | Completion Manifest | `done/production_extraction_layer_v2/completion_manifest.json` | Process tracking manifest; no durable value beyond audit trail |
| 3 | File System Governance | `done/production_extraction_layer_v2/assets/framework_operationalized/file_system_governance_v1.json` | Process governance document; archival after system is established |
| 4 | Supplemental Extraction Framework | `done/production_extraction_layer_v2/assets/framework_operationalized/supplemental_extraction_framework_v1.json` | Process framework document; archival after extraction is complete |
| 5 | Framework Target Analysis | `done/production_extraction_layer_v2/reports/framework_target_analysis.md` | Process report; archival after mapping complete |
| 6 | Gap Audit (Extraction Pass) | `done/production_extraction_layer_v2/reports/gap_audit_extraction_pass_2026-03-27.md` | Process report; archival after mapping complete |
| 7 | Content Candidates Register | `done/production_extraction_layer_v2/reports/global_content_candidates_register.csv` | Process register; superseded by this source mapping layer |
| 8 | Content Search Framework (v3) | `done/production_extraction_layer_v2/reports/global_content_search_framework_population_v3.md` | Process report; superseded by this source mapping layer |
| 9 | Search Disposition Summary (v4) | `done/production_extraction_layer_v2/reports/global_search_disposition_summary_v4.md` | Process report; superseded by this source mapping layer |
| 10 | Search Disposition Data (v4) | `done/production_extraction_layer_v2/reports/global_search_disposition_v4.csv` | Process data; superseded by this source mapping layer |
| 11 | Remaining Candidates (v3) | `done/production_extraction_layer_v2/reports/global_search_remaining_candidates_v3.md` | Process report; superseded by this source mapping layer |
| 12 | Repo Inventory Classification (v1) | `done/production_extraction_layer_v2/reports/repo_inventory_classification.csv` | Superseded by v2; stale |
| 13 | Repo Inventory Classification (v2) | `done/production_extraction_layer_v2/reports/repo_inventory_classification_v2.csv` | Superseded by this source mapping layer |
| 14 | Unused Content Mapping (v2) | `done/production_extraction_layer_v2/reports/unused_content_framework_mapping_v2.md` | Process report; superseded by this source mapping layer |

### Duplicate Cleanup

| # | Source Item | Source Path | Notes |
|---|-----------|-----------|-------|
| 1 | Global Diction Signals (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | Duplicate of libraries/editorial_packs/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json; libraries/ is primary |
| 2 | Semantic Gating Rules (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | Duplicate of libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json |
| 3 | Interaction Motifs (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | Duplicate of libraries/editorial_packs/narrative_graph/NG-INTERACTION-MOTIFS-V1.json |
| 4 | Scene Move Patterns (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | Duplicate of libraries/editorial_packs/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json |
| 5 | Global Scene Signals (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | Duplicate of libraries/editorial_packs/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json |
| 6 | Dialogue Behavior (v2 copy) | `done/production_extraction_layer_v2/assets/framework_populated/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | Duplicate of libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json |

### Deferred Support Sources

| # | Source Item | Source Path | Pack | Target | Notes |
|---|-----------|-----------|------|--------|-------|
| 1 | Adventure Action Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_adventure_action_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_adventure_action_v1.md; libraries/ Markdown is primary |
| 2 | Crime Police Procedural Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_crime_police_procedural_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_crime_police_procedural_v1.md; libraries/ Markdown is primary |
| 3 | Fantasy Dark Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_dark_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_fantasy_dark_v1.md; libraries/ Markdown is primary |
| 4 | Fantasy Epic Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_epic_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_fantasy_epic_v1.md; libraries/ Markdown is primary |
| 5 | Fantasy Fairytale Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_fairytale_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_fantasy_fairytale_v1.md; libraries/ Markdown is primary |
| 6 | Fantasy Romantic Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_romantic_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_fantasy_romantic_v1.md; libraries/ Markdown is primary |
| 7 | Fantasy Sword Sorcery Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_sword_sorcery_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_fantasy_sword_sorcery_v1.md; libraries/ Markdown is primary |
| 8 | Fantasy Urban Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_fantasy_urban_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_fantasy_urban_v1.md; libraries/ Markdown is primary |
| 9 | Historical Saga Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_historical_saga_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_historical_saga_v1.md; libraries/ Markdown is primary |
| 10 | Horror Gothic Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_horror_gothic_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_horror_gothic_v1.md; libraries/ Markdown is primary |
| 11 | Horror Supernatural Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_horror_supernatural_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_horror_supernatural_v1.md; libraries/ Markdown is primary |
| 12 | Literary Character Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_literary_character_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_literary_character_v1.md; libraries/ Markdown is primary |
| 13 | Mystery Classical Whodunit Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_classical_whodunit_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_mystery_classical_whodunit_v1.md; libraries/ Markdown is primary |
| 14 | Mystery Cozy Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_cozy_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_mystery_cozy_v1.md; libraries/ Markdown is primary |
| 15 | Mystery Noir Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_mystery_noir_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_mystery_noir_v1.md; libraries/ Markdown is primary |
| 16 | Romance Contemporary Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_contemporary_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_romance_contemporary_v1.md; libraries/ Markdown is primary |
| 17 | Romance Historical Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_historical_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_romance_historical_v1.md; libraries/ Markdown is primary |
| 18 | Romance Paranormal Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_paranormal_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_romance_paranormal_v1.md; libraries/ Markdown is primary |
| 19 | Romance Romcom Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_romcom_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_romance_romcom_v1.md; libraries/ Markdown is primary |
| 20 | Romance Suspense Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_romance_suspense_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_romance_suspense_v1.md; libraries/ Markdown is primary |
| 21 | Scifi Dystopian Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_dystopian_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_scifi_dystopian_v1.md; libraries/ Markdown is primary |
| 22 | Scifi First Contact Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_first_contact_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_scifi_first_contact_v1.md; libraries/ Markdown is primary |
| 23 | Scifi Hard Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_hard_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_scifi_hard_v1.md; libraries/ Markdown is primary |
| 24 | Scifi Military Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_military_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_scifi_military_v1.md; libraries/ Markdown is primary |
| 25 | Scifi Near Future Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_near_future_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_scifi_near_future_v1.md; libraries/ Markdown is primary |
| 26 | Scifi Space Opera Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_scifi_space_opera_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_scifi_space_opera_v1.md; libraries/ Markdown is primary |
| 27 | Thriller Domestic Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_domestic_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_thriller_domestic_v1.md; libraries/ Markdown is primary |
| 28 | Thriller Espionage Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_espionage_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_thriller_espionage_v1.md; libraries/ Markdown is primary |
| 29 | Thriller Psychological Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_thriller_psychological_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_thriller_psychological_v1.md; libraries/ Markdown is primary |
| 30 | Ya Fantasy Genre Bundle (JSON extract) | `done/production_extraction_layer_v2/assets/genre_bundles/gb_ya_fantasy_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/genre_bundles/gb_ya_fantasy_v1.md; libraries/ Markdown is primary |
| 31 | Adventurous Swift Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_adventurous_swift_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_adventurous_swift_v1.md; libraries/ Markdown is primary |
| 32 | Bleak Stark Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_bleak_stark_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_bleak_stark_v1.md; libraries/ Markdown is primary |
| 33 | Calm Assured Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_calm_assured_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_calm_assured_v1.md; libraries/ Markdown is primary |
| 34 | Cinematic Fast Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_cinematic_fast_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_cinematic_fast_v1.md; libraries/ Markdown is primary |
| 35 | Cozy Warm Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_cozy_warm_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_cozy_warm_v1.md; libraries/ Markdown is primary |
| 36 | Dark Elegant Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_dark_elegant_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_dark_elegant_v1.md; libraries/ Markdown is primary |
| 37 | Deep Pov Intimate Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_deep_pov_intimate_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_deep_pov_intimate_v1.md; libraries/ Markdown is primary |
| 38 | Dialogue Forward Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_dialogue_forward_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_dialogue_forward_v1.md; libraries/ Markdown is primary |
| 39 | Distant Observational Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_distant_observational_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_distant_observational_v1.md; libraries/ Markdown is primary |
| 40 | Epic Lyrical Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_epic_lyrical_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_epic_lyrical_v1.md; libraries/ Markdown is primary |
| 41 | Genteel Precise Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_genteel_precise_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_genteel_precise_v1.md; libraries/ Markdown is primary |
| 42 | Heroic Classic Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_heroic_classic_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_heroic_classic_v1.md; libraries/ Markdown is primary |
| 43 | Highstakes Pulsing Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_highstakes_pulsing_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_highstakes_pulsing_v1.md; libraries/ Markdown is primary |
| 44 | Historical Formal Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_historical_formal_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_historical_formal_v1.md; libraries/ Markdown is primary |
| 45 | Hopeful Inspiring Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_hopeful_inspiring_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_hopeful_inspiring_v1.md; libraries/ Markdown is primary |
| 46 | Introspective Literary Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_introspective_literary_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_introspective_literary_v1.md; libraries/ Markdown is primary |
| 47 | Lively Conversational Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_lively_conversational_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_lively_conversational_v1.md; libraries/ Markdown is primary |
| 48 | Meditative Poetic Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_meditative_poetic_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_meditative_poetic_v1.md; libraries/ Markdown is primary |
| 49 | Moody Gothic Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_moody_gothic_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_moody_gothic_v1.md; libraries/ Markdown is primary |
| 50 | Mystic Shimmering Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_mystic_shimmering_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_mystic_shimmering_v1.md; libraries/ Markdown is primary |
| 51 | Noir Gritty Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_noir_gritty_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_noir_gritty_v1.md; libraries/ Markdown is primary |
| 52 | Occult Eerie Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_occult_eerie_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_occult_eerie_v1.md; libraries/ Markdown is primary |
| 53 | Reportorial Clear Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_reportorial_clear_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_reportorial_clear_v1.md; libraries/ Markdown is primary |
| 54 | Rich Barroque Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_rich_barroque_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_rich_barroque_v1.md; libraries/ Markdown is primary |
| 55 | Romcom Bright Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_romcom_bright_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_romcom_bright_v1.md; libraries/ Markdown is primary |
| 56 | Rugged Pragmatic Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_rugged_pragmatic_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_rugged_pragmatic_v1.md; libraries/ Markdown is primary |
| 57 | Satirical Breezy Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_satirical_breezy_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_satirical_breezy_v1.md; libraries/ Markdown is primary |
| 58 | Sparse Minimal Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_sparse_minimal_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_sparse_minimal_v1.md; libraries/ Markdown is primary |
| 59 | Speculative Precise Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_speculative_precise_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_speculative_precise_v1.md; libraries/ Markdown is primary |
| 60 | Sultry Intimate Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_sultry_intimate_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_sultry_intimate_v1.md; libraries/ Markdown is primary |
| 61 | Suspense Clipped Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_suspense_clipped_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_suspense_clipped_v1.md; libraries/ Markdown is primary |
| 62 | Tense Lean Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_tense_lean_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_tense_lean_v1.md; libraries/ Markdown is primary |
| 63 | Whimsical Singsong Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_whimsical_singsong_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_whimsical_singsong_v1.md; libraries/ Markdown is primary |
| 64 | Wonder Bright Style Preset (JSON extract) | `done/production_extraction_layer_v2/assets/style_presets/sp_wonder_bright_v1.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Machine-readable secondary of libraries/style_presets/sp_wonder_bright_v1.md; libraries/ Markdown is primary |
| 65 | Diction Pack Evidence Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/diction_pack_evidence_bundle.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Supporting evidence for diction asset decisions; research-grade reference |
| 66 | Scene Database Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/omnibus_scene_database_precursor_bundle.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Large precursor dataset; supports scene lexicon enrichment |
| 67 | Phrase Pattern Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/phrase_pattern_pack_precursor_bundle.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Precursor data for phrase pattern Library Asset enrichment |
| 68 | Scene Lexicon Evidence Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/scene_lexicon_evidence_bundle.json` | Pack 9 — Framework Overlays | framework_overlay_configuration.md | Supporting evidence for scene lexicon asset decisions |

### Keep Internal Only

| # | Source Item | Source Path | Notes |
|---|-----------|-----------|-------|
| 1 | Editorial Intelligence Schema Index | `docs/schema-skeletons/00_INDEX.md` | Navigation document for schema skeletons; value is archival once skeletons mapped |
| 2 | Editorial Packs README | `libraries/editorial_packs/README.md` | Internal documentation; value is navigational only |
| 3 | Editorial Pack Promotion Manifest | `libraries/editorial_packs/promotion_manifest.json` | Internal tracking manifest; not a durable Library Asset |
| 4 | Genre Bundles Index | `libraries/genre_bundles/INDEX.md` | Navigation index; superseded by definition-layer INDEX |
| 5 | Style Presets Index | `libraries/style_presets/INDEX.md` | Navigation index; superseded by definition-layer INDEX |
| 6 | Pack Build Framework | `done/production_extraction_layer_v2/assets/framework_operationalized/pack_build_framework_v1.json` | Internal build process framework; not a durable asset |
| 7 | Story Similarity (Hold 2) | `done/production_extraction_layer_v2/assets/framework_populated/narrative_graph/NG-HOLD2-STORY-SIMILARITY-V1.json` | Held (hold-2) asset; deferred for future evaluation and potential promotion |
| 8 | Prompt Registry | `done/production_extraction_layer_v2/assets/runtime_prompt_assets/novelwriter_pipeline_prompt_registry_v1.json` | Internal prompt registry; supports workflow mode configuration as engine-layer reference |
| 9 | Story Similarity Evaluation (Hold 2) | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/story_similarity_evaluation_bundle__hold_2.json` | Held (hold-2) evaluation bundle; deferred pending future review |
| 10 | Hold 2 Gap Audit | `done/production_extraction_layer_v2/reports/hold_2_gap_audit_extraction_pass_2026-03-27.md` | Hold-2 audit; retain for traceability until hold-2 items are resolved |

