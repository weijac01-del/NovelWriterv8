# Development Tracker — MVP

> **Status:** Active execution tracker.
> **Role:** **Single operational truth hub** for current implementation status below architecture canon.
> **Purpose:** Define the near-term MVP bar and describe what is implemented now, what is implemented with caveats, and what remains unfinished.

---

## Architecture Canon Awareness

> This tracker aligns with the canonical product architecture defined in `PRODUCT_FOUNDATION.md`
> and `SYSTEM_WORKFLOW.md`. Product-facing terminology follows the Workflow / Writing Studio / Quick Draft
> model. Internal code identifiers (e.g., `SpecBuilder`, `SpecValidator`, `artifact_id`) are preserved
> where they refer to implementation-level names.

## Interpretation Guardrail

Architecture canon in `docs/architecture/*` remains controlling authority for model meaning, governance meaning, UI meaning, and terminology.
This tracker is authoritative only for **current implementation status** and near-term MVP execution reality.

This tracker describes the **near-term execution bar** only.
It does not redefine long-term product vision or Perfect-state ambitions.
Use it with `README.md`, `MVP_GOLDEN_PATH.md`, `MVP_ACCEPTANCE_CRITERIA.md`, and `Development_Tracker_Perfect.md`.

---

## Canonical MVP Evaluation Layer

The official MVP interpretation lives in:
- `MVP_GOLDEN_PATH.md`
- `MVP_INPUT_OUTPUT_CONTRACT.md`
- `MVP_ACCEPTANCE_CRITERIA.md`
- `MVP_DEMO_SCRIPT.md`
- `EXAMPLE_MVP_RUN.md`
- `MVP_KNOWN_LIMITATIONS.md`

This tracker is status-oriented.
Those files remain the pass/fail layer.

---

## MVP Definition

The MVP proves that the user can move through a **coherent, governed Golden Path**:

**seed/research → concept generation → concept evaluation → human greenlight → Blueprint build → readiness check → lock → planning → drafting → continuity → Editorial Review → revision → export**

The MVP is not Perfect.
It is the minimum implementation that proves the architecture works end to end with durable documents and real control points.

---

## Milestone Status

### Navigation / Project Context Refactor

| Item | Status | Notes |
|------|--------|-------|
| Project-first app entry | ✅ Done | Frontend root route redirects to Project Selection (`/projects`) |
| Project Selection as first-class surface | ✅ Done | Dedicated selection page and top-level navigation entry |
| Persistent current-project context | ✅ Done | Selected project context is persisted and reused across project surfaces |
| Two-level navigation model | ✅ Done | Global nav and current-project nav are separated in the UI shell |
| Project-scoped major surfaces | ✅ Done | Project Overview, Workflow History, Documents, Writing Studio, Planning Board, Progress & Quality run in selected project context |
| Silent fallback to old default/flagship project | ✅ Removed as normal behavior | Project surfaces require explicit project context; no-project state routes to Project Selection |

### M0 — Foundations (Data Models + Governance)

| Item | Status | Notes |
|------|--------|-------|
| Canonical folder structure (00–99) | ✅ Done | Present in repo structure and manifests |
| M0 schema models (Pydantic + JSON Schema) | ✅ Done | Core schemas defined and exported |
| Golden example files | ✅ Done | Under `03_PIPELINE/schemas/examples/` |
| Schema validation tests | ✅ Done | Test coverage present |
| Cross-cutting ID and versioning conventions | ✅ Done | Governance layer present |
| File management system | ✅ Done | Project docs present |
| Metadata template and naming conventions | ✅ Done | Applied broadly across documents |
| CLI entrypoint (`novelwriter`) | ✅ Done | Multiple runtime and editorial commands present |

### M1 — Knowledge Vault MVP

| Item | Status | Notes |
|------|--------|-------|
| Ingestion workflow defined | ✅ Done | Workflow docs present |
| Normalization rules defined | ✅ Done | Workflow docs present |
| Provenance/rights tracking | ✅ Done | Governance docs present |
| Ingestion Editorial Review checklist | ✅ Done | QA docs present |
| Automated ingestion workflow | ⬜ Not started | CLI ingest exists, but retrieval automation remains incomplete |
| Indexed search/retrieval | ⬜ Not started | No strong evidence of finished retrieval layer in current zip |

### M2 — Trend Research MVP

| Item | Status | Notes |
|------|--------|-------|
| Trend harvester workflow defined | ✅ Done | Docs present |
| VCP scoring rubric | ✅ Done | Docs present |
| Trend harvester Editorial Review checklist | ✅ Done | Docs present |
| Trend sources policy | ✅ Done | Docs present |
| Automated trend collection | ⬜ Not started | Still appears dependent on future external-source automation |
| Topic Signal output generation | ⬜ Not started | Schemas/docs exist; full automation not established |

### M3 — Style System MVP

| Item | Status | Notes |
|------|--------|-------|
| Style capture workflow defined | ✅ Done | Docs present |
| Style wizard flow defined | ✅ Done | Docs present |
| Style Editorial Review suite | ✅ Done | Docs present |
| Originality-safe style policy | ✅ Done | Docs present |
| Style preset library | ✅ Done | Library present |
| Genre bundle library | ✅ Done | Library present |
| Automated style capture from corpus | ⬜ Not started | Not clearly implemented in current runtime |
| Style wizard UI | 🟨 Partial | Launch UI/workflow exists, but richer style-control UX is still listed as a remaining gap |

### M4 — Blueprint Builder MVP

| Item | Status | Notes |
|------|--------|-------|
| Concept Workflow defined | ✅ Done | Docs present |
| Blueprint builder rules defined | ✅ Done | Docs present |
| Blueprint readiness check rules defined | ✅ Done | Docs present |
| Blueprint lock and change control defined | ✅ Done | Docs present |
| Blueprint Workflow Editorial Review checklist | ✅ Done | Docs present |
| Novel Blueprint schema | ✅ Done | Present |
| Automated concept → Blueprint population | ✅ Done | `spec_builder.py` and Golden Path integration exist |
| Guided concept greenlight gate | ✅ Done | Current Golden Path explicitly pauses for concept choice in the web flow |
| Blueprint readiness check and explicit lock behavior | ✅ Done | Readiness-check-lock and lock workflows exist in the control plane |
| Blueprint review/edit/lock UI in Writing Studio | ✅ Done | Writing Studio editor/readiness-lock flows exist, and the Golden Path now pauses at a pre-draft Blueprint review/lock step with editor re-entry |

### M5 — Draft Engine MVP

| Item | Status | Notes |
|------|--------|-------|
| Draft engine chapter loop defined | ✅ Done | Workflow docs present |
| Continuity update rules defined | ✅ Done | Workflow docs present |
| Draft engine Editorial Review suite | ✅ Done | Docs present |
| Drafting logging and traceability | ✅ Done | Governance docs present |
| Narrative runtime core | ✅ Done | Runtime modules present |
| Continuity ledger v2 | ✅ Done | Continuity module present |
| Editorial control plane | ✅ Done | Inspectors/reporting present |
| Web control plane | ✅ Done | FastAPI + React present |
| End-to-end drafting with Editorial Review gating | ✅ Done | Enhanced Editorial Review gate and Golden Path integration present |
| Planning visibility in Golden Path UI | ✅ Done | Workflow progress and results now show a chapter-by-chapter Planning Board review table with title, summary, POV, word target, beats, and project-aware Planning Board reentry |
| AI-powered drafting as standard Golden Path mode | ✅ Done | Guided Workflow now defaults to AI drafting through the repo-native AI layer and `drafting.prompt.yml`, with procedural fallback retained when AI drafting is disabled or unavailable |

### M6 — Revision Workflow MVP

| Item | Status | Notes |
|------|--------|-------|
| Revision Workflow defined | ✅ Done | Docs present |
| Revision packet workflow defined | ✅ Done | Docs present |
| Revision Editorial Review suite | ✅ Done | Docs present |
| Revision pass Editorial Review checklist | ✅ Done | Docs present |
| Revision packet template | ✅ Done | Template present |
| Automated multi-pass revision | ✅ Done | Revision engine and Golden Path integration present |

### M7 — Output & Export MVP

| Item | Status | Notes |
|------|--------|-------|
| Export packaging workflow defined | ✅ Done | Docs present |
| Publish package manifest template | ✅ Done | Template present |
| Automated export assembly | ✅ Done | Export engine and EPUB support present |
| Workflow analytics | ✅ Done | Backend analytics and frontend analytics page present |
| Export download from web UI | ✅ Done | Golden Path results expose `.zip` package download plus individual export file downloads |
| Live progress UX in web flow | ✅ Done | Golden Path progress uses SSE live updates with polling fallback |

---

## Summary

### What is clearly done
- Product-definition and workflow-definition layer
- Core schemas and governance layer
- Golden Path backend
- Concept generation, evaluation, and explicit greenlight in the web flow
- Blueprint build, readiness check, lock, and document governance
- Planning, drafting, continuity, Editorial Review, revision, and export backends
- Document browser/editor/history/Version Tree/diff surfaces
- Analytics surfaces
- Broad backend and frontend test coverage
- Platform reliability and governance tooling (setup validation, runtime diagnostics, manifest validation, governance enforcement with 7 rules, document integrity, audit logging, 200 tests)
- Governance API endpoints (/api/platform/*) and CLI sub-commands (novelwriter platform *)

### What remains partial
- richer style-control UX,
- and documentation truth-alignment.

### What remains meaningfully unfinished for the larger system
- upstream automation layers,
- retrieval/indexing layers,
- automated trend collection,
- and deeper corpus-driven style/research automation.

---

## Current Critical Path

The current MVP-critical path is now best understood as:

1. **Writing Studio flow completion**
   - concept greenlight, Blueprint review/edit/lock, and in-Workflow planning review are in place,
   - with Planning Board and Writing Studio remaining the deeper editing surfaces.

2. **demo-readiness gaps**
   - richer style-control UX.

3. **documentation truth-alignment**
   - remaining stale docs outside the primary architecture/MVP/onboarding set still need cleanup.

4. **controlled AI depth expansion**
   - especially style-control UX and deeper AI refinements after the governed flow remains intact.
