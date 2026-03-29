# NovelWriter Frontend

The NovelWriter frontend is the **web control plane and Writing Studio** for a product-theory-first novel workflow.

It is the interface where users inspect project state, browse and compare documents, edit structured payloads (such as blueprint-related documents), run readiness checks, and manage version workflows.

> Canonical product lifecycle: **research → concept → blueprint → lock → draft → continuity → editorial review → revision → export**.

---

## What the Frontend Is For

The frontend exists to make workflow state and documents usable by humans:

- **Control plane:** monitor and navigate projects, execution status, node timelines, and issue surfaces.
- **Writing Studio:** inspect document metadata/payloads, open version tree/history, diff versions, and perform controlled edits.
- **Readiness check and editorial review surface:** run and review checks before saving/locking decisions.
- **Operational visibility layer:** expose continuity warnings, repair queue indicators, benchmark summaries, and recent production activity.

---

## What the Frontend Owns vs. Does Not Own

### Owns

- Route-level UX and navigation for dashboard/projects/documents/editor/compare/settings.
- UI state for layout behavior, inspector panel, toasts, and editor-local draft state.
- API request orchestration (querying, mutation calls, error handling, loading states).
- Human review flows: inspect, validate, edit, compare, lock/unlock interactions.

### Does **not** own

- Product truth, workflow theory, stage ordering, or policy definitions.
- Runtime orchestration logic and generation engine behavior.
- Backend business rules, schema authority, lock policy enforcement, or editorial review decision logic.
- The novel-generation workflow itself.

The frontend is a **consumer and operator interface** for backend/runtime capabilities—not the architectural source of truth.

---

## Relationship to Backend and Runtime

The frontend communicates with backend endpoints under `/api/*` and presents backend-derived state.

At a high level:

1. Backend/runtime executes workflow steps and maintains documents/checkpoints.
2. Frontend queries those resources (dashboard, projects, documents, history, version tree, diff, validation, provider config).
3. Frontend sends user actions (save, validate, lock, unlock, create project) back to backend.
4. Backend remains authoritative for state transitions and final outcomes.

---

## Primary Screens (Route Map)

- `/dashboard` — project-level operational summary and recent projects.
- `/runs` — project list with search/filtering.
- `/runs/:checkpointId` — per-project timeline, graph, issues, produced documents.
- `/artifacts` — searchable/filterable document browser with quick-open/edit actions.
- `/artifacts/:artifactId` — document detail tabs (overview, rendered/raw payload, validation, history, version tree, diff).
- `/editor/:artifactId` — document editor with structured/raw modes, local diff preview, validation, save/version workflow.
- `/compare/:artifactId/:otherRevision` — focused version comparison view.
- `/settings` — provider/system configuration visibility.

See [frontend architecture details](./ARCHITECTURE.md) for domain-level breakdown.

---

## How This Maps to the Product Workflow

The frontend sits across multiple lifecycle stages as an **inspection + control layer**:

- **Upstream visibility (research/concept/blueprint):** browse emerging documents and inspect provenance/metadata.
- **Blueprint and lock control:** edit and validate blueprint documents, then trigger lock/unlock actions through governed APIs.
- **Draft/continuity/editorial review oversight:** monitor project issues, continuity warnings, and repair signals from dashboard and project detail views.
- **Version and compare:** review history, version tree, and diff data to guide controlled revisions.
- **Export-adjacent operations:** surface status and document outputs that feed export packaging workflows.

This preserves NovelWriter’s product-theory-first rule: the UI operationalizes workflow documents rather than redefining the workflow.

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
