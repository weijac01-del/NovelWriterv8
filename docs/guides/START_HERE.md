---
id: DOC-START-HERE
type: policy
status: active
version: v1.2
created: 2025-01-28
updated: 2026-03-30
depends_on:
  - DOC-ARCH-CANON
  - DOC-MVP-TRACKER
  - DOC-MVP-GOLDEN-PATH
tags: [entrypoint, onboarding, router]
provenance:
  source: curated
  rights: owned
summary: Router page for human contributors; architecture canon remains controlling authority and MVP tracker remains operational truth hub.
---

# START HERE (Repository Router)

This page is a **routing/orientation surface**, not a competing status authority.

## Authority split (non-negotiable)

1. **Architecture canon controls model meaning and terminology:** `docs/architecture/*`.
2. **Operational implementation truth hub:** `docs/mvp/Development_Tracker_MVP.md`.
3. **MVP path + pass/fail + limitations:** `docs/mvp/MVP_GOLDEN_PATH.md`, `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`, `docs/mvp/MVP_KNOWN_LIMITATIONS.md`.
4. **Dated audits are historical evidence, not evergreen truth:** `docs/audits/*`.

If any lower-level doc conflicts with architecture canon, canon wins.

## Read order (human contributor)

1. `README.md` — top-level product orientation + routing.
2. `docs/architecture/README.md` — controlling architecture canon.
3. `docs/guides/AI_AGENT_START_HERE.md` (if using AI agents).
4. `docs/mvp/Development_Tracker_MVP.md` — current implementation status.
5. `docs/mvp/MVP_GOLDEN_PATH.md` + `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`.
6. `docs/guides/canonical_quickstart.md` — install/run/test commands.

## Role of nearby START_HERE/index docs

### Control-plane layer
- FastAPI backend in `src/novelwriter/web/app.py`.
- React frontend (Writing Studio surfaces) in `frontend/`.
- Project-first entry and context model:
  - `/` redirects to `/projects` (Project Selection),
  - explicit project selection sets persistent, truly project-scoped current project context,
  - all project surfaces are accessed through selected project context.
- Guided Workflow web flow with:
  - launch,
  - concept greenlight,
  - Blueprint review/edit/lock,
  - live progress (SSE with polling fallback),
  - results view with export download.
- Writing Studio with project-generic chapter-factory runtime:
  - bootstrap, draft, continuity review, QA, revision, approval.
- Planning Board with corkboard/binder/outliner views and chapter reordering.
- Document surfaces for:
  - browse,
  - detail,
  - edit,
  - readiness check,
  - governing baseline,
  - lock/unlock,
  - history,
  - version tree,
  - diff.
- Governance / impact propagation / reconcile fully operational.
- Mode layer fully real: Hybrid (default) and Quick Draft operational.
- Analytics pages and endpoints.

## Where to go for specific questions

## What the MVP currently proves

NovelWriter currently proves that a user can:
1. start from Project Selection and launch a guided Workflow for a project,
2. get multiple concept candidates,
3. greenlight one concept,
4. continue into Blueprint generation,
5. run a readiness check and establish a governing baseline for the Blueprint,
6. draft under governed constraints with AI-powered drafting,
7. produce continuity and Editorial Review documents,
8. run structured multi-pass revision,
9. and export a traceable bundle with EPUB + ZIP download.

The system also proves:
- all three modes (Workflow, Writing Studio, Quick Draft) are real and behaviorally meaningful,
- governance / impact propagation / reconcile are fully operational,
- document-boundary migration is complete (Blueprint as governing shell, child documents as first-class),
- Workflow-to-project continuity is fully complete across all surfaces,
- Writing Studio provides project-generic chapter-factory runtime with full lifecycle.

## What remains partial or deferred

The following are **future enhancements**, not migration debt:

- richer style-control UX (Style Wizard for full parameter editing) is still partial,
- upstream automation (automated trend collection, dense vector retrieval) is future work,
- deeper corpus-driven style/research automation is future work,
- Heavy Outliner, Discovery, and Series modes are structurally defined but deferred.

## Quickstart

1. Read `README.md`.
2. Read `docs/architecture/README.md` (architecture canon — controlling authority).
3. Read `docs/guides/AI_AGENT_START_HERE.md`.
4. Read `docs/mvp/MVP_GOLDEN_PATH.md` and `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`.
5. Use `docs/guides/canonical_quickstart.md` for install, run, and test instructions.

## Current control-plane reality

### Backend
- FastAPI app: `src/novelwriter/web/app.py`
- Golden Path session endpoints:
  - `POST /api/golden-path/runs`
  - `GET /api/golden-path/runs/{run_id}`
  - `POST /api/golden-path/runs/{run_id}/greenlight`
- One-shot endpoint still exists:
  - `POST /api/golden-path`

### Frontend
- React/Vite app in `frontend/`
- Root route redirects to `/projects` (Project Selection)
- Main workflow launch route is `/new-run` after project selection or new-project creation
- Navigation is two-level:
  - global: Project Selection, New Project, Search, Settings
  - current project: Project Overview, Workflow History, Documents, Writing Studio, Planning Board, Progress & Quality
- Project surfaces require selected project context; when missing, users are routed to Project Selection

### Document governance
- Blueprint documents can be checked for readiness before establishing a governing baseline
- Governing baseline (locking) is explicit, not implied
- Version history, version tree, and compare views exist in the current repo

## Navigation

- `README.md` — high-level product orientation
- `docs/architecture/README.md` — architecture canon (controlling authority)
- `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` — terminology policy
- `docs/guides/AI_AGENT_START_HERE.md` — mandatory agent guardrails
- `docs/mvp/MVP_GOLDEN_PATH.md` — official current MVP sequence
- `docs/mvp/Development_Tracker_MVP.md` — current implementation status tracking
- `docs/guides/canonical_quickstart.md` — install/run/test path

## Non-negotiables

- Governance-first: drafting is downstream of governance and control.
- Document-first: decisions should survive as durable documents.
- Greenlight before commitment: concept choice is governed.
- Governing baseline before drafting: no draft generation without a readiness-checked governing baseline.
- Originality-safe style: parameterized, not imitative.
- Terminology policy: follow `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` for all visible naming.
