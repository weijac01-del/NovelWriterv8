---
id: DOC-CONTRIBUTING
type: policy
status: active
version: v1.0
created: 2025-01-28
updated: 2025-01-28
depends_on:
  - DOC-FILE-MANAGEMENT
tags: [contributing, governance]
provenance:
  source: generated
  rights: owned
summary: Contribution guidelines for ingesting corpora and creating packets.
---

# Contributing

## Principles

- **Traceability first**: every artifact must list inputs and provenance.
- **Immutable outputs**: drafts, specs, and exports are write-once; revisions create new versions.
- **Originality safety**: do not ingest copyrighted content for generation unless rights are explicit.

## Adding corpora or packets

1. Use the CLI ingestion workflow (`novelwriter ingest ...`).
2. Provide provenance and rights fields.
3. Ensure tags and summary are present.
4. Register the artifact in the appropriate MANIFEST and INDEX.

## Schema changes

- Update Pydantic model, regenerate JSON schema, update schema registry.
- Add or update golden example files under `03_PIPELINE/schemas/examples/`.
- Run `pytest` to validate.
