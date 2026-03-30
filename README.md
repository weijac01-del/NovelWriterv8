# NovelWriter

**NovelWriter is a governed, document-first writing system — not a single AI writing tool.**

It provides three ways to work:

- **Workflow** — guided progression through a governed sequence of writing stages
- **Writing Studio** — full document-graph control over the entire project
- **Quick Draft** — a constrained auxiliary mode with stronger lock-first behavior

The writer is downstream of research, concept evaluation, and governing design decisions. The writer matters, but it is not the product by itself.

> **Migration note:** The accepted product direction is the Workflow / Writing Studio / Quick Draft model described above. The current repo still operates primarily through the MVP guided workflow. Use migration-safe wording: describe the accepted direction alongside current reality.

---

## Official Current MVP Layer

If you need the **single official way NovelWriter works today**, start with these files:

1. [`MVP_GOLDEN_PATH.md`](docs/mvp/MVP_GOLDEN_PATH.md)
2. [`MVP_INPUT_OUTPUT_CONTRACT.md`](docs/mvp/MVP_INPUT_OUTPUT_CONTRACT.md)
3. [`MVP_ACCEPTANCE_CRITERIA.md`](docs/mvp/MVP_ACCEPTANCE_CRITERIA.md)
4. [`MVP_DEMO_SCRIPT.md`](docs/mvp/MVP_DEMO_SCRIPT.md)
5. [`EXAMPLE_MVP_RUN.md`](docs/mvp/EXAMPLE_MVP_RUN.md)
6. [`MVP_KNOWN_LIMITATIONS.md`](docs/mvp/MVP_KNOWN_LIMITATIONS.md)

These files are the canonical interpretation layer for **demo, review, Editorial Review, and MVP pass/fail**.

---

## What NovelWriter Is

NovelWriter is a **governed, document-first writing system** that turns research and structured editorial decisions into novel-length outputs.

Strong novels are treated as the result of:
- commercially aware and craft-aware upstream thinking,
- explicit document generation and governance,
- a governing Novel Blueprint that constrains downstream work,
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

In the governed Workflow progression (and current MVP guided path):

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

In the accepted canon, **Workflow** provides this guided progression. **Writing Studio** provides full document-graph control where writers can work across all project documents without stage constraints. **Quick Draft** provides a constrained, lock-first fast path.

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
- a guided web Workflow with Blueprint review/edit/lock, live progress, and export results surfaces,
- a FastAPI control plane,
- a React Writing Studio frontend,
- document browser, editor, Version History, Version Tree, diff, and lock surfaces,
- Readiness Check and lock behavior for Blueprint documents,
- Planning Board surfaces for chapter and scene planning,
- Story Controls for governing pre-draft inputs,
- Editorial Review and Progress & Quality endpoints,
- a working CLI,
- and broad backend/frontend test coverage.

It also still has important gaps and partial areas:
- planning visibility in the Workflow wizard is still limited to summary/reentry surfaces rather than a full pre-draft planning review step,
- AI-powered drafting is not yet the standard MVP drafting path,
- mode-aware behavior (Hybrid default, Quick Draft) is not yet fully implemented,
- and some top-level docs are still being aligned to the accepted architecture canon.

---

## Startup Decision Rule (Humans and AI)

Classify the task before you decide how much to read or validate:

- **Scoped task:** read the touched files, their immediate dependencies, and only the minimum governing docs needed for that surface. Use targeted validation only.
- **Moderate feature task:** read the touched files plus the most relevant canon/product docs for the impacted surfaces. Run broader targeted validation across the affected layers.
- **Architecture / cross-cutting task:** read the broader canon/product stack and use the heavier validation bar. This includes product-model, governance, schema, workflow/runtime architecture, shared infra/setup/CI/task-runner changes, or other broad/high-risk work.

For architecture / cross-cutting work, read in this order:

1. `README.md`
2. `docs/guides/AI_AGENT_START_HERE.md`
3. `docs/architecture/README.md` — architecture canon index
4. `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
5. `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
6. `docs/product/PRODUCT_FOUNDATION.md`
7. `docs/product/SYSTEM_WORKFLOW.md`
8. `docs/mvp/MVP_GOLDEN_PATH.md`
9. `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
10. `docs/mvp/Development_Tracker_MVP.md`
11. `docs/mvp/Development_Tracker_Perfect.md`
12. `docs/project-instructions/Project Overview.md`
13. `docs/project-instructions/Checklist and Status.md`

The architecture canon defines the accepted product model. The product docs describe the foundation and workflow. The code is an implementation subset, currently mid-migration toward the canon.

---

## Canonical Documents

- **Architecture canon:** [`docs/architecture/README.md`](docs/architecture/README.md) — controlling architecture layer
- **AI onboarding:** [`AI_AGENT_START_HERE.md`](docs/guides/AI_AGENT_START_HERE.md), [`AGENTS.md`](AGENTS.md)
- **Product thesis:** [`PRODUCT_FOUNDATION.md`](docs/product/PRODUCT_FOUNDATION.md)
- **Workflow lifecycle:** [`SYSTEM_WORKFLOW.md`](docs/product/SYSTEM_WORKFLOW.md)
- **Terminology policy:** [`08_CANONICAL_TERMINOLOGY_POLICY.md`](docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md)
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
3. **The Novel Blueprint is the governing design document.**
4. **Governance controls drafting.** In the default mode, the Blueprint serves as a document-level governing baseline. In Quick Draft, hard lock is strongest. In Writing Studio, full document-graph control is available with governance preserved.
5. **Style is parameterized, not imitated.**
6. **Continuity, Editorial Review, and revision are first-class.**
7. **Documents are durable, traceable, and versioned.**
