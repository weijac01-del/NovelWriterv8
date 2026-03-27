---
id: DOC-CHANGELOG
type: log
status: active
version: v1.0
created: 2025-01-28
updated: 2025-01-28
depends_on: []
tags: [changelog]
provenance:
  source: generated
  rights: owned
summary: Project changelog for NovelWriter.
---

# Changelog

## v0.3.0 (2026-03-27)

### Platform Reliability & Governance Tooling
- Added platform reliability and governance workstream with 9 modules and 200 tests.
- Setup validator: pre-flight environment checks (Python version, packages, directories, config).
- Runtime diagnostics: deep health checks for all system components.
- Manifest validator: artifact manifest validation, dependency graph integrity.
- Governance enforcer: 7 governance rules (lock discipline, rights enforcement, provenance, status transitions, spec lock prerequisites, tag vocabulary, export traceability).
- Artifact integrity: SHA-256 checksums, corruption detection, integrity manifests.
- Audit logger: structured, append-only audit trail with 22 event types.
- API router: 12 FastAPI endpoints under /api/platform/* for health, governance, manifest, integrity, and audit.
- Pipeline hooks: pre-operation governance enforcement for lock, draft, export, artifact lifecycle, concept greenlight, and QA evaluation.
- CLI integration: 6 platform sub-commands in the main novelwriter CLI.
- Web app integration: governance API router mounted in the control plane.
- Runbooks: recovery, troubleshooting, and governance audit procedures.
- Production manifest: full workstream traceability and documentation.

## v0.2.0 (2026-03-26)

- Source intelligence and retrieval layer (source registry, record store, source retriever, promotion pipeline).
- Editorial intelligence automation (editorial gatekeeper, decision log, style consistency analyzer, editorial brief/narrative intelligence generation).
- Golden Path three-phase pipeline (prepare_concepts → build_spec → complete_from_locked_spec).
- Frontend five-step wizard (launch → concepts → spec-review → progress → results).
- Pipeline analytics API and frontend analytics page.
- Enhanced QA gate with 17 evaluators.
- EPUB 3.0 export support.
- Expanded test coverage to 305 backend tests and 26 frontend tests.

## v0.1.0 (2025-01-28)

- Initialized canonical folder structure and root documentation.
- Added M0 schema models, examples, and tests.
- Added CLI entrypoint and smoke run command.
