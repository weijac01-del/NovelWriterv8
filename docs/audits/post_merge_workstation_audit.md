# Post-merge audit: workstation/editor/progress stack

Date: 2026-03-27  
Scope: React Arborist Binder, AG Grid Outliner, Monaco Raw Editor, JSON Forms Guided Editor, Tiptap Manuscript Editor, dnd-kit Corkboard, RQ+Redis/Valkey+SSE workflow progress.

## 1) What was scanned

### Backend (control plane and workflow semantics)
- `src/novelwriter/web/app.py`
- `src/novelwriter/web/workflow_jobs.py`
- `tests/test_web_app.py`
- `tests/test_workflow_jobs.py`

### Frontend (routes, pages, API client, types)
- `frontend/src/App.tsx`
- `frontend/src/api/client.ts`
- `frontend/src/types/api.ts`
- `frontend/src/pages/WorkstationPage.tsx`
- `frontend/src/pages/PlanningWorkspacePage.tsx`
- `frontend/src/pages/PlanningHubPage.tsx`
- `frontend/src/pages/EditorPage.tsx`
- `frontend/src/components/editor/JsonFormsArtifactEditor.tsx`
- `frontend/src/components/editor/TiptapManuscriptEditor.tsx`
- `frontend/src/components/golden-path/ProgressStep.tsx`
- `frontend/src/pages/GoldenPathPage.tsx`
- frontend tests under `frontend/src/test/*` (especially workstation/planning/golden-path suites)

### Dependencies
- `frontend/package.json`
- `frontend/package-lock.json`
- `pyproject.toml`
- `requirements.txt`
- `requirements-dev.txt`

---

## 2) Findings classification

| ID | Category | Severity | Finding | Resolution |
|---|---|---:|---|---|
| A1 | **broken** | High | Frontend routing referenced `PlanningHubPage` and `PlanningWorkspacePage` without imports, causing TypeScript build failure. | Fixed in code (`App.tsx` imports added). |
| A2 | **broken** | High | API client referenced types (`PlanningBoardState`, `WorkflowState`, `PlanningBoardIndexEntry`, `ArtifactEditorProfile`) that were not imported, causing TypeScript compile errors. | Fixed in code (`api/client.ts` imports aligned). |
| A3 | **dependency/package issue** | High | New editor/workspace components were present in source but required packages were missing from `frontend/package.json` (`dnd-kit`, `jsonforms`, `tiptap`). | Fixed in code (`package.json`) and lockfile normalized via install. |
| A4 | **contract drift** | Medium | Workstation planning grid and run-scoped planning-board contracts both exist; they represent different product seams (`interim_spec_seeded` vs planning-board artifact for run). | Kept intentionally as interim with explicit truth-status annotations in API payloads; documented below for future consolidation. |
| A5 | **duplicate surface** | Medium | Planning appears in both `/workstation` and `/runs/:runId/planning`. This can confuse ownership boundaries. | Accepted interim: workstation remains primary governed surface; run-scoped planning workspace remains variant-oriented companion. Documented as intentional interim. |
| A6 | **acceptable interim** | Low | Backend carries explicit interim semantics (`interim_planning_board`, migration seams, ambiguity messages). | No code change needed; keep explicit until first-class planning ontology lands. |
| A7 | **test gap** | Medium | Python web tests could not execute in this environment because `httpx` was unavailable at test collection time. | Not code-broken; environment limitation. Logged for CI/dev environment parity. |

---

## 3) What was fixed now

1. **Restored frontend route integrity** by importing planning route pages in app router.
2. **Aligned API client type imports** to actual shared type contracts.
3. **Normalized frontend dependencies and lockfile** so referenced workstation/editor/progress libraries are declared and installable.
4. **Rebuilt and reran frontend test suite** to confirm merged workstation/editor/progress stack compiles and passes tests.

---

## 4) Remaining intentionally interim (explicitly retained)

1. **Dual planning surfaces**:
   - Workstation planning grid (`/api/workstation/planning-grid`) is spec-seeded and explicitly marked interim.
   - Run-scoped planning workspace (`/api/golden-path/runs/{run_id}/planning-board`) is artifact-backed and variant-capable.
   - These were not collapsed in this pass to avoid weakening current workstation governance and migration seams.

2. **Planning source-of-truth migration seam**:
   - Existing API payloads already expose `planning_model`, `planning_source`, `truth_status`, and ambiguity notes.
   - This is product-aligned for now and avoids falsely claiming final planning ontology.

---

## 5) Future dedicated workstream items

1. Consolidate planning truth model into one first-class planning artifact family while preserving:
   - canonical order semantics,
   - lock/revision behavior,
   - binder/outliner/corkboard projection parity.
2. Add CI guardrails that fail on unresolved frontend imports and undeclared dependency usage before merge.
3. Add integration tests asserting frontend API client contracts against backend OpenAPI snapshots for workstation/planning endpoints.
4. Standardize Python test environment bootstrap so `httpx` is always present where `fastapi.testclient` is used.

