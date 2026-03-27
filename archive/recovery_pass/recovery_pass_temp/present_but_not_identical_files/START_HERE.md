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

## Quickstart

1. Install dependencies (see `pyproject.toml`).
2. Run tests:
   - `pytest`
3. Run a smoke run:
   - `novelwriter smoke`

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
