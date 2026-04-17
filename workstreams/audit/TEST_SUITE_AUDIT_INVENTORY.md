# TEST SUITE AUDIT INVENTORY

> Historical / non-authoritative.
> This inventory records a prior audit snapshot and includes stale path context and historical terminology.
> It is retained as audit evidence only and must not be treated as current testing authority or cleanup guidance.

Audit date: 2026-04-01 (UTC)

Scope: repository-wide test suite, fixture layer, snapshot layer, test helpers/utilities, and test execution configuration. This is an **inventory pass only**; no cleanup actions were performed.

---

## 1) Executive Summary

### Broad health assessment
- **Overall state: mixed**.
- The suite has substantial high-value contract/invariant coverage (mode policy, governance/export gate, project scoping, schema boundaries, runtime API behavior), but also clear evidence of:
  - duplicate coverage clusters,
  - brittle UI assertion patterns,
  - large shared-helper blast radius,
  - and legacy truth preservation in naming/scenario framing (not always in assertions, but frequently in fixture/story context).

### Trust posture
- **Backend core contracts:** mostly trustworthy, especially in `tests/test_mode_policy.py`, `tests/test_round2_governance_export.py`, `tests/test_schemas.py`, `tests/test_web_app.py`.
- **Frontend route/page tests:** valuable but moderately brittle due to store-seeding and surface-label coupling.
- **Snapshot layer:** no `.snap`/`__snapshots__` artifacts discovered; snapshot risk is effectively shifted to semantic text/assertion brittleness.
- **Fixture layer:** small explicit fixture set, with strongest stale-risk around `fixtures/golden_path_demo.json` and scenario literals reused as generic truth.

### Top 10 highest-risk problems
1. **Shared frontend test harness centralization** in `frontend/src/test/utils.tsx` means one context/store/query behavior change can fail many unrelated tests.
2. **Global EventSource mock** in `frontend/src/test/setup.ts` can mask runtime/event-stream regressions.
3. **`tests/test_web_app.py` breadth concentration** (33 tests + helper client patching globals) creates high blast radius for refactors.
4. **Mode behavior asserted across many files** (frontend + backend) creates redundancy and churn risk when labels/policies evolve.
5. **Project-context truth duplicated across routes/pages** increases false-failure risk from router/UI text adjustments.
6. **Fixture/demo truth leakage risk** from `fixtures/golden_path_demo.json` used in logic-heavy tests.
7. **Collection instability due to missing `httpx`** prevents full trust in current environment-driven failure classification for API tests requiring `fastapi.testclient`.
8. **Large monolithic integration files** (`test_golden_path.py`, `test_governance_engine.py`, `test_round2_governance_export.py`) make targeted failures harder to isolate.
9. **Utility label map tests** (`display-labels`, `governance-labels`) are high-maintenance if terminology changes; they are useful but can drift into stale wording preservation.
10. **Legacy naming residue** (e.g., “Archive Siege” scenario wording) can preserve old runtime assumptions via seeded data even when code paths are current.

### Likely root causes of churn
- Cross-layer mode/governance semantics evolving faster than test abstraction boundaries.
- High centralization of test setup utilities and mutable global/store patching.
- Wide use of route/UI exact-string assertions for behavior that could be better guarded by semantic/contract assertions.
- Historical accretion: additive tests for regressions without systematic de-duplication.

---

## 2) Test Inventory by File (exhaustive)

Legend: duplicate/brittleness/stale risk = none/low/medium/high.

### Backend + shared Python test files

| File | Type | Primary behavior | Current? | Fixture/helper deps | Dup risk | Brittle risk | Stale-contract risk | Classification | Notes |
|---|---|---|---|---|---|---|---|---|---|
| `tests/evaluation/test_evaluation_api.py` | backend integration/contract | evaluation run persistence + scorecard/findings/repair-plan API contracts | Mostly yes | `fastapi.testclient`, tmp dirs | medium | medium | low | Keep | Strong contract coverage; currently blocked in this env by missing `httpx`. |
| `tests/evaluation/test_evaluation_repair.py` | backend unit | evaluation models, registry, evaluators, repair planner semantics | Mostly yes | in-file builders | medium | low | low | Keep | Dense but meaningful; some overlap with planner tests elsewhere. |
| `tests/execution/test_checkpoint.py` | backend unit | checkpoint save/load/delete/list lineage persistence | Yes | temp filesystem | low | low | low | Keep | Distinct invariant tests. |
| `tests/execution/test_golden_path_execution.py` | backend integration | golden path stage chain + evidence/checkpoint/resume/regeneration metadata | Yes | checkpoint manager + temp files | medium | medium | low | Keep | Valuable runtime truth protection. |
| `tests/execution/test_integration.py` | backend integration/e2e-style | mocked stage runs, prompt files, CLI/API execution endpoints | Mostly yes | mocks + `TestClient` | medium | medium | medium | Investigate Further | Mixes several concerns; likely partial duplication with web/execution tests. |
| `tests/execution/test_prompt_assembly.py` | backend unit | prompt payload assembly/serialization/truncation | Yes | none significant | low | low | low | Keep | Stable unit-level contract assertions. |
| `tests/execution/test_provider_adapter.py` | backend unit | provider result normalization + metadata trace | Yes | provider configs | medium | low | low | Keep | Some overlap with AI layer provider tests. |
| `tests/execution/test_regeneration.py` | backend integration | bounded regeneration versions/traceability | Yes | checkpoint + engine | low | medium | low | Keep | Guards key revision invariants. |
| `tests/execution/test_run_metadata.py` | backend unit/integration | run timestamps, IDs, stage outcomes, evidence persistence, lineage fields | Yes | temp files | low | low | low | Keep | High-value audit trail coverage. |
| `tests/execution/test_stage_registry.py` | backend unit/contract | stage/contract registration and default canonical chain | Yes | registry classes | medium | low | low | Keep | Good contract guard; slight overlap with execution integration. |
| `tests/test_ai_layer.py` | backend unit/integration | AI provider models/registries/prompts/executor pipeline | Mostly yes | mock provider + temp records | medium | medium | medium | Rewrite | Very broad; likely over-coupled and somewhat implementation-detail heavy. |
| `tests/test_book_batch_normalizer.py` | backend integration | batch output structure generation | Unclear-partial | filesystem | low | low | medium | Investigate Further | Small test; verify continued product relevance. |
| `tests/test_character_dialogue_batch_normalizer.py` | backend integration | dialogue normalizer output fixtures | Unclear-partial | gzip/json fixture-like payloads | low | medium | medium | Investigate Further | Single test; uncertain runtime criticality. |
| `tests/test_child_documents.py` | backend integration/contract | child-doc extraction/migration/schema parity/API/governance integration | Yes | `TestClient`, schema/example files | medium | medium | low | Keep | Large but core to blueprint governance truth. |
| `tests/test_editorial_intelligence.py` | backend unit/integration | editorial enums/findings/brief/report/decision logging | Mostly yes | temp files | medium | medium | medium | Investigate Further | Valuable but wide; check for old editorial assumption coupling. |
| `tests/test_execution_layer.py` | backend integration | provider orchestration/eval/context/scene/export runtime | Mostly yes | temp dirs, orchestration mocks | medium | high | medium | Rewrite | High complexity + probable overlap with execution/web tests. |
| `tests/test_github_models_integration.py` | backend integration/external | real provider availability/model/token gating | Yes but env-sensitive | env token | low | high | low | Keep | Distinct external integration truth; flaky by environment. |
| `tests/test_golden_path.py` | backend integration/e2e-style | golden-path input normalization, concept/spec workflow, run lifecycle | Yes | `fixtures/golden_path_demo.json` | high | high | medium | Rewrite | Core coverage but heavily clustered, likely duplicate areas. |
| `tests/test_governance_engine.py` | backend unit/integration/contract | dependency graph, propagation, reconcile lifecycle, enforcement, project isolation | Yes | in-file builders + TestClient | medium | medium | low | Keep | Critical governance truth coverage. |
| `tests/test_mode_policy.py` | backend unit/contract | default/supported modes, transitions, readiness differences | Yes | mode policy module | medium | low | low | Keep | Canonical mode truth guardrail file. |
| `tests/test_narrative_runtime.py` | backend integration | runtime engines (context/orchestrator/scene/eval/repair/ledger) | Mostly yes | temp files | medium | medium | medium | Investigate Further | Needs mapping against active Phase-4 runtime path. |
| `tests/test_quantum_leap.py` | backend integration | QA gate, epub export, analytics | Mostly yes | zip/date/file ops | medium | medium | medium | Investigate Further | Could preserve older packaging assumptions. |
| `tests/test_repair_precedent_planner.py` | backend unit | precedent load + planner fallback behavior | Yes | precedent library | low | low | low | Keep | Focused and distinct. |
| `tests/test_revision_engine.py` | backend integration | revision models/issue extraction/revisers/pipeline/export wiring | Yes | demo fixture path + runtime objects | medium | medium | medium | Keep | Core continuity/revision path; some dependency on demo fixture truth. |
| `tests/test_round1_fixes.py` | backend regression | project mode validation/fallback logging/legacy blueprint migration edge cases | Mostly yes | `TestClient`, tmp dirs | medium | medium | medium | Investigate Further | Regression suite may include now-obsolete scenarios. |
| `tests/test_round2_governance_export.py` | backend integration/contract | governance persistence, transitions, export gate, mode validation, child-doc cutover | Yes | env monkeypatch + TestClient + temp files | high | high | low | Keep | High-value suite but monolithic and churn-prone. |
| `tests/test_schemas.py` | backend contract | schema/example/registry parity, canonical ID patterns, mode metadata schema truth | Yes | schema registry + files | low | low | low | Keep | Strong canonical contract coverage. |
| `tests/test_semantic_diction_batch.py` | backend integration | semantic batch outputs/manifest separation/downstream metadata | Mostly yes | json/gzip/file outputs | medium | medium | medium | Investigate Further | Valuable but likely format-coupled. |
| `tests/test_semantic_fidelity_pipeline.py` | backend unit | seed/concept/spec fallback text behavior | Yes | function-level calls | low | low | low | Keep | Distinct anti-placeholder invariant checks. |
| `tests/test_source_intelligence.py` | backend unit/integration | source entry gating, registry/retrieval/promotion pipeline/audit/export | Mostly yes | temp files/jsonl/gz | medium | medium | medium | Keep | Large but contract-centric; potential internal-shape coupling. |
| `tests/test_spec_builder.py` | backend unit/integration | spec build defaults/AI mapping/style resolution/edge cases | Mostly yes | mocks | medium | medium | medium | Keep | Important blueprint-to-draft boundary logic. |
| `tests/test_web_app.py` | backend route/e2e-style | API endpoints project scoping/workflow state/planning/workstation/export behaviors | Yes | `_build_client` global patch helpers + TestClient | high | high | medium | Keep | Extremely high value and high blast radius. |
| `tests/test_workflow_jobs.py` | backend unit | semantic stage IDs mapped to real pipeline identifiers | Yes | pure function | low | low | low | Keep | Good invariant test. |

### Frontend test files

| File | Type | Primary behavior | Current? | Fixture/helper deps | Dup risk | Brittle risk | Stale risk | Classification | Notes |
|---|---|---|---|---|---|---|---|---|---|
| `frontend/src/test/analytics-truth.test.tsx` | frontend route-page | analytics view truth + no raw object leaks + aggregates render | Yes | `renderWithProviders`, mocked API | medium | medium | low | Keep | Useful semantic UI truth tests. |
| `frontend/src/test/app-redirect.test.tsx` | frontend route-page | project-selection redirects for root and protected routes | Yes | router render helpers | medium | medium | low | Keep | Core project-first entry invariant. |
| `frontend/src/test/app-routes.test.tsx` | frontend component/route-shell | app layout nav + collapse preference persistence semantics | Mostly yes | store seed + render helpers | medium | medium | medium | Keep | Persistence behavior valuable; may be UI-structure sensitive. |
| `frontend/src/test/artifact-browser-truth.test.tsx` | frontend route-page | artifact metadata hydration semantics and lock-status fallback | Yes | render helpers + mocked queries | medium | medium | low | Keep | Strong contract-facing behavior. |
| `frontend/src/test/artifact-browser.test.tsx` | frontend route-page | artifact rendering/project filtering/type-filter options | Yes | render helpers | high | medium | low | Rewrite | Partial duplication with artifact-browser-truth tests. |
| `frontend/src/test/artifact-detail.test.tsx` | frontend route-page | rendered/diff tabs, evaluation scorecard/plan, version-history labeling | Mostly yes | renderWithRoute + userEvent | medium | medium | medium | Keep | Some wording-coupling risk. |
| `frontend/src/test/compare-page.test.tsx` | frontend route-page | comparison metadata + revision switching context description | Yes | renderWithRoute | low | medium | low | Keep | Distinct comparison invariant. |
| `frontend/src/test/dashboard-page.test.tsx` | frontend route-page | no implicit project load + deep-link invalid context + planning action routing | Yes | app store seed + route helpers | medium | medium | low | Keep | High-value project-context truth. |
| `frontend/src/test/display-labels.test.ts` | frontend unit | stage/artifact/QA/mode labels and map completeness | Mostly yes | label maps | medium | low | medium | Keep | Protects terminology mapping; can stale when policy text changes. |
| `frontend/src/test/editor-page.test.tsx` | frontend route-page | dirty state, manuscript mode, lock-gate, impact summary | Mostly yes | route render + API mocks | medium | high | medium | Keep | High-value but UI-coupled. |
| `frontend/src/test/editorial-posture-summary.test.tsx` | frontend component | posture summary rendering | Mostly yes | direct render | low | low | medium | Investigate Further | Tiny and wording-bound. |
| `frontend/src/test/golden-path-utils.test.ts` | frontend unit | seed idea derivation + run-detail mapping coherence | Yes | util functions | medium | low | low | Keep | Valuable semantic mapping tests. |
| `frontend/src/test/golden-path.test.tsx` | frontend route/page-flow | launch→concept→spec→results flow, buttons, sections, gating | Mostly yes | shared render + heavy mocks | high | high | medium | Rewrite | Large cluster; likely duplicates with results/phase6 tests. |
| `frontend/src/test/governance-labels.test.ts` | frontend unit | governance label map + map-coverage checks | Mostly yes | label maps | medium | low | medium | Keep | Terminology drift risk. |
| `frontend/src/test/governance-panel.test.tsx` | frontend component | compact/full panel states, empty behavior, governance OK badge | Yes | render helpers + project seed | medium | medium | low | Keep | Good contract-facing UI behavior. |
| `frontend/src/test/mode-indicator.test.tsx` | frontend component | mode badges/notes/change-button/deferred fallback display | Yes | mode store + render helper | high | medium | low | Keep | Partial overlap with mode-store + transition dialog. |
| `frontend/src/test/mode-store.test.ts` | frontend unit/contract | mode defaults, supported modes, hydration, fallback policy differences | Yes | mode store only | high | low | low | Keep | Canonical mode truth, but duplicates elsewhere. |
| `frontend/src/test/mode-transition-dialog.test.tsx` | frontend component | before/after transition effect rows | Yes | render helper + userEvent | medium | medium | low | Keep | Distinct UX contract. |
| `frontend/src/test/navigation-contract.test.ts` | frontend unit/contract | global vs project rail segregation | Yes | nav contract constants | low | low | low | Keep | Very high signal test. |
| `frontend/src/test/phase6-handoff.test.tsx` | frontend component/page-flow | handoff lifecycle recommendations, governance actions, links | Mostly yes | shared render + heavy payload mocks | high | high | medium | Rewrite | Valuable but huge and likely duplicate with results/workstation. |
| `frontend/src/test/planning-hub-mode-guidance.test.tsx` | frontend route-page | planning board mode-aware guidance text | Mostly yes | render helper | medium | medium | medium | Keep | wording-sensitive. |
| `frontend/src/test/planning-route.test.tsx` | frontend route-page | `/planning` route renders planning hub | Yes | app store state set | medium | low | low | Keep | Could be merged with broader route contract test later. |
| `frontend/src/test/planning-workspace.test.tsx` | frontend route-page/unit mix | binder/outliner coherence + reorder endpoint + reorder util semantics | Yes | renderWithRoute + userEvent | medium | medium | low | Keep | Useful for Planning Board invariants. |
| `frontend/src/test/project-selection-page.test.tsx` | frontend route-page | explicit current-project summary + clear action | Yes | store seed + route helper | medium | medium | low | Keep | Important project-first invariant. |
| `frontend/src/test/results-step.test.tsx` | frontend component | spec links, manuscript detection, editorial pass/fail, export sections | Mostly yes | heavy mocked run payloads | high | high | medium | Rewrite | overlapping with phase6 + golden-path. |
| `frontend/src/test/run-detail-truth.test.tsx` | frontend route-page | completed status/duration rendering + “What changed” visibility rules | Yes | route helper + mocked run API | medium | medium | low | Keep | Semantically valuable. |
| `frontend/src/test/runs-page.test.tsx` | frontend route-page | per-run Continue action | Yes | providers + routes | medium | medium | low | Keep | Could overlap with dashboard/workstation navigation tests. |
| `frontend/src/test/runtime-control-detail-summary.test.tsx` | frontend component | structured detail rendering without object coercion leakage | Yes | direct render | low | low | low | Keep | Good anti-raw-JSON UI guard. |
| `frontend/src/test/tiptap-manuscript-editor.test.tsx` | frontend component | toolbar/editing/read-only/sync/focus behavior | Yes | userEvent + waitFor | low | medium | low | Keep | Distinct component behavior coverage. |
| `frontend/src/test/workstation-page.test.tsx` | frontend route/page-flow | writing studio shell + governed chapter lifecycle + handoff focus behavior | Mostly yes | large mocked surface + store seed | high | high | medium | Keep | High-value, but brittle and broad. |

### Workstream-specific reliability-governance tests

| File | Type | Primary behavior | Current? | Deps | Dup risk | Brittle risk | Stale risk | Classification | Notes |
|---|---|---|---|---|---|---|---|---|---|
| `workstreams/platform_reliability_governance/tests/test_api_router.py` | backend integration/contract | reliability-governance API endpoints and response shape | Mostly yes | FastAPI TestClient | medium | medium | medium | Keep | Separate subsystem; verify active use. |
| `.../test_artifact_integrity.py` | backend unit/integration | checksums, manifest generation/verification, corruption detection | Mostly yes | temp filesystem | medium | low | low | Keep | Strong integrity contracts. |
| `.../test_audit_logger.py` | backend unit/integration | audit event model, logger behavior, persistence | Mostly yes | tmp files | medium | low | low | Keep | Potential overlap with runtime audit behavior outside workstream. |
| `.../test_cli.py` | backend integration | CLI command paths for validation/diagnostics/integrity | Mostly yes | captured stdout + tmp dirs | medium | medium | medium | Keep | CLI copy sensitivity risk. |
| `.../test_governance_enforcer.py` | backend unit | lock discipline/rights/provenance/transitions/tag vocab | Mostly yes | pure functions | medium | low | low | Keep | Good policy checks. |
| `.../test_manifest_validator.py` | backend unit/integration | metadata, manifests, dependency graph validation | Mostly yes | temp files/json | medium | low | low | Keep | Contract-strong. |
| `.../test_pipeline_hooks.py` | backend unit/integration | pre-lock/pre-draft/pre-export hooks + audit hooks | Mostly yes | monkeypatch log path | medium | medium | low | Keep | Hook behavior is high-value. |
| `.../test_runtime_diagnostics.py` | backend unit/integration | importability, dirs, governance policy/schema diagnostics | Mostly yes | filesystem env | medium | medium | medium | Keep | Can drift if diagnostic semantics change. |
| `.../test_setup_validator.py` | backend unit/integration | python/pkg/env/writable-dir/novelwriter import checks | Mostly yes | env+filesystem | medium | medium | medium | Investigate Further | Setup assumptions may drift with tooling. |

### Test-support files (no test cases but part of test architecture)

| File | Role | Risk | Classification |
|---|---|---|---|
| `tests/conftest.py` | inserts `src/` into path globally | medium blast radius | Keep |
| `frontend/src/test/setup.ts` | global jest-dom + EventSource + `elementFromPoint` polyfill | high masking risk | Keep (rewrite later) |
| `frontend/src/test/utils.tsx` | global render/provider/router/store seed helpers + default project fixture | high blast radius | Keep (split later) |
| `frontend/vitest.config.mts` | serial threaded jsdom config | medium systemic impact | Keep |

---

## 3) Behavior Coverage Matrix

> Required behaviors mapped to discovered tests. “Duplicates” marks high-overlap clusters.

### Project creation
- Covering tests: `tests/test_web_app.py` (create run/artifacts, run flow endpoints), `frontend/src/test/golden-path.test.tsx`, `tests/test_golden_path.py`.
- Duplicates: high between backend golden-path and frontend golden-path flow assertions.
- Gaps: limited explicit negative-path creation contract on frontend for API failure classes.
- Stale-risk tests: parts of `golden-path.test.tsx` and `test_golden_path.py` if demo fixture defaults diverge.
- Future survivor candidates: `tests/test_web_app.py` creation contract + one focused frontend launch-flow semantic test.

### Project selection / current project persistence
- Covering tests: `frontend/src/test/project-selection-page.test.tsx`, `app-redirect.test.tsx`, `dashboard-page.test.tsx`, `app-routes.test.tsx`, `tests/test_round1_fixes.py`, `tests/test_round2_governance_export.py` (project-id distinctions), `tests/test_web_app.py` (project filtering).
- Duplicates: medium-high across frontend route tests.
- Gaps: few direct persistence-reload tests in frontend store beyond layout collapse.
- Survivor set: project-selection page + redirect + one backend project-id persistence contract.

### No hidden fallback project
- Covering tests: `dashboard-page.test.tsx`, `app-redirect.test.tsx`, `tests/test_round1_fixes.py`, `tests/test_round2_governance_export.py` (project_id != run_id).
- Duplicates: medium.
- Gaps: explicit workstation negative case when project missing could be stronger.
- Survivors: dashboard explicit no-project + backend project_id/run_id separation tests.

### Mode default
- Covering tests: `frontend/src/test/mode-store.test.ts`, `mode-indicator.test.tsx`, `tests/test_mode_policy.py`, `tests/test_round2_governance_export.py` persisted mode validation.
- Duplicates: high.
- Gaps: backend/frontend cross-check contract test absent.
- Survivors: `tests/test_mode_policy.py` + `mode-store.test.ts` core cases.

### Mode persistence
- Covering tests: `mode-store.test.ts`, `app-routes.test.tsx` (layout persistence for collapse, not mode), `tests/test_round1_fixes.py`, `tests/test_round2_governance_export.py`.
- Duplicates: medium.
- Gaps: dedicated frontend mode persistence e2e through reload not obvious.
- Survivors: backend persisted mode validation + one frontend store hydration test.

### Mode transitions
- Covering tests: `mode-transition-dialog.test.tsx`, `mode-store.test.ts`, `tests/test_mode_policy.py`.
- Duplicates: low-medium.
- Gaps: no full UI transition workflow test from page-level trigger to persisted backend mode.
- Survivors: dialog semantic rows + backend transition legality tests.

### Hybrid vs Quick Draft differences
- Covering tests: `mode-store.test.ts`, `mode-indicator.test.tsx`, `tests/test_mode_policy.py`, `planning-hub-mode-guidance.test.tsx`.
- Duplicates: medium.
- Gaps: limited downstream behavior difference coverage in end-to-end path.
- Survivors: backend policy diff tests + one guidance/render test.

### Governance blockers
- Covering tests: `tests/test_round2_governance_export.py`, `tests/test_governance_engine.py`, `frontend/src/test/governance-panel.test.tsx`, `results-step.test.tsx`, `phase6-handoff.test.tsx`.
- Duplicates: medium-high.
- Gaps: direct “blocker reason text contract” central test absent.
- Survivors: export gate backend tests + one governance panel semantic UI test.

### Reconcile behavior
- Covering tests: `tests/test_round2_governance_export.py` reconcile transitions + 404/422 behavior, `tests/test_governance_engine.py` lifecycle.
- Duplicates: medium.
- Gaps: frontend reconcile workflow tests sparse.
- Survivors: round2 API transition matrix + governance engine lifecycle core tests.

### Export/readiness behavior
- Covering tests: `tests/test_round2_governance_export.py`, `tests/test_web_app.py`, `frontend/src/test/results-step.test.tsx`, `phase6-handoff.test.tsx`, `workstation-page.test.tsx`.
- Duplicates: high.
- Gaps: none major; over-covered.
- Survivors: backend export gate + one results-step UI semantic test.

### Blueprint governance before drafting
- Covering tests: `tests/test_child_documents.py`, `tests/test_round2_governance_export.py` child doc cutover, `frontend/src/test/editor-page.test.tsx` spec review lock gate.
- Duplicates: medium.
- Gaps: explicit full stack check from unlocked->locked->draft path limited.
- Survivors: child-document governance API tests + editor gate test.

### Workflow continuity
- Covering tests: `tests/test_revision_engine.py`, `tests/test_golden_path_execution.py`, `tests/test_web_app.py` workflow state/SSE, `run-detail-truth.test.tsx`.
- Duplicates: medium.
- Gaps: explicit continuity failure UI-to-backend mapping limited.
- Survivors: execution continuity backend + run-detail truth frontend.

### Writing Studio behavior
- Covering tests: `frontend/src/test/workstation-page.test.tsx`, `tests/test_web_app.py` workstation endpoints.
- Duplicates: low-medium (complementary layers).
- Gaps: component-level station modules mostly unisolated.
- Survivors: workstation-page flagship test + backend workstation endpoint contract tests.

### Planning Board behavior
- Covering tests: `planning-route.test.tsx`, `planning-workspace.test.tsx`, `planning-hub-mode-guidance.test.tsx`, `dashboard-page.test.tsx`, `tests/test_web_app.py` reorder.
- Duplicates: medium.
- Gaps: deeper conflict-resolution/reorder edge cases in frontend are light.
- Survivors: planning-workspace reorder semantics + backend reorder persist contract.

### Current-project visibility
- Covering tests: `project-selection-page`, `dashboard-page`, `runs-page`, `app-redirect`, backend project filters in `test_web_app.py` + round2 tests.
- Duplicates: medium-high.
- Gaps: explicit stale-store reconciliation on project deletion not clear.
- Survivors: project-selection + runs filtering backend tests.

### No raw JSON leakage in normal UI
- Covering tests: `analytics-truth.test.tsx`, `runtime-control-detail-summary.test.tsx`, `run-detail-truth.test.tsx` (indirect), possibly `artifact-detail` display tests.
- Duplicates: low.
- Gaps: broader pages not covered for this invariant.
- Survivors: analytics-truth and runtime-control-detail-summary.

### Binder-related behavior
- Covering tests: `planning-workspace.test.tsx`, `workstation-page.test.tsx`, `tests/test_web_app.py` binder rename/reorder persistence.
- Duplicates: medium.
- Gaps: binder permissions/governance interactions not deeply tested.
- Survivors: backend binder persistence + one frontend binder coherence test.

---

## 4) Snapshot Inventory

### Snapshot artifact scan result
- No Jest/Vitest snapshot artifacts found:
  - no `__snapshots__/` directories,
  - no `*.snap` files,
  - no explicit snapshot test files.

### Effective snapshot-equivalent risk
Because there is no formal snapshot layer, stale-UI risk is encoded in exact-text and structure assertions in route/page tests.

| File cluster | Screen/state represented | Obsolete-layout/state risk | Recommendation | Reason |
|---|---|---|---|---|
| `frontend/src/test/golden-path.test.tsx` | multi-step launch/concept/spec/results | medium-high | Replace with more semantic assertions (future) | Large number of exact UI assertions acts like hand-maintained snapshots. |
| `frontend/src/test/phase6-handoff.test.tsx` | handoff status/action states | medium-high | Replace partially with semantic invariants | Label/layout churn likely to cause false failures. |
| `frontend/src/test/results-step.test.tsx` | result/export/editorial sections | medium-high | Replace partial exact-text assertions | Encodes many UI-section assumptions. |
| `frontend/src/test/workstation-page.test.tsx` | writing studio shell/tab/focus flows | high | Keep core; reduce structure-detail checks | Very broad rendered surface assertions. |

Status: **No binary snapshot cleanup needed now**, but semantic-hardening cleanup should treat these files as snapshot-equivalent brittle clusters.

---

## 5) Fixture / Factory / Mock Inventory

### Explicit fixture files

| Path | Represents | Current? | Stale/default risk | Demo-truth leakage risk | Impacted tests | Risk | Classification | Reason |
|---|---|---|---|---|---|---|---|---|
| `fixtures/golden_path_demo.json` | canonical demo run payload | Partially | medium | high | `tests/test_golden_path.py`, `tests/test_revision_engine.py` | high | Rewrite/Fence demo-only | Demo scenario may be treated as generic runtime truth. |
| `fixtures/document_boundary/project_blueprint_boundary_fixture.json` | project/blueprint boundary contract example | likely yes | medium | medium | (indirect / uncertain) | medium | Investigate Further | Not clearly referenced in current suite; verify active coverage link. |
| `fixtures/golden/*.md` | valid packet examples (seed/research/concept/topic/chapter/qa/feedback/revision) | likely yes | medium | medium | schema/normalizer-related tests (indirect) | medium | Keep | Useful contract fixtures if aligned with active payload schema. |
| `fixtures/edge_cases/*.md` | invalid packet permutations | likely yes | medium | low | schema/validation tests (indirect) | medium | Keep | Useful negative contract corpus. |

### Shared test factories/mocks/helpers

| Path | Centralized contract/state | Stale defaults? | Unrealistic completeness? | Impacted tests | Risk | Classification | Reason |
|---|---|---|---|---|---|---|---|
| `frontend/src/test/utils.tsx` | default project record + router/query/store seeding | yes (`workflow_mode: null`, fixed 2026 timestamps) | medium | most frontend tests | high | Rewrite (later) | One default object drives many unrelated assumptions. |
| `frontend/src/test/setup.ts` | global EventSource + `elementFromPoint` behavior | medium | high | all frontend tests | high | Rewrite (later) | Can hide event-stream/DOM behavior regressions globally. |
| `tests/test_web_app.py::_build_client` | patched app globals/dirs + isolated test client | low | medium | all tests in file | high | Keep (refactor later) | Correct isolation, but huge central coupling. |
| `tests/test_web_app.py::_ImmediateQueue/_InlineExecutor` | forced sync execution substitutes | medium | medium | workflow state tests | medium | Keep | Useful for determinism; may diverge from production queue behavior. |
| `tests/conftest.py` | global import-path manipulation | low | low | all Python tests | medium | Keep | Needed in current structure; hidden global behavior still broad. |
| various in-file `TestClient` fixtures (round2, child docs, workstream tests) | API app bootstrap | medium | medium | corresponding files | medium | Keep | Repeated patterns indicate opportunity to standardize without changing truth. |

---

## 6) Shared Utility / Blast Radius Inventory

| Path | Centralizes | Major dependents | Blast radius | Brittle reason | Break apart later? |
|---|---|---|---|---|---|
| `frontend/src/test/utils.tsx` | provider wiring, routing harness, project-store seed | almost all frontend tests | very high | single default project context + app store mutation affects most page tests | yes |
| `frontend/src/test/setup.ts` | global DOM/runtime polyfills/mocks | all frontend tests | very high | global EventSource/DOM overrides can mask broad classes of failure | yes |
| `tests/conftest.py` | import-path environment | all Python tests | medium-high | global import behavior can hide packaging/path issues | maybe |
| `tests/test_web_app.py::_build_client` | fastapi app state isolation pattern | entire `test_web_app.py` | high | many endpoint tests rely on one patch strategy | yes |
| `tests/test_round2_governance_export.py` shared client fixtures | env-var data-dir and app bootstraps | full file | high | large file with heavy fixture reuse; failures can fan out widely | yes |

---

## 7) Redundancy Inventory

### Cluster A: Mode truth (default/support/fallback)
- Files: `tests/test_mode_policy.py`, `tests/test_round2_governance_export.py` (persisted mode validation), `frontend/src/test/mode-store.test.ts`, `frontend/src/test/mode-indicator.test.tsx`, `frontend/src/test/planning-hub-mode-guidance.test.tsx`.
- Best future survivor set: backend `test_mode_policy.py` + frontend `mode-store.test.ts` + one UI indicator test.
- Likely redundant: multiple UI label-level tests for same mode fallback semantics.
- Why: regression additions over time at backend + UI layers without consolidation.

### Cluster B: Golden path flow and results/handoff
- Files: `tests/test_golden_path.py`, `tests/test_web_app.py`, `frontend/src/test/golden-path.test.tsx`, `frontend/src/test/results-step.test.tsx`, `frontend/src/test/phase6-handoff.test.tsx`.
- Best survivor set: backend run lifecycle contract + one frontend end-to-end semantic flow + one results/handoff semantic test.
- Redundant candidates: overlapping results-state and section-header assertions across three frontend files.
- Why: layering of flow-specific regression tests for adjacent screens.

### Cluster C: Governance/export blocking
- Files: `tests/test_round2_governance_export.py`, `tests/test_governance_engine.py`, `frontend/src/test/governance-panel.test.tsx`, `phase6-handoff`, `results-step`.
- Best survivor set: round2 transition/export gate contracts + single frontend governance status rendering test.
- Redundant candidates: repeated blocker UI messaging across results/handoff surfaces.
- Why: same policy represented in multiple surfaces and tested repeatedly.

### Cluster D: Project-context / project-first routing
- Files: `app-redirect`, `dashboard-page`, `project-selection-page`, `runs-page`, plus backend `test_web_app.py` filtering tests and round2 project identity tests.
- Best survivor set: redirect + project-selection + backend project filter contract.
- Redundant candidates: multiple similar frontend route-state assertions.
- Why: project-first migration generated many guard tests.

---

## 8) Stale Contract Inventory

| Files involved | Embedded stale assumption risk | Conflicts with current truth (project-first + Phase 4 + governance operational) |
|---|---|---|
| `tests/test_golden_path.py`, `tests/test_revision_engine.py` via `fixtures/golden_path_demo.json` | demo scenario potentially treated as canonical all-purpose truth | runtime should treat demo as example, not universal baseline |
| `frontend/src/test/utils.tsx` | default `workflow_mode: null` and fixed generic project fixture used broadly | mode truth is active/operational; null-default fixture can under-represent active mode semantics |
| `frontend/src/test/golden-path.test.tsx`, `results-step`, `phase6-handoff` | exact labels/section structures may preserve older UX assumptions | Phase-4 UI truth may evolve while behavior remains correct |
| `tests/test_round1_fixes.py` | regression expectations tied to “round1 fix” era behavior naming | may preserve transition-era truth rather than current settled behavior |
| `tests/test_execution_layer.py`, `tests/test_narrative_runtime.py` | broad engine-level assertions may reflect old runtime decomposition | current lane emphasizes Phase-4 operational behavior and contracts |
| `frontend/src/test/workstation-page.test.tsx` (“Archive Siege” scenario literals) | heavy scenario-specific surface language may ossify past storytelling context | writing studio behavior should be validated semantically, not by legacy scenario naming |

Uncertainty explicitly noted:
- Direct stale schema payload drift cannot be fully proven without executing full suite + schema fixtures in a fully provisioned env.
- Some stale-risk items may still be valid; flagged as **Investigate Further** where uncertain.

---

## 9) False-Failure vs Real-Regression Heuristics

### Failures likely stale-test expectation driven
- Exact UI text/heading/order assertion failures in:
  - `frontend/src/test/golden-path.test.tsx`,
  - `frontend/src/test/phase6-handoff.test.tsx`,
  - `frontend/src/test/results-step.test.tsx`,
  - `frontend/src/test/workstation-page.test.tsx`.
- Label-map wording-only failures in `display-labels` / `governance-labels` when terminology policy evolves.
- Demo-fixture-dependent failures where runtime payload shape changed but contract did not.

### Failures likely true regression
- Backend mode policy failures (`tests/test_mode_policy.py`).
- Governance reconcile transition and export gate failures (`tests/test_round2_governance_export.py`).
- Schema ID pattern/manifest parity failures (`tests/test_schemas.py`).
- Project isolation/filtering failures (`tests/test_web_app.py`, round2 project-ID tests).
- Navigation contract segregation failure (`frontend/src/test/navigation-contract.test.ts`).

### Environment-limited (not product regressions)
- Missing dependency during collection: `httpx` required by `starlette.testclient`, currently blocking collection for:
  - `tests/evaluation/test_evaluation_api.py`,
  - `tests/test_round1_fixes.py`,
  - `tests/test_web_app.py`.

---

## 10) Recommended Cleanup Sequence (proposal only; no action taken)

1. **Preserve core invariants first**: freeze/no-delete guard list (Section 11).
2. **Stale fixture cleanup**: isolate demo fixtures (`golden_path_demo.json`) from generic truth tests.
3. **Stale snapshot-equivalent cleanup**: replace brittle exact-text/section assertions in handoff/results/golden-path/workstation clusters with semantic contracts.
4. **Duplicate consolidation**: mode and project-context duplicate clusters.
5. **Contract-test rewrite targets**: large monoliths (`test_golden_path.py`, `test_execution_layer.py`, parts of round2) into narrower contract scopes.
6. **Page/component semantic rewrite targets**: `golden-path.test.tsx`, `phase6-handoff.test.tsx`, `results-step.test.tsx`.
7. **Final deletion candidates**: only after semantic replacements pass and coverage matrix shows preserved invariants.

---

## 11) Immediate No-Delete Preservation List

High-value tests to preserve before any cleanup:
- `tests/test_mode_policy.py`
- `tests/test_round2_governance_export.py`
- `tests/test_schemas.py`
- `tests/test_governance_engine.py`
- `tests/test_web_app.py` (especially project scoping + workflow/export gate contracts)
- `tests/test_child_documents.py` (governance and child-document boundaries)
- `frontend/src/test/navigation-contract.test.ts`
- `frontend/src/test/project-selection-page.test.tsx`
- `frontend/src/test/dashboard-page.test.tsx`
- `frontend/src/test/planning-workspace.test.tsx`
- `frontend/src/test/workstation-page.test.tsx` (core governed workflow assertions)

---

## 12) Raw Findings Appendix

### File-system inventory notes
- Total discovered test files with test cases: **73**
  - Python test files: 42
  - Frontend test files (`*.test.ts/tsx`): 31
- Reported collected tests in current env: **874 collected, 3 collection errors**.

### Snapshot layer finding
- No dedicated snapshot artifacts exist. Snapshot risk appears as exact textual/structural assertions in UI tests.

### Fixture layer notes
- Core fixture directories:
  - `fixtures/golden/`
  - `fixtures/edge_cases/`
  - `fixtures/document_boundary/`
- Most Python tests use in-test factories/data builders and temp files rather than centralized fixture loaders.

### Shared execution-config notes
- Frontend tests run in `jsdom` with serialized worker behavior (`maxWorkers: 1`, `fileParallelism: false`) in `frontend/vitest.config.mts`.
- Python tests rely on `tests/conftest.py` path manipulation (`src/` insertion), a broad implicit dependency.

### Potential stale terminology hotspots (needs later manual confirmation)
- “Archive Siege” scenario references in workstation and web tests.
- Round-labeled regression files (`test_round1_fixes.py`, `test_round2_governance_export.py`) likely blend historical and current truth.

### Notes on certainty
- High certainty: inventory coverage of files and major redundancy/blast-radius clusters.
- Medium certainty: stale-contract flags where runtime semantics may have shifted.
- Lower certainty: direct dead-contract status for a subset of legacy-style integration files without executing full passing suite in fully provisioned environment.


---

## 13) Cleanup Wave 3 Resolution Log (2026-04-01)

Wave 3 final decisions for previously uncertain files:

- **Keep**
  - `tests/evaluation/test_evaluation_api.py` (API contract and persistence truth)
  - `tests/test_book_batch_normalizer.py` (active source-intelligence batch contract)
  - `tests/test_editorial_intelligence.py` (editorial governance/reporting domain contract)
  - `tests/test_narrative_runtime.py` (runtime pipeline/orchestration continuity checks)
  - `tests/test_quantum_leap.py` (QA/export/analytics integration coverage)
  - `workstreams/platform_reliability_governance/tests/test_setup_validator.py` (platform reliability setup contract)

- **Rewrite**
  - `frontend/src/test/editorial-posture-summary.test.tsx` (moved from wording-bound checks to semantic control rendering + null-state behavior)

- **Delete**
  - `tests/test_character_dialogue_batch_normalizer.py` (legacy script-path harness rooted in `Source Material/Working`, not durable product-truth contract coverage)
  - `tests/test_semantic_diction_batch.py` (fixture-heavy static artifact validation for working-material batch outputs; high stale-contract risk and low product-surface protection)

Post-resolution note:
- No remaining `Investigate Further` files from the Wave 3 required list are unresolved.
