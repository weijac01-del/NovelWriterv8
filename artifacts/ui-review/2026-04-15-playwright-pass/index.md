# Historical Screenshot Index — NovelWriter UI Audit  [DEMO-SEEDED]

> **⚠ DEMO-SEEDED CAPTURE — not ordinary product truth.**
> All screenshots in this index were taken against demo-seeded state only:
> the "Archive Siege" demo project (`PROJ-001` / run `GPRUN-ARCHIVE-SIEGE`) and
> draft project `PROJ-2E0D54`.  They are historical audit evidence only and
> do not represent live user data or ordinary product behavior.
>
> Historical / non-authoritative.
> This branch-specific capture index documents a 2026-04-15 Playwright pass only.
> Route labels, terminology, and page framing in this file may lag current repo truth; use `docs/CURRENT_STATE.md` and architecture canon for active guidance.

**Captured:** 2026-04-15  |  **Branch:** claude/screenshot-audit-capture-xiOzD  |  **Viewport:** 1440×1024

| # | File | Route | Page / State | Project | Description | Status |
|---|------|-------|-------------|---------|-------------|--------|
| 01 | `01-projects-page.png` | `/projects` | Projects Page | none | Projects selection page listing available projects (Archive Siege + Runtime Quick Draft). | ✓ |
| 02 | `02-new-project-page.png` | `/new-project` | New Project Page | none | New project creation form with title, genre, and workflow mode fields. | ✓ |
| 03 | `03-search-page.png` | `/search?project_id=PROJ-001` | Search Page | Archive Siege | Global search page with empty search state, ready for query input. | ✓ |
| 04 | `04-settings-page.png` | `/settings` | Settings Page | none | Application settings page with configuration options. | ✓ |
| 05 | `05-shell-rail-expanded.png` | `/dashboard?project_id=PROJ-001` | Shell — Rails Expanded | Archive Siege | App shell showing dashboard with both global and project navigation rails expanded. | ✓ |
| 06 | `06-shell-rail-collapsed.png` | `/dashboard?project_id=PROJ-001` | Shell — Project Rail Collapsed | Archive Siege | App shell with the project-level navigation rail collapsed to icon-only mode. | ✓ |
| 07 | `07-command-palette-open.png` | `/dashboard?project_id=PROJ-001` | Command Palette Open | Archive Siege | Command palette overlay open over the dashboard, showing available commands. | ✓ |
| 08 | `08-project-overview.png` | `/dashboard?project_id=PROJ-001` | Project Overview (Dashboard) | Archive Siege | Project overview / dashboard showing run history and project status for Archive Siege. | ✓ |
| 09 | `09-blueprint-landing.png` | `/blueprint?project_id=PROJ-001` | Blueprint Landing | Archive Siege | Blueprint page initial load showing structure editor for Archive Siege. | ✓ |
| 10 | `10-blueprint-section-card-grid.png` | `/blueprint?project_id=PROJ-001` | Blueprint — Section Card Grid | Archive Siege | Blueprint page with section card grid fully loaded, showing structural elements. | ✓ |
| 11 | `11-blueprint-section-editor.png` | `/blueprint?project_id=PROJ-001` | Blueprint — Section Editor/Detail | Archive Siege | Blueprint section editor or detail modal showing content/metadata for a selected section. | ✓ |
| 12 | `12-planning-studio-default.png` | `/planning?project_id=PROJ-001` | Planning Studio — Default State | Archive Siege | Planning Studio showing the default document list/editor for Archive Siege. | ✓ |
| 13 | `13-planning-studio-notes-state.png` | `/planning?project_id=PROJ-001` | Planning Studio — Notes/Sparse State | Archive Siege | Planning Studio in an alternate filter or notes-only view (if reachable). | ✓ |
| 14 | `14-planning-studio-empty.png` | `/planning?project_id=PROJ-2E0D54` | Planning Studio — Empty/Init State | Runtime Quick Draft | Planning Studio for a sparse project showing empty or initialization state. | ✓ |
| 15 | `15-writing-studio-chapter-list.png` | `/workstation?project_id=PROJ-001` | Writing Studio — Chapter List | Archive Siege | Writing Studio showing the chapter list with all Archive Siege chapters. | ✓ |
| 16 | `16-writing-studio-editor-ref-pane.png` | `/workstation?project_id=PROJ-001` | Writing Studio — Editor with Reference Pane | Archive Siege | Writing Studio chapter editor open with the reference pane visible alongside the text editor. | ✓ |
| 17 | `17-writing-studio-editor-no-ref.png` | `/workstation?project_id=PROJ-001` | Writing Studio — Editor without Reference Pane | Archive Siege | Writing Studio chapter editor in full-width mode with reference pane hidden. | ✓ |
| 18 | `18-export-default.png` | `/export?project_id=PROJ-001` | Export Page — Default State | Archive Siege | Export page default state for Archive Siege showing export options and manuscript readiness. | ✓ |
| 19 | `19-export-blocked.png` | `/export?project_id=PROJ-2E0D54` | Export — Blocked/Not-Ready State | Runtime Quick Draft | Export page for a project with no completed workflow, showing blocked or not-ready state. | ✓ |
| 20 | `20-export-ready.png` | `/export?project_id=PROJ-001` | Export — More-Ready State | Archive Siege | Export page for the completed Archive Siege project showing available export options. | ✓ |
| 21 | `21-document-library.png` | `/workstation?project_id=PROJ-001` | Document Library / Artifact Browser | Archive Siege | Document library or artifact browser view showing all project documents. | ✓ |
| 22 | `22-guided-workflow-launch.png` | `/new-run?project_id=PROJ-001` | Guided Workflow — Launch/Start | Archive Siege | Guided workflow launch page where the user enters a seed idea to start the AI-assisted writing workflow. | ✓ |
| 23 | `23-guided-workflow-concept-selection.png` | `/new-run?project_id=PROJ-2E0D54` | Guided Workflow — Concept Selection (Launch State) | Runtime Quick Draft | Guided workflow launch/concept-input state for a fresh project with no prior run. | ✓ |
| 24 | `24-guided-workflow-spec-review.png` | `/new-run?project_id=PROJ-2E0D54` | Guided Workflow — Spec Review (Pre-run State) | Runtime Quick Draft | Guided workflow launch form with seed idea filled in, ready to proceed toward spec generation. | ✓ |
| 25 | `25-guided-workflow-progress.png` | `/new-run?project_id=PROJ-001&run_id=GPRUN-ARCHIVE-SIEGE&resume=1` | Guided Workflow — Progress/Resume State | Archive Siege | Guided workflow re-entry showing progress or results view for the completed Archive Siege run. | ✓ |
| 26 | `26-guided-workflow-results.png` | `/runs/GPRUN-ARCHIVE-SIEGE?project_id=PROJ-001` | Guided Workflow — Results State | Archive Siege | Guided workflow results page for the completed Archive Siege run, showing stage completion and artifacts. | ✓ |
| 27 | `27-no-project-gate.png` | `/blueprint?project_id=INVALID-9999` | No Project — Gate Redirect | none | Projects page shown when navigating to a project-facing route with an invalid project ID (project gate). | ✓ |
| 28 | `28-writing-studio-no-blueprint.png` | `/workstation?project_id=PROJ-2E0D54` | Writing Studio — No Blueprint / Blocked State | Runtime Quick Draft | Writing Studio for a project with no completed workflow, showing blocked or empty chapter list. | ✓ |
| 29 | `29-blueprint-empty-state.png` | `/blueprint?project_id=PROJ-2E0D54` | Blueprint — Empty State | Runtime Quick Draft | Blueprint page for a project with no structure data, showing empty or init state. | ✓ |
| 30 | `30-artifact-detail-spec.png` | `/artifacts/SPEC-000001?project_id=PROJ-001` | Artifact Detail — Novel Spec | Archive Siege | Artifact detail view for the Novel Spec artifact showing its metadata and content. | ✓ |
| 31 | `31-editor-manuscript.png` | `/editor/MANU-000001?project_id=PROJ-001` | Editor Page — Manuscript | Archive Siege | Full-screen rich text editor for the manuscript artifact of Archive Siege. | ✓ |
| 32 | `32-run-detail.png` | `/runs/GPRUN-ARCHIVE-SIEGE?project_id=PROJ-001` | Run Detail Page | Archive Siege | Run detail page for Archive Siege showing completed pipeline stages and produced artifacts. | ✓ |
| 33 | `33-planning-workspace-run.png` | `/runs/GPRUN-ARCHIVE-SIEGE/planning?project_id=PROJ-001` | Planning Workspace — Run-Scoped | Archive Siege | Run-scoped planning workspace page for the Archive Siege run. | ✓ |
| 34 | `34-search-with-results.png` | `/search?project_id=PROJ-001` | Search Page — With Results | Archive Siege | Search page after typing "chapter", showing search results from Archive Siege documents. | ✓ |
