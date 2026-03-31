---
id: DOC-CONTRIBUTING
type: policy
status: active
version: v1.2
created: 2025-01-28
updated: 2026-03-31
depends_on:
  - DOC-FILE-MANAGEMENT
tags: [contributing, governance]
provenance:
  source: generated
  rights: owned
summary: Contribution guidelines for working on NovelWriter without drifting from the governed, project-first product model.
---

# Contributing

## Required reading before contributing

Before making changes, read these in order:

1. [`README.md`](README.md) — current top-level product story and surface model
2. [`docs/architecture/README.md`](docs/architecture/README.md) — controlling architecture canon
3. [`docs/guides/AI_AGENT_START_HERE.md`](docs/guides/AI_AGENT_START_HERE.md) — contributor operating rules
4. [`docs/product/PRODUCT_FOUNDATION.md`](docs/product/PRODUCT_FOUNDATION.md) — product thesis and invariants
5. [`docs/product/SYSTEM_WORKFLOW.md`](docs/product/SYSTEM_WORKFLOW.md) — governed lifecycle
6. [`docs/mvp/Development_Tracker_MVP.md`](docs/mvp/Development_Tracker_MVP.md) — active implementation truth hub

If you need historical context, treat dated audits and old planning docs as historical evidence only.

## Principles

- **Traceability first:** every meaningful document and decision should remain inspectable.
- **Project-first control plane:** project-facing work should respect explicit current-project context.
- **Blueprint governance before drafting:** do not bypass readiness or governing-baseline behavior.
- **Editorial Review gates are blocking:** failures do not become optional warnings.
- **Revision is structured:** changes should create traceable new versions or revision records.
- **Visible language follows canon:** use Blueprint, Document, Writing Studio, Planning Board, Editorial Review, and Progress & Quality in contributor-facing copy.
- **Vision vs. current reality:** do not collapse canon, current implementation truth, MVP compatibility, historical context, and future ambition.

## Adding corpora or packets

1. Use the CLI ingestion workflow (`novelwriter ingest ...`).
2. Provide provenance and rights fields.
3. Ensure tags and summaries are present.
4. Register new durable materials in the appropriate manifest/index layers when required.

## Schema changes

- Update the authoritative runtime model.
- Regenerate or realign exported schema/examples.
- Update affected docs that act as current-truth or contributor guidance.
- Run the relevant validation and report exactly what happened.

## Code and doc changes

- Preserve the governed lifecycle: research → concept → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export.
- Preserve the project-first surface model and current-project context rules.
- Do not reintroduce stale route names or obsolete surface hierarchies into contributor-facing docs.
- If you touch truth docs, keep canon/current reality/historical/future layers explicit.

## Local development setup

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
```

### Canonical commands

```bash
make backend
make frontend
make dev
make test
make test-frontend
make lint
```

Equivalent direct commands are available under `scripts/run`, `scripts/dev`, and `scripts/test`.
