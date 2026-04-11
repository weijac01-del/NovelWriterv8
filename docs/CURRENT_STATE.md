# CURRENT_STATE

This file is the authoritative current implementation truth for NovelWriter.

Use it for what is live now. Do not use it for architecture canon, roadmap ideas, or historical context.

## Scope

- Covers: implemented repo surfaces, operational modes, live documentation authority, and explicit non-real items.
- Does not cover: architecture canon in `docs/architecture/`, open issue tracking in `docs/ACTIVE_ISSUES.md`, or historical/archive material.

## Last verified

- Commit: `b48b2c5`
- Verified on: `2026-04-09`
- Basis: direct repo inspection of `src/`, `frontend/`, `tests/`, `scripts/`, `.github/`, and contributor-facing docs.

## What is true now

- NovelWriter is a governed, document-first repository with a Python backend and a React frontend.
- `docs/architecture/` is the controlling architecture canon.
- This file is the only authoritative current-state doc. `docs/ACTIVE_ISSUES.md` is the only authoritative open-issues doc.
- The repo now includes `docs/status/DOC_IMPACT.yaml` and `scripts/check_doc_impact.py` for documentation-governance enforcement.

## Implemented now

- Backend runtime: the repo contains FastAPI-backed project, workflow, artifact, workstation, analytics, evaluation, repair, export, and execution endpoints under `src/novelwriter/`.
- Frontend control plane: the React/Vite app exposes Project Selection, new project setup, Workflow launch/detail, Project Overview (project dashboard), Blueprint (novel design surface), Writing Studio (document editing with binder search), Planning Board, Export (readiness and packaging), search, and settings as the primary navigation surfaces. Workflow History, Documents browser/detail, Progress & Quality remain accessible as child/detail routes but are no longer top-level project pages. The project-level sidebar rail is hidden entirely when no project is selected. The topbar is a minimal contextual strip (40px) showing only the command palette trigger and project badge — the surface label was removed (active rail highlight communicates the current surface). The collapsed sidebar rail width is 64px with vertically stacked brand mark and toggle. Stale/invalid project IDs are automatically cleared with a toast notification and redirect to project selection.
- Blueprint editing: `novel_spec` now ships with a writer-facing `Blueprint Editor` profile and a real guided Blueprint surface in both EditorPage and Writing Studio. The guided surface covers premise/positioning, story structure, cast, world rules, chapter outline, story controls, revision/export posture, and readiness-linked field jumps while keeping Advanced Source secondary.
- Readiness routing: Blueprint readiness issues now point back to concrete guided controls when the field is writer-editable and reserve advanced/source fallback for explicitly technical metadata only.
- Blueprint detail framing: Document Detail now presents Blueprint Summary, story controls, world/continuity, and Blueprint entry actions in writer-facing language, with source data remaining secondary.
- Terminology alignment has advanced on several key writer-facing surfaces (for example Workflow/Workflows labels on primary workflow views and canonical Blueprint guided-field labels such as Story Structure Framework, Series Plan, Story Facts, Setups & Payoffs, and Open Threads), with additional drift cleanup still ongoing.
- Fail-closed display labels: all 20+ display label formatters now return `[Unknown X: key]` warning labels for unmapped backend values instead of silently title-casing raw keys. `sanitizeFallback()` distinguishes between null/missing (returns the plain string `'Not available'`) and explicit `"unknown"` (returns the plain string `'Status unknown'`). These are writer-facing English strings, distinct from the bracketed `[Unknown X: key]` diagnostic pattern used in the type-aware formatters.
- Fail-closed lock behavior: `editorStore.isLocked` now treats any `lock_status` value other than `'unlocked'` as locked (fail-closed), preventing edits to artifacts with unrecognized lock states.
- Fail-closed mode hydration: `modeStore` no longer marks `hydrated: true` when using a fallback policy without real API data, preventing downstream components from treating guessed governance posture as confirmed truth.
- Fail-closed editor rendering: EditorPage and Writing Studio block guided Blueprint/manuscript editing when document source JSON is invalid, and BlueprintGuidedEditor now blocks only on missing core editor/profile structure that the runtime contract actually guarantees instead of synthesizing full fallback state.
- Fail-closed project/mode context: provisional string-only project selection no longer creates a resolved `currentProjectRecord`, `useResolvedProject` stays in `resolving` until the project query returns real data, and shared mode surfaces now show polished pending/planned copy instead of silently rendering Hybrid or exposing bracketed diagnostic placeholders.
- Fail-closed document/detail/runtime metadata: Document Detail, Writing Studio, and backend artifact/runtime-control responses now surface missing lock/provenance/option/dependency metadata with writer-facing blocked/repair guidance instead of benign unlocked/default/review-complete fallbacks or raw debug copy.
- Fail-closed governance badges: unknown freshness/reconcile/severity states now render with `warning` styling instead of neutral gray, making unrecognized governance states visually urgent rather than benign.
- Provisional project context: string-only project selection now preserves `currentProjectId` / `currentProjectTitle` for routing while leaving `currentProjectRecord` null until a real project record is fetched.
- Terminology alignment has been completed across all audited writer-facing surfaces as of the 2026-04-06 audit pass. All confirmed violations have been resolved, including: Revision → Version, Scorecard → Editorial Assessment, execution → workflow, pipeline → workflow, Workspace hub → Writing Studio, Gate → Readiness, Reconcile → Review, Version Chain → Version History, Dependency Impact → Documents Affected, raw backend status keys in badge components (queue state, QA gate, continuity proposal, revision task), "Check for Issues" → "Run Readiness Check", "validate" → "confirm completeness" in writer-facing helper copy, "System details" → "Workflow Details" in the Writing Studio stage rail, internal planning model key (`scene_plan`) guarded from direct writer exposure, and workflow status badge suppressed when data is not yet loaded. New display-label formatters (`formatProposalStatus`, `formatRevisionTaskStatus`, `formatPlanningModel`) were added and covered by tests. Test fixtures have been updated to match.
- Governance/runtime controls: centralized mode policy, governance propagation, evaluation, repair, source-intelligence, and truth-guardrail code paths are present and covered by targeted tests.
- Operational modes: `hybrid` is the default supported mode and `quick_draft` is the supported constrained mode.
- Validation surface: backend pytest coverage, frontend Vitest coverage, TypeScript build, lint commands, and CI jobs are present in repo.
- Export release-flow: Export blocker routing is deterministic via `exportBlockerModel.ts` — each blocker is classified by source metadata (handoff, release_state, governance) into a typed category with an owning surface, resolve route, and action hint. No routing relies on regex matching of human-readable text. Governance blocking reasons are always hard blockers (never warnings). Export action checkpoint resolution uses `active_checkpoint_id` from the workstation graph, never array-position fallback. Dashboard progress stages and chapter counts derive from governed chapter packets (queue state, release state) rather than raw `chapter_draft` artifact counting, with a fallback to artifacts only when no packets exist.
- Child document save: the backend `save_child_document` endpoint now auto-populates `metadata` and `parent_blueprint_id` when missing, and merges incoming content fields with existing document state, so frontend callers can send partial payloads containing only content fields. Child document mutations use `retry: false` to prevent React Query from auto-retrying failed saves.
- Error surface utility: `frontend/src/utils/errorSurface.ts` provides `classifyError()` which maps API errors and network failures to typed user-friendly messages (`save_failed`, `fetch_failed`, `feature_unavailable`, `missing_project`, `invalid_payload`, `unknown`) with retry hints.

## Not yet real now

- The older doc surfaces previously referenced under `docs/guides/`, `docs/product/`, `docs/project-instructions/`, and `docs/mvp/` do not exist in the live repo and are not authoritative.
- `heavy_outliner`, `discovery`, and `series` remain canon-defined but deferred, not operational modes.
- Internal technical route and checkpoint names such as `/workstation`, `spec`, `lock`, and `qa` still exist behind the product as permitted by §8, while audited writer-facing surfaces use canonical terminology (Blueprint, Story Controls, Editorial Review, Version, Advanced Source, Writing Studio, Readiness).

## Current implementation lane

- Active lane: keep the project-first web control plane aligned to the governed document model, preserve Hybrid and Quick Draft as the operational modes, enforce anti-fake-state and project-context guardrails, and keep contributor truth centralized in a single current-state doc plus a single active-issues doc.
