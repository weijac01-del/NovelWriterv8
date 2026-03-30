# Dead / Duplicate / Archive List

> **Purpose:** Dedicated listing of all duplicates, stale materials, non-adopted materials, and archive candidates with rationale and supersession information.
>
> **Date:** 2026-03-30

---

**Total items in this list:** 90

## Duplicates

Items that exist in multiple locations. The primary source is identified; duplicates should be consolidated or removed.

| # | Source Path | Source Item | Superseded By | Preserve for Traceability? | Notes |
|---|-----------|-----------|--------------|--------------------------|-------|
| 1 | `done/production_extraction_layer_v2/assets/framework_populated/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | DP-GLOBAL-DICTION-SIGNALS-V1.json | `libraries/editorial_packs/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | No — dead weight | Exact duplicate; libraries/ version is authoritative |
| 2 | `done/production_extraction_layer_v2/assets/framework_populated/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | ERP-SEMANTIC-GATING-V1.json | `libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | No — dead weight | Exact duplicate; libraries/ version is authoritative |
| 3 | `done/production_extraction_layer_v2/assets/framework_populated/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | NG-INTERACTION-MOTIFS-V1.json | `libraries/editorial_packs/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | No — dead weight | Exact duplicate; libraries/ version is authoritative |
| 4 | `done/production_extraction_layer_v2/assets/framework_populated/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | PPP-SCENE-MOVE-AGG-V1.json | `libraries/editorial_packs/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | No — dead weight | Exact duplicate; libraries/ version is authoritative |
| 5 | `done/production_extraction_layer_v2/assets/framework_populated/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | SLX-GLOBAL-SCENE-SIGNALS-V1.json | `libraries/editorial_packs/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | No — dead weight | Exact duplicate; libraries/ version is authoritative |
| 6 | `done/production_extraction_layer_v2/assets/framework_populated/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | VP-DIALOGUE-BEHAVIOR-AGG-V1.json | `libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | No — dead weight | Exact duplicate; libraries/ version is authoritative |
| 7–36 | `done/production_extraction_layer_v2/assets/genre_bundles/*.json` (30 files) | Genre Bundle JSON extracts | `libraries/genre_bundles/*.md` (30 files) | Optional — machine-readable format | JSON extracts of Markdown originals; libraries/ Markdown is primary |
| 37–70 | `done/production_extraction_layer_v2/assets/style_presets/*.json` (34 files) | Style Preset JSON extracts | `libraries/style_presets/*.md` (34 files) | Optional — machine-readable format | JSON extracts of Markdown originals; libraries/ Markdown is primary |

---

## Stale Materials

Items superseded by newer versions or by the current system.

| # | Source Path | Source Item | Superseded By | Preserve for Traceability? | Notes |
|---|-----------|-----------|--------------|--------------------------|-------|
| 1 | `done/production_extraction_layer_v2/reports/repo_inventory_classification.csv` | Repo Inventory Classification (v1) | repo_inventory_classification_v2.csv or this source mapping layer | No — dead weight | Superseded by v2; stale |

---

## Archive Candidates

Items that served a purpose during earlier phases but are now superseded or no longer needed for active work.

| # | Source Path | Source Item | Why Archive | Superseded By | Preserve? |
|---|-----------|-----------|------------|--------------|----------|
| 1 | `done/production_extraction_layer_v2/README.md` | Production Extraction Layer v2 README | Process documentation; archival after mapping is complete | This source mapping layer | No — can be removed after mapping is finalized |
| 2 | `done/production_extraction_layer_v2/completion_manifest.json` | Completion Manifest | Process tracking manifest; no durable value beyond audit trail | This source mapping layer | No — can be removed after mapping is finalized |
| 3 | `done/production_extraction_layer_v2/assets/framework_operationalized/file_system_governance_v1.json` | File System Governance | Process governance document; archival after system is established | This source mapping layer | No — can be removed after mapping is finalized |
| 4 | `done/production_extraction_layer_v2/assets/framework_operationalized/supplemental_extraction_framework_v1.json` | Supplemental Extraction Framework | Process framework document; archival after extraction is complete | This source mapping layer | No — can be removed after mapping is finalized |
| 5 | `done/production_extraction_layer_v2/reports/framework_target_analysis.md` | Framework Target Analysis | Process report; archival after mapping complete | This source mapping layer | No — can be removed after mapping is finalized |
| 6 | `done/production_extraction_layer_v2/reports/gap_audit_extraction_pass_2026-03-27.md` | Gap Audit (Extraction Pass) | Process report; archival after mapping complete | This source mapping layer | No — can be removed after mapping is finalized |
| 7 | `done/production_extraction_layer_v2/reports/global_content_candidates_register.csv` | Content Candidates Register | Process register; superseded by this source mapping layer | This source mapping layer | No — can be removed after mapping is finalized |
| 8 | `done/production_extraction_layer_v2/reports/global_content_search_framework_population_v3.md` | Content Search Framework (v3) | Process report; superseded by this source mapping layer | This source mapping layer | No — can be removed after mapping is finalized |
| 9 | `done/production_extraction_layer_v2/reports/global_search_disposition_summary_v4.md` | Search Disposition Summary (v4) | Process report; superseded by this source mapping layer | This source mapping layer | No — can be removed after mapping is finalized |
| 10 | `done/production_extraction_layer_v2/reports/global_search_disposition_v4.csv` | Search Disposition Data (v4) | Process data; superseded by this source mapping layer | This source mapping layer | No — can be removed after mapping is finalized |
| 11 | `done/production_extraction_layer_v2/reports/global_search_remaining_candidates_v3.md` | Remaining Candidates (v3) | Process report; superseded by this source mapping layer | This source mapping layer | No — can be removed after mapping is finalized |
| 12 | `done/production_extraction_layer_v2/reports/repo_inventory_classification_v2.csv` | Repo Inventory Classification (v2) | Superseded by this source mapping layer | This source mapping layer | No — can be removed after mapping is finalized |
| 13 | `done/production_extraction_layer_v2/reports/unused_content_framework_mapping_v2.md` | Unused Content Mapping (v2) | Process report; superseded by this source mapping layer | This source mapping layer | No — can be removed after mapping is finalized |

---

## Non-Adopted / Internal-Only Materials (with archive-layer classification)

These items are classified as non-adopted but retained for internal reference. They are not promoted into any writer-facing layer.

| # | Source Path | Source Item | Why Not Adopted | Notes |
|---|-----------|-----------|----------------|-------|
| 1 | `docs/schema-skeletons/00_INDEX.md` | Editorial Intelligence Schema Index | Navigation document for schema skeletons; value is archival once skeletons mapped | Retain as internal reference |
| 2 | `libraries/editorial_packs/README.md` | Editorial Packs README | Internal documentation; value is navigational only | Retain as internal reference |
| 3 | `libraries/editorial_packs/promotion_manifest.json` | Editorial Pack Promotion Manifest | Internal tracking manifest; not a durable Library Asset | Retain as internal reference |
| 4 | `libraries/genre_bundles/INDEX.md` | Genre Bundles Index | Navigation index; superseded by definition-layer INDEX | Retain as internal reference |
| 5 | `libraries/style_presets/INDEX.md` | Style Presets Index | Navigation index; superseded by definition-layer INDEX | Retain as internal reference |
| 6 | `done/production_extraction_layer_v2/reports/hold_2_gap_audit_extraction_pass_2026-03-27.md` | Hold 2 Gap Audit | Hold-2 audit; retain for traceability until hold-2 items are resolved | Retain as internal reference |

---

## Duplicate Group Resolution Summary

All multi-parent ambiguity has been resolved. The following duplicate groups have been collapsed:

| Duplicate Group | Primary Source | Secondary / Archive |
|----------------|---------------|--------------------|
| Global Diction Signals | `libraries/editorial_packs/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` | `done/…/framework_populated/diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json` (archive) |
| Semantic Gating Rules | `libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` | `done/…/framework_populated/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json` (archive) |
| Interaction Motifs | `libraries/editorial_packs/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` | `done/…/framework_populated/narrative_graph/NG-INTERACTION-MOTIFS-V1.json` (archive) |
| Scene Move Patterns | `libraries/editorial_packs/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` | `done/…/framework_populated/phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json` (archive) |
| Global Scene Signals | `libraries/editorial_packs/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` | `done/…/framework_populated/scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json` (archive) |
| Dialogue Behavior | `libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` | `done/…/framework_populated/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json` (archive) |
| Genre Bundles (×30) | `libraries/genre_bundles/*.md` (Markdown) | `done/…/genre_bundles/*.json` (JSON secondary) |
| Style Presets (×34) | `libraries/style_presets/*.md` (Markdown) | `done/…/style_presets/*.json` (JSON secondary) |

**Total duplicate groups resolved: 8** (covering 70 individual duplicate pairs)

