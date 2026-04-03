# CURRENT_STATE

This file is the authoritative current implementation truth for NovelWriter.

Use it for what is live now. Do not use it for architecture canon, roadmap ideas, or historical context.

## Scope

- Covers: implemented repo surfaces, operational modes, live documentation authority, and explicit non-real items.
- Does not cover: architecture canon in `docs/architecture/`, open issue tracking in `docs/ACTIVE_ISSUES.md`, or historical/archive material.

## Last verified

- Commit: `9b07b8ea1bfc0d66df346a57a6f66d72fcff6cf6`
- Verified on: `2026-04-02`
- Basis: direct repo inspection of `src/`, `frontend/`, `tests/`, `scripts/`, `.github/`, and contributor-facing docs.

## What is true now

- NovelWriter is a governed, document-first repository with a Python backend and a React frontend.
- `docs/architecture/` is the controlling architecture canon.
- This file is the only authoritative current-state doc. `docs/ACTIVE_ISSUES.md` is the only authoritative open-issues doc.
- The repo now includes `docs/status/DOC_IMPACT.yaml` and `scripts/check_doc_impact.py` for documentation-governance enforcement.

## Implemented now

- Backend runtime: the repo contains FastAPI-backed project, workflow, artifact, workstation, analytics, evaluation, repair, export, and execution endpoints under `src/novelwriter/`.
- Frontend control plane: the React/Vite app exposes Project Selection, new project setup, Workflow launch/history/detail, Project Overview, Documents browser/detail, editor, compare, Planning Board, Writing Studio, Progress & Quality, search, and settings routes.
- The Novel Blueprint editor now has a writer-facing guided surface for premise/positioning, story structure, cast, world/continuity, chapter outline, story controls, and readiness; internal shell sections are no longer primary guided-editing content.
- Advanced JSON/source editing remains available, but it is explicitly secondary to the guided Blueprint editor.
- The document detail and Writing Studio surfaces now emphasize writer task flow, linked-document impact, and Blueprint editing posture more than raw metadata presentation.
- Governance/runtime controls: centralized mode policy, governance propagation, evaluation, repair, source-intelligence, and truth-guardrail code paths are present and covered by targeted tests.
- Operational modes: `hybrid` is the default supported mode and `quick_draft` is the supported constrained mode.
- Validation surface: backend pytest coverage, frontend Vitest coverage, TypeScript build, lint commands, and CI jobs are present in repo.

## Not yet real now

- The older doc surfaces previously referenced under `docs/guides/`, `docs/product/`, `docs/project-instructions/`, and `docs/mvp/` do not exist in the live repo and are not authoritative.
- `heavy_outliner`, `discovery`, and `series` remain canon-defined but deferred, not operational modes.
- Internal technical route and checkpoint names such as `/workstation`, `spec`, `lock`, and `qa` still exist even where writer-facing canon prefers product-language labels.

## Current implementation lane

- Active lane: keep the project-first web control plane aligned to the governed document model, preserve Hybrid and Quick Draft as the operational modes, enforce anti-fake-state and project-context guardrails, and keep contributor truth centralized in a single current-state doc plus a single active-issues doc.
