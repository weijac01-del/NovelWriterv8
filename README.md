# NovelWriter

**NovelWriter is a governed, document-first writing system — not a single AI writing tool.**

It provides three ways to work:

- **Workflow** — guided progression through a governed sequence of writing stages
- **Writing Studio** — full document-graph control over the entire project
- **Quick Draft** — a constrained auxiliary mode with stronger lock-first behavior

All three modes are real, explicit, persisted, and behaviorally meaningful. The writer is downstream of research, concept evaluation, and governing design decisions.

---

## Official MVP Evaluation Layer

The official MVP interpretation and pass/fail layer lives here:

0. [`Development_Tracker_MVP.md`](docs/mvp/Development_Tracker_MVP.md) — operational implementation truth hub
1. [`MVP_GOLDEN_PATH.md`](docs/mvp/MVP_GOLDEN_PATH.md)
2. [`MVP_INPUT_OUTPUT_CONTRACT.md`](docs/mvp/MVP_INPUT_OUTPUT_CONTRACT.md)
3. [`MVP_ACCEPTANCE_CRITERIA.md`](docs/mvp/MVP_ACCEPTANCE_CRITERIA.md)
4. [`MVP_DEMO_SCRIPT.md`](docs/mvp/MVP_DEMO_SCRIPT.md)
5. [`EXAMPLE_MVP_RUN.md`](docs/mvp/EXAMPLE_MVP_RUN.md)
6. [`MVP_KNOWN_LIMITATIONS.md`](docs/mvp/MVP_KNOWN_LIMITATIONS.md)

---

## What NovelWriter Is

NovelWriter is a **governed, document-first writing system** that turns research and structured editorial decisions into novel-length outputs.

Strong novels are treated as the result of:
- commercially aware and craft-aware upstream thinking,
- explicit document generation and governance,
- a governing Novel Blueprint (a true governing shell with promoted child documents as first-class documents) that constrains downstream work,
- governed downstream drafting,
- continuity tracking,
- blocking Editorial Review,
- structured revision,
- and export with audit evidence.

Core implications:
- research is not decorative,
- concept choice is not casual,
- the Novel Blueprint is not optional,
- draft generation is not phase zero,
- and revision is a system stage, not an afterthought.

At the product-navigation level, the app is **project-first**:
- root entry starts at **Project Selection**,
- users explicitly choose a project to establish **current project context** (first-class, persistent, and truly project-scoped),
- and all project work surfaces are accessed through that selected context.

---

## What NovelWriter Is Not

NovelWriter is **not**:
- a generic chatbot for fiction,
- a one-shot prompt-to-prose tool,
- a frontend shell with AI bolted on,
- an author-imitation engine,
- or a system where drafting begins before governing requirements are established.

If you read this repo as "web app first, product model second," you will make bad decisions.

---

## Canonical Workflow (Plain Language)

In the governed Workflow progression:

1. **Research / inspiration gathering** identifies commercially relevant signals and constraints.
2. **Input collection + normalization** turns user and system inputs into structured packets.
3. **Concept generation + evaluation** produces multiple candidate concepts with explicit scoring.
4. **Human greenlight** selects the concept downstream work is allowed to use.
5. **Novel Blueprint creation** builds the governing design document for story, cast, world, style, and continuity.
6. **Readiness Check + governing baseline** enforces completeness and consistency; the Blueprint becomes the governing baseline for downstream work.
7. **Planning** turns the governing Blueprint into chapter and scene structure.
8. **Drafting** generates prose under governed constraints.
9. **Continuity + Editorial Review** checks facts, structure, and narrative quality.
10. **Revision** applies structured fixes guided by a Revision Plan.
11. **Export** produces publishable output plus trace documents.

**Workflow** provides this guided progression. **Writing Studio** provides full document-graph control where writers can work across all project documents without stage constraints. **Quick Draft** provides a constrained, lock-first fast path. All three are real operating modes with explicit mode policies, persisted mode state, and mode-aware surface behavior.

For lifecycle detail, read [`SYSTEM_WORKFLOW.md`](docs/product/SYSTEM_WORKFLOW.md).

---

## Layer Separation

Keep these layers separate in all documentation and decision-making:

- **Architecture canon:** enduring product-model truth defined in `docs/architecture/`.
- **Current reality:** what the repo actually implements now.
- **MVP bar:** the minimum end-to-end proof the system satisfies.
- **Perfect / north star:** the fuller target state (see `Development_Tracker_Perfect.md`).
- **Roadmap / future ambition:** deferred capabilities not yet built.

Do not collapse those into one status statement.

---

## Current Reality (System Snapshot)

NovelWriter implements the following as current, stable product truth:

**Project identity and navigation:**
- **project-first app entry** (root route redirects to Project Selection),
- **Project Selection** as a first-class product surface,
- persistent, truly project-scoped **current project context** (used across sessions and route reentry),
- two-level navigation: **global navigation** + **current-project navigation**,
- project-scoped continuous surfaces: **Project Overview, Workflow History, Documents, Writing Studio, Planning Board, Progress & Quality, Export/Readiness**.

**Core product surfaces:**
- a real backend Golden Path implementation with AI-powered drafting,
- a gated concept-selection flow with explicit greenlight,
- a guided web Workflow with Blueprint review/edit/lock, live progress (SSE), and export results surfaces,
- Writing Studio with project-generic chapter-factory runtime (bootstrap, draft, continuity review, QA, revision, approval),
- Planning Board with corkboard/binder/outliner views and chapter reordering,
- document browser, editor, Version History, Version Tree, diff, and lock surfaces,
- Readiness Check and governing baseline behavior for Blueprint documents,
- Story Controls for governing pre-draft inputs.

**Governance and architecture maturity:**
- governance / impact propagation / reconcile fully operational and enforced (7-dimensional governance state model),
- mode layer fully real, explicit, persisted, and behaviorally meaningful (Hybrid default, Quick Draft operational; Heavy Outliner, Discovery, Series deferred),
- document-boundary migration complete (Blueprint is a true governing shell; promoted child documents are real first-class documents),
- Editorial Review and revision pipelines operational as blocking gates,
- Workflow-to-project continuity fully complete (all surfaces operate as continuous surfaces of the same governed project lifecycle),
- export engine with EPUB + ZIP packaging and download from web UI.

**Infrastructure:**
- FastAPI control plane with 40+ endpoints,
- React frontend with mode-aware components,
- broad backend/frontend test coverage,
- working CLI with 17+ commands.

**Remaining partial or deferred areas** (not migration debt — these are future enhancements):
- richer style-control UX (Style Wizard for full parameter editing) is still partial,
- upstream automation layers (automated trend collection, dense vector retrieval) are future work,
- deeper corpus-driven style/research automation is future work.

---

## Agent Startup Model (Tiered Reading + Validation)

To keep startup fast for small tasks while preserving rigor for risky work, classify tasks first:

1. **Scoped** (small/local changes)
2. **Moderate** (bounded multi-file or cross-layer feature work)
3. **Architecture/Cross-cutting** (model/schema/governance/CI/setup/shared infra)

### Reading expectations
- **Scoped:** touched files + immediate dependencies + minimum governing docs for that surface.
- **Moderate:** impacted implementation + relevant canon/product docs for the changed surface.
- **Architecture/Cross-cutting:** broad canon reading is required (architecture docs + product foundation/workflow + status trackers).

### Validation expectations
- **Scoped:** targeted checks only (default).
- **Moderate:** broader impacted-layer checks.
- **Architecture/Cross-cutting or high-risk final handoff:** full affected-stack validation; full repo suite is expected for shared setup/CI/schema/task-runner changes.

Validation honesty is mandatory: always report exactly what was run and what was not run.

## Canonical Documents

- **Architecture canon:** [`docs/architecture/README.md`](docs/architecture/README.md) — controlling architecture layer
- **AI onboarding:** [`AI_AGENT_START_HERE.md`](docs/guides/AI_AGENT_START_HERE.md), [`AGENTS.md`](AGENTS.md)
- **Product thesis:** [`PRODUCT_FOUNDATION.md`](docs/product/PRODUCT_FOUNDATION.md)
- **Workflow lifecycle:** [`SYSTEM_WORKFLOW.md`](docs/product/SYSTEM_WORKFLOW.md)
- **Terminology policy:** [`08_CANONICAL_TERMINOLOGY_POLICY.md`](docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md)
- **Official MVP path:** [`MVP_GOLDEN_PATH.md`](docs/mvp/MVP_GOLDEN_PATH.md), [`MVP_ACCEPTANCE_CRITERIA.md`](docs/mvp/MVP_ACCEPTANCE_CRITERIA.md), [`MVP_DEMO_SCRIPT.md`](docs/mvp/MVP_DEMO_SCRIPT.md), [`MVP_KNOWN_LIMITATIONS.md`](docs/mvp/MVP_KNOWN_LIMITATIONS.md)
- **Current implementation truth hub:** [`Development_Tracker_MVP.md`](docs/mvp/Development_Tracker_MVP.md)
- **Longer-term vision tracker:** [`Development_Tracker_Perfect.md`](docs/mvp/Development_Tracker_Perfect.md)
- **Developer startup:** [`canonical_quickstart.md`](docs/guides/canonical_quickstart.md)

---

## Repository Structure

```
├── src/                 # Python backend source code
├── frontend/            # React/TypeScript frontend
├── tests/               # Backend test suite
├── fixtures/            # Test fixtures (golden samples, edge cases)
├── workstreams/         # Active workstream modules and tests
├── scripts/             # Dev, run, and test scripts
├── pipeline/            # Numbered pipeline stage directories (schemas, exports, etc.)
├── libraries/           # Genre bundles and style presets
├── Source Material/     # Research data, raw data, working batches
├── docs/                # All project documentation (see docs/README.md)
│   ├── architecture/    #   Controlling architecture canon
│   ├── product/         #   Core product vision and foundation
│   ├── mvp/             #   MVP tracking and execution plans
│   ├── guides/          #   Getting started and onboarding
│   ├── governance/      #   Governance policies
│   ├── workflows/       #   Workflow stage docs
│   ├── schemas/         #   Schema documentation
│   ├── qa/              #   Editorial Review checklists, rubrics, test cases
│   └── ...              #   (proposals, templates, indexes, etc.)
└── .github/             # CI/CD, PR templates, copilot instructions
```

---

## Non-Negotiable Invariants

1. **Research and governing design precede drafting.**
2. **Concept selection is a governed decision, not an implicit side effect.**
3. **The Novel Blueprint is the governing design document** — a true governing shell with promoted child documents as first-class documents.
4. **Governance controls drafting.** In Hybrid mode, the Blueprint serves as a document-level governing baseline. In Quick Draft, hard lock is strongest. In Writing Studio, full document-graph control is available with governance preserved.
5. **Mode is explicit, persisted, and behaviorally meaningful.** Each mode defines its own lock posture, document stack, planning rigor, stale handling, and readiness threshold.
6. **Style is parameterized, not imitated.**
7. **Continuity, Editorial Review, and revision are first-class blocking systems.**
8. **Documents are durable, traceable, and versioned.**
9. **All major surfaces operate as continuous surfaces of the same governed project lifecycle.**
