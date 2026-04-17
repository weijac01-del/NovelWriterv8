# Content Pipeline

NovelWriter uses a governed five-trunk content system rooted at `content/`.

## Trunks

- `content/00_governance` — ingestion policy, overlay rules, build reports, and content governance receipts.
- `content/10_provenance` — preserved uploaded bundles, extracted handoff materials, and traceability-only source artifacts.
- `content/20_canonical_assets` — normalized canonical assets in the shared envelope format.
- `content/30_corpus` — LitBank manifests, corpus manifest rows, pilot entity samples, and deferred derived-signal scaffolding.
- `content/40_runtime` — compact surface bundles, registries, and search indexes safe for app/runtime consumption.

## Canonical storage model

NovelWriter uses **one-file-per-asset** JSON envelopes for canonical assets and corpus records.

Why this model:
- easiest to diff and review
- explicit per-asset governance and visibility
- deterministic overlay replacement
- straightforward validation and registry generation

Every canonical asset envelope includes:
- `asset_id`
- `asset_family`
- `asset_subfamily`
- `schema_version`
- `status`
- `display`
- `targets`
- `governance`
- `provenance`
- `payload`

## Base assets and micro-pass overlay

Base canonical assets come from:
- `Source Material/Working/raw/novelwriter_product_assets_completed.zip`

Micro-pass patch assets come from:
- `Source Material/Working/raw/product_assets_final_micro_pass_files.zip`

Overlay semantics are explicit and enforced:
- exact relative path match only
- full-file replacement at the matching canonical asset path
- unknown target path => hard failure
- asset-id mismatch between base and overlay => hard failure
- overlay application is recorded in `content/00_governance/overlay_report.json`

## Approved phase-one canonical inputs

Phase one limits pipeline inputs to:
1. **Product assets** (base + overlay): templates, structure models, heuristics, craft ontology, source index.
2. **Fiction editorial pack bundle**: fiction editorial packs in a separate `editorial_packs/fiction_bundle` namespace.

Repo-side library families (genre bundles, style presets, existing editorial runtime packs, repair precedents) are **not** promoted into the governed content system in phase one. They remain where they are in the repo and are loaded by their existing direct-file paths.

Canonical families produced in phase one:
- `templates/blueprint_sections`
- `templates/planning_templates`
- `structure_models/core`
- `heuristics/writing`
- `editorial_packs/fiction_bundle`
- `resources/craft_ontology`
- `source_index/core`

## Editorial packs

The fiction editorial bundle is ingested into `content/20_canonical_assets/editorial_packs/fiction_bundle`.

Rules implemented:
- kept separate from templates and heuristics
- `pack_status` preserved (`canonical_first_wave`, `canonical_framework`, `provisional_pending_corroboration`)
- tagged mainly as `hidden_runtime_support`
- not shipped as raw pack bodies in normal surface bundles
- only labels, summaries, status, and metadata are surfaced in runtime reference panels

## Provenance and preprocessing

`novelwriter_preprocessing_bundle_v2.zip` is preserved under provenance only.

What it is used for in phase one:
- traceability
- schema/handoff documentation
- source-to-surface mapping evidence

What it is **not** used for in phase one:
- direct frontend/runtime content
- raw document shipping to user-facing bundles

## LitBank staging

LitBank is staged under `content/30_corpus` only.

Implemented now:
- source manifests preserved under `content/30_corpus/manifests`
- manifest rows under `content/30_corpus/normalized/litbank/work_manifest_rows` (these are work-level manifest rows, not normalized entity output)
- pilot entity extract and mention samples under `content/30_corpus/normalized/litbank/pilot_samples` (these are raw pilot samples, not normalized entity output)
- work index registry under `content/30_corpus/work_indexes`
- deferred derived-signal registry under `content/30_corpus/derived_signals`
- ingest audit report under `content/30_corpus/audit`

Not implemented in phase one:
- normalized entity-layer records
- visible LitBank UI content
- raw corpus browsing
- downstream signal libraries beyond the deferred registry stub

## Runtime bundles

Surface-safe runtime bundles are emitted to:
- `content/40_runtime/surface_bundles/blueprint/bundle.json`
- `content/40_runtime/surface_bundles/guided_workflow/bundle.json`
- `content/40_runtime/surface_bundles/planning_studio/bundle.json`
- `content/40_runtime/surface_bundles/writing_studio/bundle.json`
- `content/40_runtime/surface_bundles/reference_panels/bundle.json`

Runtime registries are emitted to:
- `content/40_runtime/registries/asset_registry.json`
- `content/40_runtime/registries/runtime_bundle_registry.json`

Search indexes are emitted to:
- `content/40_runtime/search_indexes/surface_search_index.json`

No runtime control catalog is emitted in phase one. The app continues to use its existing direct-file runtime control definitions.

## Phase-one visibility rules

Enforced now:
- no visible pack browser
- no raw uploaded-file runtime consumption
- no heavy editorial-pack panels in Blueprint, Guided Workflow, Planning Studio, or Writing Studio
- no raw LitBank or corpus payloads in runtime surface bundles
- no provenance-only assets marked for frontend shipping
- no editorial-pack items in non-reference surface bundles
- no runtime control catalog that could serve as a de facto control browser

## Web-app integration status

The web app now consumes governed runtime surface bundles for all five approved phase-one surfaces:

| Surface | Governed endpoint | Content sourced |
|---------|------------------|----------------|
| Blueprint | `/api/governed-content/surface-bundle/blueprint` | Section scaffolds, structure model summaries |
| Guided Workflow | `/api/governed-content/surface-bundle/guided_workflow` | Structure model choices |
| Planning Studio | `/api/governed-content/surface-bundle/planning_studio` | Planning templates, structure models |
| Writing Studio | `/api/governed-content/surface-bundle/writing_studio` | Compact writing cues |
| Reference Panels | `/api/governed-content/surface-bundle/reference_panels` | Read-only summaries, pack metadata |

The authoritative story-framework registry and framework planning roles are sourced from governed canonical assets via `load_surface_bundle("blueprint")` and `load_asset_payload()` respectively.

Hardcoded content sources that previously served the same data are fenced as deprecated fallbacks. They only activate when governed bundles are missing (e.g., content pipeline has not been built). New governed IDs are the live authoritative source of truth.

Repo-side library families (genre bundles, style presets, editorial runtime packs, repair precedents, etc.) remain on their existing direct-file paths and are **not** part of the governed content system in phase one.

## Validation

The content build validates:
- schema shape via Pydantic models
- duplicate asset IDs / cross-family collisions
- broken required source references
- overlay target and ID conflicts
- visibility-policy violations
- runtime-bundle leakage of provenance-only/source-index/corpus payloads
- raw payload leakage in runtime surface bundle items

## Commands

Build the content tree:

```bash
novelwriter build-content
```

Validate the built tree:

```bash
novelwriter validate-content
```

## Adding future bundles safely

1. Preserve raw uploads under `content/10_provenance`.
2. Define governance and visibility before promotion.
3. Normalize promoted assets into one-file-per-asset envelopes.
4. Keep editorial packs separate from templates/heuristics.
5. Keep corpus inputs under `content/30_corpus` unless a derived signal is explicitly promoted.
6. Emit only compact, surface-appropriate runtime bundles.
7. Do not promote repo-side library families into the governed content system without explicit approval.
8. Update validation when adding a new family, subfamily, or required reference rule.
