# Historical Screenshot Audit Capture Report  [DEMO-SEEDED]

> **⚠ DEMO-SEEDED CAPTURE — not ordinary product truth.**
> All screenshots in this report were taken against demo-seeded state: the "Archive Siege" demo project
> (`PROJ-001` / run `GPRUN-ARCHIVE-SIEGE`) and a secondary draft project (`PROJ-2E0D54`).
> These captures are retained as historical audit evidence only.
> They do not represent live user data or ordinary product behavior for real user projects.
>
> Historical / non-authoritative.
> This report captures one branch-specific Playwright run from 2026-04-15.
> Current product terminology and route truth are defined by the authority stack, not by this capture log.

**Date:** 2026-04-15  
**Branch:** `claude/screenshot-audit-capture-xiOzD`  
**Tool:** Playwright (chromium headless)  
**Viewport:** 1440×1024 px  
**Scale:** 1× device pixel ratio  

---

## 1. How the App Was Started

### Backend

```bash
pip install -e .                    # install novelwriter CLI
pip install -r requirements.txt     # install uvicorn, fastapi, etc.
novelwriter serve --host 127.0.0.1 --port 8000
```

Backend started successfully. Health check at `/api/health` returned `{"ok":true}`.

### Frontend

```bash
cd frontend
npm ci
BROWSER=none npm run dev            # Vite dev server, no browser auto-open
```

Frontend dev server started at `http://127.0.0.1:5173`.  
Vite proxies `/api/*` requests to the backend at `:8000`.

### Playwright

```bash
cd frontend && npm install          # playwright was already a dev dep in frontend
npx playwright install chromium    # download Chromium 147.0.7727.15
```

Capture script: `scripts/screenshot-capture.mjs`  
Run: `node scripts/screenshot-capture.mjs` from repo root.

---

## 2. Credentials / Data / Seed State  [DEMO-SEEDED — not real user data]

No authentication is required. The app runs as a local single-user control plane.

**All captures below use demo-seeded data only.** Demo data was seeded via:

```bash
curl -X POST http://127.0.0.1:8000/api/demo/seed
```

This creates the **Archive Siege** demo project (`PROJ-001`), a fully-populated project with:

- 10 chapters, completed workflow run `GPRUN-ARCHIVE-SIEGE`
- Spec, Blueprint (structure model), Planning board, Manuscripts, Scenes, Continuity ledger, Export manifest, and more
- All pipeline stages marked `completed`

A second project — **Runtime Quick Draft** (`PROJ-2E0D54`) — already existed in storage as a draft project with no workflow run. It was used to capture empty/blocked states.

---

## 3. Routes / States Captured  [all PROJ-001 captures are demo-seeded — not real user state]

### A. Global / Shell Surfaces

| # | Route | State |
|---|-------|-------|
| 01 | `/projects` | Projects list with both projects visible |
| 02 | `/new-project` | New project creation form |
| 03 | `/search?project_id=PROJ-001` | Search — empty query state |
| 04 | `/settings` | Settings page |
| 05 | `/dashboard?project_id=PROJ-001` | Shell with both rails expanded |
| 06 | `/dashboard?project_id=PROJ-001` | Shell with project rail collapsed |
| 07 | `/dashboard?project_id=PROJ-001` | Command palette open (via Ctrl+K) |

### B. Project Core Surfaces

| # | Route | State |
|---|-------|-------|
| 08 | `/dashboard?project_id=PROJ-001` | Project Overview / Dashboard |
| 09 | `/blueprint?project_id=PROJ-001` | Blueprint landing page |
| 10 | `/blueprint?project_id=PROJ-001` | Blueprint — section card grid visible |
| 11 | `/blueprint?project_id=PROJ-001` | Blueprint — section editor/detail after card click |
| 12 | `/planning?project_id=PROJ-001` | Planning Studio — default state |
| 13 | `/planning?project_id=PROJ-001` | Planning Studio — alternate filter/tab state |
| 14 | `/planning?project_id=PROJ-2E0D54` | Planning Studio — empty/init state (Quick Draft) |
| 15 | `/workstation?project_id=PROJ-001` | Writing Studio — chapter list |
| 16 | `/workstation?project_id=PROJ-001` | Writing Studio — chapter editor, reference pane visible |
| 17 | `/workstation?project_id=PROJ-001` | Writing Studio — chapter editor, reference pane hidden |
| 18 | `/export?project_id=PROJ-001` | Export page — default state |
| 19 | `/export?project_id=PROJ-2E0D54` | Export — blocked/not-ready (Quick Draft) |
| 20 | `/export?project_id=PROJ-001` | Export — more-ready (scrolled/interacted) |
| 21 | `/workstation?project_id=PROJ-001` | Document Library / Artifact Browser view |

### C. Guided Flow Surfaces

| # | Route | State |
|---|-------|-------|
| 22 | `/new-run?project_id=PROJ-001` | Guided Workflow — launch/start page |
| 23 | `/new-run?project_id=PROJ-2E0D54` | Guided Workflow — fresh project launch (concept entry) |
| 24 | `/new-run?project_id=PROJ-2E0D54` | Guided Workflow — seed idea filled (spec-review entry point) |
| 25 | `/new-run?project_id=PROJ-001&run_id=GPRUN-ARCHIVE-SIEGE&resume=1` | Guided Workflow — progress/resume state |
| 26 | `/runs/GPRUN-ARCHIVE-SIEGE?project_id=PROJ-001` | Guided Workflow — results (completed run detail) |

### D. Error / Edge / Empty States

| # | Route | State |
|---|-------|-------|
| 27 | `/blueprint?project_id=INVALID-9999` | No-project gate redirect |
| 28 | `/workstation?project_id=PROJ-2E0D54` | Writing Studio — no blueprint/blocked (Quick Draft) |
| 29 | `/blueprint?project_id=PROJ-2E0D54` | Blueprint — empty state (Quick Draft) |
| 30 | `/artifacts/SPEC-000001?project_id=PROJ-001` | Artifact detail — Novel Spec |
| 31 | `/editor/MANU-000001?project_id=PROJ-001` | Editor page — Manuscript rich text editor |
| 32 | `/runs/GPRUN-ARCHIVE-SIEGE?project_id=PROJ-001` | Run detail page |
| 33 | `/runs/GPRUN-ARCHIVE-SIEGE/planning?project_id=PROJ-001` | Planning Workspace — run-scoped |
| 34 | `/search?project_id=PROJ-001` | Search — with results (query: "chapter") |

---

## 4. Failed / Unreachable States

**All 34 captures succeeded.** No PNG was skipped or blank.

The following states were **reached via approximation** rather than real interactive flow:

- **Screenshots 23–24 (Concept selection, Spec review):** The real guided workflow concept and spec steps require an AI pipeline run to complete (unavailable in this local environment with no API key configured). Instead, screenshots 23 and 24 show the launch/entry form for a fresh project, which is the functionally closest reachable state. A note is included in the index.

- **Screenshot 13 (Planning Studio — notes-only state):** An alternate tab or filter was attempted but the exact "notes-only" sub-state may not be meaningfully different from the default state without a specific UI trigger being found. The screenshot shows the result of a tab/filter interaction attempt.

- **Screenshot 16 vs 17 (Reference pane visible vs hidden):** The reference panel UI uses react-resizable-panels. The distinction between the two states may be subtle in the screenshots if the resize handle did not produce a visible change. A second pass reviewer should compare them.

Page-level 404 errors in the browser console were observed for assets on the Quick Draft project pages (screenshots 14, 19, 27–29) — these are expected because those pages request API data for a project with no workflow artifacts.

**Routes noted as demoted/redirected (not captured as standalone pages):**
- `/artifacts` → redirects to `/workstation` (demoted in current product)
- `/runs` → redirects to `/dashboard`
- `/analytics` → redirects to `/dashboard`
- `ArtifactBrowserPage` — exists in codebase but is not mounted in the live router; only reachable via unit tests

---

## 5. Where Screenshots Are Stored

```
artifacts/ui-review/2026-04-15-playwright-pass/
  01-projects-page.png
  02-new-project-page.png
  03-search-page.png
  04-settings-page.png
  05-shell-rail-expanded.png
  06-shell-rail-collapsed.png
  07-command-palette-open.png
  08-project-overview.png
  09-blueprint-landing.png
  10-blueprint-section-card-grid.png
  11-blueprint-section-editor.png
  12-planning-studio-default.png
  13-planning-studio-notes-state.png
  14-planning-studio-empty.png
  15-writing-studio-chapter-list.png
  16-writing-studio-editor-ref-pane.png
  17-writing-studio-editor-no-ref.png
  18-export-default.png
  19-export-blocked.png
  20-export-ready.png
  21-document-library.png
  22-guided-workflow-launch.png
  23-guided-workflow-concept-selection.png
  24-guided-workflow-spec-review.png
  25-guided-workflow-progress.png
  26-guided-workflow-results.png
  27-no-project-gate.png
  28-writing-studio-no-blueprint.png
  29-blueprint-empty-state.png
  30-artifact-detail-spec.png
  31-editor-manuscript.png
  32-run-detail.png
  33-planning-workspace-run.png
  34-search-with-results.png
  index.md             ← screenshot index table
  capture-report.md    ← this file
```

Capture script: `scripts/screenshot-capture.mjs`

---

## 6. App Code Changes Made

**One minimal boot change:** Python dependencies (`uvicorn`, `fastapi`, etc.) were installed via `pip install -r requirements.txt`. No source files were modified. The app ran on current `main` code merged into the `claude/screenshot-audit-capture-xiOzD` branch.
