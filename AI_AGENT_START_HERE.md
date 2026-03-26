# AI Agent — Start Here

> **This document is mandatory reading for any AI agent working on this repository.**
> Read it completely before inspecting code, proposing changes, or planning implementation.

---

## This Repo Is Product-Theory-First, Not App-Shell-First

NovelWriter is not a generic web app that happens to generate text. It is a **variable-first, artifact-first novel generation pipeline** where:

- **Research and specification come before drafting.** The AI writer is downstream of structured research, concept evaluation, and specification locking.
- **The Novel Spec is the control surface.** It is a locked variable set that governs every generation decision.
- **Style is parameterized, not imitated.** Sliders and constraints, not author names.
- **QA, continuity, and revision are first-class systems,** not afterthoughts.

If you treat this repo as "a React app with a Python backend," you will miss the point entirely.

---

## Mandatory Reading Order

Before you change any runtime or application code, you **must** read these documents in this exact order:

| Order | Document | What It Tells You |
|-------|----------|-------------------|
| 1 | [`README.md`](README.md) | What the project is, what it is not, how to navigate the repo. |
| 2 | **This file** (`AI_AGENT_START_HERE.md`) | Why you must read the docs before coding. |
| 3 | [`PRODUCT_FOUNDATION.md`](PRODUCT_FOUNDATION.md) | The original product thesis, architecture, and non-negotiable principles. |
| 4 | [`SYSTEM_WORKFLOW.md`](SYSTEM_WORKFLOW.md) | The canonical pipeline lifecycle: every stage, its inputs, outputs, and rules. |
| 5 | [`Project Instructions/Project Overview.md`](Project%20Instructions/Project%20Overview.md) | The original complete product vision document. |
| 6 | [`Development_Tracker_MVP.md`](Development_Tracker_MVP.md) | What the MVP must deliver — the practical near-term bar. |
| 7 | [`Development_Tracker_Perfect.md`](Development_Tracker_Perfect.md) | The north-star vision — what the fully realized system looks like. |
| 8 | [`Project Instructions/Checklist and Status.md`](Project%20Instructions/Checklist%20and%20Status.md) | Current status of all workstreams. |

**Do not propose substantive implementation plans before completing this reading.**

---

## Core Rules for AI Agents

### 1. The Writer Is Downstream

The draft engine (the part that generates prose) is **not** the center of the system. The center of the system is:

```
Research → Concept → Spec → Lock → Draft → QA → Revise
```

Do not optimize the UI or the writer while losing this pipeline architecture. Every change you make should preserve or strengthen this flow.

### 2. Do Not Optimize the UI While Losing System Intent

The frontend, the API routes, and the CLI are delivery surfaces. The product value is in:

- The structured research pipeline
- The concept evaluation and scoring system
- The Novel Spec as a locked control surface
- The QA gatekeeper and revision pipeline
- The continuity ledger as canonical truth

If your change makes the UI prettier but breaks or bypasses the spec-locking workflow, you have made the product worse.

### 3. Preserve Vision vs. Current Reality

The repo distinguishes between:

- **Current product reality:** what is built and working today.
- **MVP target:** the minimum viable product bar (see `Development_Tracker_MVP.md`).
- **Perfect target:** the north-star fully realized system (see `Development_Tracker_Perfect.md`).

You must preserve this distinction. Do not:
- Claim unbuilt features are working.
- Delete vision documents because the features aren't implemented yet.
- Conflate MVP goals with the full system design.

### 4. Preserve MVP vs. Perfect

- **MVP** = the minimum implementation that demonstrates the core pipeline works end-to-end.
- **Perfect** = the fully realized system with all automation, all QA gates, all revision passes, live trend harvesting, etc.

Both matter. MVP tells you what to build next. Perfect tells you what you're building toward. Neither should be deleted or merged into a single undifferentiated list.

### 5. Lock-Before-Draft Is Non-Negotiable

The Novel Spec must be validated and locked before any drafting begins. This is not a guideline — it is a core architectural invariant. If you are implementing or modifying the draft engine, it must check for a locked spec and refuse to run without one.

### 6. Style Is Parameterized

Style in this system is defined by sliders (tone, diction, rhythm, POV distance, content intensity), constraints (banned moves, POV rules), and QA checks. It is never defined by author names or by copying prose patterns from specific writers. If you are working on the style system, enforce this.

### 7. Traceability Is Required

Every artifact must carry provenance metadata: source, rights, version, dependencies. Every generation decision must be traceable to a spec variable or user override. This is enforced in schema validation and manifests.

---

## What You Should Do Before Any Implementation Work

1. **Read the mandatory docs** (listed above).
2. **Understand the pipeline** (Stages 1–13 in `SYSTEM_WORKFLOW.md`).
3. **Check current status** (`Project Instructions/Checklist and Status.md`).
4. **Identify which milestone your work falls under** (M0–M7).
5. **Verify your change preserves the pipeline architecture.**
6. **Verify your change does not bypass spec locking, QA gates, or traceability.**

---

## What You Should Never Do

- **Never bypass the spec lock.** Drafting without a locked spec violates the core architecture.
- **Never remove QA gates.** They exist for a reason and are first-class system components.
- **Never hard-code style choices.** Style must flow from parameterized palettes, not embedded constants.
- **Never delete or demote planning docs.** The `Project Instructions/` folder and workflow definitions are authoritative.
- **Never conflate what exists with what is planned.** The gap is intentional and documented.
- **Never introduce author-imitation features.** The originality-safe policy is non-negotiable.

---

## Key Reference Documents

| Category | Documents |
|----------|-----------|
| Product definition | `PRODUCT_FOUNDATION.md`, `Project Instructions/Project Overview.md` |
| Pipeline lifecycle | `SYSTEM_WORKFLOW.md`, all files in `workflows/` |
| Data models | `M0_SCHEMA_BLUEPRINT.md`, `03_PIPELINE/schemas/` |
| Governance | All files in `governance/` |
| QA suites | All files in `qa/` |
| Style system | `workflows/style_capture_workflow.md`, `workflows/style_wizard_flow.md`, `governance/originality_safe_style_policy.md` |
| Originality/safety | `SAFETY_ORIGINALITY.md`, `governance/originality_safe_style_policy.md` |
| Scoring rubrics | `rubrics/vcp_scoring_rubric.md` |
| Indexes | All files in `indexes/` |
| Templates | All files in `templates/` |
