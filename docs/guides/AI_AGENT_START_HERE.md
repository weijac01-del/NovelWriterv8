# AI Agent — Start Here (Mandatory)

> If you are an AI agent, this file is required reading before you inspect or change code.

NovelWriter is **product-theory-first**. The app shell, API, CLI, and runtime are implementation layers of a larger controlled-fiction pipeline.

---

## Core Truth You Must Preserve

NovelWriter is a governed lifecycle:

**research → concept → greenlight → spec → validate → lock → plan → draft → continuity → QA → revision → export**

The writer is downstream. If you optimize convenience while weakening upstream control, you are damaging the product.

---

## Strict Reading Order (Do Not Skip)

Read these in order before making implementation proposals:

1. `README.md`
2. `docs/guides/AI_AGENT_START_HERE.md` (this file)
3. `docs/product/PRODUCT_FOUNDATION.md`
4. `docs/product/SYSTEM_WORKFLOW.md`
5. `docs/mvp/MVP_GOLDEN_PATH.md`
6. `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
7. `docs/mvp/Development_Tracker_MVP.md`
8. `docs/mvp/Development_Tracker_Perfect.md`
9. `docs/project-instructions/Project Overview.md`
10. `docs/project-instructions/Checklist and Status.md` — current implementation status (reflects built reality, not a pre-build to-do list)
11. `docs/audits/repo_truth_audit.md` — definitive working / partial / missing classification

Only after this sequence may you make implementation claims about frontend, backend, runtime, or CLI work.

---

## Required Behaviors

### 1) Preserve product-theory-first interpretation
- Do not treat the repo as “primarily a web app.”
- Do not flatten the product into a chatbot workflow.
- Do not prioritize local polish over pipeline correctness.
- Do not treat root docs as optional commentary.

### 2) Preserve writer-downstream architecture
- Draft generation is not phase zero.
- Concepts are evaluated before commitment.
- Human greenlight is a meaningful control point in the current web flow.
- Spec validation and lock are mandatory before drafting.

### 3) Preserve reality separation
Always distinguish:
- **current reality**,
- **MVP**,
- **Perfect**,
- and **long-term vision**.

Do not report a planned feature as implemented.
Do not report an implemented but partial feature as complete without qualification.

### 4) Preserve artifact-first reasoning
Important decisions should surface as artifacts, records, states, manifests, or reports.
You should prefer:
- explicit packets,
- lock states,
- validation results,
- revision history,
- lineage,
- diffs,
- and checkpointed run state

over hidden context assumptions.

### 5) Preserve governed pipeline control
The current repo already contains meaningful control-plane behavior.
When proposing changes, do not remove or bypass:
- concept greenlight,
- validate-lock behavior,
- artifact revision/history,
- or QA/revision gates.

---

## Current Repo Reality You Must Not Misstate

The current repo includes:
- a backend Golden Path implementation,
- a two-phase concept-preparation and greenlight flow,
- a FastAPI control plane,
- a React workstation frontend,
- artifact browser and editor surfaces,
- artifact validate-lock behavior,
- revision history, lineage, and compare flows,
- QA, benchmark, and analytics surfaces.

It also still has meaningful gaps. Do not overclaim.
The visible gaps in the current repo include:
- no full spec review/edit checkpoint embedded in the Golden Path wizard before downstream execution,
- incomplete live progress UX,
- incomplete export-download UX,
- limited planning visibility in the run flow,
- AI drafting not yet the standard default Golden Path drafting mode,
- and documentation drift in some onboarding files.

---

## Implementation Guidance

### Safe priorities
High-value work typically falls into one of these buckets:
1. docs truth-alignment,
2. pipeline/workstation alignment,
3. artifact governance surfaces,
4. evaluation/repair integration,
5. upstream automation,
6. controlled AI execution improvements.

### Dangerous mistakes
Do not:
- bypass the greenlight gate because it feels slower,
- auto-draft from an unlocked spec,
- collapse artifact editing into freeform text blobs,
- replace explicit QA with vague model commentary,
- or describe template-backed behavior as deeply AI-native if it is not.

---

## How to Describe Status Correctly

Use language like:
- **implemented**,
- **implemented with caveats**,
- **partial**,
- **planned**,
- **not started**.

That is the standard expected in this repo.

---

## One-Sentence Working Model

Treat NovelWriter as a **controlled fiction-generation operating system with durable artifacts, a gated Golden Path, explicit lock discipline, continuity and QA enforcement, and an implementation surface that is real but still incomplete in polish and upstream automation.**
