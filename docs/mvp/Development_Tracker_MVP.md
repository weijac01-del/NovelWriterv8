# Development Tracker — MVP

> **Status:** Active execution tracker.
> **Purpose:** Define the near-term MVP bar and describe what is implemented now, what is implemented with caveats, and what remains unfinished.

---

## Interpretation Guardrail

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

**seed/research → concept generation → concept evaluation → human greenlight → spec build → validation → lock → planning → drafting → continuity → QA → revision → export**

The MVP is not Perfect.
It is the minimum implementation that proves the architecture works end to end with durable artifacts and real control points.

---

## Milestone Status

### M0 — Foundations (Data Models + Governance)

| Item | Status | Notes |
|------|--------|-------|
| Canonical folder structure (00–99) | ✅ Done | Present in repo structure and manifests |
| M0 schema models (Pydantic + JSON Schema) | ✅ Done | Core schemas defined and exported |
| Golden example files | ✅ Done | Under `03_PIPELINE/schemas/examples/` |
| Schema validation tests | ✅ Done | Test coverage present |
| Cross-cutting ID and versioning conventions | ✅ Done | Governance layer present |
| File management system | ✅ Done | Project docs present |
| Metadata template and naming conventions | ✅ Done | Applied broadly across artifacts |
| CLI entrypoint (`novelwriter`) | ✅ Done | Multiple runtime and editorial commands present |

### M1 — Knowledge Vault MVP

| Item | Status | Notes |
|------|--------|-------|
| Ingestion workflow defined | ✅ Done | Workflow docs present |
| Normalization rules defined | ✅ Done | Workflow docs present |
| Provenance/rights tracking | ✅ Done | Governance docs present |
| Ingestion QA checklist | ✅ Done | QA docs present |
| Automated ingestion pipeline | ⬜ Not started | CLI ingest exists, but retrieval automation remains incomplete |
| Indexed search/retrieval | ⬜ Not started | No strong evidence of finished retrieval layer in current zip |

### M2 — Trend Research MVP

| Item | Status | Notes |
|------|--------|-------|
| Trend harvester workflow defined | ✅ Done | Docs present |
| VCP scoring rubric | ✅ Done | Docs present |
| Trend harvester QA checklist | ✅ Done | Docs present |
| Trend sources policy | ✅ Done | Docs present |
| Automated trend collection | ⬜ Not started | Still appears dependent on future external-source automation |
| Topic Signal output generation | ⬜ Not started | Schemas/docs exist; full automation not established |

### M3 — Style System MVP

| Item | Status | Notes |
|------|--------|-------|
| Style capture workflow defined | ✅ Done | Docs present |
| Style wizard flow defined | ✅ Done | Docs present |
| Style QA suite | ✅ Done | Docs present |
| Originality-safe style policy | ✅ Done | Docs present |
| Style preset library | ✅ Done | Library present |
| Genre bundle library | ✅ Done | Library present |
| Automated style capture from corpus | ⬜ Not started | Not clearly implemented in current runtime |
| Style wizard UI | 🟨 Partial | Launch UI/workflow exists, but richer style-control UX is still listed as a remaining gap |

### M4 — Spec Builder MVP

| Item | Status | Notes |
|------|--------|-------|
| Concept pipeline workflow defined | ✅ Done | Docs present |
| Spec builder rules defined | ✅ Done | Docs present |
| Spec validation rules defined | ✅ Done | Docs present |
| Spec lock and change control defined | ✅ Done | Docs present |
| Spec pipeline QA checklist | ✅ Done | Docs present |
| Novel Spec schema | ✅ Done | Present |
| Automated concept → spec population | ✅ Done | `spec_builder.py` and Golden Path integration exist |
| Guided concept greenlight gate | ✅ Done | Current Golden Path explicitly pauses for concept choice in the web flow |
| Spec validation and explicit lock behavior | ✅ Done | Validate-lock and lock workflows exist in the control plane |
| Spec review/edit/lock UI in workstation | 🟨 Partial | Editor and validate-lock flows exist, but the Golden Path wizard still lacks a proper pre-draft spec review step |

### M5 — Draft Engine MVP

| Item | Status | Notes |
|------|--------|-------|
| Draft engine chapter loop defined | ✅ Done | Workflow docs present |
| Continuity update rules defined | ✅ Done | Workflow docs present |
| Draft engine QA suite | ✅ Done | Docs present |
| Drafting logging and traceability | ✅ Done | Governance docs present |
| Narrative runtime core | ✅ Done | Runtime modules present |
| Continuity ledger v2 | ✅ Done | Continuity module present |
| Editorial control plane | ✅ Done | Inspectors/reporting present |
| Web control plane | ✅ Done | FastAPI + React present |
| End-to-end drafting with QA gating | ✅ Done | Enhanced QA gate and Golden Path integration present |
| Planning visibility in Golden Path UI | 🟨 Partial | Planning stage exists in backend, but frontend visibility is still listed as a gap |
| AI-powered drafting as standard Golden Path mode | 🟨 Partial | AI execution architecture exists, but AI drafting is still called out as a remaining improvement rather than the baseline path |

### M6 — Revision Pipeline MVP

| Item | Status | Notes |
|------|--------|-------|
| Revision pipeline defined | ✅ Done | Docs present |
| Revision packet workflow defined | ✅ Done | Docs present |
| Revision QA suite | ✅ Done | Docs present |
| Revision pass QA checklist | ✅ Done | Docs present |
| Revision packet template | ✅ Done | Template present |
| Automated multi-pass revision | ✅ Done | Revision engine and Golden Path integration present |

### M7 — Output & Export MVP

| Item | Status | Notes |
|------|--------|-------|
| Export packaging workflow defined | ✅ Done | Docs present |
| Publish package manifest template | ✅ Done | Template present |
| Automated export assembly | ✅ Done | Export engine and EPUB support present |
| Pipeline analytics | ✅ Done | Backend analytics and frontend analytics page present |
| Export download from web UI | 🟨 Partial | Export exists, but direct UI download behavior is still identified as an open gap |
| Live progress UX in web flow | 🟨 Partial | Run/progress surfaces exist, but live progress consumption is still called out as incomplete |

---

## Summary

### What is clearly done
- Product-definition and workflow-definition layer
- Core schemas and governance layer
- Golden Path backend
- Concept generation, evaluation, and explicit greenlight in the web flow
- Spec build, validation, lock, and artifact governance
- Planning, drafting, continuity, QA, revision, and export backends
- Artifact browser/editor/history/lineage/diff surfaces
- Analytics surfaces
- Broad backend and frontend test coverage
- Platform reliability and governance tooling (setup validation, runtime diagnostics, manifest validation, governance enforcement with 7 rules, artifact integrity, audit logging, 200 tests)
- Governance API endpoints (/api/platform/*) and CLI sub-commands (novelwriter platform *)

### What remains partial
- spec review/edit inside the Golden Path wizard before drafting,
- live progress updates in the frontend,
- export download UX,
- planning visibility in the main run flow,
- richer style-control UX,
- AI drafting as the default standard path,
- and documentation truth-alignment.

### What remains meaningfully unfinished for the larger system
- upstream automation layers,
- retrieval/indexing layers,
- automated trend collection,
- and deeper corpus-driven style/research automation.

---

## Current Critical Path

The current MVP-critical path is now best understood as:

1. **workstation-flow completion**
   - concept greenlight already exists,
   - but spec review/edit/lock still needs to be fully surfaced in the main wizard flow.

2. **demo-readiness gaps**
   - live progress,
   - planning visibility,
   - export download.

3. **documentation truth-alignment**
   - top-level onboarding docs need to match current repo reality.

4. **controlled AI depth expansion**
   - especially AI drafting and related UX only after the governed flow remains intact.
