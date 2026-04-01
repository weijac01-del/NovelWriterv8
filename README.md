# NovelWriter

**NovelWriter is a governed, document-first writing system for novel projects.**

It is not a one-shot prompt-to-prose tool. It is a project-scoped control plane where research, concept choice, Blueprint governance, planning, drafting, continuity, Editorial Review, revision, and export all stay tied to the same governed project lifecycle.

NovelWriter provides three real ways to work:

- **Workflow** — guided progression through the governed lifecycle
- **Writing Studio** — full document-graph control for the active project
- **Quick Draft** — a constrained auxiliary mode with stronger lock-first behavior

The writer is downstream of research, concept evaluation, and Blueprint governance.

---

## What ships today

### Project-first control plane

NovelWriter now opens **project-first**:

- `/` redirects to **Project Selection** (`/projects`)
- selecting a project establishes persistent **current project context**
- project work stays scoped to that selected project until the user switches context
- navigation is split into **global navigation** and **current-project navigation**

### Major project surfaces

The live project rail exposes six project-scoped surfaces:

| Surface | Route | Role |
|---|---|---|
| **Project Overview** | `/dashboard` | Current project status, blockers, next actions, and quick handoff |
| **Workflow History** | `/runs` | Guided workflow sessions, history, and run-level drill-down |
| **Documents** | `/artifacts` | Project document browser, detail views, editor, version history, and compare |
| **Writing Studio** | `/workstation` | Full project-governance workspace for document review, drafting, revision, and export work |
| **Planning Board** | `/planning`, `/runs/:runId/planning` | Structural planning, chapter order, and planning-focused editing |
| **Progress & Quality** | `/analytics` | Metrics, editorial signals, and project-level quality visibility |

**Export and readiness are live, but they are integrated capabilities rather than a seventh top-level rail item.**
They surface through Project Overview state, Workflow results, document readiness checks, governance readiness endpoints, and Writing Studio export/readiness controls.

### Governed lifecycle

The governed lifecycle remains:

**research → concept → greenlight → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

The guided **Workflow** is the current MVP compatibility path through that lifecycle.
**Writing Studio** is the full-control surface for working across the same governed project documents.
**Quick Draft** is the stronger lock-first path for writers who want a more constrained experience.

### Governance, modes, and document model

Current implemented product truth:

- governance, impact propagation, and reconcile behavior are live in the runtime and API layer
- mode is explicit, persisted, and behaviorally meaningful
- **Hybrid** is the default operational mode
- **Quick Draft** is operational as the constrained auxiliary mode
- **Heavy Outliner**, **Discovery**, and **Series** remain defined but deferred
- the **Novel Blueprint** is the governing shell for the project and participates in a child-document-aware document graph
- planning, drafting, continuity, Editorial Review, revision, and export all operate as continuous parts of the same project lifecycle

### Editorial, revision, and export posture

NovelWriter treats quality control as first-class product behavior:

- **Readiness Check** establishes the governing baseline before drafting
- **Editorial Review** is a blocking gate, not a suggestion layer
- **Revision** is a structured stage with traceable deltas
- **Export** produces a traceable package rather than a disconnected output dump

---

## What NovelWriter is not

NovelWriter is **not**:

- a generic fiction chatbot
- a frontend shell with product theory bolted on later
- a system where drafting starts before governing decisions exist
- an author-imitation engine
- a product where Workflow, Planning Board, Writing Studio, Documents, quality review, and export behave like separate adjacent apps

If you read this repo as “UI first, product model second,” you will make bad decisions.

---

## Layer separation

Keep these layers separate in docs, code reviews, and planning:

- **Architecture canon** — enduring product-model authority in `docs/architecture/`
- **Current reality** — what the repo implements now
- **MVP compatibility path** — the guided proof path used for current MVP evaluation
- **Perfect / north star** — the longer-term automation target
- **Historical context** — dated audits, migration notes, and retired planning snapshots

Do not collapse those into one status statement.

---

## Current reality vs. deferred work

### Settled current reality

NovelWriter currently provides:

- project-first entry and persistent current-project context
- real Workflow / Writing Studio / Quick Draft operating model
- guided concept selection and Blueprint governance before drafting
- Planning Board and Writing Studio continuity within the same project
- document browsing, editing, readiness, history, version tree, and compare flows
- governance-aware project state, editorial blockers, revision posture, and export readiness signals
- export packaging through the live control plane and export APIs

### Deferred or still-maturing areas

These are **not** architecture-migration debt. They are current product gaps or future enhancements:

- richer style-control UX for full parameter editing
- deeper upstream automation for trend collection and retrieval
- fuller corpus-driven style/research automation
- full operational rollout of Heavy Outliner, Discovery, and Series modes

---

## Start here

### Human contributors

1. `README.md`
2. `docs/architecture/README.md`
3. `docs/guides/START_HERE.md`
4. `docs/mvp/Development_Tracker_MVP.md`
5. `docs/product/PRODUCT_FOUNDATION.md`
6. `docs/product/SYSTEM_WORKFLOW.md`
7. `docs/guides/canonical_quickstart.md`

### AI contributors

1. `README.md`
2. `AGENTS.md`
3. `docs/guides/AI_AGENT_START_HERE.md`
4. `docs/architecture/README.md`
5. `docs/mvp/Development_Tracker_MVP.md`

### Historical context only

The following classes of docs are useful background, but they are **not** the current-truth layer:

- dated audits in `docs/audits/`
- historical project-instructions planning docs
- milestone-completion snapshots superseded by the active tracker

---

## Canonical documents

- **Architecture canon:** [`docs/architecture/README.md`](docs/architecture/README.md)
- **Current implementation truth hub:** [`docs/mvp/Development_Tracker_MVP.md`](docs/mvp/Development_Tracker_MVP.md)
- **Product thesis:** [`docs/product/PRODUCT_FOUNDATION.md`](docs/product/PRODUCT_FOUNDATION.md)
- **Governed lifecycle:** [`docs/product/SYSTEM_WORKFLOW.md`](docs/product/SYSTEM_WORKFLOW.md)
- **Human onboarding router:** [`docs/guides/START_HERE.md`](docs/guides/START_HERE.md)
- **AI onboarding router:** [`docs/guides/AI_AGENT_START_HERE.md`](docs/guides/AI_AGENT_START_HERE.md)
- **MVP compatibility path:** [`docs/mvp/MVP_GOLDEN_PATH.md`](docs/mvp/MVP_GOLDEN_PATH.md)
- **North-star tracker:** [`docs/mvp/Development_Tracker_Perfect.md`](docs/mvp/Development_Tracker_Perfect.md)
- **Audit baseline index:** [`docs/audits/AUDIT_BASELINE_INDEX.md`](docs/audits/AUDIT_BASELINE_INDEX.md)
- **Developer setup:** [`docs/guides/canonical_quickstart.md`](docs/guides/canonical_quickstart.md)

---

## Repository structure

```text
├── src/                 # Python backend and runtime/control-plane logic
├── frontend/            # React/TypeScript web control plane
├── tests/               # Backend test suite
├── workstreams/         # Workstream modules and tests
├── scripts/             # Run, dev, and test helpers
├── pipeline/            # Schemas, examples, exports, and pipeline assets
├── libraries/           # Genre bundles and style presets
├── Source Material/     # Research and source-material inputs
└── docs/                # Architecture canon, product docs, trackers, guides, audits
```

---

## Non-negotiable invariants

1. **Research and governing design precede drafting.**
2. **Concept choice is explicit and governed.**
3. **The Novel Blueprint governs downstream work.**
4. **Readiness and governing-baseline behavior remain real product controls.**
5. **Editorial Review and revision remain blocking systems.**
6. **Documents are durable, traceable, and versioned.**
7. **Mode is explicit, persisted, and behaviorally meaningful.**
8. **Workflow, Planning Board, Writing Studio, Documents, and export/readiness behavior all belong to the same governed project lifecycle.**
9. **Style is parameterized, not imitated.**
