# Phase 1 Report — Main

Section A: Full file coverage proof
Method: multiple repo-slice agents were deployed across src/tests/fixtures, frontend, and docs/content/pipeline/artifacts/scripts/workstreams, then reconciled against a full tracked-file traversal of the live repo.

Tracked coverage: 1,176 tracked files across 202 tracked directories were read/traversed from the live checkout.

Root files reviewed:
.env.example, .gitignore, .python-version, AGENTS.md, CHANGELOG.md, CONTRIBUTING.md, Makefile, README.md, pyproject.toml, requirements-dev.txt, requirements.txt, tox.ini

Top-level tracked paths reviewed (all tracked files under each were read):

.github (9)
Source Material (209)
artifacts (36)
content (269)
docs (38)
fixtures (41)
frontend (194)
libraries (80)
pipeline (93)
scripts (11)
src (105)
tests (38)
workstreams (41)
Tracked directories reviewed:

```text
.github
.github/ISSUE_TEMPLATE
.github/instructions
.github/workflows
Source Material
Source Material/Working
Source Material/Working/agent_3_semantic_diction_supplemental_batch
Source Material/Working/agent_3_semantic_diction_supplemental_batch/manifests
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/evidence_candidates
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/gated
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/gated/evidence_candidates
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/gated/synthesis_bundles
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/production_ready
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/production_ready/evidence_candidates
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/production_ready/synthesis_bundles
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/raw_normalized
Source Material/Working/agent_3_semantic_diction_supplemental_batch/outputs/synthesis_bundles
Source Material/Working/agent_3_semantic_diction_supplemental_batch/raw_inputs
Source Material/Working/agent_book_chunk_relation_evaluation_batch
Source Material/Working/agent_book_chunk_relation_evaluation_batch/outputs
Source Material/Working/agent_book_chunk_relation_evaluation_batch/outputs/evaluation
Source Material/Working/agent_book_chunk_relation_evaluation_batch/outputs/evidence
Source Material/Working/agent_book_chunk_relation_evaluation_batch/outputs/raw_normalized
Source Material/Working/agent_book_chunk_relation_evaluation_batch/outputs/synthesis
Source Material/Working/agent_book_chunk_relation_evaluation_batch/raw_inputs
Source Material/Working/agent_book_chunk_relation_evaluation_batch/validation
Source Material/Working/agent_character_dialogue_batch
Source Material/Working/agent_character_dialogue_batch/bundles
Source Material/Working/agent_character_dialogue_batch/evidence
Source Material/Working/agent_character_dialogue_batch/inputs
Source Material/Working/agent_character_dialogue_batch/inputs/raw
Source Material/Working/agent_character_dialogue_batch/normalized
Source Material/Working/raw
artifacts
artifacts/ui-review
artifacts/ui-review/2026-04-15-playwright-pass
content
content/00_governance
content/10_provenance
content/10_provenance/editorial_bundle
content/10_provenance/litbank_bundle
content/10_provenance/preprocessing_bundle
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/README
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/product_assets
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/product_assets/blueprint_sections
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/product_assets/craft_ontology
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/product_assets/planning_templates
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/product_assets/source_index
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/product_assets/structure_models
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/product_assets/writing_heuristics
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/prompts
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/schemas
content/10_provenance/preprocessing_bundle/preprocessing_bundle_v2/sources
content/10_provenance/product_assets_base
content/10_provenance/product_assets_base/product_assets
content/10_provenance/product_assets_base/product_assets/blueprint_sections
content/10_provenance/product_assets_base/product_assets/craft_ontology
content/10_provenance/product_assets_base/product_assets/planning_templates
content/10_provenance/product_assets_base/product_assets/source_index
content/10_provenance/product_assets_base/product_assets/structure_models
content/10_provenance/product_assets_base/product_assets/writing_heuristics
content/10_provenance/product_assets_overlay
content/10_provenance/product_assets_overlay/product_assets
content/10_provenance/product_assets_overlay/product_assets/blueprint_sections
content/10_provenance/product_assets_overlay/product_assets/structure_models
content/10_provenance/raw_uploads
content/20_canonical_assets
content/20_canonical_assets/editorial_packs
content/20_canonical_assets/editorial_packs/fiction_bundle
content/20_canonical_assets/heuristics
content/20_canonical_assets/heuristics/writing
content/20_canonical_assets/resources
content/20_canonical_assets/resources/craft_ontology
content/20_canonical_assets/source_index
content/20_canonical_assets/source_index/core
content/20_canonical_assets/structure_models
content/20_canonical_assets/structure_models/core
content/20_canonical_assets/templates
content/20_canonical_assets/templates/blueprint_sections
content/20_canonical_assets/templates/planning_templates
content/30_corpus
content/30_corpus/audit
content/30_corpus/derived_signals
content/30_corpus/manifests
content/30_corpus/normalized
content/30_corpus/normalized/litbank
content/30_corpus/normalized/litbank/pilot_samples
content/30_corpus/normalized/litbank/work_manifest_rows
content/30_corpus/work_indexes
content/40_runtime
content/40_runtime/registries
content/40_runtime/search_indexes
content/40_runtime/surface_bundles
content/40_runtime/surface_bundles/blueprint
content/40_runtime/surface_bundles/guided_workflow
content/40_runtime/surface_bundles/planning_studio
content/40_runtime/surface_bundles/reference_panels
content/40_runtime/surface_bundles/writing_studio
docs
docs/architecture
docs/architecture/github-models-hotswap
docs/audits
docs/editorial
docs/status
docs/testing
fixtures
fixtures/document_boundary
fixtures/edge_cases
fixtures/golden
frontend
frontend/public
frontend/src
frontend/src/api
frontend/src/assets
frontend/src/components
frontend/src/components/blueprint
frontend/src/components/command
frontend/src/components/editor
frontend/src/components/golden-path
frontend/src/components/layout
frontend/src/components/planning
frontend/src/components/shared
frontend/src/components/ui
frontend/src/components/workstation
frontend/src/config
frontend/src/hooks
frontend/src/lib
frontend/src/lib/icons
frontend/src/lib/ui
frontend/src/pages
frontend/src/store
frontend/src/styles
frontend/src/test
frontend/src/types
frontend/src/utils
libraries
libraries/editorial_packs
libraries/editorial_packs/diction_pack
libraries/editorial_packs/editorial_rule_pack
libraries/editorial_packs/narrative_graph
libraries/editorial_packs/phrase_pattern_pack
libraries/editorial_packs/scene_lexicon_pack
libraries/editorial_packs/voice_pack
libraries/genre_bundles
libraries/repair_precedents
libraries/style_presets
pipeline
pipeline/00_ADMIN
pipeline/01_CORPUS_STATIC
pipeline/02_CORPUS_RUNS
pipeline/03_PIPELINE
pipeline/03_PIPELINE/schemas
pipeline/03_PIPELINE/schemas/archived
pipeline/03_PIPELINE/schemas/examples
pipeline/04_SPECS
pipeline/05_DRAFTS
pipeline/06_EXPORTS
pipeline/06_EXPORTS/archive_siege
pipeline/06_EXPORTS/checkpoints
pipeline/07_PROMPTS
pipeline/08_AUTOMATIONS
pipeline/09_TESTS
pipeline/99_ARCHIVE
scripts
scripts/dev
scripts/run
scripts/test
src
src/novelwriter
src/novelwriter/ai
src/novelwriter/ai/prompts
src/novelwriter/ai/prompts/definitions
src/novelwriter/ai/providers
src/novelwriter/content_pipeline
src/novelwriter/evals
src/novelwriter/evaluation
src/novelwriter/execution
src/novelwriter/governance
src/novelwriter/model_lab
src/novelwriter/prompt_lab
src/novelwriter/repair
src/novelwriter/scoring
src/novelwriter/stages
src/novelwriter/web
src/novelwriter/web/demo
src/novelwriter/web/static
tests
tests/evaluation
tests/execution
workstreams
workstreams/Audit
workstreams/audit
workstreams/editorial_intelligence_automation
workstreams/import_system
workstreams/platform_reliability_governance
workstreams/platform_reliability_governance/runbooks
workstreams/platform_reliability_governance/tests
workstreams/source_intelligence_retrieval
workstreams/source_intelligence_retrieval/reference
workstreams/source_intelligence_retrieval/validation
```

## Section B: Complete demo/seed inventory

### Backend / runtime

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/archive_siege_seed.py**
Symbols: `ARCHIVE_SIEGE_DEMO_PROJECT_ID`, `ARCHIVE_SIEGE_PROJECT_TITLE`, `ARCHIVE_SIEGE_RUN_ID`, `ARCHIVE_SIEGE_SPEC_ID`, `ARCHIVE_SIEGE_INTERIM_PLAN_ID`, `ARCHIVE_SIEGE_STRUCTURE_ID`, `ARCHIVE_SIEGE_SCENE_PLAN_ID`, `ARCHIVE_SIEGE_CHARACTER_MAP_ID`, `ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID`, `ARCHIVE_SIEGE_WORLD_RULES_ID`, `ARCHIVE_SIEGE_PLANNING_NOTES_ID`, `ARCHIVE_SIEGE_PLANNING_BOARD_ID`, `ARCHIVE_SIEGE_MANUSCRIPT_IDS`, `ARCHIVE_SIEGE_CONTINUITY_LEDGER_ID`, `ARCHIVE_SIEGE_EXPORT_MANIFEST_ID`, `ARCHIVE_SIEGE_QA_ARTIFACT_ID`, `ARCHIVE_SIEGE_REVISION_ARTIFACT_ID`, `ARCHIVE_SIEGE_EDITORIAL_BRIEF_ID`, `ARCHIVE_SIEGE_PREDRAFT_ARTIFACT_IDS`, `ARCHIVE_SIEGE_DEMO_ARTIFACT_IDS`
Behavior: central hardcoded Archive Siege demo ID map and artifact roster.
Category: seed definition

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/demo/archive_siege_provider.py**
Symbols: `ArchiveSiegeProvider`, `is_demo_project()`, `is_demo_artifact()`, `seed_project()`, `runtime_control_definitions()`, `runtime_control_options()`, `seed_artifacts()`, `planning_board_project_id()`, `project_graph_artifact_ids()`
Behavior: provider/orchestrator that gates demo project/artifact checks, seeds the demo project, and rewrites project-graph artifact selection for the demo branch.
Category: seed provider/orchestrator

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py**
Symbols/routes:
- `_archive_siege_demo_provider()`
- `_is_archive_siege_demo_project()` / `_is_archive_siege_demo_artifact()`
- `_archive_siege_seed_input()`
- `_archive_siege_planning_chapters()` / `_archive_siege_planning_rows()`
- `_archive_siege_active_spec()` / `_archive_siege_spec_payload()` / `_archive_siege_active_spec_revision_id()`
- `_archive_siege_mode_metadata()` (`"mode_origin": "seed_data"`)
- `_archive_siege_scene_plan_rows()`
- `_archive_siege_structure_model_payload()`
- `_archive_siege_scene_plan_payload()`
- `_archive_siege_character_map_payload()`
- `_archive_siege_relationship_map_payload()`
- `_archive_siege_world_rules_artifact_payload()`
- `_archive_siege_planning_notes_payload()`
- `_archive_siege_planning_board_payload()`
- `_archive_siege_predraft_artifacts()`
- `_archive_siege_runtime_control_definitions_cached()`
- `_archive_siege_runtime_controls_payload()`
- `_archive_siege_selected_framework_id()`
- `_archive_siege_runtime_control_selection_map()`
- `_archive_siege_runtime_control_surfaces_cached()`
- `_archive_siege_runtime_control_catalog()` / `_archive_siege_runtime_control_detail()`
- `_seed_packet_queue_state()` / `_seed_packet_state_history()`
- `_archive_siege_predraft_reference_payloads()`
- `_archive_siege_seed_artifacts()`
- `_archive_siege_session_state()`
- `_ensure_archive_siege_seeded()`
- `_load_artifact_for_read()`
- `POST /api/demo/seed`
- `GET /api/workstation/runtime-controls/catalog`
- `GET /api/workstation/runtime-controls/detail`
- `GET /api/workstation/project-graph`
- `GET /api/workstation/planning-grid`
- `PATCH /api/workstation/planning-grid/{row_id}`
- `POST /api/workstation/planning-grid/reorder`
- export bundle path in `/api/workstation/export-package`

Behavior: main demo seed/orchestration hub. It fabricates Archive Siege seed input, concept candidates, spec, planning board, reference docs, runtime-control selections, chapter packet queue states/history, seeded workflow state, export bundles, and in-memory fallback reads for demo artifact IDs. It also contains demo-specific mutation branches on planning-grid updates/reorders and demo-specific export inclusion of predraft artifacts.
Category: seed provider/orchestrator / endpoint/transport / state derivation / fallback/defaulting / export/reporting

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py**
Symbols: `_make_engine()`, `create_run()`, `execution_mode = "mock_deterministic"`, `"execution_notice": "This run uses the deterministic mock execution provider in this environment."`
Behavior: non-demo fake execution path; backend run creation is explicitly mock-backed and advertised as such.
Category: other

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py**
Symbols: `workflow_runtime_metadata(queue_mode=_queue_mode(), execution_mode="seeded_snapshot", runtime_origin="seeded_flagship", seeded=True)` inside `_archive_siege_run_detail_payload()` / `_archive_siege_session_state()`
Behavior: seeded flagship run posture with pre-completed workflow metadata.
Category: state derivation

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/models.py**
Symbols: `ProjectRecord.is_demo`; embedded example payload fields including `CHPK-ARCHIVE-001`, `chapter_id: "CH-ARCHIVE-001"`, `spec_id: "SPEC-000001"`, `workflow_mode: "quick_draft"` in model examples
Behavior: schema-level support for demo flag plus embedded seeded/example document state in model examples.
Category: seed definition / docs/comments

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/providers.py**
Symbols: `MockProvider`, `_default_responses`, fallback string `"[MockProvider] No canned response..."`
Behavior: canned deterministic text generation for concept/spec/scene/continuity/evaluation tasks.
Category: seed provider/orchestrator / other

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/ai/providers/mock.py**
Symbols: `_MOCK_RESPONSES`, `MockProvider`
Behavior: second mock-provider implementation with structured canned JSON/text responses for concept_generation, concept_evaluation, spec_generation, planning, scene_generation, bounded_drafting, etc.
Category: other

**/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/cli.py**
Symbols: `_generate_id()`, commands using `MockProvider()` (run, graph/pipeline execution helpers)
Behavior: CLI paths that run with mock providers and generate synthetic IDs/examples.
Category: other

### Frontend source

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/store/modeStore.ts**
Symbols: `DEFAULT_MODE`, `HYBRID_FALLBACK_POLICY`, `QUICK_DRAFT_FALLBACK_POLICY`, `getFallbackPolicy()`, `setMode()`, `hydrated`
Behavior: local fallback governance policies populate mode state before API hydration.
Category: fallback/defaulting

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/utils/childDocuments.ts**
Symbols: `buildChildDocumentPayload()`, injected governance values `governing_state: 'governing'`, `freshness_state: 'fresh'`, `readiness_state: 'not_checked'`, `reconcile_state: 'not_required'`, `export_state: 'ready_with_warnings'`, dependency defaults `freshness_state: 'fresh'`, `reconcile_state: 'not_required'`
Behavior: frontend pre-earns governance/freshness/export posture at payload construction time.
Category: state derivation / fallback/defaulting

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/utils/legacyBlueprintFallbacks.ts**
Symbols: `LegacyBlueprintSectionFallback`, `buildLegacyBlueprintSectionFallbacks()`
Behavior: derives fallback Blueprint section previews from legacy/partial spec data when child docs are missing.
Category: fallback/defaulting / UI/rendering

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/utils/goldenPath.ts**
Symbols: `buildSeedIdea()`, `sessionToRunDetail()`
Behavior: synthesizes a seed idea string from launch inputs, falls back to `${projectName} novel premise.`, and maps run detail with hardcoded tokens: 0, cost: 0, continuity: `[]`.
Category: state derivation / fallback/defaulting

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/pages/ProjectSetupPage.tsx**
Symbols: canned genre list, structure-model list, placeholders `e.g., 25`, `e.g., 80000`, premise placeholder, mode cards
Behavior: seeded setup/UI defaults and canned option bundles.
Category: UI/rendering / fallback/defaulting

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/pages/SearchPage.tsx**
Symbols: `QUICK_SEARCH_SUGGESTIONS = ['Chapter 12 draft', 'Archive Siege chapter packet', 'Latest editorial review', 'Runtime Quick Draft run']`
Behavior: search surface ships demo/project-specific canned suggestion chips.
Category: UI/rendering

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/components/golden-path/LaunchStep.tsx**
Symbol/text: `"Use AI drafting for chapter prose, with template fallback if AI is unavailable."`
Behavior: explicit template fallback posture in launch UI.
Category: docs/comments / UI/rendering

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/types/api.ts**
Symbols: `is_demo`, governance state enums (`fresh`, `governing`, `not_required`, `ready_with_warnings`)
Behavior: API contracts expose demo flag and the same governance/export state vocabulary used in seeded/fallback payloads.
Category: other

### Frontend tests / fixture-backed UI state

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/utils.tsx**
Symbols: `DEFAULT_TEST_PROJECT`, `seedProjectContext()`, `renderWithProviders()`
Behavior: central seeded project fixture and test-time project-context injection.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/project-selection-page.test.tsx**
Symbols/tests: mocked second project `{ project_id: 'PROJ-002', title: 'Second Project', is_demo: true }`
Behavior: explicit demo project fixture rendered in project selection tests.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/project-setup-seed-fields.test.tsx**
Symbols/tests: verifies seed fields and payload `genre`, `target_chapters`, `target_word_count`, `structure_model`, `premise`
Behavior: tests depend on seeded setup-context values.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/golden-path.test.tsx**
Symbols/tests: `seedHandoffMocks()`, `awaitingResponse`, `specReviewResponse`, `completedResponse`, concept IDs `CPT-001`/`CPT-002`, `project_id: 'PROJ-001'`, `project_title: 'Archive Siege'`
Behavior: canned guided-workflow state fixtures for concept/spec/completed handoff.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/golden-path-utils.test.ts**
Symbols/tests: `buildSeedIdea()` expectations using Archive Siege; seeded session IDs `GPRUN-001`, `CPT-001`, `MANU-001`, `SPEC-001`
Behavior: test assertions depend on canned seed-idea composition and seeded run IDs.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/blueprint-child-payload-truth.test.tsx**
Tests: asserts `buildChildDocumentPayload()` emits `governing`, `fresh`, `not_required`, `ready_with_warnings`
Behavior: frontend tests explicitly bless optimistic governance defaults.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/child-documents.test.ts**
Tests: same envelope/governance defaults for child-document builders
Behavior: fixture-backed confirmation of seeded governance state.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/editor-contract-guardrails.test.tsx**
Symbols/tests: hardcoded `baseArtifact`, fallback-suppression assertions (`“must NOT render hardcoded fallback sections”`)
Behavior: guardrails exist precisely because fallback/legacy seeded sections are possible.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/blueprint-locked-state.test.tsx**
Test: uses legacy seeded Blueprint artifacts for locked review cards when child documents are still absent
Behavior: explicitly exercises legacy seeded Blueprint fallback rendering.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/workstation-page.test.tsx**
Test: restores Blueprint references from legacy seeded artifacts when child documents are absent
Behavior: workstation test path depends on seeded legacy Blueprint references.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/test/workstation-truth.test.tsx, planning-hub-board-selection.test.tsx, blueprint-depth.test.tsx, blueprint-completion.test.ts, run-detail-truth.test.tsx, artifact-detail.test.tsx, blueprint-planning-docs.test.tsx, workstation-references.test.ts, planning-hub-mode-guidance.test.tsx, planning-hub-rich-editor.test.tsx**
Symbols: Archive Siege titles/summaries such as `"Archive Siege"`, `"A city archive becomes a weapon."`, `"Archive Siege locked flagship Blueprint."`
Behavior: UI tests render demo-themed values as fixture state.
Category: tests / UI/rendering

### Backend tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_web_app.py**
Tests/routes/symbols:
- `test_runs_endpoint_surfaces_seeded_flagship_runtime()`
- `test_demo_and_normal_project_records_remain_distinct()`
- `test_demo_seed_route_still_wires_runtime_controls()`
- `test_non_demo_project_routes_do_not_require_demo_assumptions()`
- `test_workstation_binder_rename_and_reorder_persist()`
- `test_archive_siege_workstation_graph_surfaces_flagship_metadata()`
- `test_archive_siege_workstation_graph_read_is_read_only_until_explicit_bootstrap()`
- `test_archive_siege_chapter_packet_reads_require_explicit_bootstrap()`
- `test_archive_siege_checkpoint_review_and_export_packages()`
- `test_archive_siege_runtime_controls_require_lock_discipline_and_surface_catalog()`
- direct use of `POST /api/demo/seed`, `GPRUN-ARCHIVE-SIEGE`, `PROJ-001`, `SPEC-000001`, `MANU-000002`, `PLAN-ARCHIVE-SIEGE-DEFAULT`
Behavior: large backend suite explicitly seeds/demo-wires Archive Siege and tests both seeded paths and anti-leak guardrails.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_truth_guardrails_backend.py**
Tests/routes/symbols:
- `test_projects_list_does_not_auto_seed_demo_records()`
- `test_project_load_missing_returns_404_without_creating_state()`
- `test_artifact_detail_get_does_not_create_files_for_demo_artifacts()`
- `test_artifact_detail_get_returns_demo_spec_without_writing()`
- `test_artifact_history_get_does_not_create_files()`
- `test_artifact_diff_get_does_not_create_files()`
- `test_workstation_project_graph_get_does_not_create_state()`
- `test_chapter_packets_list_get_returns_unbootstrapped_state_without_creating_packets()`
- later chapter-packet neutrality test after explicit seed/bootstrap
Behavior: anti-fake-state guardrails around demo fallback reads and no-write-on-read behavior.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_round1_mode_and_seed_regressions.py**
Tests/symbols: `TestNoArchiveSiegeLeakage`, `test_project_list_does_not_auto_seed_demo()`, `test_project_load_returns_404_for_missing()`, `test_explicit_demo_seed_endpoint_works()`
Behavior: focused demo-isolation regression suite.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_editor_contract_guardrails.py**
Symbols/tests: `_get_manuscript_artifact()`, `ARCHIVE_SIEGE_MANUSCRIPT_IDS`, `ARCHIVE_SIEGE_SPEC_ID`, editor-profile tests using `MANU-000001` / `SPEC-000001`
Behavior: editor contract tests assume seeded demo manuscripts/spec artifacts are available by read path.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_golden_path.py**
Symbols/tests: `DEMO_FIXTURE`, `demo_input()`, `test_full_golden_path_demo`, assertions on `"The Cartographer's Prophecy"`
Behavior: uses `fixtures/golden_path_demo.json` as demo-only narrative seed through full Golden Path logic.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_revision_engine.py**
Symbols/tests: `DEMO_FIXTURE`, `demo_input()`
Behavior: revision pipeline tests use same demo fixture.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_child_documents.py**
Symbols/tests: `_load_novel_spec_example()` reads `pipeline/03_PIPELINE/schemas/examples/novel_spec.json`
Behavior: child-document migration tests are example-backed on Archive Siege seeded spec payload.
Category: tests

### Fixtures / examples / exported seeded state

**/home/runner/work/NovelWriterv6/NovelWriterv6/fixtures/golden_path_demo.json**
Symbols/content: `"The Cartographer's Prophecy"`, `[DEMO FIXTURE ONLY]`, literary-thriller seed, chapter count 12
Behavior: explicit demo narrative seed fixture.
Category: seed definition / tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/fixtures/README.md**
Text: `golden_path_demo.json is a demo-only narrative seed and must not be treated as generic truth`
Behavior: policy/guardrail documentation around demo fixture.
Category: docs/comments

**/home/runner/work/NovelWriterv6/NovelWriterv6/fixtures/golden/*.md, fixtures/edge_cases/*.md, fixtures/document_boundary/project_blueprint_boundary_fixture.json**
Behavior: fixture-backed valid/invalid/example payload corpus used by tests; not demo-specific but part of example-state surface.
Category: tests

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/03_PIPELINE/schemas/examples/novel_spec.json**
Symbols/content: `SPEC-000001`, tags `archive-siege`, `flagship`, `framework_id: "save-the-cat"`, `palette_id: "SP-SUSPENSE-CLIPPED-V1"`, `GB-THRILLER-PSYCHOLOGICAL-V1`, `GSNAP-SPEC-000001`, locked/fresh/governing/export-ready posture
Behavior: flagship Archive Siege example payload masquerading as canonical schema example.
Category: seed definition / state derivation

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/03_PIPELINE/schemas/examples/seed_packet.json**
Symbols/content: `PKT-000001`, tags `seed`, `"Snowbound Signal"`
Behavior: seeded packet example.
Category: seed definition

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/03_PIPELINE/schemas/examples/chapter_packet.json, character_document.json, chapter_outline_document.json, story_structure.json, world_setting.json, market_positioning.json, continuity_ledger.json, revision_plan.json, revision_log.json, revision_pass_brief.json, draft_bundle.json, planning_artifact.json, export_bundle.json**
Behavior: schema examples with seeded IDs (`PKT-000001`, `CPT-000001`, `GRN-000001`, `SPEC-000001`, `STRUCT-000001`, `SCENES-000001`, `MANU-000001`, `QA-000001`, `EDBRIEF-000001`, `GSNAP-SPEC-000001`) and prewired governance/readiness/export posture.
Category: seed definition / docs/comments

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/06_EXPORTS/checkpoints/project-record-PROJ-001.json**
Symbols/content: `PROJ-001`, `Archive Siege`, `is_demo: true`, `GPRUN-ARCHIVE-SIEGE`, `SPEC-000001`
Behavior: persisted seeded demo project record.
Category: export/reporting

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/06_EXPORTS/checkpoints/workflow-state-GPRUN-ARCHIVE-SIEGE.json**
Symbols/content: `execution_mode: "seeded_snapshot"`, `runtime_origin: "seeded_flagship"`, `seeded: true`, completed semantic stages, approved checkpoints, defaulted artifact IDs
Behavior: fully seeded workflow-state export.
Category: export/reporting / state derivation

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/06_EXPORTS/checkpoints/golden-path-session-GPRUN-ARCHIVE-SIEGE.json**
Symbols/content: `run_id: GPRUN-ARCHIVE-SIEGE`, `project_id: PROJ-001`, `project_title: Archive Siege`, prepared input with Archive Siege premise and concept candidates
Behavior: full seeded guided-workflow session snapshot.
Category: export/reporting

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/06_EXPORTS/checkpoints/workflow-events-GPRUN-ARCHIVE-SIEGE.jsonl**
Behavior: pre-recorded event trace for the seeded run.
Category: export/reporting

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/06_EXPORTS/checkpoints/workstation-state-PROJ-001.json, workstation-state-PROJ-2E0D54.json**
Behavior: pre-saved workstation state snapshots; `PROJ-001` is demo-backed, `PROJ-2E0D54` is sparse checkpoint fixture state.
Category: export/reporting / state derivation

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/06_EXPORTS/checkpoints/project-record-PROJ-2E0D54.json**
Symbols/content: `Runtime Quick Draft`, `is_demo: false`, checkpointed state
Behavior: non-demo but still preloaded checkpoint project state.
Category: export/reporting

**/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/06_EXPORTS/archive_siege/archive-siege-project-bundle.json and archive-siege-export-manifest.json**
Behavior: ready-made Archive Siege export bundle and manifest.
Category: export/reporting

### Content / seed bundles / preloaded data

**/home/runner/work/NovelWriterv6/NovelWriterv6/content/10_provenance/editorial_bundle/manifest.json**
Symbols/content: `*.seed.json` created files, `pack_statuses`, `provisional_pending_corroboration`, `canonical_first_wave`, `canonical_framework`
Behavior: provenance manifest explicitly tracks editorial seed packs.
Category: seed definition / docs/comments

**/home/runner/work/NovelWriterv6/NovelWriterv6/content/10_provenance/editorial_bundle/*.seed.json**
Files: `characterisation_relational_signals.seed.json`, `concealment_secret_burden.seed.json`, `confession_disclosure_patterns.seed.json`, `discourse_presentation_ontology.seed.json`, `interaction_primitives.seed.json`, `pressure_refusal_confrontation.seed.json`, `role_linked_speech_signatures.seed.json`, `scene_qc_rules.seed.json`, `scene_structure_cycle.seed.json`
Behavior: canonical editorial seed data source files.
Category: seed definition

**/home/runner/work/NovelWriterv6/NovelWriterv6/content/20_canonical_assets/editorial_packs/fiction_bundle/*.json**
Files: `characterisation_relational_signals.json`, `concealment_secret_burden.json`, `confession_disclosure_patterns.json`, `discourse_presentation_ontology.json`, `interaction_primitives.json`, `pressure_refusal_confrontation.json`, `role_linked_speech_signatures.json`, `scene_qc_rules.json`, `scene_structure_cycle.json`
Symbols/content: `seed_path`, `pack_status` (`canonical_first_wave`, `canonical_framework`, `provisional_pending_corroboration`)
Behavior: canonical assets preserve seed provenance metadata into runtime-facing pack files.
Category: seed propagation

**/home/runner/work/NovelWriterv6/NovelWriterv6/content/00_governance/content_policy.json**
Symbols/content: `canonical_asset_count`, `corpus_record_count`, `runtime_bundle_count`, base/overlay bundle policy
Behavior: documents prebuilt canonical/runtime asset state counts.
Category: docs/comments / other

**/home/runner/work/NovelWriterv6/NovelWriterv6/content/40_runtime/registries/asset_registry.json, search_indexes/surface_search_index.json, surface_bundles/*/bundle.json**
Behavior: prebuilt runtime bundles and search indexes exist in-tree.
Category: other

### Docs / audits / scripts / artifacts

**/home/runner/work/NovelWriterv6/NovelWriterv6/docs/audits/repository-truth-audit-2026-04-11.md**
Statements: mock provider default, synthetic checkpoint approvals, auto-seeded planning board, optimistic frontend governance metadata
Behavior: repo self-audits exactly the same fake/derived-state risks.
Category: docs/comments

**/home/runner/work/NovelWriterv6/NovelWriterv6/docs/testing/TESTING_PLAYBOOK.md**
Statements: prefer in-test builders over demo fixtures; story/demo fixtures are scenario content only
Behavior: explicit guardrail against fixture-as-truth drift.
Category: docs/comments

**/home/runner/work/NovelWriterv6/NovelWriterv6/workstreams/audit/TEST_SUITE_AUDIT_INVENTORY.md**
Statements: flags `fixtures/golden_path_demo.json` as “high demo-truth leakage risk”; lists stale-risk tests
Behavior: internal audit inventory of demo fixture leakage.
Category: docs/comments

**/home/runner/work/NovelWriterv6/NovelWriterv6/workstreams/PLAN.md and workstreams/Audit/AUDIT_PLAN_v2.md**
Behavior: explicitly discuss Archive Siege demo wiring, anti-fake-state coverage, and demo leakage risks.
Category: docs/comments

**/home/runner/work/NovelWriterv6/NovelWriterv6/scripts/screenshot-capture.mjs**
Symbols/content: hardcoded `PROJ-001`, `GPRUN-ARCHIVE-SIEGE`, `PROJ-2E0D54`; comments/steps for Planning Studio default state, Export default state, “Back to demo project for workstation”, fill seed idea placeholder
Behavior: UI capture script is demo-driven and uses seeded demo and checkpoint projects as navigation fixtures.
Category: other / UI/rendering

**/home/runner/work/NovelWriterv6/NovelWriterv6/artifacts/ui-review/2026-04-15-playwright-pass/capture-report.md**
Symbols/content: `curl -X POST ... /api/demo/seed`, explicit “This creates the Archive Siege demo project (PROJ-001), a fully-populated project…”, routes for seeded surfaces
Behavior: artifact report documents demo seeding and presents seeded surfaces as captured UI states.
Category: docs/comments / UI/rendering

**/home/runner/work/NovelWriterv6/NovelWriterv6/artifacts/ui-review/2026-04-15-playwright-pass/index.md**
Symbols/content: Archive Siege-backed screenshots for dashboard, blueprint, planning, workstation, export, run detail, artifact detail, editor; also quick-draft seed-idea screenshot
Behavior: screenshot index is explicitly seeded/demo-backed.
Category: docs/comments / UI/rendering

## Section C: Immediate red flags

- `src/novelwriter/web/app.py::_load_artifact_for_read()` — silent in-memory fallback to demo payloads on `GET /api/artifacts/{artifact_id}`.
- `src/novelwriter/web/app.py::_make_engine()` — web engine defaults to `MockProvider()`.
- `src/novelwriter/web/app.py::create_run()` — every `/api/runs` execution advertises `execution_mode = "mock_deterministic"`.
- `src/novelwriter/web/app.py::_archive_siege_session_state()` / workflow runtime metadata — seeded flagship run is emitted as completed with `seeded_snapshot` / `seeded_flagship`.
- `src/novelwriter/web/app.py::_seed_packet_queue_state()` / `_seed_packet_state_history()` — fabricated chapter queue posture/history.
- `src/novelwriter/web/app.py` demo branches in planning-grid patch/reorder — demo-only cascading mutations to planning board and chapter packets.
- `frontend/src/utils/childDocuments.ts::buildChildDocumentPayload()` — optimistic governance/freshness/export posture injected before backend evaluation.
- `frontend/src/store/modeStore.ts` — fallback policies become live UI policy before API hydration.
- `frontend/src/utils/legacyBlueprintFallbacks.ts` — legacy fallback rendering can surface seeded/spec-derived sections when child docs are absent.
- `frontend/src/pages/SearchPage.tsx` — product search suggestions ship with Archive Siege- and Runtime Quick Draft-specific canned queries.
- `tests/test_editor_contract_guardrails.py::_get_manuscript_artifact()` — contract test assumes seeded `MANU-000001` exists on read path.
- `pipeline/03_PIPELINE/schemas/examples/novel_spec.json` — canonical schema example is explicitly archive-siege / flagship, not neutral.
- `pipeline/06_EXPORTS/checkpoints/workflow-state-GPRUN-ARCHIVE-SIEGE.json` — completed seeded workflow snapshot with approved/defaulted posture.
- `fixtures/golden_path_demo.json + tests/test_golden_path.py + tests/test_revision_engine.py` — logic-heavy tests rely on demo narrative fixture.
- `docs/audits/repository-truth-audit-2026-04-11.md` — repo already documents the same fake-state risks; they are not hypothetical.
- `scripts/screenshot-capture.mjs + artifacts/ui-review/...` — screenshot automation and published artifacts are explicitly demo/project-fixture-backed.

## Section D: Search terms and patterns used

The audit was not limited to search. Searches were used only to cross-check a full tracked-file read.

Exact search terms / heuristics used:

```text
archive[_ -]?siege
Archive Siege
\bdemo\b
/api/demo/seed
demo/seed
\bseed(?:ed|ing)?\b
seed_
fixture
golden_path_demo
flagship
preload
example
sample
fake
mock
default
fallback
canned
is_demo
seeded_flagship
seeded_snapshot
DEFAULT_TEST_PROJECT
HYBRID_FALLBACK_POLICY
QUICK_DRAFT_FALLBACK_POLICY
seed_path
\.seed\.json
MockProvider
execution_mode
execution_notice
mock_deterministic
PROJ-
RUN-
GPRUN-
SPEC-
MANU-
ART-
CHPK-
GSNAP-
framework_id
genre_bundle_id
style_preset_id
save-the-cat
planning grid
chapter packet
seed idea
governing_state
freshness_state
reconcile_state
ready_with_warnings
not_required
```

Heuristics used beyond keyword search:
- tracked-file traversal via `git ls-files`
- direct inspection of all hotspot files named in the prompt
- review of checkpoint/export/example JSON payloads for seeded IDs and pre-earned posture
- review of frontend/store/utils code for fallback and optimistic-state construction
- review of tests for fixture-backed truth assumptions
- review of docs/artifacts/scripts for demo propagation into screenshots, reports, and contributor guidance

Noise explicitly encountered and excluded from Section B as non-product touchpoints: incidental lexical uses of words like “demo” inside large Source Material corpora and unrelated generic test fixture scaffolding that was not tied to demo/seed/state-leakage behavior.
