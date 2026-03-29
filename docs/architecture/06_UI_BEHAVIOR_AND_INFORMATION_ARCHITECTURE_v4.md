# UI Behavior and Information Architecture

**Project:** PMJAK/NovelWriterv3  
**Status:** Draft for canonization  
**Date:** 2026-03-29  
**Depends on:** Architecture Decision, Governance State Model, Artifact Taxonomy, Dependency and Propagation Model, Workflow Modes Spec

## 1. Purpose

This document defines how NovelWriter’s surfaces, routes, labels, and focused views should behave.

It exists because the current repo already has many useful surfaces, but they currently:
- communicate overlapping meanings,
- over-privilege the guided workflow as the default reentry surface,
- fragment planning across several contexts,
- and still use lock language that is stronger than the actual governed behavior already present in the workstation/editor surfaces.

## 2. Design Principles

1. **Keep Workflow.**
2. **Keep Workstation.**
3. **Make Workstation the explicit full-control environment.**
4. **Make Workflow a guided focus system, not the ontology of the whole project.**
5. **Keep context visible in focused work.**
6. **Reduce clutter, not truth.**
7. **Make lock language truthful.**
8. **Clarify planning hierarchy.**
9. **Reentry should respect project state and last-used surface.**
10. **Naming must be normalized.**
11. **Fix semantics before adding more surfaces or more steps.**
12. **Do not delete meaningful existing surfaces prematurely.**

## 3. Top-Level Navigation Structure

Recommended top-level concepts:
- New Project / Start
- Workflow
- Workstation
- Planning Workspace
- Document Library / Artifact Library
- History / Runs
- Analytics / Quality

Planning Workspace should ultimately be top-level navigable if it remains a real operating surface.

## 4. Workflow Surface Behavior

### 4.1 General structure
Workflow is the guided surface.

Use Workflow for:
- project kickoff
- guided progression
- next-step focus
- narrowed artifact sets
- user-friendly summaries of blockers, warnings, and next actions

### 4.2 Context rail
Each focused workflow view should eventually include a persistent compact context area with:
- project title
- active mode
- premise/logline
- genre/audience
- selected concept where relevant
- governing baseline / compiled snapshot status where relevant
- stale/conflict count
- quick links to Planning Workspace and Workstation
- warnings/blockers

This is a required shared workflow pattern, not an optional nice-to-have.

### 4.3 Step definitions by mode
The same workflow shell may emphasize different artifacts and language depending on mode.

- **Hybrid:** balanced guidance, governing baseline language, snapshot compilation where needed
- **Quick Draft:** stronger lock/gating emphasis, stronger downstream conformity language
- **Heavy Outliner:** stronger planning completeness emphasis
- **Discovery:** lighter front-loaded structure and stronger post-draft structural support
- **Series:** stronger canon/continuity emphasis

### 4.4 Step behavior rules
Workflow should:
- present the most relevant current artifact set,
- explain what the user should focus on now,
- show blockers and required next actions,
- allow access to deeper surfaces when needed,
- reduce clutter without removing governing context.

Workflow should not:
- hide that other artifacts exist,
- pretend the stage is the only truth of the project,
- imply no future change is possible after every lock point,
- trap users away from Workstation.

### 4.5 Lock language in Workflow
Use language such as:
- governing baseline
- reviewed and approved
- locked for downstream generation
- compiled downstream snapshot
- unlocking may affect dependent artifacts
- changes may require reconcile

Avoid as default language:
- “no changes after this point”
- “final forever”
- “everything downstream is frozen”

These may only appear in narrowly scoped Quick Draft copy where appropriate, and even then must still be accurate.

## 5. Workstation Surface Behavior

### 5.1 General structure
Workstation is the full project governance environment.

It should expose:
- binder/tree/library access
- artifact states
- version history
- lineage
- diff/compare
- checkpoint/review state
- runtime controls
- planning access
- chapter packets
- continuity and QA structures
- revision actions
- release/export readiness
- change requests and reconcile actions

### 5.2 Workstation guidance
Workstation is not merely a raw admin console.

It should include:
- what-to-do-next guidance
- state summaries
- risk summaries
- queue and review-gate visibility
- actionable transitions into planning, chapter work, and revision work

### 5.3 Artifact state visualization
Workstation should make clear:
- which documents are governing
- which documents are stale or conflicting
- what changed
- what downstream impact exists
- what can be reconciled
- what is ready for release/export

### 5.4 Dependency visualization
Workstation is the canonical place for:
- full graph
- edge types
- impact chains
- reconcile history
- conflict queues

### 5.5 Impact report display
Impact reports should be fully visible in Workstation, including:
- source artifact
- affected artifacts
- severity
- stale/conflict status
- suggested reconcile actions
- action history where available

## 6. Reentry and Resumption Behavior

### 6.1 Current problem
The current repo still over-privileges reentry into Workflow.

### 6.2 Target behavior
Reentry should prefer:
1. **last-used surface**, if meaningful
2. otherwise, the surface most appropriate to current project state

### 6.3 Dashboard behavior
Dashboards and overview surfaces should not assume every active project should reopen in Workflow. They should be able to reopen in:
- Workflow
- Workstation
- Planning Workspace

depending on context.

### 6.4 Run History behavior
History and run detail surfaces should eventually offer clearer distinctions such as:
- Open Workflow
- Open Workstation
- Open Planning Workspace

rather than silently forcing a guided resume path.

## 7. Planning Surface Hierarchy

### 7.1 Current problem
Planning is currently represented in too many places without a cleanly explained hierarchy.

### 7.2 Target hierarchy
- **Workflow planning summary** = lightweight visibility, warnings, and links
- **Planning Workspace** = dedicated structure editing surface
- **Workstation planning tab** = planning in the context of the full artifact-governance graph

This means:
- Workflow summarizes planning
- Planning Workspace specializes in planning
- Workstation contextualizes planning within the whole project

## 8. Workflow-to-Workstation Transition

### 8.1 Transition points
Workflow should provide strong transitions into Workstation at moments such as:
- spec / baseline review
- lock/unlock consequences
- stale/conflict review
- revision planning
- export/release readiness

### 8.2 Transition points from Workstation to Workflow
Workstation should be able to send the user back into Workflow for:
- guided next-step progression
- focused guided tasks
- constrained mode flows such as Quick Draft

### 8.3 Transition communication
Transitions should be explained as:
- moving from guided focus into full control,
- or moving from full control into guided focus,
not as moving between “main app” and “advanced side tool.”

## 9. Warning and Notification Behavior

### 9.1 Warning categories
Warnings should distinguish at minimum:
- informational
- advisory
- stale
- conflicting
- blocking
- release-critical

### 9.2 Warning placement
- Workflow: simplified, focused warnings
- Workstation: full detail, impact reports, conflict queues
- Planning Workspace: planning-specific warnings relevant to structure and chapter ordering

### 9.3 Warning dismissal
Warnings should not disappear merely because they are dismissed from view. Dismissal behavior should be separate from actual resolution.

## 10. Naming Conventions

Recommended canonical user-facing names:
- **Workflow** — guided surface
- **Workstation** — full-control surface
- **Planning Workspace** — dedicated structural-planning surface
- **Document Library** or **Artifact Library** — browse/reference surface
- **Run History** or **Project History** — history surface

Avoid uncontrolled use of:
- Writing Studio
- Editorial Workstation
- Blueprint as singular technical truth
- mixed use of spec and blueprint without distinction

Use:
- **Spec** for orchestration/governance artifact
- **Blueprint** only if retained as a user-friendly umbrella summary, not as the singular technical truth
- otherwise prefer explicit artifact names

## 11. Mode Indicator

The UI should eventually surface:
- current mode
- what that mode implies
- which artifacts are expected or optional
- how lock/gating differs by mode
- what happens if the user changes mode

The first step is:
- visible mode metadata,
- initial mode selection surface,
- first implementation split = Hybrid and Quick Draft,
- mode-aware copy before full per-mode UX divergence.

## 12. Existing Repo Alignment

The repo already has the surfaces it needs.

The near-term job is not to invent many more surfaces. It is to:
- correct meanings,
- reconcile naming,
- stabilize routing and reentry,
- stabilize planning hierarchy,
- and reposition existing surfaces coherently.

## 13. Relationship to Other Documents

This document:
- applies the surface model from ADR_0001,
- applies state communication from the Governance doc,
- applies artifact hierarchy from the Taxonomy,
- applies impact reporting from Dependency and Propagation,
- and applies mode emphasis from the Workflow Modes Spec.

## 14. Acceptance Criteria

This document is accepted when it clearly defines:
- top-level surface hierarchy,
- Workflow behavior,
- Workstation behavior,
- planning hierarchy,
- reentry behavior,
- warning behavior,
- naming rules,
- and initial mode-aware UI expectations.

## 15. Bottom Line

The repo already has the surfaces it needs.

The job now is to make those surfaces tell one coherent story:

- **Workflow** guides focus.
- **Workstation** governs the full project.
- **Planning Workspace** specializes in structure.
- **Quick Draft** is a constrained auxiliary mode.
- **Context remains visible.**
- **Lock language becomes truthful.**
- **Reentry and naming become coherent.**
- **Semantics are fixed before the app grows more surfaces or more steps.**
