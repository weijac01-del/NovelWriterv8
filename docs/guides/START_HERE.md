---
id: DOC-START-HERE
type: policy
status: active
version: v1.1
created: 2025-01-28
updated: 2026-03-26
depends_on:
  - DOC-PROJECT-INSTRUCTIONS
  - DOC-PROJECT-OVERVIEW
  - DOC-FILE-MANAGEMENT
  - DOC-CHECKLIST
tags: [entrypoint, overview]
provenance:
  source: generated
  rights: owned
summary: Root entrypoint for the current NovelWriter MVP, including the gated Golden Path and control-plane reality.
---

# START HERE (Repository Entry)

This repo now contains a **real MVP implementation surface** for the NovelWriter pipeline described in `docs/project-instructions/`.

The original project documents remain authoritative for long-term vision.
This file exists to orient a contributor or AI agent to **current repo reality**.

## Canonical references

- `docs/project-instructions/START HERE README.md`
- `docs/project-instructions/Project Overview.md`
- `docs/project-instructions/File Management System (AI-Optimized).md`
- `docs/project-instructions/Checklist and Status.md`

## What exists now

### Product and workflow layer
- Root product-definition docs and MVP docs.
- Canonical staged lifecycle centered on research, concept, greenlight, spec, lock, plan, draft, continuity, QA, revision, and export.
- Explicit separation between current reality, MVP, and Perfect.

### Runtime layer
- `src/novelwriter/golden_path.py` implements the MVP Golden Path.
- The Golden Path now supports a **two-phase flow**:
  - prepare concepts,
  - then continue from a human concept greenlight.
- CLI support exists for smoke runs, pipeline execution, Golden Path execution, evaluation, benchmarking, export, provider listing, research, ingest, and editorial reporting.

### Control-plane layer
- FastAPI backend in `src/novelwriter/web/app.py`.
- React frontend in `frontend/`.
- Golden Path web flow with:
  - launch,
  - concept greenlight,
  - progress view,
  - results view.
- Artifact surfaces for:
  - browse,
  - detail,
  - edit,
  - validate,
  - validate-lock,
  - lock/unlock,
  - history,
  - lineage,
  - diff.
- Analytics pages and endpoints.

### Evaluation and export layer
- QA and evaluator infrastructure in `src/novelwriter/eval_engine.py`.
- Export support including EPUB packaging.
- Pipeline analytics and QA trend tracking.

## What the MVP currently proves

NovelWriter currently proves that a user can:
1. start a Golden Path run,
2. get multiple concept candidates,
3. greenlight one concept,
4. continue into spec generation,
5. validate and lock a spec,
6. draft under locked constraints,
7. produce continuity and QA artifacts,
8. optionally run revision,
9. and export a traceable bundle.

## What is still incomplete or partial

The repo is materially stronger than an early scaffold, but it is not the finished product.
The most important remaining gaps visible in the current repo are:

- the Golden Path wizard still lacks a true **spec review/edit step before downstream execution**,
- live progress updating in the frontend is still incomplete,
- export download behavior from the UI is still incomplete,
- planning visibility inside the run flow is still limited,
- AI-powered drafting is not yet the standard default drafting path,
- some top-level onboarding docs still lag behind implementation reality.

## Quickstart

1. Read `README.md`.
2. Read `docs/guides/AI_AGENT_START_HERE.md`.
3. Read `docs/mvp/MVP_GOLDEN_PATH.md` and `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`.
4. Use `docs/guides/canonical_quickstart.md` for install, run, and test instructions.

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
- Main workflow route is `/new-run`
- Additional surfaces include dashboard, runs, run detail, artifacts, editor, compare, analytics, and settings

### Artifact governance
- Spec artifacts can be validated before lock
- Locking is explicit, not implied
- Revision history, lineage, and compare views exist in the current repo

## Navigation

- `README.md` — high-level product orientation
- `docs/guides/AI_AGENT_START_HERE.md` — mandatory agent guardrails
- `docs/mvp/MVP_GOLDEN_PATH.md` — official current MVP sequence
- `docs/mvp/Development_Tracker_MVP.md` — current near-term status tracking
- `docs/guides/canonical_quickstart.md` — install/run/test path
- `docs/architecture/frontend_workstation_audit.md` — current workstation assessment
- `docs/mvp/updated_mvp_execution_plan.md` — practical next-step plan

## Non-negotiables

- Variable-first: drafting is downstream of control.
- Artifact-first: decisions should survive as durable artifacts.
- Greenlight before commitment: concept choice is governed.
- Lock before drafting: no draft generation without validated lock.
- Originality-safe style: parameterized, not imitative.
