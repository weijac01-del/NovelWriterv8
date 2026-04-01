# Targeted Recovery Log

## Purpose

This document records recovery decisions made during the NovelWriterv2 consolidation effort. It provides an audit trail for what was examined, what was recovered, and what was intentionally left archived.

---

## Legacy Artifact Directories

### `PriorRepoFiles/`

**Status:** Retained as historical reference only.

This directory contains legacy artifacts from prior repository iterations, including:

- `CONTRIBUTING.md.md` — Earlier contributing guidelines (superseded by root `CONTRIBUTING.md`)
- `INDEX.md` — Prior repository index (superseded by root `INDEX.md`)
- `MANIFEST.json`, `MANIFEST (1).json` — Earlier manifest versions (superseded by `MASTER_MANIFEST.json`)
- `recovery_manifest.json` — Manifest from a prior recovery attempt
- `SCHEMA_REGISTRY.json` — Earlier schema registry snapshot
- `RECOVERY_INDEX.md` — Index from a prior recovery pass
- Miscellaneous planning and brainstorming text files

**Decision:** These files are **not** imported into the active codebase. They remain in `PriorRepoFiles/` as a historical record of the repository's evolution. No content from this directory is referenced by runtime code, tests, or CI.

### `recovery_pass/`

**Status:** Retained as historical reference only.

This directory contains forensic diff analysis from prior recovery efforts:

- `diff_analysis/` — Line-by-line diffs between prior and current file versions
- `entirely_new_files/` — Files that existed only in the new repository
- `final_recovered/` — Files selected for recovery in earlier passes
- `identical_files/` — Files confirmed identical between repo versions
- `present_but_not_identical_files/` — Files that existed in both versions but differed
- `unmatched_or_uncertain_files/` — Files that could not be confidently matched
- `pass1_manifest.json` — First recovery pass manifest
- `pass2_manifest.json` — Second recovery pass manifest
- Foundation audit documentation

**Decision:** These files document the forensic process used to reconcile prior repository states. They are **not** consumed by any active code path. They remain as reference material for understanding what changed between repository iterations.

---

## Recovery Decisions

### What Was Recovered

| Item | Action | Rationale |
|---|---|---|
| Core pipeline code (`src/`) | Already present | No recovery needed; active codebase is authoritative |
| Schema definitions (`schemas/`) | Already present | Current schemas are canonical |
| Test suite (`tests/`) | Already present | 298 backend tests verified passing |
| Frontend (`frontend/`) | Already present | 26 frontend tests verified passing |
| Fixture data (`fixtures/`) | Already present | Golden path and edge case fixtures intact |
| Documentation (`*.md`, `Project Instructions/`) | Already present | Foundational docs verified in repo truth audit |

### What Was Left Archived

| Item | Location | Reason |
|---|---|---|
| Prior manifests | `PriorRepoFiles/` | Superseded by `MASTER_MANIFEST.json` |
| Prior recovery indexes | `PriorRepoFiles/` | Historical only; no actionable content |
| Diff analysis artifacts | `recovery_pass/` | Forensic record; not needed for forward development |
| Earlier schema snapshots | `PriorRepoFiles/` | Current `schemas/` directory is authoritative |

### What Was Not Recovered or Created

- **No editorial-intelligence expansion material** was recovered or created. The editorial intelligence subsystem operates with its existing prompt definitions and evaluator configurations.
- **No broad restoration** was performed. The current codebase was confirmed to be complete and functional through test execution and manual audit.
- **No files were migrated** from `PriorRepoFiles/` or `recovery_pass/` into active code paths.

---

## Conclusion

The targeted recovery review confirmed that the active NovelWriterv2 codebase is self-consistent and complete. Legacy directories (`PriorRepoFiles/`, `recovery_pass/`) are preserved solely for historical traceability and should not be modified or relied upon for forward development.
