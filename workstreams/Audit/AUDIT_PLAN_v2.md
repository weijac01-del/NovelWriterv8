# NovelWriter — Audit Plan v2  [HISTORICAL SNAPSHOT]

> **⚠ HISTORICAL SNAPSHOT — not current repo authority.**
> This document was an execution shopping list generated for an earlier branch-specific audit pass (v4-era, branch baseline `work`, as of 2026-04-01).
> It contains stale terminology, stale TODO items, stale branch metadata, and implementation assumptions that may no longer apply.
> **Do not use this document to guide current code changes, tests, or product behavior.**
> **All TODO items in this document are historical and may already be completed, superseded, or invalidated.**
> Use `docs/architecture/README.md`, `docs/CURRENT_STATE.md`, and `docs/ACTIVE_ISSUES.md` instead.

> **Updated**: 2026-04-01  
> **Scope**: Live repo execution checklist (one discrete change per item)  
> **Branch baseline**: `work`  
> **Replaces**: broad narrative planning with implementation-ready, AI-taskable items.

---

## How to use this plan  [HISTORICAL — do not follow]

> **⚠ This section is historical.** These instructions were for an earlier audit pass and must not be followed as current guidance.
> All items below may already be done, superseded, or invalidated. Check `docs/CURRENT_STATE.md` and `docs/ACTIVE_ISSUES.md` before taking any action.

For **every item** below, run the same micro-loop:

1. **Identify** — confirm the issue exists using the exact file(s) and grep/test hints.
2. **Remediate** — apply only the minimal patch described.
3. **Dependencies** — update any linked helper/type/test imports listed.
4. **Validate** — run the item’s targeted check command only.
5. **Record** — mark status + paste command output snippet in PR notes.

Status legend: `TODO` / `IN_PROGRESS` / `DONE` / `BLOCKED`.

---

## Track A — Writer-facing terminology and page framing  [HISTORICAL — status unknown, do not act on TODOs]

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| A-01 | TODO | Ensure Artifact Detail title is writer-facing, not raw ID-only | `frontend/src/pages/ArtifactDetailPage.tsx` has `<h1>{artifactId}</h1>` or equivalent raw fallback | Replace header with formatted artifact type/title context + ID as secondary metadata | `frontend/src/pages/ArtifactDetailPage.tsx` | Use `formatArtifactType` from display labels if missing | `npm test --prefix frontend -- ArtifactDetailPage` |
| A-02 | TODO | Normalize Workstation primary heading for no-project fallback | Search for fallback `'Writing Studio'` and verify consistency with terminology policy | Ensure heading/subheading always use canonical “Writing Studio” and project context block | `frontend/src/pages/WorkstationPage.tsx` | None unless adding shared helper | `npm test --prefix frontend -- WorkstationPage` |
| A-03 | TODO | Remove remaining raw queue state keys from workstation tables | Find regex: `queue_state` render paths showing underscores/raw values | Route all queue state rendering through `formatQueueState()` | `frontend/src/pages/WorkstationPage.tsx` | Import `formatQueueState` from `frontend/src/utils/displayLabels.ts` | `npm test --prefix frontend -- WorkstationPage` |
| A-04 | TODO | Remove remaining raw revision lane keys in UI | Find regex: `revision_lane` in render cells/chips | Replace with `formatRevisionLane()` | `frontend/src/pages/WorkstationPage.tsx`, `frontend/src/pages/RunDetailPage.tsx` | Import formatter where needed | `npm test --prefix frontend -- "WorkstationPage|RunDetailPage"` |
| A-05 | TODO | Standardize run status chips to writer language | Find direct usage of raw run status string in chips/tables | Replace with `formatWorkflowStatus()` + unknown fallback policy | `frontend/src/pages/RunsPage.tsx`, `frontend/src/pages/RunDetailPage.tsx` | Ensure formatter export exists | `npm test --prefix frontend -- "RunsPage|RunDetailPage"` |
| A-06 | TODO | Add missing writer-context subtitle on Compare page | Verify Compare has h1 but lacks “what/why compared” subtitle | Add subtitle with compared artifact labels + revision rationale | `frontend/src/pages/ComparePage.tsx` | May reuse compare metadata helper | `npm test --prefix frontend -- ComparePage` |
| A-07 | TODO | Ensure Settings page keeps canonical term “Writing Engine Settings” | Verify page title matches canon and nav label/tooltips align | Align title, breadcrumb, and aria label strings | `frontend/src/pages/SettingsPage.tsx`, `frontend/src/components/layout/navigationContract.ts` | Update snapshots/tests if string changes | `npm test --prefix frontend -- "SettingsPage|navigation-contract"` |

---

## Track B — Results, compare trust, and handoff clarity  [HISTORICAL — status unknown, do not act on TODOs]

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| B-01 | TODO | Add “Primary Deliverable” grouping in Results | Results list appears as flat file list | Introduce grouped sections: Primary Deliverable vs Supporting Governance Files | `frontend/src/components/golden-path/ResultsStep.tsx` | Reuse `formatExportFile` metadata | `npm test --prefix frontend -- ResultsStep` |
| B-02 | TODO | Add compare provenance block | Compare page does not show both source timestamps/IDs | Add provenance card with source A/B ID, created_at, and reason | `frontend/src/pages/ComparePage.tsx` | Add type fields in compare API type if missing | `npm test --prefix frontend -- ComparePage` |
| B-03 | TODO | Add direct “Open in Editor” handoff from run detail completion | Completed run view lacks explicit editor CTA | Add CTA button using project-aware route builder | `frontend/src/pages/RunDetailPage.tsx` | Use `buildProjectPath` helper if needed | `npm test --prefix frontend -- RunDetailPage` |
| B-04 | TODO | Add direct “View in Document Library” handoff from run detail | No clear artifact browser handoff | Add button/link to `/artifacts` with active project context | `frontend/src/pages/RunDetailPage.tsx` | Same routing helper as above | `npm test --prefix frontend -- RunDetailPage` |
| B-05 | TODO | Clarify export readiness status in dashboard summary | Export readiness icon present without explicit rule explanation | Add short explanatory tooltip or helper copy (“ready when qa+revision gates pass”) | `frontend/src/pages/DashboardPage.tsx` | None | `npm test --prefix frontend -- DashboardPage` |

---

## Track C — Loading/empty/error state quality and telemetry truth  [HISTORICAL — status unknown, do not act on TODOs]

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| C-01 | TODO | Distinguish “unavailable” metrics from numeric zero in Run Detail | Metric components display `0` when field absent/null | Render em-dash + “Unavailable” tooltip for null/undefined; retain `0` when numeric | `frontend/src/pages/RunDetailPage.tsx` | Add helper `isMetricAvailable` if needed | `npm test --prefix frontend -- RunDetailPage` |
| C-02 | TODO | Distinguish unavailable metrics in Progress step | Progress stage cards default to zero values | Apply same null-vs-zero rendering policy as Run Detail | `frontend/src/components/golden-path/ProgressStep.tsx` | Shared metric formatting helper | `npm test --prefix frontend -- ProgressStep` |
| C-03 | TODO | Add stage-specific loading messages | Loading spinner text remains generic during multi-stage flow | Provide stage-key-driven message map using canonical stage labels | `frontend/src/components/shared/LoadingSpinner.tsx` | Import `formatStageLabel` | `npm test --prefix frontend -- LoadingSpinner` |
| C-04 | TODO | Normalize empty states by scenario type | Empty states vary ad-hoc between pages | Use `EmptyState` variants for empty/error/partial/stale consistently | `frontend/src/pages/RunDetailPage.tsx`, `frontend/src/pages/ComparePage.tsx`, `frontend/src/pages/WorkstationPage.tsx` | Add/extend props in `EmptyState.tsx` if required | `npm test --prefix frontend -- "RunDetailPage|ComparePage|WorkstationPage"` |
| C-05 | TODO | Add polling freshness indicator for running runs | No explicit “last updated”/refresh interval indicator | Add timestamp + polling interval label in running state banner | `frontend/src/pages/RunDetailPage.tsx` | Ensure query hook exposes `dataUpdatedAt` | `npm test --prefix frontend -- RunDetailPage` |

---

## Track D — Navigation and project context integrity  [HISTORICAL — status unknown, do not act on TODOs]

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| D-01 | TODO | Guarantee “New Project” route contract is `/new-project` everywhere | Search for stale `/new-run` in nav and link helpers | Replace stale route literals with canonical global contract path | `frontend/src/components/layout/navigationContract.ts`, route tests | Update tests with new expected path | `npm test --prefix frontend -- navigation-contract` |
| D-02 | TODO | Ensure deep-workspace auto-collapse only fires on boundary transitions | Auto-collapse runs excessively on internal tab changes | Gate collapse side effect to non-deep→deep transitions only | `frontend/src/components/layout/AppLayout.tsx` | None | `npm test --prefix frontend -- AppLayout` |
| D-03 | TODO | Ensure project gate return-to parameter is preserved across selection | Project selection flow may drop `return_to` query state | Persist and replay return path after selection confirmation | `frontend/src/pages/ProjectSelectionPage.tsx`, `frontend/src/components/layout/AppLayout.tsx` | May update project handoff hook | `npm test --prefix frontend -- "ProjectSelectionPage|AppLayout"` |
| D-04 | TODO | Ensure project-switch invalidation covers all project-scoped query keys | Some cached views still show prior project data | Expand invalidation utility to include missing key families | `frontend/src/utils/queryInvalidation.ts` + hook callers | Update query key constants if used | `npm test --prefix frontend -- queryInvalidation` |

---

## Track E — Backend quality depth (seed fidelity, QA, revision effectiveness)  [HISTORICAL — status unknown, do not act on TODOs]

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| E-01 | TODO | Add seed fidelity trace field in concept/spec pipeline outputs | No explicit seed lineage in concept/spec artifacts | Add `seed_fidelity_trace` object and carry through stage outputs | `src/novelwriter/golden_path.py`, `src/novelwriter/spec_builder.py`, schema models | Update Pydantic/dataclass models + serialization | `pytest tests/ -q -k "concept or spec"` |
| E-02 | TODO | Add planning specificity score to planning outputs | Planning artifacts lack measurable specificity metric | Compute `plan_specificity_score` and persist with rationale | `src/novelwriter/models.py`, `src/novelwriter/evaluation/evaluators.py`, planning stage code | Register evaluator + update scorecard fields | `pytest tests/ -q -k "planning and specificity"` |
| E-03 | TODO | Add placeholder suppression evaluator in drafting QA | Draft outputs can include placeholders without hard signal | Implement `PlaceholderDetector` and fail/flag above threshold | `src/novelwriter/evaluation/evaluators.py`, `src/novelwriter/evaluation/registry.py`, scene/draft engine | Add evaluator config thresholds | `pytest tests/ -q -k "placeholder"` |
| E-04 | TODO | Add Narrative Voice evaluator | QA currently misses POV/tense drift signal | Implement evaluator + register in QA pipeline | `src/novelwriter/evaluation/evaluators.py`, `src/novelwriter/evaluation/registry.py` | Update evaluator weights/config | `pytest tests/ -q -k "voice"` |
| E-05 | TODO | Add Emotional Arc evaluator | QA lacks emotional progression signal | Implement evaluator + register | same as above | score aggregation update | `pytest tests/ -q -k "emotional"` |
| E-06 | TODO | Add Dialogue Quality evaluator | QA misses dialogue-specific defects | Implement evaluator + register | same as above | score aggregation update | `pytest tests/ -q -k "dialogue"` |
| E-07 | TODO | Make revision tasks evidence-linked | Revision task payload lacks specific finding linkage | Include source QA finding IDs and excerpt pointers in tasks | `src/novelwriter/revision_engine.py`, `src/novelwriter/web/app.py` | API response schema update | `pytest tests/ -q -k "revision task"` |
| E-08 | TODO | Add revision effectiveness score | No measurable resolved/total ratio per revision pass | Add score computation and analytics exposure | `src/novelwriter/evaluation/scorecard.py`, `src/novelwriter/pipeline_analytics.py` | API/DTO field addition | `pytest tests/ -q -k "revision effectiveness"` |

---

## Track F — Editorial asset operationalization  [HISTORICAL — status unknown, do not act on TODOs]

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| F-01 | TODO | Create formal editorial asset inventory | No `ASSET_INVENTORY.md` exists under docs/editorial | Add inventory with family, status, owner, runtime wiring target | `docs/editorial/ASSET_INVENTORY.md` | None | `python - <<'PY'\nimport pathlib;print(pathlib.Path('docs/editorial/ASSET_INVENTORY.md').exists())\nPY` |
| F-02 | TODO | Wire Editorial Rule pack into evaluator runtime | Pack present but not invoked during QA pass | Load rule pack in evaluator initialization and apply to scoring | `src/novelwriter/evaluation/evaluators.py` | Add config loader path constants | `pytest tests/ -q -k "editorial rule"` |
| F-03 | TODO | Wire scene lexicon signals into scene engine | Scene signal assets exist but not consumed | Add lexicon injection step before generation/revision scoring | `src/novelwriter/scene_engine.py` | Add asset resolver dependency | `pytest tests/ -q -k "scene lexicon"` |
| F-04 | TODO | Surface active editorial controls in UI | Users cannot see which editorial controls are active | Add active controls summary panel in editor/workstation | `frontend/src/components/workstation/EditorialPostureSummary.tsx`, `frontend/src/pages/EditorPage.tsx` | API field for active controls if absent | `npm test --prefix frontend -- "EditorialPostureSummary|EditorPage"` |

---

## Dependency and sequencing constraints (strict)

1. Complete **Track A** before broad **Track B** copy changes (shared terminology consistency).
2. Complete **C-01/C-02** before backend telemetry schema changes to avoid conflicting UI assumptions.
3. Finish **E-01/E-02/E-03** before **E-04..E-08** (upstream quality signals before downstream scoring).
4. Complete **F-01** before runtime wiring tasks **F-02/F-03**.

---

## Definition of Done per item

An item is **DONE** only when all are true:
- Code/docs change merged for listed file set.
- Dependency changes (imports/types/tests/config) updated.
- Targeted validation command passes.
- PR note includes before/after behavior in one sentence.

---

## Global validation commands  [HISTORICAL — these were the validation commands for this audit pass, not current guidance]

```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```

---

## Historical PR Ledger  [FROZEN — as of 2026-04-01; not a live record]

> **⚠ FROZEN HISTORICAL RECORD.** This ledger was the execution-facing record for the 30 most recent merged PRs as of 2026-04-01.
> It is NOT kept up to date and must NOT be used as current PR history or validation guidance.
> PR refs, commits, validation tracks, and evidence rows are frozen at the time of writing.
> For current PR history, check GitHub directly.

### Inventory

| # | Mainline commit | PR ref | Title | Touched areas | Validation track |
|---|---|---|---|---|---|
| 1 | `3cdd167` | `#78` | Update topbar shortcut hint by platform | `frontend/src/components/layout/TopbarCommandTrigger.tsx` | `Shell/Nav` |
| 2 | `a2dbb75` | `#77` | Add AppLayout toast and reduced-motion tests | `frontend/src/test/app-layout-toast-motion.test.tsx`, `frontend/src/components/layout/AppLayout.tsx` | `Shell/Nav` |
| 3 | `fef0eb0` | `#76` | Improve Planning Board tab a11y semantics and keyboard nav | `frontend/src/components/planning/*`, `frontend/src/pages/PlanningWorkspacePage.tsx` | `Shell/Nav` |
| 4 | `6d9e58a` | `#75` | Remove duplicate Settings link from project rail | `frontend/src/components/layout/AppLayout.tsx` | `Shell/Nav` |
| 5 | `12cf10f` | `#74` | Replace planning board CSS vars with global design tokens | `frontend/src/styles/planning-board.css` | `Shell/Nav` |
| 6 | `39709dc` | `#73` | Guard command palette project entries when no active project is selected | `frontend/src/components/command/CommandPalette.tsx` | `Shell/Nav` |
| 7 | `adcaac1` | `#72` | Unify command palette on cmdk implementation | `frontend/src/components/command/CommandPalette.tsx`, `frontend/src/styles/global.css`, `frontend/src/test/command-palette.test.tsx` | `Shell/Nav` |
| 8 | `c5694db` | `#71` | Update Workstation panels to PanelGroup/PanelResizeHandle API | `frontend/src/pages/WorkstationPage.tsx` | `Writer/UI` |
| 9 | `b9f4ef3` | `#70` | Canonicalize revision_pass_brief as governed non-child document | `src/novelwriter/child_documents.py`, `src/novelwriter/child_documents_api.py`, `tests/test_child_documents.py` | `Backend` |
| 10 | `22eb144` | `#69` | Refactor Archive Siege demo wiring behind provider module | `src/novelwriter/web/app.py`, `src/novelwriter/web/demo/archive_siege_provider.py`, `tests/test_web_app.py` | `Backend` |
| 11 | `5f27917` | `not surfaced` | Add governance lock gate checks before golden path run starts | `src/novelwriter/web/app.py`, `tests/test_web_app.py` | `Backend` |
| 12 | `1242588` | `not surfaced` | Enforce governance gate for artifact validate-lock | `src/novelwriter/web/app.py`, `tests/test_web_app.py` | `Backend` |
| 13 | `ba0c6a8` | `not surfaced` | Fail closed on governance gate errors with structured blocker payloads | `src/novelwriter/web/app.py`, `tests/test_web_app.py` | `Backend` |
| 14 | `a5d1aed` | `#65` | Workspace density: 3-panel Writing Studio + denser Documents UI | `frontend/src/pages/WorkstationPage.tsx`, `frontend/src/styles/workspace-density.css` | `Writer/UI` |
| 15 | `8f19456` | `not surfaced` | Polish Planning Board hub and workspace surfaces | `frontend/src/pages/PlanningWorkspacePage.tsx`, planning UI components | `Shell/Nav` |
| 16 | `f6bd78f` | `not surfaced` | Polish app shell with cmdk palette, sonner toasts, and lucide icons | `frontend/src/components/layout/*`, `frontend/src/components/command/*`, icon utilities | `Shell/Nav` |
| 17 | `128b5f3` | `not surfaced` | Polish shared UI primitives with compatible styling upgrades | shared frontend UI primitives and styles | `Writer/UI` |
| 18 | `acb04e0` | `#61` | Shell & interaction layer completion pass: command palette, active states, topbar, rail density | `frontend/src/components/layout/*`, `frontend/src/components/command/*` | `Shell/Nav` |
| 19 | `e58ebfc` | `#60` | Polish product surfaces and harden Writing Studio binder behavior | `frontend/src/pages/WorkstationPage.tsx`, binder behavior tests | `Writer/UI` |
| 20 | `69374eb` | `not surfaced` | Fix binder error scope, fix form-input class, filter current project from recents | frontend layout, form styling, recent-project filtering | `Writer/UI` |
| 21 | `70d0013` | `#56` | Fix 5 Copilot review issues from PR #56 | cross-cutting frontend fixes and tests | `Harness/Audit` |
| 22 | `4e1a6fa` | `not surfaced` | Add Writing Studio overview landing | `frontend/src/pages/WorkstationPage.tsx` and related landing surface | `Writer/UI` |
| 23 | `f2f2214` | `not surfaced` | Add demo isolation docstrings to Archive Siege helper functions | `src/novelwriter/web/demo/*` | `Backend` |
| 24 | `1cdee88` | `not surfaced` | Promote RevisionPassBriefDocument to first-class governed document | `src/novelwriter/*`, docs, child-document tests | `Backend` |
| 25 | `371fcf5` | `not surfaced` | Add governance enforcement gates to draft/export/lock endpoints | `src/novelwriter/web/app.py`, governance tests | `Backend` |
| 26 | `dbb57b1` | `not surfaced` | Complete outstanding audit items: tracks A/B/C/D/F | audit docs and targeted follow-on implementation | `Harness/Audit` |
| 27 | `2972f88` | `not surfaced` | Refine audit plan v2 into actionable shopping list | audit docs only | `Harness/Audit` |
| 28 | `70bb895` | `not surfaced` | Add live-repo audit plan v2 | audit docs only | `Harness/Audit` |
| 29 | `7668e47` | `not surfaced` | Test: wave4 stabilize suite and close project-identity gaps | `frontend/src/test/*`, `tests/test_*` harnesses | `Harness/Audit` |
| 30 | `d2e8021` | `#52` | Add enhanced EmptyState and UX improvements for runs, compare, editor, and results | `frontend/src/pages/*`, `frontend/src/components/shared/EmptyState.tsx` | `Writer/UI` |

### Validation Tracks  [HISTORICAL — frozen at 2026-04-01; not current guidance]

- `Shell/Nav`: `npm test --prefix frontend -- src/test/command-palette.test.tsx src/test/app-layout-toast-motion.test.tsx src/test/planning-workspace.test.tsx src/test/dashboard-page.test.tsx`
- `Writer/UI`: `npm test --prefix frontend -- src/test/run-detail-truth.test.tsx src/test/results-step.test.tsx src/test/workstation-page.test.tsx && npx tsc -b --noEmit --prefix frontend && npm run lint --prefix frontend`
- `Backend`: `python -m pytest tests/test_mode_policy.py tests/test_child_documents.py tests/test_round2_governance_export.py tests/test_revision_engine.py tests/test_golden_path.py -q --basetemp=.pytest_tmp_backend`
- `Harness/Audit`: `python -m pytest tests/test_web_app.py -q --maxfail=1 --basetemp=.pytest_tmp_web_app_full`

### Evidence Table  [HISTORICAL — regressions listed here may already be resolved]

| Symptom | Reproduction command | Impacted PR(s) | Root cause | Fix commit | Validation result | Classification |
|---|---|---|---|---|---|---|
| Frontend dependency drift caused module-resolution failures after checkout | `npm test --prefix frontend` on a stale install | `#61`, `#63`, `#65`, `#71`, `#72`, `#77`, `#78` | Workspace `node_modules` no longer matched `frontend/package-lock.json` | `n/a` | `npm ci` restored parity, and the final `npm test`, `npx tsc -b --noEmit`, and `npm run lint` gates passed cleanly | `verification blocker` |
| Pre-Blueprint projects advertised runtime-control state that did not exist and allowed follow-on control-detail requests | `python -m pytest tests/test_web_app.py -q -k non_demo_project_routes_do_not_require_demo_assumptions --basetemp=.pytest_tmp_web_app_smoke` and `npm test --prefix frontend -- workstation-page.test.tsx` | `#65`, `#71` | Empty workstation/runtime-control payloads still implied a selected framework and the frontend defaulted to a synthetic control path | `c894c4f` | No-Blueprint graph/catalog payloads now stay empty, detail requests fail closed with `404`, and the workstation page no longer issues follow-on runtime-control queries | `direct regression` |
| Non-demo chapter packets inherited the Archive Siege demo's seeded revision state and stale QA/revision blockers | `python -m pytest tests/test_mode_policy.py tests/test_child_documents.py tests/test_round2_governance_export.py tests/test_revision_engine.py tests/test_golden_path.py -q --basetemp=.pytest_tmp_backend` | `#69` | Shared chapter-packet seeding reused the demo-only `revision_required` path for generic projects | `c894c4f` | Non-demo packet seeds now stay at truthful pre-draft state, while demo revision-required packets derive their blockers from evaluated QA results instead of fabricated gate payloads | `direct regression` |
| Frontend run-detail/workstation fixes included drift in duration semantics, effect timing, and test-only `ResizeObserver` support placement | `npm test --prefix frontend`, `npx tsc -b --noEmit --prefix frontend`, `npm run lint --prefix frontend` | `#52`, `#60`, `#65`, `#71`, `#77` | Recent UI changes left runtime semantics and test harness assumptions out of sync | `41e5c42`, `c894c4f` | Run detail now reports `0ms` truthfully, the active timer effect no longer updates terminal states, and `ResizeObserver` fallback support lives only in frontend test setup | `direct regression` |
| Windows pytest temp-directory permissions blocked backend verification unless pytest used a repo-writable temp base | `python -m pytest -q` on this Windows checkout | `#47`, `#50`, `#51`, `#52`, `#53`, `#56`, `#60`, `#61`, `#65`, `#69`, `#70` | Environment-specific temp-root permissions in `%TEMP%`, not a repo contract issue | `n/a` | Backend verification passed with explicit repo-writable temp bases: `292 passed, 1 skipped` on the governance suites and `45 passed` on `tests/test_web_app.py` | `verification blocker` |
