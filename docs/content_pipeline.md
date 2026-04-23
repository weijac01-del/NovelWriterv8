# Content Pipeline

NovelWriter uses a governed five-trunk content system rooted at `content/`.

**Related documents:**
- `docs/repo_pack_intake.md` — Repo-side pack intake and promotion pipeline
- `docs/repo_pack_authoring_templates.md` — Copy-paste templates for all five families
- `docs/repo_pack_runtime_truth_matrix.md` — Promoted vs runtime-consumed truth matrix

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

## Live governed surface integrations

Phase one connects the governed runtime bundles to the following four surfaces. Each integration is live — not deferred:

### Blueprint
- `GovernedContentProvider` loads `content/40_runtime/surface_bundles/blueprint/bundle.json`.
- `extractBlueprintScaffolds(bundle)` extracts `templates/blueprint_sections` items.
- `BlueprintPage` calls `buildSectionFocus(governedScaffolds)` to derive authoritative section focus points.
- When the bundle is absent, `buildSectionFocus` falls back to `SECTION_FOCUS_FALLBACK` (hardcoded, degraded mode only).

### Guided Workflow
- `GovernedContentProvider` loads `content/40_runtime/surface_bundles/guided_workflow/bundle.json`.
- `extractStructureModels(bundle)` extracts `structure_models` items as `{ id: assetId, label }` options.
- `LaunchStep` select uses **governed asset IDs as option values** (e.g. `save_the_cat`), not display labels.
- `GoldenPathPage` passes `structure_model_id` to `createGoldenPathRun`; the backend validates against `_interim_story_framework_values()` and calls `_apply_framework_selection()` during greenlight.
- Legacy frontend labels (`save-the-cat` etc.) are resolved to governed IDs at backend ingestion via `_resolve_framework_id`.
- Fallback options in `FALLBACK_STRUCTURE_MODEL_OPTIONS` also use governed IDs; the fallback activates only when the bundle fails to load.

### Planning Studio
- `GovernedContentProvider` loads `content/40_runtime/surface_bundles/planning_studio/bundle.json`.
- `extractPlanningTemplates(bundle)` extracts `templates/planning_templates` items with `kind === 'planning_template'`.
- `PlanningHubPage` renders `PlanningTemplateGuide` inside each editor panel showing governed `fieldGroupLabels` as chips.
- `data-testid={planning-template-guide-${kind}}` is present when governed content is loaded.
- When the bundle is absent, `PlanningTemplateGuide` renders nothing (silent degraded mode).

### Writing Studio
- `GovernedContentProvider` loads `content/40_runtime/surface_bundles/writing_studio/bundle.json`.
- `extractWritingCues(bundle)` extracts `heuristics/compact_reference` items.
- `WorkstationPage` prepends governed cue references to the reference pane item list.
- Cue items have `id: governed-cue-${assetId}` and `subtitle: 'Governed writing support'`.

### Deferred surfaces
- `reference_panels` bundle is loaded by `GovernedContentProvider` but no phase-one surface consumes it yet.
- Direct/detail compatibility routes (`/artifacts`, `/artifacts/:id`, `/editor/:id`) are not integrated in phase one; the integration claim was removed from prior PR drafts.

## Backend governed API

The app now exposes two governed content endpoints:

- `GET /api/governed-content/surface-bundle/{surface}` — returns the surface bundle JSON (400 for unknown surface name, 404 when bundle file absent, 200 with bundle).
- `GET /api/governed-content/framework-registry` — returns `{"frameworks": [...], "legacy_id_map": {...}}` for the governed structure model registry.

These endpoints are backed by `load_surface_bundle(surface)` in `content_pipeline/access.py`, which is `@lru_cache`'d per surface name.

## Web-app isolation (pre-phase-one behaviors)

The governed five-trunk content tree is still phase-one scoped. Repo-side library families are **not** canonical assets under `content/20_canonical_assets`.

However, the repo now includes a separate **repo-side substantive library lane** for:
- `scene_lexicon_pack`
- `diction_pack`
- `voice_pack`
- `phrase_pattern_pack`
- `repair_precedents`

Rules implemented now for that lane:
- source records stay repo-side under `libraries/`
- target families are authored as one-record-per-file libraries
- machine-enforced family contracts validate the source records
- graph integrity is validated across linked constructs before promotion
- richness/coverage validation must pass before promotion
- promoted outputs, runtime catalogs, and the manifest must stay coherent with the current source records
- only reduced runtime-safe outputs under `libraries/*/promoted_runtime/` are eligible for runtime consumption
- current live runtime use is partial:
  - `scene_lexicon_pack` is consumed by `scene_engine.py` through one selected/default promoted record plus its validated source record fields
  - `voice_pack`, `diction_pack`, and `phrase_pattern_pack` are promoted repo-side but are **not** currently surfaced as live runtime-control selectors because they do not yet have honest downstream consumers
- raw heavy source records are not used directly by the runtime-control UI

`editorial_rule_pack` and `narrative_graph` remain on their existing direct-file loading paths.

## Validation

The content build validates:
- schema shape via Pydantic models
- duplicate asset IDs / cross-family collisions
- broken required source references
- overlay target and ID conflicts
- visibility-policy violations
- runtime-bundle leakage of provenance-only/source-index/corpus payloads
- raw payload leakage in runtime surface bundle items
- repo-side library family contracts for the five target substantive families
- linked-construct target existence and family/ID consistency across the five target families
- richness thresholds (count, thickness, variety, machine usability, downstream usefulness)
- promotion gating for repo-side substantive library families
- reduced runtime option outputs emitted from validated source libraries only
- promoted-output/source-record coherence
- runtime catalog coherence with the current promoted output set
- stale manifest/runtime artifact drift after source-record edits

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
