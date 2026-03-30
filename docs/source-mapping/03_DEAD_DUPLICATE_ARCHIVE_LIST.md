# Dead / Duplicate / Archive List

> **Purpose:** Dedicated listing of all duplicates, stale materials, non-adopted materials, and archive candidates with rationale and supersession information.
>
> **Date:** 2026-03-30

---

## Coverage Summary

| Disposition bucket | Count |
|---|---:|
| **Duplicates** | 70 |
| **Stale** | 1 |
| **Archive candidates** | 13 |
| **Non-adopted / internal-only traceability items** | 6 |
| **Total archive-layer items** | **90** |

---

## Duplicates

All duplicate groups are resolved. Every duplicate entry below names a primary source, a secondary/archive treatment, and a superseding source where applicable.

| # | Source Path | Source Item | Primary / Superseding Source | Secondary Treatment | Notes |
|---|---|---|---|---|---|
| 1 | `done/production_extraction_layer_v2/assets/framework_populated/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | DP-GLOBAL-DICTION-SIGNALS-V1.json | `libraries/editorial_packs/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | Archive duplicate copy | Exact duplicate; `libraries/` version is authoritative |
| 2 | `done/production_extraction_layer_v2/assets/framework_populated/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | ERP-SEMANTIC-GATING-V1.json | `libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | Archive duplicate copy | Exact duplicate; `libraries/` version is authoritative |
| 3 | `done/production_extraction_layer_v2/assets/framework_populated/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | NG-INTERACTION-MOTIFS-V1.json | `libraries/editorial_packs/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | Archive duplicate copy | Exact duplicate; `libraries/` version is authoritative |
| 4 | `done/production_extraction_layer_v2/assets/framework_populated/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | PPP-SCENE-MOVE-AGG-V1.json | `libraries/editorial_packs/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | Archive duplicate copy | Exact duplicate; `libraries/` version is authoritative |
| 5 | `done/production_extraction_layer_v2/assets/framework_populated/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | SLX-GLOBAL-SCENE-SIGNALS-V1.json | `libraries/editorial_packs/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | Archive duplicate copy | Exact duplicate; `libraries/` version is authoritative |
| 6 | `done/production_extraction_layer_v2/assets/framework_populated/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | VP-DIALOGUE-BEHAVIOR-AGG-V1.json | `libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | Archive duplicate copy | Exact duplicate; `libraries/` version is authoritative |
| 7 | `done/production_extraction_layer_v2/assets/genre_bundles/*.json` (30 files) | Genre Bundle JSON extracts | `libraries/genre_bundles/*.md` (30 Markdown primaries) | Retain only as secondary / machine-readable trace if needed | Markdown bundle is primary; JSON extracts are resolved as secondary/archive-format copies |
| 8 | `done/production_extraction_layer_v2/assets/style_presets/*.json` (34 files) | Style Preset JSON extracts | `libraries/style_presets/*.md` (34 Markdown primaries) | Retain only as secondary / machine-readable trace if needed | Markdown preset is primary; JSON extracts are resolved as secondary/archive-format copies |

---

## Stale Materials

| # | Source Path | Source Item | Superseded By | Treatment | Notes |
|---|---|---|---|---|---|
| 1 | `done/production_extraction_layer_v2/reports/repo_inventory_classification.csv` | Repo Inventory Classification (v1) | `done/production_extraction_layer_v2/reports/repo_inventory_classification_v2.csv` and this source-mapping layer | Mark stale / archive | Older inventory output superseded by v2 and by the current mapping layer |

---

## Archive Candidates

These items served earlier extraction / audit work but no longer feed a pack or a governed support asset.

| # | Source Path | Source Item | Why Archive | Superseded By |
|---|---|---|---|---|
| 1 | `done/production_extraction_layer_v2/README.md` | Production Extraction Layer v2 README | Process documentation only | This source-mapping layer |
| 2 | `done/production_extraction_layer_v2/completion_manifest.json` | Completion Manifest | Process tracking manifest only | This source-mapping layer |
| 3 | `done/production_extraction_layer_v2/assets/framework_operationalized/file_system_governance_v1.json` | File System Governance | Extraction/process governance document only | This source-mapping layer |
| 4 | `done/production_extraction_layer_v2/assets/framework_operationalized/supplemental_extraction_framework_v1.json` | Supplemental Extraction Framework | Extraction/process framework only | This source-mapping layer |
| 5 | `done/production_extraction_layer_v2/reports/framework_target_analysis.md` | Framework Target Analysis | Process report only | This source-mapping layer |
| 6 | `done/production_extraction_layer_v2/reports/gap_audit_extraction_pass_2026-03-27.md` | Gap Audit (Extraction Pass) | Process report only | This source-mapping layer |
| 7 | `done/production_extraction_layer_v2/reports/global_content_candidates_register.csv` | Content Candidates Register | Superseded process register | This source-mapping layer |
| 8 | `done/production_extraction_layer_v2/reports/global_content_search_framework_population_v3.md` | Content Search Framework (v3) | Superseded process report | This source-mapping layer |
| 9 | `done/production_extraction_layer_v2/reports/global_search_disposition_summary_v4.md` | Search Disposition Summary (v4) | Superseded process report | This source-mapping layer |
| 10 | `done/production_extraction_layer_v2/reports/global_search_disposition_v4.csv` | Search Disposition Data (v4) | Superseded process data | This source-mapping layer |
| 11 | `done/production_extraction_layer_v2/reports/global_search_remaining_candidates_v3.md` | Remaining Candidates (v3) | Superseded process report | This source-mapping layer |
| 12 | `done/production_extraction_layer_v2/reports/repo_inventory_classification_v2.csv` | Repo Inventory Classification (v2) | Superseded by the current source-mapping layer | This source-mapping layer |
| 13 | `done/production_extraction_layer_v2/reports/unused_content_framework_mapping_v2.md` | Unused Content Mapping (v2) | Superseded process report | This source-mapping layer |

---

## Non-Adopted / Internal-Only Traceability Items

These items are intentionally not promoted into a governed destination layer, but they remain visible for traceability or operational context.

| # | Source Path | Source Item | Why Not Adopted | Current Treatment |
|---|---|---|---|---|
| 1 | `docs/schema-skeletons/00_INDEX.md` | Editorial Intelligence Schema Index | Navigation-only index after skeleton mapping is complete | Keep internal only as traceability material |
| 2 | `libraries/editorial_packs/README.md` | Editorial Packs README | Navigation-only usage documentation | Keep internal only as traceability material |
| 3 | `libraries/editorial_packs/promotion_manifest.json` | Editorial Pack Promotion Manifest | Internal promotion tracking manifest, not a governed Library Asset | Keep internal only as traceability material |
| 4 | `libraries/genre_bundles/INDEX.md` | Genre Bundles Index | Navigation-only index superseded by definition-layer control docs | Keep internal only as traceability material |
| 5 | `libraries/style_presets/INDEX.md` | Style Presets Index | Navigation-only index superseded by definition-layer control docs | Keep internal only as traceability material |
| 6 | `done/production_extraction_layer_v2/reports/hold_2_gap_audit_extraction_pass_2026-03-27.md` | Hold 2 Gap Audit | Hold-2 traceability report, not a governed support asset | Keep internal only until hold-2 review resolves |

---

## Duplicate Group Resolution Summary

| Duplicate group | Primary source | Secondary / archive source | Resolution status |
|---|---|---|---|
| Global Diction Signals | `libraries/editorial_packs/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | `done/…/framework_populated/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | Resolved |
| Semantic Gating Rules | `libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | `done/…/framework_populated/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | Resolved |
| Interaction Motifs | `libraries/editorial_packs/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | `done/…/framework_populated/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | Resolved |
| Scene Move Patterns | `libraries/editorial_packs/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | `done/…/framework_populated/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | Resolved |
| Global Scene Signals | `libraries/editorial_packs/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | `done/…/framework_populated/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | Resolved |
| Dialogue Behavior | `libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | `done/…/framework_populated/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | Resolved |
| Genre Bundles (30-file cluster) | `libraries/genre_bundles/*.md` | `done/…/genre_bundles/*.json` | Resolved |
| Style Presets (34-file cluster) | `libraries/style_presets/*.md` | `done/…/style_presets/*.json` | Resolved |

**Total duplicate groups resolved:** **8**

**Total duplicate items resolved:** **70**

**Residual ambiguity:** **None.** Every duplicate cluster has an identified primary source and an explicit secondary/archive treatment.
