# NovelWriter Frontend

The NovelWriter frontend is the **web control plane and editorial workstation** for a product-theory-first novel pipeline.

It is the interface where users inspect run state, browse and compare artifacts, edit structured payloads (such as spec-related artifacts), run validation checks, and manage revision workflows.

> Canonical product lifecycle: **research → concept → spec → lock → draft → continuity → QA → revision → export**.

---

## What the Frontend Is For

The frontend exists to make pipeline state and artifacts usable by humans:

- **Control plane:** monitor and navigate pipeline runs, execution status, node timelines, and issue surfaces.
- **Artifact workstation:** inspect artifact metadata/payloads, open lineage/history, diff revisions, and perform controlled edits.
- **Validation and QA surface:** run and review validation checks before saving/locking decisions.
- **Operational visibility layer:** expose continuity warnings, repair queue indicators, benchmark summaries, and recent production activity.

---

## What the Frontend Owns vs. Does Not Own

### Owns

- Route-level UX and navigation for dashboard/runs/artifacts/editor/compare/settings.
- UI state for layout behavior, inspector panel, toasts, and editor-local draft state.
- API request orchestration (querying, mutation calls, error handling, loading states).
- Human review flows: inspect, validate, edit, compare, lock/unlock interactions.

### Does **not** own

- Product truth, pipeline theory, stage ordering, or policy definitions.
- Runtime orchestration logic and generation engine behavior.
- Backend business rules, schema authority, lock policy enforcement, or QA decision logic.
- The novel-generation pipeline itself.

The frontend is a **consumer and operator interface** for backend/runtime capabilities—not the architectural source of truth.

---

## Relationship to Backend and Runtime

The frontend communicates with backend endpoints under `/api/*` and presents backend-derived state.

At a high level:

1. Backend/runtime executes pipeline steps and maintains artifacts/checkpoints.
2. Frontend queries those resources (dashboard, runs, artifacts, history, lineage, diff, validation, provider config).
3. Frontend sends user actions (save, validate, lock, unlock, create run) back to backend.
4. Backend remains authoritative for state transitions and final outcomes.

---

## Primary Screens (Route Map)

- `/dashboard` — project-level operational summary and recent runs.
- `/runs` — run list with search/filtering.
- `/runs/:checkpointId` — per-run timeline, graph, issues, produced artifacts.
- `/artifacts` — searchable/filterable artifact browser with quick-open/edit actions.
- `/artifacts/:artifactId` — artifact detail tabs (overview, rendered/raw payload, validation, history, lineage, diff).
- `/editor/:artifactId` — artifact editor with structured/raw modes, local diff preview, validation, save/revision workflow.
- `/compare/:artifactId/:otherRevision` — focused revision comparison view.
- `/settings` — provider/system configuration visibility.

See [frontend architecture details](./ARCHITECTURE.md) for domain-level breakdown.

---

## How This Maps to the Product Workflow

The frontend sits across multiple lifecycle stages as an **inspection + control layer**:

- **Upstream visibility (research/concept/spec):** browse emerging artifacts and inspect provenance/metadata.
- **Spec and lock control:** edit and validate spec-like artifacts, then trigger lock/unlock actions through governed APIs.
- **Draft/continuity/QA oversight:** monitor run issues, continuity warnings, and repair signals from dashboard and run detail views.
- **Revision and compare:** review history, lineage, and diff data to guide controlled revisions.
- **Export-adjacent operations:** surface status and artifact outputs that feed export packaging workflows.

This preserves NovelWriter’s product-theory-first rule: the UI operationalizes pipeline artifacts rather than redefining the pipeline.

---

## Local Development

From repository root:

```bash
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
```

Run services:

```bash
# backend
make backend

# frontend
make frontend

# both
make dev
```

Equivalent scripts:

```bash
./scripts/run/backend.sh
./scripts/run/frontend.sh
./scripts/dev/up.sh
```

Default frontend dev URL is typically `http://localhost:5173` (Vite default), with API calls proxied/served by the backend environment.

---

## Documentation Entry Points

- **Frontend architecture details:** [`frontend/ARCHITECTURE.md`](./ARCHITECTURE.md)
- **Repository product foundation:** [`../PRODUCT_FOUNDATION.md`](../PRODUCT_FOUNDATION.md)
- **Canonical lifecycle:** [`../SYSTEM_WORKFLOW.md`](../SYSTEM_WORKFLOW.md)
- **AI onboarding and guardrails:** [`../AI_AGENT_START_HERE.md`](../AI_AGENT_START_HERE.md)
