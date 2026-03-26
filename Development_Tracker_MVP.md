# Development Tracker — MVP

> **Status:** Active execution tracker.
> **Purpose:** Define the minimum viable product bar — what must work end-to-end to demonstrate the core pipeline.

---

## Interpretation Guardrail

This tracker describes the **near-term execution bar** only. It does not redefine long-term product vision or current implementation reality. Use this with `README.md`, `PRODUCT_FOUNDATION.md`, and `Development_Tracker_Perfect.md` to preserve all three distinctions.

---


## Canonical MVP Evaluation Layer

The official MVP pass/fail and demo interpretation lives in:
- `MVP_GOLDEN_PATH.md`
- `MVP_INPUT_OUTPUT_CONTRACT.md`
- `MVP_ACCEPTANCE_CRITERIA.md`
- `MVP_DEMO_SCRIPT.md`
- `EXAMPLE_MVP_RUN.md`
- `MVP_KNOWN_LIMITATIONS.md`

Use these files to judge whether the MVP is "real" end-to-end. This tracker remains status-oriented, while acceptance criteria remain gate-oriented.

---

## MVP Definition

The MVP demonstrates that the **research → concept → spec → lock → draft → QA → revise** pipeline works end-to-end, even if individual stages are simplified or partially manual.

The MVP is not the full vision. It is the minimum implementation that proves the architecture is sound and the workflow produces usable output.

---

## Milestone Status

### M0 — Foundations (Data Models + Governance)

| Item | Status | Notes |
|------|--------|-------|
| Canonical folder structure (00–99) | ✅ Done | All folders with README/INDEX/MANIFEST |
| M0 schema models (Pydantic + JSON Schema) | ✅ Done | All 8 core schemas defined and exported |
| Golden example files | ✅ Done | Under `03_PIPELINE/schemas/examples/` |
| Schema validation tests | ✅ Done | pytest suite passing |
| Cross-cutting ID and versioning conventions | ✅ Done | Documented in `governance/ids_and_versioning.md` |
| File management system | ✅ Done | `Project Instructions/File Management System (AI-Optimized).md` |
| Metadata template and naming conventions | ✅ Done | Enforced across all artifacts |
| CLI entrypoint (`novelwriter`) | ✅ Done | Smoke run, pipeline execution, editorial commands |

### M1 — Knowledge Vault MVP

| Item | Status | Notes |
|------|--------|-------|
| Ingestion workflow defined | ✅ Done | `workflows/ingestion_playbook.md` |
| Normalization rules defined | ✅ Done | `workflows/normalization_rules.md` |
| Provenance/rights tracking | ✅ Done | `governance/rights_provenance.md` |
| Ingestion QA checklist | ✅ Done | `qa/ingestion_qa_checklist.md` |
| Automated ingestion pipeline | ⬜ Not started | CLI `ingest` command exists but vault retrieval is manual |
| Indexed search/retrieval | ⬜ Not started | Planned: keyword + tags + optional embeddings |

### M2 — Trend Research MVP

| Item | Status | Notes |
|------|--------|-------|
| Trend harvester workflow defined | ✅ Done | `workflows/trend_harvester_workflow.md` |
| VCP scoring rubric | ✅ Done | `rubrics/vcp_scoring_rubric.md` |
| Trend harvester QA checklist | ✅ Done | `qa/trend_harvester_qa_checklist.md` |
| Trend sources policy | ✅ Done | `governance/trend_sources_policy.md` |
| Automated trend collection | ⬜ Not started | Requires external source connectors |
| Topic Signal output generation | ⬜ Not started | Schema exists, automation pending |

### M3 — Style System MVP

| Item | Status | Notes |
|------|--------|-------|
| Style capture workflow defined | ✅ Done | `workflows/style_capture_workflow.md` |
| Style wizard flow defined | ✅ Done | `workflows/style_wizard_flow.md` |
| Style QA suite | ✅ Done | `qa/style_qa_suite.md` |
| Originality-safe style policy | ✅ Done | `governance/originality_safe_style_policy.md` |
| Style preset library | ✅ Done | 31 presets in `libraries/style_presets/` |
| Genre bundle library | ✅ Done | 28 bundles in `libraries/genre_bundles/` |
| Automated style capture from corpus | ⬜ Not started | Workflow defined, automation pending |
| Style wizard UI | ⬜ Not started | Flow defined, frontend pending |

### M4 — Spec Builder MVP

| Item | Status | Notes |
|------|--------|-------|
| Concept pipeline workflow defined | ✅ Done | `workflows/concept_pipeline.md` |
| Spec builder rules defined | ✅ Done | `workflows/spec_builder_rules.md` |
| Spec validation rules defined | ✅ Done | `workflows/spec_validation_rules.md` |
| Spec lock and change control defined | ✅ Done | `workflows/spec_lock_and_change_control.md` |
| Spec pipeline QA checklist | ✅ Done | `qa/spec_pipeline_qa_checklist.md` |
| Novel Spec schema | ✅ Done | `03_PIPELINE/schemas/novel_spec.schema.json` |
| Automated concept → spec population | ✅ Done | `src/novelwriter/spec_builder.py` — AI-driven SpecBuilder with fallback, integrated into golden path and CLI |
| Spec review/edit/lock UI | ⬜ Not started | Workflow defined, frontend pending |

### M5 — Draft Engine MVP

| Item | Status | Notes |
|------|--------|-------|
| Draft engine chapter loop defined | ✅ Done | `workflows/draft_engine_chapter_loop.md` |
| Continuity update rules defined | ✅ Done | `workflows/continuity_update_rules.md` |
| Draft engine QA suite | ✅ Done | `qa/draft_engine_qa_suite.md` |
| Drafting logging and traceability | ✅ Done | `governance/drafting_logging_and_traceability.md` |
| Narrative runtime core | ✅ Done | Context engine, orchestrator, scene engine, eval engine, repair engine |
| Continuity ledger v2 | ✅ Done | Propose → validate → commit model |
| Editorial control plane | ✅ Done | Inspectors, reporting, CLI commands |
| Web control plane | ✅ Done | FastAPI backend + React frontend |
| End-to-end drafting with QA gating | ✅ Done | `EnhancedQAGate` integrates 17 EvalHarness evaluators (POV, pacing, repetition, style drift, continuity, etc.) as blocking QA gate in golden path. Enabled via `enable_enhanced_qa` flag. |

### M6 — Revision Pipeline MVP

| Item | Status | Notes |
|------|--------|-------|
| Revision pipeline defined | ✅ Done | `workflows/revision_pipeline.md` |
| Revision packet workflow defined | ✅ Done | `workflows/revision_packet_workflow.md` |
| Revision QA suite | ✅ Done | `qa/revision_qa_suite.md` |
| Revision pass QA checklist | ✅ Done | `qa/revision_pass_qa_checklist.md` |
| Revision packet template | ✅ Done | `templates/revision_packet_template.md` |
| Automated multi-pass revision | ✅ Done | `src/novelwriter/revision_engine.py` — 3-pass pipeline (developmental → continuity → line), integrated into golden path with `enable_revision` flag, CLI command, and API endpoint |

### M7 — Output & Export MVP

| Item | Status | Notes |
|------|--------|-------|
| Export packaging workflow defined | ✅ Done | `workflows/export_packaging.md` |
| Publish package manifest template | ✅ Done | `templates/publish_package_manifest.md` |
| Automated export assembly | ✅ Done | `ExportEngine` supports JSON, Markdown, HTML, and EPUB formats. `EpubExporter` produces EPUB 3.0 packages with title page, styled chapters, TOC. Golden path auto-exports. |
| Pipeline analytics | ✅ Done | `PipelineAnalytics` tracks stage-level metrics, QA trends, genre distribution. Web API endpoints + React analytics dashboard. |

---

## Summary

**What is done:** Schema foundations, governance layer, all workflow definitions, QA suites, style/genre libraries, a working narrative runtime with web UI, automated multi-pass revision pipeline, full EvalHarness QA gating integration, EPUB export, and pipeline analytics.

**What remains for MVP:** Automation of the upstream pipeline stages (trend collection, concept synthesis, spec population, spec locking UI).

**The critical path:** Spec builder automation → spec lock workflow → upstream pipeline automation.
