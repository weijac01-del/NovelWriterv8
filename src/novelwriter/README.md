# Backend Source Map

This file is a local wayfinding map for `src/novelwriter/`.

## Purpose

This package contains the Python backend for NovelWriter. It implements backend truth and contract behavior, but it does not override architecture canon.

## High-level areas

Representative seams include:
- `web/` — HTTP app, route handling, static serving, and web-facing orchestration
- `composition/` — chapter composition, refresh, provenance, run/snapshot records, and read models
- `content_pipeline/` — governed content loading/building
- `imports/` — import-specific logic
- `repair/`, `editorial/`, `eval_engine/`, `providers/`, `orchestrator/` — supporting backend systems
- `models.py` — core schema entities and record definitions

## High-risk files

The following files require extra care because they are large or cross-cutting:

- `web/app.py`
- `models.py`

Before editing either one, determine whether the work should instead happen in a narrower seam.

## Backend law

- Surface ownership must remain strict.
- Unknown or unmapped states must fail closed or surface explicit degraded truth.
- Compatibility behavior must not silently become canonical behavior.
- Current implementation claims must match `docs/CURRENT_STATE.md`.

## Before making backend changes

Determine whether the task affects:
- route contracts
- schema entities
- persistence/read models
- composition/provenance lineage
- governed content/runtime control loading
- compatibility-only behavior

Then read only the governing docs proportionate to that scope, following `AGENTS.md`.

## Validation expectation

At minimum, run targeted backend tests for touched areas.

Run broader validation whenever you change:
- route contracts
- schema entities
- persistence behavior
- composition/provenance logic
- shared helpers used across multiple surfaces
