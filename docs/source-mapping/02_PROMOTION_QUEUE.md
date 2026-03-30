# Promotion Queue

> **Purpose:** Practical, priority-ordered queue of all mapped actions divided into Now, Next, and Later buckets.
>
> **Date:** 2026-03-30

---

## Queue Summary

| Bucket | Count | Description |
|--------|-------|-------------|
| **Now** | 78 | Direct promotion candidates plus immediate template-support work |
| **Next** | 24 | Definition, remaining template-support work, rewrite-required document/library sources, examples, and one internal-only support asset |
| **Later** | 98 | Archive / duplicate / stale / non-adopted handling plus low-priority internal-only or enrichment assets |
| **Total** | 200 | |

### Destination-layer cross-check

| Bucket | Definition | Template support | Document support source | Library Asset | Example | Archive / duplicate / stale / non-adopted | Total |
|---|---|---|---|---|---|---|---|
| **Now** | 0 | 8 | 0 | 70 | 0 | 0 | 78 |
| **Next** | 8 | 2 | 2 | 9 | 3 | 0 | 24 |
| **Later** | 0 | 0 | 0 | 8 | 0 | 90 | 98 |
| **Total** | **8** | **10** | **2** | **87** | **3** | **90** | **200** |

---

## Now — Immediate Promotion Candidates

These items are either production-ready **Library Assets** or immediate **Template support** inputs.

### Library Assets — promote directly now (70 total)

| Group | Count | Source scope | Destination layer |
|---|---:|---|---|
| Editorial packs | 6 | `libraries/editorial_packs/*` production-ready primaries | Library Asset |
| Genre bundles | 30 | `libraries/genre_bundles/*.md` Markdown primaries | Library Asset |
| Style presets | 34 | `libraries/style_presets/*.md` Markdown primaries | Library Asset |

### Template support — use now (8 total)

| # | Source Item | Source Path | Pack | Specific Target |
|---|---|---|---|---|
| 1 | Continuity Ledger Schema | `docs/schemas/continuity_ledger.md` | Pack 5 — Continuity Ledger | `docs/templates/05_continuity_ledger/continuity_ledger.md` |
| 2 | Novel Spec (Blueprint) Schema | `docs/schemas/novel_spec.md` | Pack 1 — Project Foundation | `docs/templates/01_project_foundation/concept_page.md`, `docs/templates/01_project_foundation/one_page_summary.md` |
| 3 | Concept Packet Schema | `docs/schemas/packet_concept.md` | Pack 1 — Project Foundation | `docs/templates/01_project_foundation/concept_page.md` |
| 4 | Feedback Packet Schema | `docs/schemas/packet_feedback.md` | Pack 6 — Editorial Assessment + Revision Plan | `docs/templates/06_editorial_assessment_revision_plan/editorial_assessment.md`, `docs/templates/06_editorial_assessment_revision_plan/beta_feedback.md` |
| 5 | Research Packet Schema | `docs/schemas/packet_research.md` | Pack 4 — World / Setting / Research | `docs/templates/04_world_setting_research/research_notes.md` |
| 6 | Seed Packet Schema | `docs/schemas/packet_seed.md` | Pack 1 — Project Foundation | `docs/templates/01_project_foundation/story_seed.md` |
| 7 | Editorial Review Results Schema | `docs/schemas/qa_results.md` | Pack 6 — Editorial Assessment + Revision Plan | `docs/templates/06_editorial_assessment_revision_plan/editorial_assessment.md` |
| 8 | Revision Packet Schema | `docs/schemas/revision_packet.md` | Pack 6 — Editorial Assessment + Revision Plan | `docs/templates/06_editorial_assessment_revision_plan/revision_plan.md`, `docs/templates/06_editorial_assessment_revision_plan/revision_pass_brief.md` |

---

## Next — Definition Support, Rewrite Work, Examples, and Remaining Support Sources

### Definition (8 total)

| # | Source Item | Source Path | Specific Target |
|---|---|---|---|
| 1 | Style Palette Schema | `docs/schemas/style_palette.md` | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| 2 | Editorial Asset Base Schema | `docs/schema-skeletons/01_editorial_asset_base_schema.md` | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| 3 | Scene Lexicon Pack Schema | `docs/schema-skeletons/02_scene_lexicon_pack_schema.md` | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| 4 | Diction Pack Schema | `docs/schema-skeletons/03_diction_pack_schema.md` | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| 5 | Editorial Rule Pack Schema | `docs/schema-skeletons/04_editorial_rule_pack_schema.md` | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| 6 | Voice Pack Schema | `docs/schema-skeletons/05_voice_pack_schema.md` | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| 7 | Phrase Pattern Pack Schema | `docs/schema-skeletons/06_phrase_pattern_pack_schema.md` | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |
| 8 | Editorial Asset Registry Schema | `docs/schema-skeletons/07_editorial_asset_registry_schema.md` | `docs/definitions/definition-files/09_framework_overlays/framework_overlay_configuration.md` |

### Remaining template support (2 total)

| # | Source Item | Source Path | Pack | Specific Target |
|---|---|---|---|---|
| 1 | Chapter Packet Schema | `docs/schemas/chapter_packet.md` | Pack 2 — Structure Planning | `docs/templates/02_structure_planning/chapter_outline.md`, `docs/templates/02_structure_planning/scene_brief.md` |
| 2 | Topic Signal Schema | `docs/schemas/topic_signal.md` | Pack 1 — Project Foundation | `docs/templates/01_project_foundation/market_positioning.md` |

### Document support source — rewrite required (2 total)

| # | Source Item | Source Path | Pack | Specific Target | Notes |
|---|---|---|---|---|---|
| 1 | Revision Precedents | `libraries/repair_precedents/revision_precedents.json` | Pack 6 — Editorial Assessment + Revision Plan | Revision Plan / Editorial Assessment document family | Needs rewrite to align with writer-facing revision language |
| 2 | Speaker Signatures (Continuity) | `done/production_extraction_layer_v2/assets/framework_populated/continuity_qa/CQA-SPEAKER-SIGNATURES-V1.json` | Pack 5 — Continuity Ledger | Continuity Ledger document family | Needs rewrite to align with continuity-ledger usage |

### Example candidates (3 total)

| # | Source Item | Source Path | Pack | Specific Target |
|---|---|---|---|---|
| 1 | Continuity Checkpoint Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/continuity_checkpoint_bundle.json` | Pack 5 — Continuity Ledger | Example companion for `docs/templates/05_continuity_ledger/continuity_ledger.md` |
| 2 | Persona System Precursor Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/persona_system_precursor_bundle.json` | Pack 3 — Character | Example companion for `docs/templates/03_character/character_document.md` |
| 3 | Editorial Evaluation Fixture Bundle | `done/production_extraction_layer_v2/assets/supplemental_synthesis_bundles/qa_evaluation_fixture_bundle.json` | Pack 6 — Editorial Assessment + Revision Plan | Example companion for `docs/templates/06_editorial_assessment_revision_plan/editorial_assessment.md` |

### Library Asset promotion work — next (9 total)

| Group | Count | Source scope | Notes |
|---|---:|---|---|
| Rewrite-required Pack 9 unique assets | 4 | `DP-SEMANTIC-CORE-V1`, `PPP-SEMANTIC-DIALOGUE-V1`, `SLX-DIALOGUE-EXCHANGE-V1`, `VP-SEMANTIC-ARCHETYPE-V1` | Promote after rewrite into Pack 9 Library Assets |
| Enrichment / precursor support sources | 4 | Diction enrichment, narrative-graph precursor, scene-lexicon enrichment, voice-pack precursor | Support Pack 9 Library Asset promotion work |
| Internal-only support asset | 1 | `editorial_schema_blueprints_v1.json` | Keep internal only as Pack 9 build reference |

---

## Later — Archive Handling, Duplicate Cleanup, and Low-Priority Support Assets

### Archive / duplicate / stale / non-adopted (90 total)

| Group | Count | Treatment |
|---|---:|---|
| Process-era archive / stale items | 14 | Archive or mark stale (`done/production_extraction_layer_v2/README.md`, manifests, framework docs, superseded reports, stale inventory file) |
| Non-adopted navigation / manifest / traceability items | 6 | Keep internal only as non-adopted traceability material (`docs/schema-skeletons/00_INDEX.md`, library indexes / manifests, hold-2 audit) |
| Direct duplicate asset copies | 6 | Archive duplicate Wave 3 copies in favor of `libraries/editorial_packs/*` primaries |
| Genre bundle JSON extracts | 30 | Secondary archive copies; Markdown `libraries/genre_bundles/*.md` files remain primary |
| Style preset JSON extracts | 34 | Secondary archive copies; Markdown `libraries/style_presets/*.md` files remain primary |
| **Total** | **90** | |

### Library Assets — later only (8 total)

| Group | Count | Source scope | Notes |
|---|---:|---|---|
| Internal-only support/config assets | 4 | Pack Build Framework, Story Similarity (Hold 2), Prompt Registry, Story Similarity Evaluation (Hold 2) | Retain internally; do not promote now |
| Low-priority evidence / precursor support assets | 4 | Diction evidence, scene database precursor, phrase-pattern precursor, scene-lexicon evidence | Valuable later, but not current adoption priorities |

---

## Queue Interpretation Rules

- **Destination layer** and **promotion action** are separate. For example, `Use as support source` can land in **Template support**, **Definition**, or **Library Asset** depending on the destination.
- **Packs 8 and 9 remain support layers.** Their queue entries do not convert them into ordinary writer-facing document families.
- **Archive / duplicate / stale / non-adopted** items remain fully counted in the queue even when grouped, so the queue still reconciles to all 200 inventoried items.
