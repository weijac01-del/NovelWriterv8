# NovelWriter Frontend

The frontend is the **web control plane** for NovelWriter’s governed, document-first writing system.
It is downstream of the product model; it does not define the product model.

---

## What the frontend is for

The frontend gives writers and contributors access to the live project lifecycle:

- establish or switch **current project context**
- launch or revisit guided **Workflow** sessions
- browse, inspect, edit, compare, and version **Documents**
- work in **Writing Studio** across the active project document graph
- use **Planning Board** for structural editing
- inspect **Progress & Quality** signals
- run readiness, review, revision, and export actions exposed by the backend control plane

---

## Product model the frontend must preserve

- **Project-first entry:** `/` redirects to `/projects`
- **Current-project continuity:** project-facing routes reopen against explicit selected project context
- **Two-level navigation:** global navigation + current-project navigation
- **Visible project surfaces:** Project Overview, Workflow History, Documents, Writing Studio, Planning Board, Progress & Quality
- **Integrated export/readiness:** export and readiness are exposed through project state, Workflow results, document readiness, governance readiness, and Writing Studio controls rather than a separate top-level page
- **Governed lifecycle:** research → concept → Blueprint → readiness → governing baseline → plan → draft → continuity → Editorial Review → revision → export

---

## Primary routes

| Route | Visible surface | Role |
|---|---|---|
| `/projects` | Project Selection | Choose or switch current project context |
| `/new-run` | Workflow launch | Start a new guided workflow/project run |
| `/dashboard` | Project Overview | Project state, blockers, next actions, handoff |
| `/runs` | Workflow History | Guided workflow history for the current project |
| `/runs/:checkpointId` | Workflow detail | Run-level timeline, artifacts, issues, and outputs |
| `/artifacts` | Documents | Project document browser |
| `/artifacts/:artifactId` | Document detail | Readiness, history, version tree, raw/writer views |
| `/editor/:artifactId` | Document editor | Structured/raw editing and save/version flow |
| `/compare/:artifactId/:otherRevision` | Compare Versions | Version diff view |
| `/workstation` | Writing Studio | Full-control workspace for project documents, planning, revision, and export work |
| `/planning` | Planning Board | Planning-board entry for the active project |
| `/runs/:runId/planning` | Planning Board | Run-scoped planning-board workspace |
| `/analytics` | Progress & Quality | Metrics, trends, and quality visibility |
| `/settings` | Settings | Writing-engine and environment configuration |

`/workstation`, `/planning`, and `/analytics` are internal route names; visible product language should use **Writing Studio**, **Planning Board**, and **Progress & Quality**.

---

## What the frontend owns vs. does not own

### Owns

- route-level UX and navigation
- project-context persistence in the UI shell
- query/mutation orchestration and loading/error states
- writer-facing interaction patterns for browse/edit/compare/review flows

### Does not own

- architecture canon
- lifecycle meaning
- governance semantics
- schema authority
- final lock/reconcile/readiness decisions
- export or Editorial Review policy logic

The backend/runtime remains authoritative for state transitions and outcomes.

---

## Documentation entry points

- **Top-level product story:** [`../README.md`](../README.md)
- **Architecture canon:** [`../docs/architecture/README.md`](../docs/architecture/README.md)
- **Current implementation truth:** [`../docs/CURRENT_STATE.md`](../docs/CURRENT_STATE.md)
- **Open issue ledger:** [`../docs/ACTIVE_ISSUES.md`](../docs/ACTIVE_ISSUES.md)
- **Contributor protocol:** [`../AGENTS.md`](../AGENTS.md)
