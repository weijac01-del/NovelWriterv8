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
summary: Root entrypoint for the current NovelWriter MVP, including the gated Workflow and control-plane reality.
---

# START HERE (Repository Entry)

This repo now contains a **real MVP implementation surface** for the NovelWriter governed writing system described in `docs/architecture/` and `docs/project-instructions/`.

The original project documents remain authoritative for long-term vision.
This file exists to orient a contributor or AI agent to **current repo reality**.

## Canonical references

- `docs/architecture/README.md` — architecture canon (controlling authority)
- `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` — terminology policy
- `docs/project-instructions/START HERE README.md`
- `docs/project-instructions/Project Overview.md`
- `docs/project-instructions/File Management System (AI-Optimized).md`
- `docs/project-instructions/Checklist and Status.md`

## What exists now

### Product and workflow layer
- Root product-definition docs, architecture canon docs, and MVP docs.
- Governed, document-first system with three modes: **Workflow** (guided progression), **Writing Studio** (full control), **Quick Draft** (constrained auxiliary).
- Canonical staged lifecycle centered on research, concept, greenlight, Blueprint, governing baseline, plan, draft, continuity, Editorial Review, revision, and export.
- Explicit separation between current reality, MVP, and Perfect.

### Runtime layer
- `src/novelwriter/golden_path.py` implements the MVP Golden Path.
- The Golden Path now supports a **two-phase flow**:
  - prepare concepts,
  - then continue from a human concept greenlight.
- CLI support exists for smoke runs, pipeline execution, Golden Path execution, evaluation, benchmarking, export, provider listing, research, ingest, and editorial reporting.

### Control-plane layer
- FastAPI backend in `src/novelwriter/web/app.py`.
- React frontend (Writing Studio surfaces) in `frontend/`.
- Golden Path web flow with:
  - launch,
  - concept greenlight,
  - progress view,
  - results view.
- Document surfaces for:
  - browse,
  - detail,
  - edit,
  - readiness check,
  - readiness check + governing baseline,
  - lock/unlock,
  - history,
  - version tree,
  - diff.
- Analytics pages and endpoints.

### Evaluation and export layer
- Editorial Review and evaluator infrastructure in `src/novelwriter/eval_engine.py`.
- Export support including EPUB packaging.
- Pipeline analytics and Editorial Review trend tracking.

## What the MVP currently proves

NovelWriter currently proves that a user can:
1. start a Golden Path project,
2. get multiple concept candidates,
3. greenlight one concept,
4. continue into Blueprint generation,
5. run a readiness check and establish a governing baseline for the Blueprint,
6. draft under governed constraints,
7. produce continuity and Editorial Review documents,
8. optionally run revision,
9. and export a traceable bundle.

## What is still incomplete or partial

The repo is materially stronger than an early scaffold, but it is not the finished product.
The most important remaining gaps visible in the current repo are:

- the Golden Path wizard still lacks a true **Blueprint review/edit step before downstream execution**,
- live progress updating in the frontend is still incomplete,
- export download behavior from the UI is still incomplete,
- planning visibility inside the run flow is still limited,
- AI-powered drafting is not yet the standard default drafting path,
- some top-level onboarding docs still lag behind implementation reality.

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
- Main workflow route is `/new-run`
- Additional surfaces include dashboard, projects, project detail, documents, editor, compare, analytics, and settings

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
- `docs/mvp/Development_Tracker_MVP.md` — current near-term status tracking
- `docs/guides/canonical_quickstart.md` — install/run/test path
- `docs/architecture/frontend_workstation_audit.md` — current Writing Studio assessment
- `docs/mvp/updated_mvp_execution_plan.md` — practical next-step plan

## Non-negotiables

- Governance-first: drafting is downstream of governance and control.
- Document-first: decisions should survive as durable documents.
- Greenlight before commitment: concept choice is governed.
- Governing baseline before drafting: no draft generation without a readiness-checked governing baseline.
- Originality-safe style: parameterized, not imitative.
- Terminology policy: follow `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` for all visible naming.
