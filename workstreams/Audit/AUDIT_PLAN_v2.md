# NovelWriter v4 — Audit Plan v2 (Execution Shopping List)

> **Updated**: 2026-04-01  
> **Scope**: Live repo execution checklist (one discrete change per item)  
> **Branch baseline**: `work`  
> **Replaces**: broad narrative planning with implementation-ready, AI-taskable items.

---

## How to use this plan (AI-optimized)

For **every item** below, run the same micro-loop:

1. **Identify** — confirm the issue exists using the exact file(s) and grep/test hints.
2. **Remediate** — apply only the minimal patch described.
3. **Dependencies** — update any linked helper/type/test imports listed.
4. **Validate** — run the item’s targeted check command only.
5. **Record** — mark status + paste command output snippet in PR notes.

Status legend: `TODO` / `IN_PROGRESS` / `DONE` / `BLOCKED`.

---

## Track A — Writer-facing terminology and page framing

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

## Track B — Results, compare trust, and handoff clarity

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| B-01 | TODO | Add “Primary Deliverable” grouping in Results | Results list appears as flat file list | Introduce grouped sections: Primary Deliverable vs Supporting Governance Files | `frontend/src/components/golden-path/ResultsStep.tsx` | Reuse `formatExportFile` metadata | `npm test --prefix frontend -- ResultsStep` |
| B-02 | TODO | Add compare provenance block | Compare page does not show both source timestamps/IDs | Add provenance card with source A/B ID, created_at, and reason | `frontend/src/pages/ComparePage.tsx` | Add type fields in compare API type if missing | `npm test --prefix frontend -- ComparePage` |
| B-03 | TODO | Add direct “Open in Editor” handoff from run detail completion | Completed run view lacks explicit editor CTA | Add CTA button using project-aware route builder | `frontend/src/pages/RunDetailPage.tsx` | Use `buildProjectPath` helper if needed | `npm test --prefix frontend -- RunDetailPage` |
| B-04 | TODO | Add direct “View in Document Library” handoff from run detail | No clear artifact browser handoff | Add button/link to `/artifacts` with active project context | `frontend/src/pages/RunDetailPage.tsx` | Same routing helper as above | `npm test --prefix frontend -- RunDetailPage` |
| B-05 | TODO | Clarify export readiness status in dashboard summary | Export readiness icon present without explicit rule explanation | Add short explanatory tooltip or helper copy (“ready when qa+revision gates pass”) | `frontend/src/pages/DashboardPage.tsx` | None | `npm test --prefix frontend -- DashboardPage` |

---

## Track C — Loading/empty/error state quality and telemetry truth

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| C-01 | TODO | Distinguish “unavailable” metrics from numeric zero in Run Detail | Metric components display `0` when field absent/null | Render em-dash + “Unavailable” tooltip for null/undefined; retain `0` when numeric | `frontend/src/pages/RunDetailPage.tsx` | Add helper `isMetricAvailable` if needed | `npm test --prefix frontend -- RunDetailPage` |
| C-02 | TODO | Distinguish unavailable metrics in Progress step | Progress stage cards default to zero values | Apply same null-vs-zero rendering policy as Run Detail | `frontend/src/components/golden-path/ProgressStep.tsx` | Shared metric formatting helper | `npm test --prefix frontend -- ProgressStep` |
| C-03 | TODO | Add stage-specific loading messages | Loading spinner text remains generic during multi-stage flow | Provide stage-key-driven message map using canonical stage labels | `frontend/src/components/shared/LoadingSpinner.tsx` | Import `formatStageLabel` | `npm test --prefix frontend -- LoadingSpinner` |
| C-04 | TODO | Normalize empty states by scenario type | Empty states vary ad-hoc between pages | Use `EmptyState` variants for empty/error/partial/stale consistently | `frontend/src/pages/RunDetailPage.tsx`, `frontend/src/pages/ComparePage.tsx`, `frontend/src/pages/WorkstationPage.tsx` | Add/extend props in `EmptyState.tsx` if required | `npm test --prefix frontend -- "RunDetailPage|ComparePage|WorkstationPage"` |
| C-05 | TODO | Add polling freshness indicator for running runs | No explicit “last updated”/refresh interval indicator | Add timestamp + polling interval label in running state banner | `frontend/src/pages/RunDetailPage.tsx` | Ensure query hook exposes `dataUpdatedAt` | `npm test --prefix frontend -- RunDetailPage` |

---

## Track D — Navigation and project context integrity

| ID | Status | Discrete change | Identify (exact signal) | Remediate (exact action) | Files to change | Dependency changes | Targeted validation |
|---|---|---|---|---|---|---|---|
| D-01 | TODO | Guarantee “New Project” route contract is `/new-project` everywhere | Search for stale `/new-run` in nav and link helpers | Replace stale route literals with canonical global contract path | `frontend/src/components/layout/navigationContract.ts`, route tests | Update tests with new expected path | `npm test --prefix frontend -- navigation-contract` |
| D-02 | TODO | Ensure deep-workspace auto-collapse only fires on boundary transitions | Auto-collapse runs excessively on internal tab changes | Gate collapse side effect to non-deep→deep transitions only | `frontend/src/components/layout/AppLayout.tsx` | None | `npm test --prefix frontend -- AppLayout` |
| D-03 | TODO | Ensure project gate return-to parameter is preserved across selection | Project selection flow may drop `return_to` query state | Persist and replay return path after selection confirmation | `frontend/src/pages/ProjectSelectionPage.tsx`, `frontend/src/components/layout/AppLayout.tsx` | May update project handoff hook | `npm test --prefix frontend -- "ProjectSelectionPage|AppLayout"` |
| D-04 | TODO | Ensure project-switch invalidation covers all project-scoped query keys | Some cached views still show prior project data | Expand invalidation utility to include missing key families | `frontend/src/utils/queryInvalidation.ts` + hook callers | Update query key constants if used | `npm test --prefix frontend -- queryInvalidation` |

---

## Track E — Backend quality depth (seed fidelity, QA, revision effectiveness)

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

## Track F — Editorial asset operationalization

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

## Global validation commands (only when a batch spans multiple tracks)

```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```
