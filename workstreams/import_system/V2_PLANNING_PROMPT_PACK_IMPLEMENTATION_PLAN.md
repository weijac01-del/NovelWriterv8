# V2 Planning-Document Prompt-Pack Support — Implementation Plan
Status: adopted  
Repository: `PMJAK/NovelWriterv7`  
Scope: all implementation waves for the broad V2 product family  
Authority posture: forward-looking workstream implementation plan; does not supersede architecture canon or current-state truth until adopted

---

## Contract version

Canonical contract version string: `v2.planning_import.v1`

## Wave sequence

| Wave | Target | Status |
|------|--------|--------|
| Wave 1 | Chapter Packets | In progress |
| Wave 2 | Scene Cards | Planned |
| Wave 3 | Planning Notes | Planned |
| Wave 4 | Sequence Notes | Planned |

Each wave is independently shippable and tested.

## Contract family names

- **ERC** (External Return Contract): the strict JSON shape the external AI must return.
- **IAC** (Import Acceptance Contract): the importer-owned contract that validates the ERC and maps to live writable surfaces.
- **Envelope**: the shared top-level JSON wrapper (`V2Envelope`) around all V2 return files.
- **Classification states**: Acceptable, Incomplete, Ambiguous, Malformed.
- **Context profile**: per-document-type Blueprint section selection and compression rules.

## Repository locations

| Concern | Location |
|---------|----------|
| Prompt templates | `workstreams/import_system/prompt_templates/` |
| Fixtures | `workstreams/import_system/fixtures/v2/{kind}/` |
| Examples | `workstreams/import_system/examples/` |
| Shared V2 backend types | `src/novelwriter/imports/v2/` |
| Per-kind mappers | `src/novelwriter/imports/v2/mappers/` |
| Frontend V2 types/components | `frontend/src/features/imports/v2/` |
| Backend tests | `tests/test_v2_*.py` |
| Frontend tests | `frontend/src/test/v2-*.test.{ts,tsx}` |

## Phased implementation summary

- **Phase 0** — Documentation and contract freeze (this document)
- **Phase 1** — Shared V2 foundation (types, parser, classifier, validation, ingestion, prompt utilities)
- **Phase 2** — Blueprint context-assembly engine
- **Phase 3** — Prompt-generation framework
- **Phase 4** — Wave 1: Chapter Packets (end-to-end)
- **Phase 5** — Wave 2: Scene Cards
- **Phase 6** — Wave 3: Planning Notes
- **Phase 7** — Wave 4: Sequence Notes
- **Phase 8** — Broad V2 hardening and polish

See companion spec: `workstreams/import_system/Version_2_Specification.md`
