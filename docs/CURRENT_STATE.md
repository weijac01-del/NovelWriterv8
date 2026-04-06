# CURRENT_STATE

This file is the authoritative current implementation truth for NovelWriter.

Use it for what is live now. Do not use it for architecture canon, roadmap ideas, or historical context.

## Scope

- Covers: implemented repo surfaces, operational modes, live documentation authority, and explicit non-real items.
- Does not cover: architecture canon in `docs/architecture/`, open issue tracking in `docs/ACTIVE_ISSUES.md`, or historical/archive material.

## Last verified

- Commit: `953d694`
- Verified on: `2026-04-03`
- Basis: direct repo inspection of `src/`, `frontend/`, `tests/`, `scripts/`, `.github/`, and contributor-facing docs.

## What is true now

- NovelWriter is a governed, document-first repository with a Python backend and a React frontend.
- `docs/architecture/` is the controlling architecture canon.
- This file is the only authoritative current-state doc. `docs/ACTIVE_ISSUES.md` is the only authoritative open-issues doc.
- The repo now includes `docs/status/DOC_IMPACT.yaml` and `scripts/check_doc_impact.py` for documentation-governance enforcement.

## Implemented now

- Backend runtime: the repo contains FastAPI-backed project, workflow, artifact, workstation, analytics, evaluation, repair, export, and execution endpoints under `src/novelwriter/`.
- Frontend control plane: the React/Vite app exposes Project Selection, new project setup, Workflow launch/history/detail, Project Overview, Documents browser/detail, editor, compare, Planning Board, Writing Studio, Progress & Quality, search, and settings routes.
- Blueprint editing: `novel_spec` now ships with a writer-facing `Blueprint Editor` profile and a real guided Blueprint surface in both EditorPage and Writing Studio. The guided surface covers premise/positioning, story structure, cast, world rules, chapter outline, story controls, revision/export posture, and readiness-linked field jumps while keeping Advanced Source secondary.
- Readiness routing: Blueprint readiness issues now point back to concrete guided controls when the field is writer-editable and reserve advanced/source fallback for explicitly technical metadata only.
- Blueprint detail framing: Document Detail now presents Blueprint Summary, story controls, world/continuity, and Blueprint entry actions in writer-facing language, with source data remaining secondary.
- Terminology alignment has advanced on several key writer-facing surfaces (for example Workflow/Workflows labels on primary workflow views and canonical Blueprint guided-field labels such as Story Structure Framework, Series Plan, Story Facts, Setups & Payoffs, and Open Threads), with additional drift cleanup still ongoing.
- Fail-closed display labels: all 20+ display label formatters now return `[Unknown X: key]` warning labels for unmapped backend values instead of silently title-casing raw keys. `sanitizeFallback()` now distinguishes between null/missing (`[Not available]`) and explicit `"unknown"` (`[Unknown]`).
- Fail-closed lock behavior: `editorStore.isLocked` now treats any `lock_status` value other than `'unlocked'` as locked (fail-closed), preventing edits to artifacts with unrecognized lock states.
- Fail-closed mode hydration: `modeStore` no longer marks `hydrated: true` when using a fallback policy without real API data, preventing downstream components from treating guessed governance posture as confirmed truth.
- Fail-closed governance badges: unknown freshness/reconcile/severity states now render with `warning` styling instead of neutral gray, making unrecognized governance states visually urgent rather than benign.
- Provisional project records: `appStore.normalizeProjectRecord` now uses `'unknown'` status (not `'active'`) and appends `[loading]` to project titles when constructing provisional records from an ID alone.
- Terminology alignment has been remediated across the audited primary writer-facing surfaces, including current workflow, governance, planning, editor, and document views. This repo state no longer treats prior drift fixes such as Revision → Version, Scorecard → Editorial Assessment, execution → workflow, pipeline → workflow, Workspace hub → Writing Studio, Gate → Readiness, Reconcile → Review, and Dependency Impact → Documents Affected as unresolved work, but terminology should continue to be verified as new surfaces are added.
- Governance/runtime controls: centralized mode policy, governance propagation, evaluation, repair, source-intelligence, and truth-guardrail code paths are present and covered by targeted tests.
- Operational modes: `hybrid` is the default supported mode and `quick_draft` is the supported constrained mode.
- Validation surface: backend pytest coverage, frontend Vitest coverage, TypeScript build, lint commands, and CI jobs are present in repo.

## Not yet real now

- The older doc surfaces previously referenced under `docs/guides/`, `docs/product/`, `docs/project-instructions/`, and `docs/mvp/` do not exist in the live repo and are not authoritative.
- `heavy_outliner`, `discovery`, and `series` remain canon-defined but deferred, not operational modes.
- Internal technical route and checkpoint names such as `/workstation`, `spec`, `lock`, and `qa` still exist behind the product as permitted by §8, while audited writer-facing surfaces use canonical terminology (Blueprint, Story Controls, Editorial Review, Version, Advanced Source, Writing Studio, Readiness).

## Current implementation lane

- Active lane: keep the project-first web control plane aligned to the governed document model, preserve Hybrid and Quick Draft as the operational modes, enforce anti-fake-state and project-context guardrails, and keep contributor truth centralized in a single current-state doc plus a single active-issues doc.
