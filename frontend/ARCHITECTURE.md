# Frontend Architecture — NovelWriter

This document describes how the React frontend is organized as a control plane for the NovelWriter workflow.

> **Terminology policy:** Writer-facing visible labels use canonical product terms
> ("document," "workflow," "blueprint," "version," "version tree"). Internal code
> identifiers — component names, type names, route paths, API endpoints — retain
> their technical names (e.g., `ArtifactDetailPage`, `/runs`, `RevisionTimeline`).
> This document uses writer-facing terms in descriptive text and preserves code names
> where they reference implementation.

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
   - Quick navigation into projects/documents/settings.

2. **Projects domain**
   - Project list and filtering.
   - Project detail: checkpoint status, timeline, graph nodes/edges, issues, produced documents.

3. **Documents domain**
   - Document browser with search/filter/sort and quick metadata inspection.
   - Document detail tabs: overview, rendered/raw payload, validation, version history, version tree, diff compare.

4. **Editor domain**
   - Structured and raw editing modes.
   - Local dirty tracking + save state + validation surface.
   - Save-as-version controls and lock-aware behavior.
   - Local diff preview before persistence.

5. **Compare / Diff domain**
   - Side-by-side metadata context with raw diff display.
   - Version navigation from document history and direct compare route.

6. **Settings domain**
   - Provider configuration visibility from backend.

---

## 3) Shared UI Composition

The UI uses shared components for consistent cross-domain behavior:

- **Presentation primitives:** `Card`, `Badge`, `MetadataRow`.
- **Data interaction primitives:** `DataTable`, `FilterBar`, `Tabs`.
- **Feedback primitives:** `LoadingSpinner`, `EmptyState`, `ValidationCallout`, `ConfirmDialog`, `SaveStateIndicator`.
- **Version intelligence primitives:** `RevisionTimeline`, `DiffPanel`.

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
   - Tracks current document snapshot, edited payload, dirty state, save/validation state, and lock status.

This separation prevents backend data concerns from mixing with UI ergonomics and editor-local interactions.

---

## 5) API Client Layer

A centralized API client module wraps `fetch` and exposes typed request functions.

### Responsibilities

- Attach standard request headers.
- Decode JSON payloads.
- Normalize error handling through a typed `ApiError`.
- Provide domain methods (health, dashboard, projects, documents, search, providers, benchmarks, export center, examples).

### Non-responsibilities

- Does not encode product policy.
- Does not own validation rules or lock logic semantics.
- Does not decide stage transitions.

Those responsibilities remain backend/runtime concerns.

---

## 6) Major UI Domains and Product Workflow Mapping

| UI Domain | Primary User Intent | Workflow Stages Supported |
|---|---|---|
| Dashboard | Understand system health and active work | continuity, editorial review, revision, export monitoring |
| Projects | Observe execution and inspect issues | planning, draft, continuity, editorial review, revision |
| Documents | Discover and inspect generated/managed documents | concept, blueprint, lock, draft, continuity, editorial review, revision |
| Editor | Modify structured document payloads with validation | blueprint, lock prep, revision |
| Compare/Diff | Evaluate changes and version tree before/after edits | lock governance, revision, editorial review |
| Context/Inspector | Quick metadata/context access without route switching | cross-stage operational support |
| Editorial Review/Repair Surfaces | Review warnings/errors and remediation context | editorial review, revision |
| Benchmarks (dashboard signal) | Track model/runtime quality trends | editorial review, revision, optimization feedback |

Notes:

- “Context,” “editorial review/repair,” and “benchmarks” are currently surfaced through dashboard/project/document experiences rather than dedicated standalone routes.
- The frontend can expose these concerns even when backend implementation depth differs by stage.

---

## 7) Expected User Flow Through the Frontend

A common operator flow:

1. Open **Dashboard** to assess continuity warnings, repair queue, and recent activity.
2. Move to **Projects** to inspect execution state and choose a checkpoint.
3. Open **Project Detail** to inspect timeline/graph/issues and jump to produced documents.
4. Use **Document Browser** to locate target documents via filters/search.
5. Open **Document Detail** to review metadata, rendered/raw payload, validation status, and version tree/history.
6. Enter **Editor** for controlled payload changes.
7. Run **validation**, then save (optionally as new version) under lock-aware constraints.
8. Use **Compare** (or detail diff tab) to inspect version deltas and provenance chain.
9. Return to **Projects/Dashboard** to monitor downstream impact and outstanding issues.
10. Continue until documents/projects satisfy editorial review and are ready for export packaging.

---

## 8) Boundaries and Guardrails

To stay consistent with NovelWriter’s product-theory-first architecture:

- Frontend changes must not imply that UI is the source of lifecycle truth.
- Route/component convenience must not bypass spec lock, editorial review, continuity, or revision expectations.
- Any user action that appears to change workflow state should map to explicit backend APIs and audit trails.

