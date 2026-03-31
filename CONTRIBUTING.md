---
id: DOC-CONTRIBUTING
type: policy
status: active
version: v1.1
created: 2025-01-28
updated: 2026-03-26
depends_on:
  - DOC-FILE-MANAGEMENT
tags: [contributing, governance]
provenance:
  source: generated
  rights: owned
summary: Contribution guidelines for ingesting corpora and creating packets.
---

# Contributing

## Required Reading Before Contributing

Before making any changes to this repository, read the foundational documents in this order:

1. [`README.md`](README.md) — project overview and navigation.
2. [`docs/guides/AI_AGENT_START_HERE.md`](docs/guides/AI_AGENT_START_HERE.md) — mandatory rules (applies to humans too).
3. [`docs/product/PRODUCT_FOUNDATION.md`](docs/product/PRODUCT_FOUNDATION.md) — product thesis, architecture, and non-negotiable principles.
4. [`docs/product/SYSTEM_WORKFLOW.md`](docs/product/SYSTEM_WORKFLOW.md) — canonical workflow lifecycle.
5. [`docs/mvp/Development_Tracker_MVP.md`](docs/mvp/Development_Tracker_MVP.md) — current MVP status and priorities.

This reading ensures your contribution aligns with the product architecture and does not inadvertently weaken the workflow design.

## Principles

- **Traceability first**: every document must list inputs and provenance.
- **Immutable outputs**: drafts, blueprints, and exports are write-once; revisions create new versions.
- **Originality safety**: do not ingest copyrighted content for generation unless rights are explicit.
- **Project-first entry, Blueprint-governed work**: app entry is project-first, and project-scoped surfaces should respect explicit current-project context.
- **Blueprint-first**: the current MVP guided workflow still enforces readiness check and governing baseline before drafting. Do not bypass this compatibility path.
- **Editorial review gates are blocking**: failed editorial review checks prevent workflow progression, not just log warnings.
- **Vision vs. reality**: preserve the distinction between what exists now and what the system aspires to become.

> **Terminology policy:** Writer-facing visible language uses canonical product terms
> (document, blueprint, workflow, version, editorial review). Internal code identifiers
> and class names retain their technical names. See `docs/architecture/` for the controlling
> architecture canon.

## Adding corpora or packets

1. Use the CLI ingestion workflow (`novelwriter ingest ...`).
2. Provide provenance and rights fields.
3. Ensure tags and summary are present.
4. Register the document in the appropriate MANIFEST and INDEX.

## Schema changes

- Update Pydantic model, regenerate JSON schema, update schema registry.
- Add or update golden example files under `03_PIPELINE/schemas/examples/`.
- Run `pytest` to validate.

## Code changes

- Verify your change preserves the governed lifecycle (research → concept → Blueprint → readiness check → governing baseline → plan → draft → Editorial Review → revision → export).
- Verify your change does not bypass project selection, Blueprint governance, editorial review gates, or traceability requirements.
- Run the relevant backend/frontend checks before submitting and report exactly what you ran.
- Reference the relevant milestone (M0–M7) and workflow document for your change.

## Local Development Setup

```bash
# from repository root
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
```

### Canonical commands

```bash
# backend web control plane
make backend

# frontend dev server (new terminal)
make frontend

# run both backend + frontend together
make dev

# tests
make test

# frontend tests
make test-frontend
```

Equivalent direct commands are available via scripts under `scripts/run`, `scripts/dev`, and `scripts/test`.
