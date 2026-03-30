# AI Agent — Start Here (Mandatory)

> If you are an AI agent, this file is required reading before you inspect or change code.

NovelWriter is a **governed, document-first writing system**. The app shell, API, CLI, and runtime are implementation layers of a larger governed writing architecture that provides three modes: **Workflow** (guided progression), **Writing Studio** (full control), and **Quick Draft** (constrained auxiliary). **Planning Board** is a planning surface within that architecture, not a separate replacement worldview.

---

## Core Truth You Must Preserve

NovelWriter is a governed lifecycle:

**research → concept → greenlight → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

The writer is downstream. If you optimize convenience while weakening upstream governance, you are damaging the product.

---

## Classify the Task Before You Start

Do **not** default to a full reading sweep or full baseline validation for every task.

### 1) Scoped tasks
Examples: UI polish, isolated component/page edits, narrow docs changes, copy/label changes, small bug fixes with limited blast radius.

- Read the touched files, their immediate dependencies, and only the minimum governing docs needed for that surface.
- Read `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` if you change visible naming.
- Use targeted validation only.

### 2) Moderate feature tasks
Examples: page-level feature work, one-surface API or route changes, bounded cross-file frontend/backend work.

- Read the touched files plus the most relevant canon/product docs for the impacted surfaces.
- Run broader targeted validation across each impacted layer.
- Escalate to the architecture / cross-cutting bar if the scope expands into shared setup, CI, schemas, governance, or multiple core surfaces.

### 3) Architecture / cross-cutting tasks
Examples: product-model changes, governance/model/schema work, workflow/runtime architecture changes, shared infra/setup/CI/task-runner changes.

- Read these in order before making implementation proposals:
  1. `docs/architecture/README.md` — architecture canon overview (controlling authority)
  2. `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  3. `docs/architecture/02_GOVERNANCE_STATE_MODEL.md`
  4. `docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md`
  5. `docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
  6. `docs/architecture/05_WORKFLOW_MODES_SPEC.md`
  7. `docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
  8. `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
  9. `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` — canonical terminology policy (controls all visible naming)
  10. `README.md`
  11. `docs/product/PRODUCT_FOUNDATION.md`
  12. `docs/product/SYSTEM_WORKFLOW.md`
  13. `docs/mvp/MVP_GOLDEN_PATH.md`
  14. `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
  15. `docs/mvp/Development_Tracker_MVP.md`
  16. `docs/mvp/Development_Tracker_Perfect.md`
  17. `docs/project-instructions/Project Overview.md`
  18. `docs/project-instructions/Checklist and Status.md` — current implementation status (reflects built reality, not a pre-build to-do list)
  19. `docs/audits/repo_truth_audit.md` — definitive working / partial / missing classification

Only architecture / cross-cutting work requires this full canon sweep by default.

## Validation by Task Class

- **Scoped tasks:** run only the checks needed for the touched area. Docs/instruction-only changes may require no automated tests if you report that honestly.
- **Moderate feature tasks:** run targeted validation across each impacted layer.
- **Architecture / cross-cutting tasks:** run the full affected stack, and use the full repo validation set for shared setup, dependency, validation, schema, CI, or other broad/high-risk changes.
- **Final handoff for risky work:** report exactly what you ran. If the full suite was not run, say so clearly and explain why.

---

## Required Behaviors

### 1) Preserve governed, document-first interpretation
- Do not treat the repo as “primarily a web app.”
- Do not flatten the product into a chatbot workflow.
- Do not prioritize local polish over governance correctness.
- Do not treat root docs as optional commentary.

### 2) Preserve writer-downstream architecture
- Draft generation is not phase zero.
- Concepts are evaluated before commitment.
- Human greenlight is a meaningful control point in the current web flow.
- Blueprint readiness check and governing baseline are required before drafting.

### 3) Preserve reality separation
Always distinguish:
- **current reality**,
- **accepted direction / migration target**,
- **MVP**,
- **Perfect**,
- and **long-term vision**.

Do not report a planned feature as implemented.
Do not report an implemented but partial feature as complete without qualification.
Preserve the current MVP guided Workflow path as a protected compatibility path while the accepted direction broadens the product model.

### 4) Preserve document-first reasoning
Important decisions should surface as documents, records, states, manifests, or reports.
You should prefer:
- explicit packets,
- governing baselines (lock states),
- readiness check results,
- version history,
- version tree,
- diffs,
- and checkpointed project state

over hidden context assumptions.

### 5) Preserve governed control
The current repo already contains meaningful control-plane behavior.
When proposing changes, do not remove or bypass:
- concept greenlight,
- readiness check / governing baseline behavior,
- document version history,
- or Editorial Review / revision gates.

### 6) Follow the canonical terminology policy
Use the mappings defined in `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` for all visible naming. Key mappings include:
- "Novel Blueprint" not "Novel Spec" (user-facing)
- "Document" not "Artifact" (user-facing)
- "Editorial Review" not "QA" (user-facing)
- "Writing Studio" not "Workstation"
- "Version Tree" not "Lineage"
- "Story Controls" not "Runtime Controls"

Internal code identifiers (`novel_spec`, `artifact_id`, etc.) may remain where technically necessary.
Do not rename internal identifiers, schema fields, or compatibility literals unless the task explicitly requires a verified migration-safe change.

### 7) Keep work scoped and repo-grounded
- Inspect the repository and the controlling docs before making claims.
- Do not use prompt-cleanup or terminology tasks to rename internal implementation details unnecessarily.
- Do not turn a scoped task into a repo-wide rewrite.
- Do not overclaim completion when only one path, one surface, or one layer has been updated.

---

## Current Repo Reality You Must Not Misstate

The current repo includes:
- a backend Golden Path implementation,
- a guided web Workflow with Blueprint review/edit/lock, live progress, and export results surfaces,
- a two-phase concept-preparation and greenlight flow,
- a FastAPI control plane,
- a React Writing Studio frontend,
- document browser and editor surfaces,
- Blueprint readiness check and governing baseline behavior,
- version history, version tree, and compare flows,
- Editorial Review, benchmark, and analytics surfaces,
- Planning Board surfaces (partial),
- Story Controls integration.

It also still has meaningful gaps. Do not overclaim.
The visible gaps in the current repo include:
- richer style-control UX in the guided launch flow,
- and documentation drift in some onboarding files.

---

## Implementation Guidance

### Safe priorities
High-value work typically falls into one of these buckets:
1. docs truth-alignment,
2. Workflow / Writing Studio alignment,
3. document governance surfaces,
4. Editorial Review / revision integration,
5. upstream automation,
6. controlled AI execution improvements.

### Dangerous mistakes
Do not:
- bypass the greenlight gate because it feels slower,
- auto-draft from a Blueprint that has not passed readiness check,
- collapse document editing into freeform text blobs,
- replace explicit Editorial Review with vague model commentary,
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

Treat NovelWriter as a **governed, document-first writing system with durable documents, a gated Workflow, explicit Blueprint governance, continuity and Editorial Review enforcement, Writing Studio and Quick Draft modes, and an implementation surface that is real but still incomplete in polish and upstream automation.**
