# NovelWriter v4 — Full Implementation Audit Plan

> Historical / non-authoritative.
> This branch-specific audit plan is retained as historical implementation context only.
> It predates the current authority stack and contains stale terminology, branch names, and completion claims.
> Use `docs/architecture/README.md`, `docs/CURRENT_STATE.md`, and `docs/ACTIVE_ISSUES.md` for current repo truth.

> **Last Updated**: 2026-04-01  
> **Branch**: `copilot/add-project-selection-flow`  
> **Scope**: Comprehensive audit of all workstreams, phases, and implementation areas  
> **Baseline**: `Claude Plan.txt` (8-workstream roadmap) + Architecture Canon + Repository State

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Architecture Canon Status](#architecture-canon-status)
3. [WS-1 — Project Shell & Navigation (Added by PR)](#ws-1--project-shell--navigation)
4. [WS-2 — Writer-Facing Terminology, Page Purpose & Navigation](#ws-2--writer-facing-terminology-page-purpose--navigation)
5. [WS-3 — Workstation & Editor Curation](#ws-3--workstation--editor-curation)
6. [WS-4 — Results, Export, Re-entry & Compare Trust](#ws-4--results-export-re-entry--compare-trust)
7. [WS-5 — Observability, Instrumentation & Performance Perception](#ws-5--observability-instrumentation--performance-perception)
8. [WS-6 — Seed Fidelity, Concept/Spec/Planning Quality & Draft Contract](#ws-6--seed-fidelity-conceptspecplanning-quality--draft-contract)
9. [WS-7 — Semantic QA & Revision Effectiveness](#ws-7--semantic-qa--revision-effectiveness)
10. [WS-8 — Editorial Asset Operationalization](#ws-8--editorial-asset-operationalization)
11. [Cross-Cutting Infrastructure](#cross-cutting-infrastructure)
12. [Active Workstreams (Parallel Tracks)](#active-workstreams-parallel-tracks)
13. [Dependency Map](#dependency-map)
14. [Verification Commands](#verification-commands)
15. [Risk Register](#risk-register)

---

## Executive Summary

### What This PR Delivered

This PR (`copilot/add-project-selection-flow`) implemented **Phase 1** of the app behavior alignment — the project-first shell and navigation foundation — plus **partial Phase 2–3** work on the Dashboard and Progress & Quality surfaces. It touched **12 files** with **376 insertions / 100 deletions** across:

- `App.tsx` — Session reentry redirect
- `AppLayout.tsx` — Icon-only collapsed rails, deep workspace auto-collapse
- `navigationContract.ts` — New Project route fix
- `DashboardPage.tsx` — Stage summary, next-steps guidance, alert banners
- `AnalyticsPage.tsx` — Readiness signals panel, blockers vs. warnings
- `ProjectSelectionPage.tsx` — Project switch cache invalidation
- `ProjectSetupPage.tsx` — Mode selection with explanation cards
- `appStore.ts` — `setProjectRailUserCollapsed`, `reentryPathForSurface`
- `global.css` — Dashboard alerts, icon-only rail styles
- `app-routes.test.tsx` — Fixed 3 pre-existing test failures
- `navigation-contract.test.ts` — Updated for `/new-project` route
- `queryInvalidation.ts` — New project-scoped cache invalidation utility

### Overall Progress

| Area | Status | Completion |
|------|--------|------------|
| Architecture Canon | ✅ Complete | 100% |
| WS-1 Shell & Navigation (PR) | ✅ Complete | 100% |
| WS-2 Terminology & Navigation | 🔶 Partial | ~25% |
| WS-3 Workstation & Editor | ❌ Not Started | 0% |
| WS-4 Results, Export, Compare | ❌ Not Started | 0% |
| WS-5 Observability | 🔶 Partial | ~15% |
| WS-6 Seed Fidelity | ❌ Not Started | 0% |
| WS-7 Semantic QA & Revision | ❌ Not Started | 0% |
| WS-8 Editorial Assets | 🔶 Partial (workstream exists) | ~20% |
| Platform Reliability Workstream | ✅ Complete | 100% |
| Source Intelligence Workstream | ✅ Complete | 100% |
| Editorial Intelligence Workstream | ✅ Complete | 100% |

---

## Architecture Canon Status

All 9+ architecture canon documents are live and authoritative under `docs/architecture/`.

| Document | File | Status |
|----------|------|--------|
| ADR 0001: Workflow/Writing Studio/Quick Draft | `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md` | ✅ Complete |
| Governance State Model | `02_GOVERNANCE_STATE_MODEL.md` | ✅ Complete |
| Canonical Document Taxonomy | `03_CANONICAL_DOCUMENT_TAXONOMY.md` | ✅ Complete |
| Document Dependency & Propagation | `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md` | ✅ Complete |
| Workflow Modes Spec | `05_WORKFLOW_MODES_SPEC.md` | ✅ Complete |
| UI Behavior & Info Architecture | `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md` | ✅ Complete |
| ADR 0002: Schema Authority | `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md` | ✅ Complete |
| Canonical Terminology Policy | `08_CANONICAL_TERMINOLOGY_POLICY.md` | ✅ Complete |
| System Terminology Stack | `09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md` | ✅ Complete |
| GitHub Models Hotswap | `github_models_hotswap/` (13 docs) | ✅ Complete |

**Verification**: Architecture canon is the controlling authority for all implementation decisions.

---

## WS-1 — Project Shell & Navigation

> **Added by this PR** — not in the original 8-workstream plan but required as foundation.

### Phase 1.1: Icon-Only Collapsed Rails ✅ COMPLETE
- **File**: `AppLayout.tsx`
- **What**: Collapsed rails show chevron toggle (`▸`/`◂`) instead of text buttons
- **What**: Labels hidden via `.sidebar-link-label` class, icons centered
- **CSS**: `.global-rail.collapsed`, `.project-rail.collapsed` icon-only styles

### Phase 1.2: Project Identity Always Visible ✅ COMPLETE
- **File**: `AppLayout.tsx`
- **What**: Topbar compact badge persists when rails collapsed (`data-testid="topbar-project-badge"`)

### Phase 1.3: Deep Workspace Auto-Collapse ✅ COMPLETE
- **File**: `AppLayout.tsx`
- **What**: Project rail auto-collapses entering `/workstation`, `/editor`, `/planning`
- **Store**: New `setProjectRailUserCollapsed` action in `appStore.ts`

### Phase 1.4: Session Reentry ✅ COMPLETE
- **File**: `App.tsx`
- **What**: `ReentryRedirect` component checks `lastProjectId + lastSurface`
- **What**: Redirects to last active surface with project context on cold start
- **Store**: New `reentryPathForSurface()` helper in `appStore.ts`

### Phase 1.5: Project Switch Cache Invalidation ✅ COMPLETE
- **File**: `queryInvalidation.ts` (new), `ProjectSelectionPage.tsx`
- **What**: `invalidateProjectScopedQueries()` clears all project-keyed React Query caches on switch

### Phase 1.6: Navigation Contract Fix ✅ COMPLETE
- **File**: `navigationContract.ts`
- **What**: "New Project" global nav corrected from `/new-run` → `/new-project`

### Phase 1.7: Test Fixes ✅ COMPLETE
- **File**: `app-routes.test.tsx`, `navigation-contract.test.ts`
- **What**: Fixed 3 pre-existing test failures (missing import, button name, route context)
- **Result**: All 155 tests pass

---

## WS-2 — Writer-Facing Terminology, Page Purpose & Navigation

### Batch 2A — Page Purpose & Hierarchy

| Item | File | Status | Notes |
|------|------|--------|-------|
| DashboardPage header | `DashboardPage.tsx` | ✅ Done | "Project Overview" with ModeIndicator |
| RunsPage header | `RunsPage.tsx` | ✅ Pre-existing | "Workflow History — Review past and current writing sessions" |
| RunDetailPage header | `RunDetailPage.tsx` | ❌ Not Done | Needs "Workflow Detail" framing |
| ArtifactBrowserPage header | `ArtifactBrowserPage.tsx` | ❌ Not Done | Needs "Document Library" framing |
| ArtifactDetailPage header | `ArtifactDetailPage.tsx` | ❌ Not Done | Needs dynamic header based on artifact type |
| EditorPage header | `EditorPage.tsx` | ❌ Not Done | Needs "Edit [type label]" framing |
| WorkstationPage header | `WorkstationPage.tsx` | ❌ Not Done | Needs writer-first framing |
| AnalyticsPage header | `AnalyticsPage.tsx` | ✅ Pre-existing | "Progress & Quality" |
| SettingsPage header | `SettingsPage.tsx` | ❌ Not Done | Needs "Writing Engine Settings" framing |
| PlanningHubPage header | `PlanningHubPage.tsx` | ✅ Pre-existing | "Planning Board" |
| ComparePage header | `ComparePage.tsx` | ❌ Not Done | Needs "Compare Versions" framing |

### Batch 2B — Terminology Normalization

| Item | Status | Notes |
|------|--------|-------|
| Extend `displayLabels.ts` with packet states | ❌ Not Done | |
| Extend `displayLabels.ts` with revision lanes | ❌ Not Done | |
| Extend `displayLabels.ts` with lock states | ❌ Not Done | |
| Extend `displayLabels.ts` with queue states | ❌ Not Done | |
| Extend `displayLabels.ts` with severity levels | ❌ Not Done | |
| Replace raw IDs in WorkstationPage | ❌ Not Done | Shows raw packet_ref IDs |
| Replace raw queue_state values | ❌ Not Done | |
| Replace raw revision_lane keys | ❌ Not Done | |

### Batch 2C — Navigation Clarity

| Item | Status | Notes |
|------|--------|-------|
| AppLayout sidebar section dividers | ❌ Not Done | Create/Browse/Analyze/Configure groups |
| ResultsStep cross-links | ❌ Not Done | "View in Document Library", "Open in Editor" |

---

## WS-3 — Workstation & Editor Curation

### Batch 3A — Workstation Information Hierarchy

| Item | File | Status | Notes |
|------|------|--------|-------|
| Reorganize WorkstationPage layout | `WorkstationPage.tsx` | ❌ Not Done | Writer actions top, system detail collapsed |
| Hide Monaco/ag-grid internals by default | `WorkstationPage.tsx` | ❌ Not Done | |
| Primary action prominence | `WorkstationPage.tsx` | ❌ Not Done | Draft/QA/Approve/Export buttons |
| Writer-relevant chapter columns | `WorkstationPage.tsx` | ❌ Not Done | Title/status/word count default |
| DashboardPage stats reorder | `DashboardPage.tsx` | 🔶 Partial | Stats exist but not reordered for writer-first |
| RunDetailPage context distinction | `RunDetailPage.tsx` | ❌ Not Done | |
| CSS utility classes | `global.css` | 🔶 Partial | Some added, more needed |

### Batch 3B — Guided Editor Humanization

| Item | File | Status | Notes |
|------|------|--------|-------|
| EditorPage mode selector labels | `EditorPage.tsx` | ❌ Not Done | Rename to "Guided Editor"/"Manuscript Editor"/"Advanced (JSON)" |
| JsonFormsArtifactEditor labels | `JsonFormsArtifactEditor.tsx` | ❌ Not Done | Writer terminology + help text |
| ConfirmDialog for lock/validate | `ConfirmDialog.tsx` | ❌ Not Done | Explain consequences |
| editorStore default mode | `editorStore.ts` | ❌ Not Done | Default to 'structured' for non-manuscript |

### Batch 3C — Raw/Advanced Views Relegation

| Item | File | Status | Notes |
|------|------|--------|-------|
| ArtifactDetailPage "Raw Data" → last position | `ArtifactDetailPage.tsx` | ❌ Not Done | Rename to "Advanced (JSON)" |
| ComparePage "Raw Diff" toggle | `ComparePage.tsx` | ❌ Not Done | Behind "Advanced" disclosure |
| AppLayout inspector label | `AppLayout.tsx` | ❌ Not Done | "Developer Tools" or "Advanced Inspector" |
| EditorPage raw mode disclosure | `EditorPage.tsx` | ❌ Not Done | Hidden behind "Advanced" |

---

## WS-4 — Results, Export, Re-entry & Compare Trust

### Batch 4A — Results as Writer-First Handoff

| Item | File | Status | Notes |
|------|------|--------|-------|
| ResultsStep "What's Next?" section | `ResultsStep.tsx` | ❌ Not Done | Edit/Review/Export/Revise/New options |
| RunDetailPage next-action guidance | `RunDetailPage.tsx` | ❌ Not Done | For completed runs |

### Batch 4B — Export Package Coherence

| Item | File | Status | Notes |
|------|------|--------|-------|
| ResultsStep deliverables separation | `ResultsStep.tsx` | ❌ Not Done | Primary vs supporting files |
| WorkstationPage download button | `WorkstationPage.tsx` | ❌ Not Done | Export package download |
| Backend export endpoint verification | `web/app.py` | ❌ Not Done | MIME types, end-to-end |

### Batch 4C — Compare/History/Revision Trust

| Item | File | Status | Notes |
|------|------|--------|-------|
| ComparePage context header | `ComparePage.tsx` | ❌ Not Done | What two versions, when created |
| RevisionTimeline labels | `RevisionTimeline.tsx` | ❌ Not Done | Meaningful labels for revisions |
| ArtifactDetailPage version history | `ArtifactDetailPage.tsx` | ❌ Not Done | Explain why each revision was created |

---

## WS-5 — Observability, Instrumentation & Performance Perception

### Batch 5A — Timing & Metrics Truth

| Item | File | Status | Notes |
|------|------|--------|-------|
| StageMetrics type extension | `types/api.ts` | ❌ Not Done | duration_ms, retries, token_usage, cost |
| RunDetailPage stage metrics | `RunDetailPage.tsx` | ❌ Not Done | Show "—" for unavailable |
| AnalyticsPage metric footnotes | `AnalyticsPage.tsx` | 🔶 Partial | Readiness signals added; metrics distinction not done |
| ProgressStep per-stage timing | `ProgressStep.tsx` | ❌ Not Done | |
| Backend null vs 0 for metrics | `web/app.py` | ❌ Not Done | |
| metrics_completeness field | `pipeline_analytics.py` | ❌ Not Done | |

### Batch 5B — Loading & State Hygiene

| Item | File | Status | Notes |
|------|------|--------|-------|
| LoadingSpinner stage-aware messages | `LoadingSpinner.tsx` | ❌ Not Done | Stage-specific messages |
| EmptyState variants | `EmptyState.tsx` | ❌ Not Done | empty/error/partial/stale |
| WorkstationPage loading messages | `WorkstationPage.tsx` | ❌ Not Done | |
| AnalyticsPage state messages | `AnalyticsPage.tsx` | 🔶 Partial | Some improvement, not comprehensive |
| RunDetailPage waiting messages | `RunDetailPage.tsx` | ❌ Not Done | |

### Batch 5C — Performance Perception

| Item | File | Status | Notes |
|------|------|--------|-------|
| ProgressStep elapsed time | `ProgressStep.tsx` | ❌ Not Done | |
| RunDetailPage auto-refresh polling | `RunDetailPage.tsx` | ❌ Not Done | 5s polling for running workflows |
| WorkstationPage refresh indicator | `WorkstationPage.tsx` | ❌ Not Done | Last-updated timestamps |

---

## WS-6 — Seed Fidelity, Concept/Spec/Planning Quality & Draft Contract

### Batch 6A — Seed-to-Concept/Spec Fidelity

| Item | File | Status | Notes |
|------|------|--------|-------|
| Concept generation seed preservation | `golden_path.py` | ❌ Not Done | seed_fidelity_trace field |
| Spec generation fidelity check | `spec_builder.py` | ❌ Not Done | Validate greenlit concept signals |
| Prompt template strengthening | `stages/prompts.py` | ❌ Not Done | Seed signal preservation |

### Batch 6B — Planning Specificity & Contract Quality

| Item | File | Status | Notes |
|------|------|--------|-------|
| Planning stage actionable specificity | `golden_path.py` | ❌ Not Done | Scene beats, character arcs, continuity checkpoints |
| plan_specificity_score model field | `models.py` | ❌ Not Done | |
| PlanSpecificityEvaluator | `evaluation/evaluators.py` | ❌ Not Done | Flag generic plans |

### Batch 6C — Draft Placeholder Suppression

| Item | File | Status | Notes |
|------|------|--------|-------|
| PlaceholderDetector evaluator | `evaluation/evaluators.py` | ❌ Not Done | [TODO], Lorem ipsum, filler |
| Register PlaceholderDetector | `evaluation/registry.py` | ❌ Not Done | |
| Scene engine post-generation check | `scene_engine.py` | ❌ Not Done | Reject placeholder-heavy output |

---

## WS-7 — Semantic QA & Revision Effectiveness

### Batch 7A — Semantic QA Signal Expansion

| Item | File | Status | Notes |
|------|------|--------|-------|
| NarrativeVoiceEvaluator | `evaluation/evaluators.py` | ❌ Not Done | POV breaks, tense shifts |
| EmotionalArcEvaluator | `evaluation/evaluators.py` | ❌ Not Done | Flat emotional progression |
| DialogueQualityEvaluator | `evaluation/evaluators.py` | ❌ Not Done | Talking heads, expo dumping |
| Register new evaluators | `evaluation/registry.py` | ❌ Not Done | |

### Batch 7B — Revision Task Quality

| Item | File | Status | Notes |
|------|------|--------|-------|
| Evidence-linked revision tasks | `revision_engine.py` | ❌ Not Done | Reference specific QA finding |
| Bounded repair plans | `repair/planner.py` | ❌ Not Done | Clear success criteria |
| API revision task responses | `web/app.py` | ❌ Not Done | Include evidence links |

### Batch 7C — Revision Effectiveness Scoring

| Item | File | Status | Notes |
|------|------|--------|-------|
| RevisionDeltaEvaluator enhancement | `evaluation/evaluators.py` | ❌ Not Done | Score problem resolution |
| revision_effectiveness_score | `evaluation/scorecard.py` | ❌ Not Done | Resolved/total ratio |
| Revision effectiveness metrics | `pipeline_analytics.py` | ❌ Not Done | |

---

## WS-8 — Editorial Asset Operationalization

### Batch 8A — Asset Inventory & Classification

| Item | Status | Notes |
|------|--------|-------|
| Create `docs/editorial/ASSET_INVENTORY.md` | ❌ Not Done | Classification of all editorial asset families |
| Audit `libraries/editorial_packs/` (6 packs) | ❌ Not Done | |
| Audit `libraries/genre_bundles/` (30 bundles) | ❌ Not Done | |
| Audit `libraries/style_presets/` (34 presets) | ❌ Not Done | |
| Audit `libraries/repair_precedents/` | ❌ Not Done | |
| Classify: Operational / High-value-unused / Later-useful / Archive-only | ❌ Not Done | |

### Batch 8B — Runtime Wiring Targets

| Item | File | Status | Notes |
|------|------|--------|-------|
| EditorialRuleEvaluator | `evaluation/evaluators.py` | ❌ Not Done | Load ERP-SEMANTIC-GATING-V1.json |
| Scene lexicon wiring | `scene_engine.py` | ❌ Not Done | SLX-GLOBAL-SCENE-SIGNALS-V1.json |
| Register new evaluator | `evaluation/registry.py` | ❌ Not Done | |
| Narrative graph wiring | `editorial_intelligence.py` | ❌ Not Done | NG-INTERACTION-MOTIFS-V1.json |

### Batch 8C — Writer-Facing Surfacing

| Item | File | Status | Notes |
|------|------|--------|-------|
| EditorialPostureSummary active controls | `EditorialPostureSummary.tsx` | ❌ Not Done | Which controls active and why |
| EditorPage contextual editorial guidance | `EditorPage.tsx` | ❌ Not Done | Style match guidance |
| displayLabels.ts editorial labels | `displayLabels.ts` | ❌ Not Done | |

---

## Cross-Cutting Infrastructure

### CI/CD & Project Setup ✅ COMPLETE (pre-existing)

| Item | Status | Notes |
|------|--------|-------|
| `.github/workflows/ci.yml` | ✅ Complete | CI pipeline |
| `.github/workflows/copilot-setup-steps.yml` | ✅ Complete | Agent setup |
| `.github/PULL_REQUEST_TEMPLATE.md` | ✅ Complete | PR template |
| `.github/ISSUE_TEMPLATE/product-alignment.yml` | ✅ Complete | Issue template |
| `Makefile` | ✅ Complete | Build/test commands |
| `.env.example` | ✅ Complete | Environment config |
| `AGENTS.md` | ✅ Complete | Agent operating protocol |
| `CONTRIBUTING.md` | ✅ Complete | Contribution guidelines |
| `CHANGELOG.md` | ✅ Complete | Change log |

### Frontend Foundation ✅ COMPLETE (pre-existing)

| Component | Status | Notes |
|-----------|--------|-------|
| 16 page components | ✅ Complete | All major pages exist |
| React Query data layer | ✅ Complete | API client + hooks |
| Zustand stores (appStore, modeStore, editorStore) | ✅ Complete | State management |
| Two-rail navigation model | ✅ Complete | Global + project rails |
| Shared component library | ✅ Complete | Card, Badge, DataTable, etc. |
| 155 frontend tests | ✅ Complete | All passing |
| Vitest + jsdom test setup | ✅ Complete | |

### Backend Foundation ✅ COMPLETE (pre-existing)

| Component | Status | Notes |
|-----------|--------|-------|
| Golden Path pipeline engine | ✅ Complete | 13-stage pipeline |
| Evaluation engine | ✅ Complete | QA evaluators |
| Export engine | ✅ Complete | Novel export |
| Revision/repair engine | ✅ Complete | Revision management |
| Editorial intelligence engine | ✅ Complete | Post-QA analysis |
| Continuity ledger | ✅ Complete | Canon tracking |
| Mode policy system | ✅ Complete | Hybrid + Quick Draft |
| Child documents API | ✅ Complete | Document decomposition |
| Source registry/retrieval | ✅ Complete | Research integration |
| Web API endpoints | ✅ Complete | REST API |
| CLI interface | ✅ Complete | Command line |
| 445+ backend tests | ✅ Complete | |

---

## Active Workstreams (Parallel Tracks)

### Track A: Editorial Intelligence Automation ✅ COMPLETE

- **Location**: `workstreams/editorial_intelligence_automation/`
- **Core module**: `src/novelwriter/editorial_intelligence.py`
- **Components**: EditorialIntelligenceEngine, EditorialGatekeeper, EditorialDecisionLog, StyleConsistencyAnalyzer
- **Prompt definitions**: editorial_style_analysis, editorial_narrative_analysis
- **Status**: Implementation notes complete, manifests defined

### Track B: Platform Reliability & Governance ✅ COMPLETE

- **Location**: `workstreams/platform_reliability_governance/`
- **Modules** (all with tests):
  - `setup_validator.py` — Pre-flight environment checks
  - `runtime_diagnostics.py` — Deep health checks
  - `manifest_validator.py` — Artifact validation
  - `governance_enforcer.py` — 7 automated governance rules
  - `artifact_integrity.py` — SHA-256 checksums
  - `audit_logger.py` — Structured audit trail
  - `pipeline_hooks.py` — Pipeline integration
  - `api_router.py` — REST API endpoints
  - `cli.py` — Command-line interface
- **Tests**: 9 test files covering all modules
- **Runbooks**: governance_audit.md, recovery.md, troubleshooting.md
- **Status**: Production-ready

### Track C: Source Intelligence & Retrieval ✅ COMPLETE

- **Location**: `workstreams/source_intelligence_retrieval/`
- **Architecture**: Source Registry, Record Store, Source Retriever
- **Reference docs**: policy_matrix.md, rights_provenance.md, extraction target model, gating rules
- **Validation**: validation_report.json
- **Status**: Production-ready

---

## Dependency Map

```
WS-3A → WS-3B → WS-3C      (sequential within track)
WS-5A → WS-5B → WS-5C      (sequential within track)
WS-8A → WS-8B → WS-8C      (sequential within track)
WS-2A → WS-2B → WS-2C      (sequential within track)
WS-4A → WS-4B → WS-4C      (sequential within track)
WS-6A → WS-6B → WS-6C      (sequential within track)
WS-7A → WS-7B → WS-7C      (sequential within track)

Cross-track dependencies:
- WS-3 should complete before WS-2 (layout before terminology)
- WS-5A should precede WS-8C (metrics schema helps editorial surfacing)
- WS-6 should complete before WS-7 (better upstream before QA expansion)

Parallelization groups:
- Track A (WS-3 → WS-2 → WS-4): Frontend writer-surface curation
- Track B (WS-5): Observability — standalone
- Track C (WS-8): Editorial assets — standalone
- Track D (WS-6 → WS-7): Deep semantic quality — backend-focused
```

---

## Verification Commands

```bash
# Backend tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q

# Frontend tests
npm test --prefix frontend

# Frontend build check
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)

# Repo-native shortcuts
make install
make test
make test-frontend
make lint
```

### Current Test Status (as of PR)

| Suite | Result | Notes |
|-------|--------|-------|
| Frontend (vitest) | ✅ 155/155 pass | 3 previously-failing tests fixed by PR |
| Frontend build (vite) | ✅ Pass | |
| Frontend lint (eslint) | ✅ Pass | |
| Frontend type-check (tsc) | ⚠️ 2 pre-existing errors | `ProgressStep.tsx` spec_summary property |
| Backend (pytest) | ✅ 445+ pass | Pre-existing |

---

## Risk Register

| Risk | Severity | Mitigation |
|------|----------|------------|
| WorkstationPage (~1453 lines) reorganization touches many test assumptions | High | Run full test suite after each sub-batch |
| Backend golden_path.py (~2499+ lines) changes could break pipeline stages | High | Integration test through full pipeline run |
| Terminology changes must not break internal schema names | Medium | Follow 08_CANONICAL_TERMINOLOGY_POLICY — UI only |
| Pre-existing type errors in ProgressStep.tsx may mask new issues | Low | Fix before WS-5A |
| Monolithic novel_spec decomposition has data migration implications | Medium | Maintain backward compatibility per ADR 0002 |
| Three deferred modes (Heavy Outliner, Discovery, Series) are spec'd but unbuilt | Low | Explicitly deferred; no deadline pressure |

---

## Summary Scorecard

### Completed ✅
- Architecture canon (9+ documents)
- Project shell & navigation (WS-1, this PR)
- Session reentry & project switch invalidation
- Dashboard stage summary & next-steps guidance
- Progress & Quality readiness signals
- Mode selection with explanation cards
- Pre-existing test fixes
- 3 active workstreams (editorial intelligence, platform reliability, source intelligence)
- Full backend pipeline engine (golden path, evaluation, export, revision, editorial)
- Full frontend page surface (16 pages)
- CI/CD & project infrastructure

### Remaining ❌
- WS-2: Terminology normalization (6 pages need header framing, displayLabels extensions)
- WS-3: Workstation & editor curation (largest visual impact, 3 batches)
- WS-4: Results, export, re-entry & compare trust (3 batches)
- WS-5: Observability & performance perception (3 batches, partial start)
- WS-6: Seed fidelity & planning quality (3 batches, backend-focused)
- WS-7: Semantic QA & revision effectiveness (3 batches, backend-focused)
- WS-8: Editorial asset operationalization (3 batches, mixed frontend/backend)
- `docs/editorial/ASSET_INVENTORY.md` creation
- ComparePage, ArtifactDetailPage, EditorPage writer-framing
- LoadingSpinner/EmptyState variant system
- Live auto-refresh polling for running workflows
- New backend evaluators (6+ planned)
- Revision effectiveness scoring
- Placeholder detection in draft output

### Recommended Next Priority
1. **WS-3A** (Workstation Information Hierarchy) — Highest writer-visible impact, no dependencies
2. **WS-5A** (Timing & Metrics Truth) — Enables downstream observability work
3. **WS-2A** (Page Purpose & Hierarchy) — Quick wins across many pages
