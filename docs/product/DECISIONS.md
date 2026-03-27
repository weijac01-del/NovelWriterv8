---
id: DOC-DECISIONS
type: log
status: active
version: v1.0
created: 2025-01-28
updated: 2025-01-28
depends_on: []
tags: [decisions]
provenance:
  source: generated
  rights: owned
summary: Decision log for NovelWriter implementation choices.
---

# Decision Log

## 2025-01-28

- **Stack**: Python with Pydantic v2, Typer CLI, pytest, ruff, black.
- **Packaging**: `pyproject.toml` with a console script `novelwriter`.
- **Schema authority**: JSON Schema exports stored under `03_PIPELINE/schemas/` with a registry in `03_PIPELINE/SCHEMA_REGISTRY.json`.
- **Vault policy**: PDFs remain as static corpora; ingestion records metadata only.
