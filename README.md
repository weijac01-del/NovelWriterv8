# NovelWriter

**NovelWriter is a product-theory-first, variable-first, artifact-first novel production system, not a single AI writing tool.**

It is built around a canonical lifecycle:

**research → concept → greenlight → spec → validate → lock → plan → draft → continuity → QA → revision → export**

The writer is downstream of this lifecycle. It matters, but it is not the product by itself.

---

## Official Current MVP Layer

If you need the **single official way NovelWriter works today**, start with these files:

1. [`MVP_GOLDEN_PATH.md`](docs/mvp/MVP_GOLDEN_PATH.md)
2. [`MVP_INPUT_OUTPUT_CONTRACT.md`](docs/mvp/MVP_INPUT_OUTPUT_CONTRACT.md)
3. [`MVP_ACCEPTANCE_CRITERIA.md`](docs/mvp/MVP_ACCEPTANCE_CRITERIA.md)
4. [`MVP_DEMO_SCRIPT.md`](docs/mvp/MVP_DEMO_SCRIPT.md)
5. [`EXAMPLE_MVP_RUN.md`](docs/mvp/EXAMPLE_MVP_RUN.md)
6. [`MVP_KNOWN_LIMITATIONS.md`](docs/mvp/MVP_KNOWN_LIMITATIONS.md)

These files are the canonical interpretation layer for **demo, review, QA, and MVP pass/fail**.

---

## What NovelWriter Is

NovelWriter is a **controlled fiction-production pipeline** that turns research and structured editorial decisions into novel-length outputs.

Strong novels are treated as the result of:
- commercially aware and craft-aware upstream thinking,
- explicit artifact generation,
- locked control surfaces,
- governed downstream drafting,
- continuity tracking,
- blocking QA,
- structured revision,
- and export with audit evidence.

Core implications:
- research is not decorative,
- concept choice is not casual,
- the Novel Spec is not optional,
- draft generation is not phase zero,
- and revision is a system stage, not an afterthought.

---

## What NovelWriter Is Not

NovelWriter is **not**:
- a generic chatbot for fiction,
- a one-shot prompt-to-prose tool,
- a frontend shell with AI bolted on,
- an author-imitation engine,
- or a system where drafting begins before the governing requirements are stable.

If you read this repo as “web app first, product model second,” you will make bad decisions.

---

## Canonical Workflow (Plain Language)

1. **Research / inspiration gathering** identifies commercially relevant signals and constraints.
2. **Input collection + normalization** turns user and system inputs into structured packets.
3. **Concept generation + evaluation** produces multiple candidate concepts with explicit scoring.
4. **Human greenlight** selects the concept the downstream pipeline is allowed to use.
5. **Novel Spec creation** builds the full control surface for story, cast, world, style, and continuity.
6. **Validation + lock** enforces consistency and blocks drafting until the spec is locked.
7. **Planning** turns the locked spec into executable chapter and scene structure.
8. **Drafting** generates prose under locked constraints.
9. **Continuity + QA** checks facts, structure, and narrative quality.
10. **Revision** applies structured fixes.
11. **Export** produces publishable output plus trace artifacts.

For lifecycle detail, read [`SYSTEM_WORKFLOW.md`](docs/product/SYSTEM_WORKFLOW.md).

---

## Current Reality vs MVP vs Perfect

Keep these separate.

- **Current reality:** what the repo actually implements now.
- **MVP:** the minimum end-to-end proof bar the system must satisfy now.
- **Perfect / north star:** the fuller target state.
- **Long-term vision:** the broadest product ambition.

Do not collapse those into one status statement.

---

## Current Reality (Repo Snapshot)

Based on the current repo contents, NovelWriter now has:
- a real backend Golden Path implementation,
- a gated concept-selection flow,
- a FastAPI control plane,
- a React workstation frontend,
- artifact browser, editor, revision history, lineage, diff, and lock surfaces,
- validate-lock behavior for spec artifacts,
- QA and analytics endpoints,
- a working CLI,
- and broad backend/frontend test coverage.

It also still has important gaps and partial areas:
- the web Golden Path does **not yet** include an explicit spec review step before drafting,
- progress updates are not yet fully live-consumed in the frontend,
- export download behavior is still incomplete,
- planning visibility in the run wizard is limited,
- AI-powered drafting is not yet the standard MVP drafting path,
- and some top-level docs still lag behind implementation reality.

---

## Required Reading Order (Humans and AI)

Before proposing architecture changes or making implementation claims, read in this order:

1. `README.md`
2. `docs/guides/AI_AGENT_START_HERE.md`
3. `docs/product/PRODUCT_FOUNDATION.md`
4. `docs/product/SYSTEM_WORKFLOW.md`
5. `docs/mvp/MVP_GOLDEN_PATH.md`
6. `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
7. `docs/mvp/Development_Tracker_MVP.md`
8. `docs/mvp/Development_Tracker_Perfect.md`
9. `docs/project-instructions/Project Overview.md`
10. `docs/project-instructions/Checklist and Status.md`

The docs define the product model. The code is an implementation subset of that model.

---

## Canonical Documents

- **AI onboarding:** [`AI_AGENT_START_HERE.md`](docs/guides/AI_AGENT_START_HERE.md), [`AGENTS.md`](AGENTS.md)
- **Product thesis:** [`PRODUCT_FOUNDATION.md`](docs/product/PRODUCT_FOUNDATION.md)
- **Lifecycle reference:** [`SYSTEM_WORKFLOW.md`](docs/product/SYSTEM_WORKFLOW.md)
- **Official MVP path:** [`MVP_GOLDEN_PATH.md`](docs/mvp/MVP_GOLDEN_PATH.md), [`MVP_ACCEPTANCE_CRITERIA.md`](docs/mvp/MVP_ACCEPTANCE_CRITERIA.md), [`MVP_DEMO_SCRIPT.md`](docs/mvp/MVP_DEMO_SCRIPT.md), [`MVP_KNOWN_LIMITATIONS.md`](docs/mvp/MVP_KNOWN_LIMITATIONS.md)
- **Execution status:** [`Development_Tracker_MVP.md`](docs/mvp/Development_Tracker_MVP.md), [`Development_Tracker_Perfect.md`](docs/mvp/Development_Tracker_Perfect.md)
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
│   ├── product/         #   Core product vision and architecture
│   ├── mvp/             #   MVP tracking and execution plans
│   ├── guides/          #   Getting started and onboarding
│   ├── architecture/    #   Technical architecture specs
│   ├── governance/      #   Governance policies
│   ├── workflows/       #   Pipeline workflow docs
│   ├── schemas/         #   Schema documentation
│   ├── qa/              #   QA checklists, rubrics, test cases
│   └── ...              #   (proposals, templates, indexes, etc.)
├── archive/             # Legacy/recovery files (historical reference)
└── .github/             # CI/CD, PR templates, copilot instructions
```

---

## Non-Negotiable Invariants

1. **Research/specification precede drafting.**
2. **Concept selection is a governed decision, not an implicit side effect.**
3. **Novel Spec is the control surface.**
4. **No drafting without validated, locked spec.**
5. **Style is parameterized, not imitated.**
6. **Continuity, QA, and revision are first-class.**
7. **Artifacts are durable, traceable, and versioned.**
