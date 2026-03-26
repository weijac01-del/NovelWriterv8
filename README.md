# NovelWriter

**NovelWriter is a product-theory-first novel production system, not a single AI writing tool.**

It is built around a canonical pipeline:

**research → concept → spec → lock → draft → continuity → QA → revision → export**

The AI writer is downstream of this pipeline. It is important, but it is not the product by itself.

---

## MVP Golden Path (Official, Current Reality)

If you need the **single official way NovelWriter works today**, start here:

1. [`MVP_GOLDEN_PATH.md`](MVP_GOLDEN_PATH.md)
2. [`MVP_INPUT_OUTPUT_CONTRACT.md`](MVP_INPUT_OUTPUT_CONTRACT.md)
3. [`MVP_ACCEPTANCE_CRITERIA.md`](MVP_ACCEPTANCE_CRITERIA.md)
4. [`MVP_DEMO_SCRIPT.md`](MVP_DEMO_SCRIPT.md)
5. [`EXAMPLE_MVP_RUN.md`](EXAMPLE_MVP_RUN.md)
6. [`MVP_KNOWN_LIMITATIONS.md`](MVP_KNOWN_LIMITATIONS.md)

These files are the canonical MVP layer for demo, review, QA, and implementation alignment.

---

## What NovelWriter Is

NovelWriter is a **variable-first, artifact-first system** that turns research and structured decisions into novel-length manuscripts.

Core idea: strong novels come from a controlled process, not from one-shot prompting.

NovelWriter therefore emphasizes:
- market and inspiration research,
- concept generation and scoring,
- comprehensive **Novel Spec** creation,
- mandatory **spec validation and lock** before prose generation,
- chapter-level continuity and QA,
- structured revision before export.

---

## What NovelWriter Is Not

NovelWriter is **not**:
- just a chat interface that writes chapters from ad-hoc prompts,
- a frontend-only product with “AI writing” bolted on,
- an author-imitation engine,
- a system where drafting starts before requirements are stable.

If you treat this repo as “web app first, product model second,” you will make incorrect decisions.

---

## Canonical Workflow (Plain Language)

1. **Research / inspiration gathering** identifies commercially relevant signals and constraints.
2. **Input collection + normalization** converts user and corpus inputs into traceable packets.
3. **Concept generation + evaluation** creates and scores candidate novel concepts.
4. **Novel Spec creation** builds the full control surface (market, story, characters, style, continuity rules).
5. **Validation and lock** enforces consistency and freezes the spec.
6. **Planning + drafting** generates chapters within locked constraints.
7. **Continuity + QA** checks facts, structure, and style compliance.
8. **Repair / revision** runs structured corrective passes.
9. **Export** produces publish-ready output plus audit artifacts.

For stage-by-stage details, read [`SYSTEM_WORKFLOW.md`](SYSTEM_WORKFLOW.md).

---

## Product Reality vs. Product Vision

Keep these four frames separate:

- **Long-term product vision:** full end-to-end automated system design (see `Project Instructions/Project Overview.md`).
- **Current product reality:** what is implemented right now in docs/runtime/tooling.
- **MVP target:** minimum end-to-end proof bar (see `Development_Tracker_MVP.md`).
- **Perfect / north-star target:** fully realized destination (see `Development_Tracker_Perfect.md`).

Do **not** collapse these into one list.

---

## Required Reading Order (Humans and AI)

Before proposing architecture changes or editing runtime code, read in this exact order:

1. `README.md` (this file)
2. `AI_AGENT_START_HERE.md`
3. `PRODUCT_FOUNDATION.md`
4. `SYSTEM_WORKFLOW.md`
5. `Project Instructions/Project Overview.md`
6. `Development_Tracker_MVP.md`
7. `Development_Tracker_Perfect.md`
8. `Project Instructions/Checklist and Status.md`

The documentation layer defines the product. Code is an implementation subset.

---

## Canonical Documents

- **AI onboarding rules:** [`AI_AGENT_START_HERE.md`](AI_AGENT_START_HERE.md), [`AGENTS.md`](AGENTS.md)
- **Product thesis:** [`PRODUCT_FOUNDATION.md`](PRODUCT_FOUNDATION.md)
- **Lifecycle reference:** [`SYSTEM_WORKFLOW.md`](SYSTEM_WORKFLOW.md)
- **Canonical MVP path:** [`MVP_GOLDEN_PATH.md`](MVP_GOLDEN_PATH.md), [`MVP_ACCEPTANCE_CRITERIA.md`](MVP_ACCEPTANCE_CRITERIA.md), [`MVP_DEMO_SCRIPT.md`](MVP_DEMO_SCRIPT.md)
- **Original vision source:** [`Project Instructions/Project Overview.md`](Project%20Instructions/Project%20Overview.md)
- **Execution status:** [`Development_Tracker_MVP.md`](Development_Tracker_MVP.md), [`Development_Tracker_Perfect.md`](Development_Tracker_Perfect.md)

---

## Non-Negotiable Invariants

1. **Research/specification precede drafting.**
2. **Novel Spec is the control surface.**
3. **No drafting without validated, locked spec.**
4. **Style is parameterized, not imitated.**
5. **Continuity, QA, and revision are first-class.**
6. **Artifacts are traceable and versioned.**
