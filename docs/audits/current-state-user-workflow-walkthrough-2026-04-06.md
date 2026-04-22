# Current-State User Workflow Walkthrough

> **Historical snapshot — non-authoritative for active writer-facing terminology.**
>
> This document preserves stale historical surface terminology for traceability only. It explicitly uses deprecated terms including:
> - `Planning Board` (superseded by Planning Studio / Planning Document)
> - `Workstation` / `/workstation` route (superseded by Writing Studio)
> - Internal historical route/surface naming such as `/workstation`
>
> Do not use this document as authority for current product language.  
> For active writer-facing terminology, see:
> - `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` (binding terminology policy)
> - `docs/CURRENT_STATE.md` (current implementation truth)
> - `docs/ACTIVE_ISSUES.md` (open issue ledger)

_Date: 2026-04-06_  
_Basis: direct inspection of `frontend/src/`, related hooks/stores, and current route/API wiring_

## 1. Purpose and status

This document is a non-authoritative walkthrough of the live frontend user flow in NovelWriter.

- It explains how the current product actually behaves.
- It supplements `docs/CURRENT_STATE.md`; it does not replace it.
- It describes the current implementation lane, not the full architecture canon or future target.

## 2. Executive summary

NovelWriter currently behaves as a **project-first web control plane** with three primary project surfaces:

1. **Workflow** for guided launch, resumption, and workflow history.
2. **Writing Studio** for full-control document governance, Blueprint work, chapter work, readiness, and export posture.
3. **Planning Board** for chapter sequencing and structural planning.

The live frontend opens through **Project Selection**, persists the active project and last-used surface, and fail-closes when project or governance state is missing. Search and Settings are global; most other surfaces are project-scoped.

## 3. Top-level route inventory

The React router currently exposes these routes:

| Route | Live surface |
|---|---|
| `/` | Re-entry redirect |
| `/projects` | Project Selection |
| `/new-project` | New Project |
| `/new-run` | Guided Workflow launch/resume |
| `/dashboard` | Project Overview |
| `/runs` | Workflow History |
| `/runs/:checkpointId` | Workflow Detail |
| `/runs/:runId/planning` | Planning Board for a workflow-generated board |
| `/artifacts` | Document Library |
| `/artifacts/:artifactId` | Document Detail |
| `/editor/:artifactId` | Full Editor |
| `/compare/:artifactId/:otherRevision` | Compare Versions |
| `/workstation` | Writing Studio |
| `/planning` | Planning Board board list |
| `/analytics` | Progress & Quality |
| `/search` | Global Search |
| `/settings` | Settings |

## 4. App-shell behavior

### 4.1 Cold start and re-entry

- App root checks `currentProjectId`, then `lastProjectId`, plus persisted `lastSurface`.
- If both exist, the user is redirected back to the last primary surface with project context.
- If not, the app redirects to **Project Selection**.

### 4.2 Navigation model

The shell uses two rails:

- **Global rail:** Project Selection, New Project, Search, Settings
- **Project rail:** Project Overview, Workflow History, Documents, Writing Studio, Planning Board, Progress & Quality

Project rails auto-collapse on narrow screens and also collapse when entering deeper workspace paths such as Writing Studio, Editor, or Planning Board.

### 4.3 Global controls

- `Cmd/Ctrl + K` opens the command palette.
- Toasts are global and store-backed.
- Project-scoped paths redirect to `/projects?project_gate=1&return_to=...` when there is no resolved project.

## 5. Project context and mode behavior

### 5.1 Project resolution

Project resolution is centralized in `useResolvedProject()`:

- route query project ID wins over stored project ID
- the frontend fetches the real project record before treating project state as resolved
- invalid project IDs clear project and mode state
- string-only project selection keeps provisional routing context but does not count as a fully resolved project

### 5.2 Operational modes

Only two modes are operational now:

- `hybrid`
- `quick_draft`

The mode store resolves unsupported or missing mode values to `hybrid`, but only marks itself hydrated when a real API policy is present. Fallback mode policy is available for early rendering, but the UI does not treat that as confirmed governance truth.

## 6. Primary user journey

### 6.1 Entry: Project Selection

`/projects` is the front door.

The page can show:

- a **Welcome back** banner using `lastProjectId`
- a **Current Project** card
- a project grid with status and mode badges
- an empty-state hero for first-time or empty-workspace use

Selecting a project:

- sets provisional current project context
- seeds mode from the selected record when available
- honors `return_to` if present
- otherwise opens **Project Overview**

### 6.2 New project creation

`/new-project` asks for:

- working title
- work style: **Guided & Flexible** (`hybrid`) or **Fast & Focused** (`quick_draft`)

Creating a project:

- stores the full project record
- hydrates mode state
- invalidates the projects query
- toasts success
- immediately routes into guided **Workflow**

### 6.3 Guided Workflow

`/new-run` is the guided launch and resume surface.

The live flow is:

1. **Launch** — seed idea and workflow inputs
2. **Concepts** — generated concept candidates
3. **Pre-Draft Review / Blueprint review** — generated Blueprint summary and lock step
4. **Progress** — planning, drafting, continuity, Editorial Review, revision, export
5. **Results** — terminal output state

The page supports `?run_id=...&resume=1` re-entry. When resumed, it infers the correct step from the stored workflow state.

Locking the Blueprint advances the workflow into downstream planning/drafting work.

### 6.4 Project Overview

`/dashboard` is the project handoff surface.

It combines:

- **Current Stage & Status**
- blocker/advisory/review counts
- governance summary
- **What Should I Do Next?** recommendations from project handoff state
- recent workflow list
- key document totals

This page is effectively the main cross-surface routing hub once a project is active.

### 6.5 Workflow History and Workflow Detail

`/runs` provides:

- search
- status filtering
- workflow counts
- table actions into Writing Studio and Workflow resume

`/runs/:checkpointId` provides:

- workflow header and refresh loop
- health summary
- timeline
- workflow map
- issues
- produced documents
- next actions after completion

The detail view also backfills current project context from the workflow record.

### 6.6 Document Library and Document Detail

`/artifacts` supports:

- project scope vs global scope
- search
- document type, project, workflow, lock, and version filters
- sorting
- quick preview inspector
- direct edit actions

`/artifacts/:artifactId` provides:

- Overview
- Writer View / Blueprint Summary
- Readiness
- Version History
- Version Tree
- Compare Versions
- Source

For Blueprint documents, the rendered view becomes a writer-facing **Blueprint Summary** with sections for story structure, cast, world and continuity, chapter outline, and story controls.

Document Detail also exposes:

- readiness check
- editorial assessment
- revision plan generation
- governance panel
- dependency impact visibility
- lock / unlock actions

## 7. Writing Studio and Planning Board

### 7.1 Writing Studio

`/workstation` is the full-control environment.

Its overview card grid currently centers four live areas:

- **Blueprint**
- **Planning Board**
- **Chapter work**
- **Export readiness**

From there the user can:

- open the governing Blueprint
- jump into Planning Board
- initialize or continue chapter packets
- inspect export blockers

The workspace also exposes a Binder and multiple focused sub-views, including embedded planning and chapter work consoles.

### 7.2 Blueprint and document editing

There are two editing surfaces:

- **EditorPage** (`/editor/:artifactId`) for the full document editor
- embedded editor experiences inside **Writing Studio**

The editor family is profile-driven:

- **Blueprint guided editor** for Blueprint documents
- **JSON Forms structured editor** for schema-backed structured documents
- **Manuscript editor** for prose fields
- **Advanced Source** for raw document editing

The Blueprint review flow includes an explicit **Pre-Draft Review** card with save, readiness, and lock-before-draft steps.

### 7.3 Planning Board

NovelWriter currently exposes Planning Board in two ways:

- `/planning` — project board list
- `/runs/:runId/planning` — a workflow-generated board view

The focused board view supports:

- **Binder**
- **Outliner**
- **Corkboard**
- chapter selection
- drag-and-drop reorder

Planning Board is positioned as the focused structure surface, while Writing Studio remains the broader governance surface.

## 8. Supporting global surfaces

### 8.1 Search

`/search` is global and searches across:

- projects indirectly through workflow/document summaries
- workflows
- documents

Users can scope to all results, workflows only, or documents only. Opening a result also re-establishes current project context before navigating.

### 8.2 Progress & Quality

`/analytics` is project-scoped and combines:

- readiness signals
- blockers and editorial-issue summaries
- governance panel
- workflow KPIs
- editorial trend data

It acts as a project health dashboard rather than a workflow launcher.

### 8.3 Settings

`/settings` is global and currently covers:

- theme preference (`light`, `dark`, `system`)
- configured writing engine providers
- optional technical provider details

## 9. Reliability and fail-closed behavior

Several important fail-closed behaviors now shape the live workflow:

- project-scoped pages do not silently render without a resolved project
- mode hydration does not treat fallback policy as confirmed truth
- editor lock state treats anything except explicit `unlocked` as locked
- guided editing blocks when source JSON is invalid
- Blueprint guided editing blocks on missing required profile/editor contract pieces instead of synthesizing fake state
- workflow/detail metadata surfaces prefer missing-state guidance over optimistic defaults

This means the current product favors explicit blocked/pending states over guessed readiness.

## 10. Current route-to-user-intent matrix

| Surface | Primary user intent | Typical next action |
|---|---|---|
| Project Selection | choose context | open Project Overview |
| New Project | start a novel project | launch guided Workflow |
| Workflow | launch or resume guided progression | review Blueprint, continue workflow |
| Workflow History | inspect prior sessions | open Workflow or Writing Studio |
| Workflow Detail | inspect one workflow deeply | open Writing Studio or Documents |
| Project Overview | decide what to do next | follow recommended surface |
| Document Library | browse and filter documents | open detail or editor |
| Document Detail | inspect governance and versions | run readiness, assess, revise, edit |
| Editor | make direct document changes | save, check readiness, lock Blueprint |
| Writing Studio | govern the project end-to-end | open Blueprint, planning, chapters, export |
| Planning Board | shape chapter structure | reorder and refine planning |
| Progress & Quality | review project health | resolve blockers or editorial issues |
| Search | jump back into work quickly | open workflow or document |
| Settings | manage workspace preferences | adjust theme or provider posture |

## 11. Reality notes

- The frontend is already strongly aligned to **Workflow / Writing Studio / Planning Board** as the main surface model.
- Internal route names such as `/workstation` and `/artifacts` still exist, but the visible product language is writer-facing.
- Planning Board is top-level navigable and also reachable from Workflow and Writing Studio.
- Workflow remains the guided path; Writing Studio remains the full-control governed workspace.
- Search and Settings are global exceptions in an otherwise project-scoped shell.

## 12. Bottom line

The live NovelWriter experience is currently:

- **project-first**
- **surface-based**
- **governance-aware**
- **fail-closed on missing truth**

The normal writer journey is:

**Project Selection → New Project or Project Overview → Guided Workflow → Blueprint review/lock → Writing Studio / Planning Board / Documents / Progress & Quality as needed**

That is the clearest description of the current implemented user workflow in this repository today.
