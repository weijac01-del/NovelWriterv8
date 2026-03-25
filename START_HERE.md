---
id: DOC-START-HERE
type: policy
status: active
version: v1.0
created: 2025-01-28
updated: 2025-01-28
depends_on:
  - DOC-PROJECT-INSTRUCTIONS
  - DOC-PROJECT-OVERVIEW
  - DOC-FILE-MANAGEMENT
  - DOC-CHECKLIST
tags: [entrypoint, overview]
provenance:
  source: generated
  rights: owned
summary: Root entrypoint for the NovelWriter MVP implementation and how it maps to the project instructions.
---

# START HERE (Repository Entry)

This repository now includes a working MVP scaffold for the **variable-first novel-generation pipeline** described in `/Project Instructions`. The original project documents remain intact and authoritative.

## Canonical references (unchanged)

- `/Project Instructions/START HERE README.md`
- `/Project Instructions/Project Overview.md`
- `/Project Instructions/File Management System (AI-Optimized).md`
- `/Project Instructions/Checklist and Status.md`

## What exists now

- **Canonical folder structure** (00–99) with README/INDEX/MANIFEST files per folder.
- **M0 schema foundation** (Pydantic models + JSON Schema exports + golden examples + tests).
- **CLI entrypoint** (`novelwriter`) with a smoke run command to validate basic wiring.
- **Automation stubs** for schema export and manifest regeneration (documented).
- **Narrative Runtime Core** across:
  - context engineering runtime (`src/novelwriter/context_engine.py`)
  - durable graph orchestration (`src/novelwriter/orchestrator.py`)
  - hierarchical arc/chapter/scene/beat execution (`src/novelwriter/scene_engine.py`)
  - evidence-grounded QA evaluators (`src/novelwriter/eval_engine.py`)
  - bounded repair and regression checks (`src/novelwriter/repair_engine.py`)
  - continuity ledger v2 with propose→validate→commit (`src/novelwriter/continuity_ledger.py`)
  - editorial control plane inspectors/reporting (`src/novelwriter/editorial.py`)

## Quickstart

1. Install dependencies (see `pyproject.toml`).
2. Run tests:
   - `pytest`
3. Run a smoke run:
   - `novelwriter smoke`
4. Run narrative runtime pipeline:
   - `novelwriter run-pipeline --pipeline full --project-id PROJ-001`
5. Inspect editorial control plane:
   - `novelwriter editorial-checkpoints`
   - `novelwriter editorial-run-report --checkpoint-id <checkpoint_id>`
6. Run the local web control plane:
   - `python -m pip install -e ".[dev,web]"`
   - `novelwriter serve --host 127.0.0.1 --port 8000`
   - open `http://127.0.0.1:8000`

## Web control plane architecture (local-first)

- Backend: `src/novelwriter/web/app.py` (FastAPI app wrapping existing runtime modules).
- Frontend shell: `src/novelwriter/web/static/` (`index.html`, `style.css`, `app.js`).
- Runtime integration points:
  - orchestrator execution (`ExecutionEngine`, `PipelineFactory`)
  - evaluator/benchmark (`EvalHarness`, `BenchmarkFixtures`)
  - editorial/reporting (`RunInspector`, `ContextBundleInspector`, `HTMLReportGenerator`)
  - live run updates via SSE (`GET /api/runs/{run_id}/events`)
  - persisted packet/spec artifact editing with lock/revision APIs (`/api/artifacts/*`)
- Tests:
  - `tests/test_web_app.py` for API routes and control-plane surface smoke coverage.

## Navigation

- `INDEX.md` — root navigation map.
- `03_PIPELINE/schemas/` — canonical schemas + examples.
- `08_AUTOMATIONS/` — scripts and workflow notes.
- `00_ADMIN/` — decisions, changelog, policies.

## Non-negotiables enforced

- Variable-first: Novel Spec is locked before drafts.
- Traceability: all artifacts include provenance + version metadata.
- Versioning: immutable outputs and pointer files.
- Originality-safe: style is parameterized, no author imitation.
