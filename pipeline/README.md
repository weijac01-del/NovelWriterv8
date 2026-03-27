# Pipeline Artifacts

This directory contains the numbered pipeline stage directories that hold runtime artifacts, schemas, and scaffolding for the NovelWriter production pipeline.

| Directory | Stage | Purpose |
|-----------|-------|---------|
| `00_ADMIN/` | Admin | Governance, policies, decision log |
| `01_CORPUS_STATIC/` | Corpus | Static corpora vault (metadata-only in MVP) |
| `02_CORPUS_RUNS/` | Corpus | Run-specific packets and inputs |
| `03_PIPELINE/` | Pipeline | Schema registry, validators, and example artifacts |
| `04_SPECS/` | Specs | Novel Specs (locked, versioned) |
| `05_DRAFTS/` | Drafts | Drafts and chapter packets |
| `06_EXPORTS/` | Exports | Export bundles, checkpoints, editorial reports |
| `07_PROMPTS/` | Prompts | Prompt library |
| `08_AUTOMATIONS/` | Automations | Scripts and workflows |
| `09_TESTS/` | Tests | Acceptance and regression notes |
| `99_ARCHIVE/` | Archive | Deprecated artifacts |

These directories are referenced by the backend code (`src/novelwriter/cli.py`, `src/novelwriter/web/app.py`) for reading schemas, writing exports, and managing pipeline artifacts.
