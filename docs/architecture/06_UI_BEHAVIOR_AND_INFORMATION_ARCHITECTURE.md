# UI Behavior and Information Architecture

**Project:** PMJAK/NovelWriterv3
**Status:** Active architecture reference (implemented navigation model reflected)
**Date:** 2026-03-30
**Depends on:** Architecture Decision, Governance State Model, Canonical Document Taxonomy, Document Dependency and Propagation Model, Workflow Modes Spec

## 1. Purpose

This document defines how NovelWriter’s surfaces, routes, labels, and focused views should behave.

It exists to keep UI semantics aligned with current implementation and architecture canon.
The navigation refactor is now implemented and this document describes that current behavior.

## 2. Core Principles

1. **Keep Workflow.**
2. **Keep Writing Studio.**
3. **Make Writing Studio the explicit full-control environment.**
4. **Make Workflow a guided focus system, not the ontology of the whole project.**
5. **Keep context visible in focused work.**
6. **Reduce clutter, not truth.**
7. **Use writer-facing terminology consistently.**
8. **Clarify Planning Board hierarchy.**
9. **Reentry should respect project state and last-used surface.**
10. **Naming must be normalized.**
11. **Fix semantics before adding more surfaces or more steps.**
12. **Do not delete meaningful existing surfaces prematurely.**

## 3. Canonical Surface Hierarchy

NovelWriter now uses a **project-first, two-level navigation model**:

1. **Global navigation** (app-level)
   - Project Selection
   - New Project
   - Search
   - Settings
2. **Current-project navigation** (unlocked after project selection)
   - Project Overview
   - Workflow History
   - Documents
   - Writing Studio
   - Planning Board
   - Progress & Quality

The app root enters via Project Selection, not Project Overview.

### Workflow
The guided surface.

Use Workflow for:
- project kickoff
- guided progression
- next-step focus
- narrowed document sets
- writer-friendly summaries of blockers, warnings, and next actions

### Writing Studio
The full-control environment.

Use Writing Studio for:
- full document graph access
- review/change-control
- full binder/document browsing
- version history / version tree / compare
- chapter brief management
- Story Controls
- export readiness
- export package control

### Planning Board
A specialized structural-editing environment subordinate to the overall product model.

Planning Board is:
- a dedicated focused environment for structural planning
- accessible from both Workflow and Writing Studio
- not the primary top-level ontology of the whole app
- not the only place planning exists

## 4. Canonical Naming

Recommended canonical user-facing names:
- **Workflow** — guided surface
- **Writing Studio** — full-control surface
- **Planning Board** — dedicated structural-planning surface
- **Documents** — umbrella noun for stored records
- **Project Overview** — overview/dashboard surface
- **Workflow History** — guided-history surface
- **Progress & Quality** — metrics and quality surface
- **Novel Blueprint / Blueprint** — governing project design document
- **Version** — saved revision in history
- **Readiness Check** — writer-facing label for pre-gate checks
- **Editorial Review / Editorial Assessment** — quality/evaluation layer
- **Revision Plan** — writer-facing repair layer
- **Story Controls** — writer-facing label for runtime-control-like settings

### Technical names that may remain only where needed
- `novel_spec`
- `chapter_packet`
- internal ids
- schema/model names

These may appear in technical or architecture contexts, but should not drive writer-facing copy.

## 5. Workflow Behavior

### What Workflow is for
Workflow should:
- present the most relevant current document set
- explain what the writer should focus on now
- show blockers and required next actions
- allow access to deeper surfaces when needed
- reduce clutter without removing governing context

### Mandatory thin shared context rail
Each focused workflow view should eventually include a persistent compact context area with:
- project title / working title
- active mode
- premise/logline
- genre / target audience
- selected concept where relevant
- governing baseline / compiled snapshot status where relevant
- stale / conflicting count
- quick links to Planning Board and Writing Studio
- warnings / blockers

This is a required shared workflow pattern, not an optional nice-to-have.

### What Workflow should not do
Workflow should not:
- hide that other documents exist
- pretend the stage is the only truth of the project
- imply no future change is possible after every lock point
- trap writers away from Writing Studio

### Keep the guided shell stable for now
Do not expand the guided workflow into more steps yet.

First:
- fix meaning,
- fix copy,
- fix routing,
- fix reentry,
- fix context behavior,
- and stabilize surface hierarchy.

## 6. Writing Studio Behavior

### What Writing Studio is for
Writing Studio is the full project governance environment.

It should expose:
- binder/tree/library access
- document states
- version history
- version tree
- compare
- review-gate state
- Story Controls
- Planning Board access
- chapter briefs
- continuity and Editorial Review structures
- revision actions
- export readiness
- change requests and reconcile actions

### What Writing Studio should communicate
Writing Studio should make clear:
- which documents are governing
- which documents are stale or conflicting
- what changed
- what downstream impact exists
- what can be reconciled
- what is ready for export

### Writing Studio repositioning, not reinvention
Do not rebuild Writing Studio from scratch.

Instead:
- preserve its current strengths,
- clarify its role and naming,
- separate writer guidance from deeper system detail more cleanly,
- and make it the canonical place for deep governance, dependency, revision, and export work.

## 7. Quick Draft UX Behavior

Quick Draft should be visually and behaviorally distinct.

### Quick Draft should emphasize
- fewer visible branches
- stronger guided progression
- stronger lock warnings
- stronger downstream impact warnings
- faster route to drafting/export
- reduced document clutter

### Quick Draft should still show
- that unlock/reopen is possible
- that downstream impact may require reconcile
- that the writer has chosen a constrained mode, not the universal product truth

## 8. Reentry Rules

### Reentry default
Reentry should prefer:
1. **last-used surface**, if meaningful
2. otherwise, the surface most appropriate to current project state
3. while always keeping explicit current-project context visible and switchable

### Examples
- brand new guided project -> `New Project` / guided workflow launch
- document-rich active project with ongoing revision/governance work -> Writing Studio
- explicit Quick Draft project -> Quick Draft / constrained workflow
- planning-focused session -> Planning Board if that was last used

### Reentry choice prompt
Where helpful, the product may offer:
- Open Workflow
- Open Writing Studio
- Open Planning Board

rather than silently forcing one path.

Silent fallback to an old flagship/default project is not normal behavior and should not be treated as the baseline product model.

## 9. Planning Hierarchy

Planning hierarchy is canonical and should be stated clearly.

### Workflow planning summary
Purpose:
- lightweight visibility
- progress snapshot
- warnings
- link out to deeper planning surfaces

### Planning Board
Purpose:
- dedicated structure editing
- binder / outliner / corkboard behavior
- chapter ordering and structural manipulation

### Writing Studio planning section
Purpose:
- planning access inside the full document-governance environment
- integrated with review, chapter briefs, and project-wide document control

This means:
- Workflow summarizes planning
- Planning Board specializes in planning
- Writing Studio contextualizes planning within the full project graph

### Top-level navigability
Planning Board is explicitly top-level navigable in the current project-navigation rail and remains accessible from Workflow and Writing Studio.

## 10. Lock Language

Current lock language is too absolute.

### Canonical lock language
Use language such as:
- governing baseline
- reviewed and approved
- locked for downstream drafting
- compiled downstream snapshot
- unlocking may affect linked documents
- changes may require reconcile

### Avoid as default language
- “no changes after this point”
- “final forever”
- “everything downstream is frozen”

These may only appear in narrowly scoped Quick Draft copy where appropriate, and even then must still be accurate.

## 11. Mode-Aware Semantics in Guided Surfaces

The same surface may communicate different semantics depending on mode.

### Hybrid
Use language such as:
- approve governing baseline
- compile downstream snapshot
- unlock/supersede later with impact analysis

### Quick Draft
Use stronger language such as:
- lock before downstream drafting
- stronger gating
- stronger stale/blocking behavior after change

This matters especially in:
- Blueprint Review
- Workflow Progress
- Project Files / results surfaces

## 12. Results and Handoff Behavior

The results surface should not feel like a dead end.

### Results should do three things
1. summarize generated documents by meaningful grouping
2. provide download/package actions
3. provide a strong handoff into Writing Studio

Recommended additions:
- prominent “Continue in Writing Studio”
- “Open Planning Board”
- “Review Revision Plan”
- “Open Governing Documents”

## 13. Route / Nav Guidance

### Sidebar/navigation model (implemented)
Global rail:
- Project Selection
- New Project
- Search
- Settings

Project rail:
- Project Overview
- Workflow History
- Documents
- Writing Studio
- Planning Board
- Progress & Quality

Project surfaces are project-scoped by current project context and should route users back to Project Selection when no project is selected.

## 14. Mode-Aware UX

The product needs explicit mode-aware UX.

### Initial scaffolding
The first step is not a huge mode explosion. The first step is:
- visible mode metadata,
- initial mode selection surface,
- first implementation split = Hybrid and Quick Draft,
- mode-aware copy and labels before full per-mode UX divergence.

### At minimum the UI must eventually surface
- current mode
- what that mode implies
- which documents are expected or optional
- how lock/gating differs by mode
- what happens if the writer changes mode

### Mode-aware emphasis examples
- Hybrid -> balanced guidance
- Heavy Outliner -> planning-first emphasis
- Discovery -> draft-first emphasis
- Series -> canon/continuity emphasis
- Quick Draft -> constrained high-governance emphasis

## 15. Explicitly Rejected

This IA rejects:
- collapsing everything into a generic drafting shell
- keeping Workflow as the only meaningful user path
- leaving Writing Studio semantically underdefined
- allowing planning to remain fragmented without hierarchy
- keeping naming drift indefinitely
- making Quick Draft invisible or pretending it is the universal truth
- solving current IA problems by adding more surfaces before meaning is fixed

## 16. Remaining Open Questions

1. How far should mode-specific UX diverge after the current Hybrid/Quick Draft baseline?
2. What is the minimum shared context rail content across all Workflow-focused views?
3. How should long-term reentry heuristics evolve when project surfaces have conflicting recency signals?

## 17. Bottom Line

The repo already has the surfaces it needs.

The job now is to make those surfaces tell one coherent story:

- **Workflow** guides focus.
- **Writing Studio** governs the full project.
- **Planning Board** specializes in structure.
- **Quick Draft** is a constrained auxiliary mode.
- **Context remains visible.**
- **Lock language becomes truthful.**
- **Reentry and naming become coherent.**
- **Semantics are fixed before the app grows more surfaces or more steps.**
