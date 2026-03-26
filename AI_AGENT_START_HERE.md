# AI Agent — Start Here (Mandatory)

> If you are an AI agent, this file is required reading before you inspect or change code.

NovelWriter is **product-theory-first**. The app shell (frontend/backend/CLI) is implementation, not product definition.

---

## Core Truth You Must Preserve

NovelWriter is a pipeline system:

**research → concept → spec → lock → draft → continuity → QA → revision → export**

The writer is downstream. If you optimize UI/runtime convenience while weakening upstream research/spec intent, you are breaking product architecture.

---

## Strict Reading Order (Do Not Skip)

Read these in order before making implementation proposals:

1. `README.md`
2. `AI_AGENT_START_HERE.md` (this file)
3. `PRODUCT_FOUNDATION.md`
4. `SYSTEM_WORKFLOW.md`
5. `Project Instructions/Project Overview.md`
6. `Development_Tracker_MVP.md`
7. `Development_Tracker_Perfect.md`
8. `Project Instructions/Checklist and Status.md`

Only after this sequence may you inspect runtime/app code for implementation work.

---

## Required Behaviors

### 1) Preserve Product-Theory-First Interpretation
- Do not treat the repository as “primarily a web app.”
- Do not prioritize local app polish over pipeline correctness.
- Do not reframe docs as optional; docs are source-of-truth architecture.

### 2) Preserve Writer-Downstream Architecture
- Draft generation is not phase zero.
- Concept and spec stages determine drafting constraints.
- Spec lock is mandatory before draft generation.

### 3) Preserve Reality Separation
You must keep these distinct:
- **Current reality** (what exists now),
- **MVP** (near-term execution bar),
- **Perfect** (north-star target),
- **Long-term vision** (original architecture intent).

### 4) Protect Non-Negotiables
- No draft without locked spec.
- No removal/weakening of QA gates.
- No style imitation framing.
- No loss of traceability/provenance expectations.

---

## Failure Modes to Avoid

- Over-focusing on frontend/backend structure and underweighting pipeline stages.
- Proposing drafting improvements that bypass concept/spec stages.
- Treating planning documents as stale because implementation is partial.
- Claiming unbuilt capabilities are currently implemented.

---

## Decision Rule

If there is a conflict between “local implementation convenience” and “documented product architecture,” choose documented product architecture.


## MVP Canonical Layer (Required for Product Proposals)

Before proposing any product-flow change, read these files after the strict reading order above:

1. `MVP_GOLDEN_PATH.md`
2. `MVP_INPUT_OUTPUT_CONTRACT.md`
3. `MVP_ACCEPTANCE_CRITERIA.md`
4. `MVP_DEMO_SCRIPT.md`
5. `EXAMPLE_MVP_RUN.md`
6. `MVP_KNOWN_LIMITATIONS.md`

Treat these as the source-of-truth for **current MVP reality**. Do not substitute aspirational Perfect-state assumptions.
