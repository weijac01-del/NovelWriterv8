# Frontend Architecture — NovelWriter

This document describes how the React frontend is organized as a control plane for the NovelWriter pipeline.

## 1) Architectural Position

The frontend is an operator interface over backend/runtime systems.

- **Authoritative systems:** product docs, backend APIs, runtime orchestration.
- **Frontend role:** render operational state, capture user intent, and submit governed actions.

It is intentionally downstream of product definition and runtime policy.

---

## 2) Route / Page Architecture

### Global shell

All primary routes run inside a shared `AppLayout` with:

- sidebar navigation,
- top search + run shortcut,
- inspector side panel,
- global toast notifications.

### Page domains

1. **Dashboard domain**
   - Usage summary, continuity warnings, repair queue, benchmark summary.
   - Quick navigation into runs/artifacts/settings.

2. **Runs domain**
   - Run list and filtering.
   - Run detail: checkpoint status, timeline, graph nodes/edges, issues, produced artifacts.

3. **Artifacts domain**
   - Artifact browser with search/filter/sort and quick metadata inspection.
   - Artifact detail tabs: overview, rendered/raw payload, validation, revision history, lineage, diff compare.

4. **Editor domain**
   - Structured and raw editing modes.
   - Local dirty tracking + save state + validation surface.
   - Save-as-revision controls and lock-aware behavior.
   - Local diff preview before persistence.

5. **Compare / Diff domain**
   - Side-by-side metadata context with raw diff display.
   - Revision navigation from artifact history and direct compare route.

6. **Settings domain**
   - Provider configuration visibility from backend.

---

## 3) Shared UI Composition

The UI uses shared components for consistent cross-domain behavior:

- **Presentation primitives:** `Card`, `Badge`, `MetadataRow`.
- **Data interaction primitives:** `DataTable`, `FilterBar`, `Tabs`.
- **Feedback primitives:** `LoadingSpinner`, `EmptyState`, `ValidationCallout`, `ConfirmDialog`, `SaveStateIndicator`.
- **Revision intelligence primitives:** `RevisionTimeline`, `DiffPanel`.

This keeps domain pages thin and focused on orchestration rather than repeated UI logic.

---

## 4) State Architecture

State is split by concern:

1. **Server state (remote, authoritative):**
   - Managed with React Query.
   - Query keys partition by domain (`dashboard`, `runs`, `artifact`, `diff`, etc.).
   - Mutations wrap side-effect actions (save, validate, lock/unlock, create run).

2. **Global UI state (cross-page):**
   - Zustand app store.
   - Manages sidebar collapse, inspector panel, toasts, and global search input.
   - Selective persistence for stable UI preferences.

3. **Editor workspace state (page-level domain):**
   - Separate Zustand editor store.
   - Tracks current artifact snapshot, edited payload, dirty state, save/validation state, and lock status.

This separation prevents backend data concerns from mixing with UI ergonomics and editor-local interactions.

---

## 5) API Client Layer

A centralized API client module wraps `fetch` and exposes typed request functions.

### Responsibilities

- Attach standard request headers.
- Decode JSON payloads.
- Normalize error handling through a typed `ApiError`.
- Provide domain methods (health, dashboard, runs, artifacts, search, providers, benchmarks, export center, examples).

### Non-responsibilities

- Does not encode product policy.
- Does not own validation rules or lock logic semantics.
- Does not decide stage transitions.

Those responsibilities remain backend/runtime concerns.

---

## 6) Major UI Domains and Product Workflow Mapping

| UI Domain | Primary User Intent | Workflow Stages Supported |
|---|---|---|
| Dashboard | Understand system health and active work | continuity, QA, revision, export monitoring |
| Runs | Observe execution and inspect issues | planning, draft, continuity, QA, revision |
| Artifacts | Discover and inspect generated/managed artifacts | concept, spec, lock, draft, continuity, QA, revision |
| Editor | Modify structured artifact payloads with validation | spec, lock prep, revision |
| Compare/Diff | Evaluate changes and lineage before/after edits | lock governance, revision, QA |
| Context/Inspector | Quick metadata/context access without route switching | cross-stage operational support |
| QA/Repair Surfaces | Review warnings/errors and remediation context | QA, revision |
| Benchmarks (dashboard signal) | Track model/runtime quality trends | QA, revision, optimization feedback |

Notes:

- “Context,” “QA/repair,” and “benchmarks” are currently surfaced through dashboard/run/artifact experiences rather than dedicated standalone routes.
- The frontend can expose these concerns even when backend implementation depth differs by stage.

---

## 7) Expected User Flow Through the Frontend

A common operator flow:

1. Open **Dashboard** to assess continuity warnings, repair queue, and recent activity.
2. Move to **Runs** to inspect execution state and choose a checkpoint.
3. Open **Run Detail** to inspect timeline/graph/issues and jump to produced artifacts.
4. Use **Artifact Browser** to locate target artifacts via filters/search.
5. Open **Artifact Detail** to review metadata, rendered/raw payload, validation status, and lineage/history.
6. Enter **Editor** for controlled payload changes.
7. Run **validation**, then save (optionally as new revision) under lock-aware constraints.
8. Use **Compare** (or detail diff tab) to inspect revision deltas and provenance chain.
9. Return to **Runs/Dashboard** to monitor downstream impact and outstanding issues.
10. Continue until artifact/runs satisfy QA and are ready for export packaging.

---

## 8) Boundaries and Guardrails

To stay consistent with NovelWriter’s product-theory-first architecture:

- Frontend changes must not imply that UI is the source of lifecycle truth.
- Route/component convenience must not bypass spec lock, QA, continuity, or revision expectations.
- Any user action that appears to change pipeline state should map to explicit backend APIs and audit trails.

