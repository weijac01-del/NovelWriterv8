# AI Agent — Start Here

> Required onboarding for AI agents. Use this with `AGENTS.md`.

NovelWriter is a **governed, document-first writing system** with three real operating modes:

- **Workflow** — guided progression through the governed lifecycle
- **Writing Studio** — full document-graph control for the active project
- **Quick Draft** — constrained auxiliary mode with stronger lock-first behavior

## Current product model to preserve

- app entry is **project-first** (`/` → `/projects`)
- **Project Selection** establishes persistent, project-scoped current project context
- navigation is two-level: **global navigation** + **current-project navigation**
- current-project navigation exposes **Project Overview, Workflow History, Documents, Writing Studio, Planning Board, and Progress & Quality**
- export/readiness is a **cross-surface capability** exposed through project state, Workflow results, document readiness flows, governance readiness, and Writing Studio controls
- governance, impact propagation, and reconcile behavior are operational
- mode is explicit, persisted, and behaviorally meaningful
- the Blueprint is the governing shell inside a child-document-aware document graph
- Workflow-to-project continuity is complete across active surfaces

## Fast operating rule

Classify first, then match reading and validation effort to the task:

1. **Scoped**
2. **Moderate**
3. **Architecture / cross-cutting**

If scope grows, re-classify and escalate.

## Reading policy

### Scoped
Read touched files, immediate dependencies, and the minimum controlling docs for that surface.

### Moderate
Read impacted implementation plus the most relevant canon/product docs.

### Architecture / cross-cutting
Read the architecture canon broadly first, then `README.md`, product docs, and the active tracker/status docs.

## Validation policy

### Scoped
Run targeted checks for touched areas.

### Moderate
Run broader impacted-layer checks.

### Architecture / cross-cutting or high-risk handoff
Run the full affected-stack validation suite and report exactly what happened.

## Validation honesty

- State the exact commands run.
- Do not claim full validation unless the full suite actually ran.
- Call out pre-existing failures separately from regressions.
- Do not use historical audits as proof of current reality.

## Non-negotiable invariants

- Do not bypass Blueprint governance or readiness requirements.
- Do not weaken continuity, Editorial Review, or revision gates.
- Preserve the distinction between canon, current reality, MVP compatibility, historical context, and future ambition.
- Use canonical visible terminology (Blueprint, Document, Writing Studio, Planning Board, Editorial Review, Progress & Quality).
- Preserve the three-mode model as real, not aspirational.
