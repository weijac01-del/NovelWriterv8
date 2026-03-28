# Gap Audit And Extraction Pass

Date: 2026-03-27

## Summary

- Total unmapped files reviewed: 370
- Total plausibly promotable candidates: 40
- Total rejected candidates: 330
- Total P1 candidates: 21
- Total P2 candidates: 13
- Total P3 candidates: 6
- Total DROP candidates: 330

## Candidate Table

| file_path or file_family | current_classification | mapped_in_done_v2 | promotability_assessment | why_it_still_matters | best_target_framework | required_action | priority |
|---|---|---:|---|---|---|---|---|
| `src/novelwriter/ai/prompts/definitions/*.prompt.yml` (14 files) | runtime-asset | no | genuinely promotable | Core stage prompts still govern normalization, concepting, spec build, planning, drafting, QA, revision, and editorial analysis, but were not yet surfaced in `done` as a reusable runtime asset registry. | reusable runtime content layer | Normalize into a stage-aligned prompt registry asset. | P1 |
| `docs/schema-skeletons/{00,01,02,04,05,06,07}*.md` (7 files) | framework | no | genuinely promotable | These are close-to-production schema skeletons that define the editorial asset layer and registry shape, but were not yet operationalized into the done layer. | planning / structure asset | Extract into a structured schema-blueprint pack. | P1 |
| `docs/build-packet/01_PACK_CONSTRUCTION_SPEC.md` + `02_SEED_PACK_PLAN.md` + `03_SOURCE_TO_PACK_MAP.md` + `04_PACK_AUTHORING_RULES.md` + `05_MVP_BUILD_SEQUENCE.md` (5 files) | framework | no | genuinely promotable | They still hold the locked pack-build order, seed-pack priorities, authoring constraints, and source-to-pack mapping logic for framework construction. | planning / structure asset | Consolidate into a machine-readable pack-build framework asset. | P2 |
| `docs/build-packet/extraction_supplement/01-06*.md` (6 files) | framework | no | genuinely promotable | They define the later-wave evidence model, source-class mapping, extraction target model, and safe-use gating for supplemental asset families that are only partially reflected in current done outputs. | source-to-framework mapping input | Consolidate into a machine-readable supplemental extraction framework asset. | P2 |
| `docs/project-instructions/File Management System (AI-Optimized).md` | framework | no | probably promotable | It still contains concrete storage governance, metadata, indexing, pointer, and automation rules that were not yet promoted into the extraction layer. | planning / structure asset | Normalize into a storage-governance framework asset. | P2 |
| `Source Material/Working/agent_character_dialogue_batch/evidence/continuity_signal_candidate.jsonl.gz` | archive-only (underclassified) | no | probably promotable | The file contains reusable dialogue-behavior continuity signals that can safely become a QA-only speaker-signature asset after abstraction. | continuity / QA asset | Aggregate into abstraction-only speaker-signature bands. | P2 |
| `docs/project-instructions/Project Overview.md` + `docs/project-instructions/Checklist and Status.md` (2 files) | framework | no | unclear | They still contain useful planning context, but much of the substance is already duplicated or superseded by newer root/product docs and current trackers. | planning / structure asset | Hold until a broader documentation convergence pass. | P3 |
| `Source Material/Working/agent_character_dialogue_batch/evidence/{character_archetype,character_role,character_trait,scenario_prompt}_candidate.jsonl.gz` (4 files) | archive-only (underclassified) | no | unclear | The family may support later persona-system or character-template work, but it remains character-specific, IP-heavy, and insufficiently abstracted for safe promotion today. | voice pack / planning asset | Hold for a later abstraction pass with stronger de-identification. | P3 |
| `Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/*` (34 files) | runtime-asset | no | probably not promotable | Most of the substantive family is already represented by `DP-SEMANTIC-CORE-V1`, `ERP-SEMANTIC-GATING-V1`, `NG-INTERACTION-MOTIFS-V1`, `SLX-DIALOGUE-EXCHANGE-V1`, and existing supplemental bundles. The remaining members are raw, gated, or duplicate evidence copies. | already promoted / supplemental provenance only | Do not re-promote; keep as provenance inputs only. | DROP |
| `Source Material/Working/agent_book_chunk_relation_evaluation_batch/outputs/*` (12 files) | runtime-asset / archive-only mix | no | definitely not promotable as new work | The promotable scene, continuity, and QA substance is already surfaced in `SLX-GLOBAL-SCENE-SIGNALS-V1`, `DP-GLOBAL-DICTION-SIGNALS-V1`, `PPP-SCENE-MOVE-AGG-V1`, `continuity_checkpoint_bundle.json`, and `qa_evaluation_fixture_bundle.json`. | already promoted / supplemental provenance only | Do not re-promote; keep as provenance inputs only. | DROP |
| `Source Material/Working/agent_character_dialogue_batch` remaining archive files (24 files after holds) | archive-only | no | definitely not promotable | Remaining files are raw inputs, validation artifacts, or IP-heavy bundles whose safe abstractions are already partially surfaced elsewhere. | archive-only / ignore-only | Do not promote in this pass. | DROP |
| `Source Material/Working/*/normalize*.py` (2 files) | framework | no | definitely not promotable | These are batch implementation helpers, not reusable framework or content assets. | none | Keep as upstream tooling only. | DROP |
| `docs/build-packet/00_READ_ME_FIRST.md` + `docs/build-packet/extraction_supplement/00_READ_ME_FIRST.md` + `docs/project-instructions/START HERE README.md` (3 files) | framework | no | definitely not promotable | Pointer/readme wrappers are useful navigation aids but do not contain enough new framework substance beyond the promoted core docs. | none | Do not promote separately. | DROP |
| `libraries/style_presets/INDEX.md` + `libraries/genre_bundles/INDEX.md` (2 files) | mixed | no | definitely not promotable | They are library pointers already superseded by the normalized JSON assets under `done/assets/style_presets` and `done/assets/genre_bundles`. | already promoted | No new work required. | DROP |
| `Source Material/*.pdf` ignore family (11 files) | ignore | no | definitely not promotable | They are intentionally ignored reference packets in the primary ledger. | none | Keep ignored. | DROP |
| `Source Material/Raw Data/*` and mirrored raw working inputs (219 files) | archive-only | no | definitely not promotable | Raw dumps, corpora shards, and intermediate records are upstream material, not canonical framework assets. | archive-only | Do not promote. | DROP |
| `src/novelwriter/*` production runtime framework code excluding prompt definitions (49 files) | framework | no | definitely not promotable | This is executable application implementation, not reusable framework content or extraction-layer substance. | none | Leave in source runtime only. | DROP |
| `src/novelwriter/web/static/*` (3 files) | runtime-asset | no | definitely not promotable | Static web shell files are runtime plumbing without downstream editorial or framework value. | none | Do not promote. | DROP |

## Extraction Outputs Created

- `done/production_extraction_layer_v2/assets/framework_operationalized/pack_build_framework_v1.json`
- `done/production_extraction_layer_v2/assets/framework_operationalized/supplemental_extraction_framework_v1.json`
- `done/production_extraction_layer_v2/assets/framework_operationalized/file_system_governance_v1.json`
- `done/production_extraction_layer_v2/assets/framework_operationalized/editorial_schema_blueprints_v1.json`
- `done/production_extraction_layer_v2/assets/runtime_prompt_assets/novelwriter_pipeline_prompt_registry_v1.json`
- `done/production_extraction_layer_v2/assets/framework_populated/continuity_qa/CQA-SPEAKER-SIGNATURES-V1.json`

## Residual Gap After This Pass

- `docs/project-instructions/Project Overview.md`
- `docs/project-instructions/Checklist and Status.md`
- `Source Material/Working/agent_character_dialogue_batch/evidence/character_archetype_candidate.jsonl.gz`
- `Source Material/Working/agent_character_dialogue_batch/evidence/character_role_candidate.jsonl.gz`
- `Source Material/Working/agent_character_dialogue_batch/evidence/character_trait_candidate.jsonl.gz`
- `Source Material/Working/agent_character_dialogue_batch/evidence/scenario_prompt_candidate.jsonl.gz`

These remain because they are either broader planning docs better handled in a later documentation-convergence pass, or character-specific evidence families that still need stronger de-identification and policy review before safe promotion.
