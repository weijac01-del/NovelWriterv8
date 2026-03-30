# AI Agent — Start Here (Mandatory)

> If you are an AI agent, this file is required reading before you inspect or change code.

NovelWriter is a **governed, document-first writing system**. The app shell, API, CLI, and runtime are implementation layers of a larger governed writing architecture that provides three modes: **Workflow** (guided progression), **Writing Studio** (full control), and **Quick Draft** (constrained auxiliary). **Planning Board** is a planning surface within that architecture, not a separate replacement worldview.

---

## Core Truth You Must Preserve

NovelWriter is a governed lifecycle:

**research → concept → greenlight → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

The writer is downstream. If you optimize convenience while weakening upstream governance, you are damaging the product.

---

## Strict Reading Order (Do Not Skip)

Read these in order before making implementation proposals:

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
11. `docs/guides/AI_AGENT_START_HERE.md` (this file)
12. `docs/product/PRODUCT_FOUNDATION.md`
13. `docs/product/SYSTEM_WORKFLOW.md`
14. `docs/mvp/MVP_GOLDEN_PATH.md`
15. `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
16. `docs/mvp/Development_Tracker_MVP.md`
17. `docs/mvp/Development_Tracker_Perfect.md`
18. `docs/project-instructions/Project Overview.md`
19. `docs/project-instructions/Checklist and Status.md` — current implementation status (reflects built reality, not a pre-build to-do list)
20. `docs/audits/repo_truth_audit.md` — definitive working / partial / missing classification

Only after this sequence may you make implementation claims about frontend, backend, runtime, or CLI work.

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
- AI drafting not yet the standard default Golden Path drafting mode,
- richer style-control UX still limited to genre presets,
- upstream automation (trend harvesting, ingestion, retrieval) not implemented,
- and some documentation may still drift from implementation over time.

Gaps that have been addressed and should no longer be described as missing:
- Blueprint review/edit checkpoint is now embedded in the Golden Path wizard as a pre-draft review step with approval gate.
- Live progress UX now includes SSE streaming, polling fallback, live activity ticker, and stage descriptions.
- Export download UX now includes ZIP package download, individual file downloads, and clear file categorization.
- Planning visibility is now surfaced in the ProgressStep with chapter outlines, word targets, and a link to the Planning Board.
- Editorial Review is now presented as an explicit checkpoint with status badges, gate summary banners, and issue display.
- Surface hierarchy (Workflow / Writing Studio / Planning Board) is now clearly distinguished in navigation, dashboard, and page headers.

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
