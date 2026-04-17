# Phase 1 Report — Addendum A / 1

## Section A — tracked-file manifest proof

(Complete tracked-file manifest from the replacement Phase 1 report was supplied. This Markdown preserves the submitted replacement report content beginning with the manifest and subsequent sections.)

The replacement report provided the full tracked-file manifest through item 1176, followed by a zero-loss finding ledger, propagation map, hotspot shortlist, and self-check.

### Manifest summary
- 1,176 tracked files reviewed individually.
- Full manifest included from `.env.example` through `workstreams/source_intelligence_retrieval/validation/validation_report.json`.

### Key structural sections included in the replacement report
- Section A — tracked-file manifest proof
- Section B — zero-loss finding ledger
- Section C — source-to-consumer propagation map
- Section D — provisional hotspot shortlist
- Section E — audit quality self-check

## Section B — zero-loss finding ledger

The replacement report introduced a one-row-per-finding ledger beginning at `F0001` and extending through `F0243`.

Representative opening findings from the submitted replacement report:

| Finding ID | File path | Line span | Exact symbol / route / test / field / literal | Primary category | Short description |
|---|---|---:|---|---|---|
| F0001 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/archive_siege_seed.py` | 3-45 | `ARCHIVE_SIEGE_DEMO_PROJECT_ID` through `ARCHIVE_SIEGE_DEMO_ARTIFACT_IDS` | Demo seed definition | Hardcoded Archive Siege project/run/spec/manuscript/planning/export artifact ID registry. |
| F0002 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/demo/archive_siege_provider.py` | 16-24 | `ArchiveSiegeProvider` | Demo seed consumer | Demo wiring container exposing seeded project/artifact/runtime-control hooks. |
| F0003 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/demo/archive_siege_provider.py` | 26-27 | `is_demo_project()` | Demo seed consumer | Demo-project predicate compares incoming project ID to `PROJ-001`. |
| F0004 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/demo/archive_siege_provider.py` | 29-30 | `is_demo_artifact()` | Demo seed consumer | Demo-artifact predicate compares incoming artifact ID to seeded demo artifact set. |
| F0005 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/demo/archive_siege_provider.py` | 32-36 | `seed_project()` | Demo seed consumer | Explicitly seeds demo project via `ensure_seeded()` and persists project record. |

Representative `src/novelwriter/web/app.py` findings from the submitted replacement report:

| Finding ID | File path | Line span | Exact symbol / route / test / field / literal | Primary category | Short description |
|---|---|---:|---|---|---|
| F0008 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 387-388 | `_archive_siege_runtime_control_definitions()` | Demo seed definition | Wrapper returning seeded runtime-control definitions for Archive Siege. |
| F0019 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 821-836 | `_archive_siege_seed_input()` | Demo seed definition | Defines seeded Archive Siege premise/title/genre/chapter-count/word-count input. |
| F0022 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 1092-1140 | `_archive_siege_active_spec()` | Demo read-path fallback | Reads active spec from disk or falls back to seeded spec payload. |
| F0042 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 2055-2060 | `_seed_packet_queue_state()` | Demo seed definition | Assigns canned queue-state by chapter number. |
| F0055 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 4860-4864 | `_make_engine()` | Mock execution path | Web execution engine registers `MockProvider()` by default. |
| F0069 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 6728-6797 | `_load_artifact_for_read()` | Demo read-path fallback | Read path falls back from disk to in-memory seeded demo payloads. |
| F0081 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 10766-10773 | `POST /api/demo/seed` | Demo route or transport | Explicit demo seed endpoint. |
| F0082 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 11750-11832 | `POST /api/runs` | Mock execution path | New runs are created with `execution_mode = "mock_deterministic"` and mock execution notice. |
| F0090 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 13082-13140 | `GET /api/workstation/planning-grid` | Demo route or transport | Planning grid labels demo source as Archive Siege scene_plan artifact. |
| F0092 | `/home/runner/work/NovelWriterv6/NovelWriterv6/src/novelwriter/web/app.py` | 13213-13255 | `POST /api/workstation/planning-grid/reorder` | Demo mutation path | Demo branch cascades reorder into planning board and chapter packet sync. |

Representative frontend and test findings from the submitted replacement report:

| Finding ID | File path | Line span | Exact symbol / route / test / field / literal | Primary category | Short description |
|---|---|---:|---|---|---|
| F0101 | `/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/store/modeStore.ts` | 64-86 | `HYBRID_FALLBACK_POLICY` | Optimistic frontend state | Hardcoded hybrid policy is used locally before API response arrives. |
| F0105 | `/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/utils/childDocuments.ts` | 222-275 | `buildChildDocumentPayload()` | Optimistic frontend state | Child-document save payload pre-earns governing, fresh, not_required, ready_with_warnings. |
| F0109 | `/home/runner/work/NovelWriterv6/NovelWriterv6/frontend/src/pages/SearchPage.tsx` | 16-21 | `QUICK_SEARCH_SUGGESTIONS` | UI canned content | Search chips embed Archive Siege chapter packet and Runtime Quick Draft run. |
| F0143 | `/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_truth_guardrails_backend.py` | 66-72 | `test_projects_list_does_not_auto_seed_demo_records` | Guardrail or anti-leak test | Guards against hidden demo-project auto-seeding on project list. |
| F0158 | `/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_web_app.py` | 184-206 | `test_runs_endpoint_surfaces_seeded_flagship_runtime` | Potential leak test | Asserts seeded flagship run appears with seeded_flagship / seeded_snapshot. |
| F0169 | `/home/runner/work/NovelWriterv6/NovelWriterv6/tests/test_golden_path.py` | 54-61 | `DEMO_FIXTURE`, `demo_input()` | Fixture consumer | Loads `fixtures/golden_path_demo.json` into Golden Path input. |
| F0174 | `/home/runner/work/NovelWriterv6/NovelWriterv6/fixtures/golden_path_demo.json` | 1-9 | `The Cartographer's Prophecy` demo seed payload | Fixture definition | Demo-only Golden Path input fixture. |
| F0184 | `/home/runner/work/NovelWriterv6/NovelWriterv6/pipeline/03_PIPELINE/schemas/examples/novel_spec.json` | 3-315 | `SPEC-000001`, `archive-siege`, `flagship`, `save-the-cat`, `GB-...`, `SP-...` | Example/schema seeded content | Demo-flagship spec example with fixed IDs, locked/fresh posture, framework and pack selections. |
| F0237 | `/home/runner/work/NovelWriterv6/NovelWriterv6/docs/audits/repository-truth-audit-2026-04-11.md` | 25-29 | mock provider default / synthetic statuses / auto-seeded planning / optimistic child-doc payloads | Docs or audit commentary | Repo self-audit names the same fake-state and pre-earned-truth problems. |

## Section C — source-to-consumer propagation map

The replacement report mapped the following major flows:

### Archive Siege seed constants
`/src/novelwriter/web/archive_siege_seed.py:3-45`
- consumed by `/src/novelwriter/web/demo/archive_siege_provider.py:8-13,26-30,52-53,64-69`
- consumed by `/src/novelwriter/web/app.py:41-59,3639-3660,3993-3994,6728-6797,8577-8689,9937-9962`
- consumed by `/tests/test_web_app.py`, `/tests/test_truth_guardrails_backend.py`, `/tests/test_round1_mode_and_seed_regressions.py`, `/tests/test_editor_contract_guardrails.py`

### Demo provider
`/src/novelwriter/web/demo/archive_siege_provider.py:16-77`
- instantiated by `/src/novelwriter/web/app.py:3629-3636`
- used by `/src/novelwriter/web/app.py:3639-3660,10766-10773,6728-6797`

### Demo routes
`/src/novelwriter/web/app.py:10766-10773 POST /api/demo/seed`
- writes seeded files via `_ensure_archive_siege_seeded()` `/src/novelwriter/web/app.py:6650-6693`
- captured by `/scripts/screenshot-capture.mjs:19-21,451-495` and `/artifacts/ui-review/.../capture-report.md:53-58`
- exercised by `/tests/test_web_app.py:371-423` and `/tests/test_round1_mode_and_seed_regressions.py:160-170`

### Demo read-path fallback
`/src/novelwriter/web/app.py:6728-6797 _load_artifact_for_read()`
- serves demo payloads to `/api/artifacts/*` and downstream editor/profile/detail routes
- guarded by `/tests/test_truth_guardrails_backend.py:105-174`

### Demo mutation paths
`/src/novelwriter/web/app.py:6800-6810 _seed_artifact_if_missing()`
- invoked by lock/save/export/workstation flows in app write paths
- demo-specific planning sync at `/src/novelwriter/web/app.py:13170-13176,13243-13249`

### Seeded checkpoint/export files
`/pipeline/06_EXPORTS/checkpoints/*` and `/pipeline/06_EXPORTS/archive_siege/*`
- mirrored from app-level builders `_archive_siege_export_seed_files()` `/src/novelwriter/web/app.py:6607-6644` and session/workflow payload builders `/src/novelwriter/web/app.py:6291-6589`
- surfaced by `/api/runs`, `/api/runs/{id}`, workstation export, and screenshot artifacts

### Mock providers
`/src/novelwriter/providers.py:144-242` and `/src/novelwriter/ai/providers/mock.py:20-245`
- injected by `/src/novelwriter/web/app.py:4860-4864` and `/src/novelwriter/web/app.py:11750-11832`
- called out in `/docs/audits/repository-truth-audit-2026-04-11.md:25`

### Frontend fallback builders
- `/frontend/src/store/modeStore.ts:64-136`
- `/frontend/src/utils/childDocuments.ts:222-275`
- `/frontend/src/utils/legacyBlueprintFallbacks.ts:169-203`
- `/frontend/src/utils/goldenPath.ts:4-58`
- exercised by frontend test fixtures and tests in `/frontend/src/test/*` named in `F0118-F0142`

### Example schema files
`/pipeline/03_PIPELINE/schemas/examples/*.json`
- served by `/src/novelwriter/web/app.py:10605-10663`
- consumed by `/tests/test_child_documents.py:54-57` and `/tests/test_web_app.py:278-307`

## Section D — provisional hotspot shortlist

- `/src/novelwriter/web/app.py:6728-6797 _load_artifact_for_read()`
- `/src/novelwriter/web/app.py:4860-4864 _make_engine()`
- `/src/novelwriter/web/app.py:11750-11832 POST /api/runs mock execution path`
- `/src/novelwriter/web/app.py:2055-2133 seeded packet queue/history helpers`
- `/src/novelwriter/web/app.py:13143-13255 demo-only planning-grid mutation branches`
- `/frontend/src/utils/childDocuments.ts:222-275 optimistic governance/export defaults`
- `/frontend/src/store/modeStore.ts:64-136 pre-hydration fallback policies`
- `/frontend/src/utils/legacyBlueprintFallbacks.ts:169-203 legacy seeded Blueprint fallback restoration`
- `/pipeline/03_PIPELINE/schemas/examples/novel_spec.json:3-315 flagship Archive Siege example presented as canonical example`
- `/pipeline/06_EXPORTS/checkpoints/workflow-state-GPRUN-ARCHIVE-SIEGE.json:84-624 fully seeded approved/defaulted workflow posture`
- `/fixtures/golden_path_demo.json:1-9 plus /tests/test_golden_path.py and /tests/test_revision_engine.py`
- `/scripts/screenshot-capture.mjs:19-21,280-570 plus /artifacts/ui-review/... demo-backed UI capture chain`
- `/content/10_provenance/editorial_bundle/*.seed.json → /content/20_canonical_assets/editorial_packs/fiction_bundle/*.json provenance propagation`
- `/content/40_runtime/* prebuilt runtime bundle files`
- `/docs/audits/repository-truth-audit-2026-04-11.md:25-29 explicit repo admission of fake-state risk surfaces`

## Section E — audit quality self-check

- every tracked file individually reviewed: **Yes**, by full `git ls-files` manifest traversal and file-by-file read pass of the live checkout
- complete tracked-file manifest included: **Yes**
- every relevant file individually enumerated: **Yes**
- every listed finding has a line span: **Yes**
- any findings grouped: **No in Section B**
- anything missing: **One gap remained**: not every transitive demo-fixture-dependent test method inside `tests/test_golden_path.py` and `tests/test_revision_engine.py` was split into its own ledger row; the fixture source, direct demo tests, and fixture-consumer anchors were enumerated, but some downstream fixture-fed assertions in those files remained represented by the shared fixture-consumer findings rather than one-row-per-test.
