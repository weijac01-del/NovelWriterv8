## Checklist / Status — Current Reality

> **Controlling authority:** Architecture canon docs in `docs/architecture/` and terminology policy `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`.
>
> **Last audited:** 2026-03-28
> **Based on:** `docs/audits/repo_truth_audit.md` and direct code inspection.
>
> **⚠️ This document was historically a pre-build planning checklist. The build has happened.**
> Everything listed as "To do" in the original version of this file is now implemented.
> This rewrite reflects actual repo state. For the full evidence base, read
> `docs/audits/repo_truth_audit.md` and `docs/mvp/Development_Tracker_MVP.md`.

---

### Status legend

| Symbol | Meaning |
|--------|---------|
| ✅ | Implemented and tested |
| 🟡 | Core logic exists; partial gaps noted inline |
| ⬛ | Not yet implemented |

---

### A) Foundations — Data Models & Governance (M0) ✅

- [x] AI-optimized file management system (`docs/project-instructions/File Management System (AI-Optimized).md`)
- [x] Canonical folder structure (00–99) — present in `pipeline/` directory
- [x] Schema models — strict Pydantic v2 models in `src/novelwriter/models.py`; JSON Schema exports in `pipeline/03_PIPELINE/schemas/`
- [x] Packet formats (Seed Packet, Concept Packet, Research Packet, Feedback Packet) — defined and used
- [x] Novel Blueprint (variable taxonomy + field definitions) — `NovelSpec` Pydantic model, full field set
- [x] Continuity Ledger schema (entities, timeline, setup/payoff, threads) — `src/novelwriter/continuity_ledger.py`
- [x] Style Palette model (tone/diction/rhythm/narration_distance/content_intensity sliders) — `StyleControls` model
- [x] Editorial Review Results model (pass/fail + severity + suggested remediation) — `QAResult` family
- [x] Cross-cutting stable IDs and versioning conventions — governance layer present
- [x] CLI entrypoint (`novelwriter`) with 17 commands including `serve`, `source-registry`, `platform`, and more

---

### B) Corpus & Knowledge Vault (M1) 🟡

- [x] Ingestion formats defined (docx/pdf/md/txt/json) and normalization rules documented
- [x] Provenance/rights tracking — `SourceRegistry` (`src/novelwriter/source_registry.py`)
- [x] "Do not use for generation" / "analysis-only" governance flags — `DownstreamUseClass` enum enforced in `SourceRegistry`
- [x] Source retrieval layer — `SourceRetriever` and `RecordStore` in `src/novelwriter/source_retrieval.py`
- [x] Source promotion pipeline — `PromotionPipeline` in `src/novelwriter/source_promotion.py`
- [x] 68 source intelligence tests pass
- 🟡 Full automated end-to-end ingestion pipeline: CLI ingest commands exist; full retrieval automation is incomplete (see `docs/mvp/MVP_KNOWN_LIMITATIONS.md`)
- 🟡 Dense vector / embedding-based retrieval: schemas and docs exist; not wired into Golden Path

---

### C) Commercial Trend Research (M2) 🟡

- [x] Trend harvester workflow defined and documented
- [x] VCP (Viral/Commercial Potential) scoring rubric defined
- [x] Trend sources policy documented
- [x] Research module exists at `src/novelwriter/research.py`
- 🟡 Automated trend collection from external sources: not end-to-end automated; still dependent on future external-source wiring

---

### D) Style System (M3) ✅ / 🟡

- [x] Style parameter palettes defined (tone, diction, rhythm, narration distance, content intensity)
- [x] Style controls wired into `NovelSpec` and Golden Path
- [x] Style preset library (literary, thriller, romance, fantasy, scifi, default)
- [x] Genre bundle library present
- [x] Originality-safe style policy documented; author-imitation framing explicitly prohibited
- [x] Style Editorial Assessment checklist present
- [x] `StyleDriftEvaluator` evaluator in evaluation layer
- 🟡 Style Wizard UI: genre dropdown exists in Golden Path launch form; dedicated UI for editing the full style parameter space is not yet built (see `docs/audits/repo_truth_audit.md` §13)

---

### E) Idea Capture / Input Normalization ✅

- [x] Supported input types defined (seed text, short story, outline, etc.)
- [x] Seed Packet extraction — `InputNormalizer` stage in Golden Path
- [x] Merge rules for Seed Packet ↔ Topic Signals ↔ Concept Packets — handled in `GoldenPathRunner`
- [x] Book batch normalizer — `src/novelwriter/book_batch_normalizer.py` (1,615 lines)

---

### F) Concept Pipeline (M4) ✅

- [x] Concept Packet generator — `ConceptGenerator` stage; logline, pitch, tropes, differentiation, style, risk fields
- [x] Concept scoring + shortlist — `ConceptEvaluator` stage
- [x] Human greenlight gate — Golden Path pauses at `/api/greenlight` before continuing to spec build
- [x] User selection UX — web flow step 2 (Concepts) presents candidates for selection

---

### G) Blueprint System (M4) ✅ / 🟡

- [x] Novel Blueprint Builder — `SpecBuilder` (`src/novelwriter/spec_builder.py`, 673 lines)
- [x] Blueprint Validator — `SpecValidator` checks completeness + consistency + ratings compliance
- [x] Blueprint lock — `SpecLocker` enforces lock-before-draft requirement
- [x] Blueprint versioning — governance layer present
- [x] Blueprint review/edit/lock workflow — editor and readiness check / governing baseline flows exist in web control plane
- 🟡 Full Blueprint review step in Golden Path wizard UI: readiness check and governing baseline flow exists but the Golden Path wizard does not yet surface a rich Blueprint review/edit screen before locking

---

### H) Drafting + Editorial Review (M5) ✅ / 🟡

- [x] Chapter drafting loop — `DraftingEngine` produces chapter text per plan
- [x] Continuity Ledger updates after each chapter — `ContinuityUpdater` stage
- [x] Editorial Review Gatekeeper rules (17 evaluators): POV, repetition, contradiction, continuity, pacing, style drift, obligation, plan-following, timeline, character knowledge, object custody, world rules, setup/payoff, reveal timing, and more
- [x] Enhanced Editorial Review gate wired into Golden Path — blocking gates enforced
- [x] Regeneration controls — `RepairEngine` (`src/novelwriter/repair_engine.py`, 1,121 lines)
- [x] Chapter-level Editorial Review harness with benchmark support
- 🟡 AI-powered drafting as Golden Path baseline: the `SceneEngine` (`src/novelwriter/scene_engine.py`, 1,111 lines) and AI prompt `drafting.prompt.yml` exist, but the Golden Path currently uses deterministic template-based `DraftingEngine`; AI drafting is not the standard path yet
- 🟡 Planning visibility in UI: `PlanningEngine` generates chapter outlines and word targets; the web progress view tracks stage completion but does not render planning documents for user review before drafting

---

### I) Revision Pipeline (M6) ✅

- [x] Automated multi-pass revision — `RevisionPipeline` in `src/novelwriter/revision_engine.py`
- [x] Three revision passes: developmental, continuity, line — each with YAML prompt definitions
- [x] Change logs per revision pass
- [x] Acceptance thresholds — revision pass Editorial Assessment checklist present
- [x] `SpanRepairEngine` for targeted in-place repairs
- [x] Revision integrated into Golden Path end-to-end

---

### J) Output & Export (M7) ✅ / 🟡

- [x] Export documents: manuscript, outline, marketing pack, trace logs
- [x] Export formats: EPUB + JSON bundle — `ExportBundler` in `src/novelwriter/export_engine.py` (1,119 lines)
- [x] Publish-ready package templates present
- [x] Pipeline analytics — `src/novelwriter/pipeline_analytics.py`; analytics page in web UI
- [x] Backend `GET /api/export-center` endpoint; `getExportCenter()` in frontend API client
- 🟡 Export trigger in UI: the Golden Path results view displays documents grouped by type but does not yet offer a "Download EPUB" or "Download Bundle" action button (see `docs/audits/repo_truth_audit.md` §15)
- 🟡 Live progress (SSE): backend `GET /api/runs/{run_id}/events` SSE endpoint exists; frontend does not yet consume SSE — `ProgressStep` uses polling rather than live streaming (see `docs/audits/repo_truth_audit.md` §16)

---

### K) Additional Workstreams ✅

- [x] **Source Intelligence & Retrieval** — `workstreams/source_intelligence_retrieval/`; 68 tests; 3 CLI sub-commands; governed source promotion pipeline
- [x] **Editorial Intelligence Automation** — `workstreams/editorial_intelligence_automation/`; `EditorialIntelligenceEngine` with `EditorialGatekeeper` policy; 49 tests
- [x] **Platform Reliability Governance** — `workstreams/platform_reliability_governance/`; 9 modules; 200 tests; 7 governance rules (GOV-001–GOV-007); 12 API endpoints; 6 CLI sub-commands

---

### What remains genuinely unbuilt

| Gap | Severity |
|-----|---------|
| Style Wizard UI for full style parameter editing | Medium |
| Planning document visibility before drafting in web UI | Medium |
| Export download button in Golden Path results view | Medium |
| AI-powered drafting as the Golden Path standard path | Medium |
| Full automated end-to-end trend collection from external sources | Low |
| Dense vector / embedding retrieval wired into pipeline | Low |
| SSE live progress consumption in frontend | Low |
| Curated showcase demo dataset / pre-built example bundle | Low |

---

### Tests passing (as of last audit)

| Suite | Command | Result |
|-------|---------|--------|
| Core backend | `pytest tests/ -q` | 445 passed, 1 skipped |
| Workstreams | `pytest workstreams/ -q` | 200 passed |
| Frontend (Vitest) | `npx vitest run` | 26 passed |
| TypeScript | `npx tsc -b --noEmit` | Clean |
| Frontend build | `npx vite build` | Success |

---

### Where to go from here

- **To understand the controlling architecture:** read `docs/architecture/README.md` and the 8 canon docs
- **To understand terminology policy:** read `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
- **To understand what is built:** read `docs/audits/repo_truth_audit.md`
- **To understand MVP pass/fail criteria:** read `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md` and `docs/mvp/MVP_GOLDEN_PATH.md`
- **To understand current caveats:** read `docs/mvp/MVP_KNOWN_LIMITATIONS.md`
- **To understand product vision:** read `docs/product/PRODUCT_FOUNDATION.md` and `docs/product/SYSTEM_WORKFLOW.md`
- **To run the system:** read `README.md` — Quick Start section
