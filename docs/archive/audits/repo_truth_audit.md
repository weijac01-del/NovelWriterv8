# Historical Repository Truth Audit Snapshot

> **Status:** historical snapshot / evidence only.
> This file preserves a point-in-time audit view and may intentionally contain statements that were correct when written but are no longer current truth.
> For active truth, use `README.md`, `docs/architecture/README.md`, and `docs/mvp/Development_Tracker_MVP.md`.


> Generated from codebase inspection. Classifies every major system area
> as **working**, **partial**, **stale**, **misleading**, or **missing**.
>
> **Historical evidence note:** This is an audit snapshot, not the evergreen operational status owner.
> For current implementation status authority, use `docs/mvp/Development_Tracker_MVP.md`.

> **Controlling authority:** The architecture documents in `docs/product/`
> (`PRODUCT_FOUNDATION.md`, `SYSTEM_WORKFLOW.md`) are the canonical source
> for product architecture. This audit reflects the current implementation
> truthfully against that canon. Where terminology differs between internal
> code identifiers and writer-facing labels, this document preserves code
> names verbatim and uses canonical product terms elsewhere.

---

## Status Legend

| Status       | Definition |
|--------------|------------|
| ✅ Working    | Code exists, tests pass, does what it claims |
| 🟡 Partial    | Core logic exists but incomplete or not fully integrated |
| 🟠 Stale      | Code/docs exist but are outdated or diverged from reality |
| 🔴 Misleading | Documentation or naming implies capability that doesn't exist |
| ⬛ Missing     | No implementation exists |

---

## 1. Golden Path Pipeline — ✅ Working

**Location:** `src/novelwriter/golden_path.py` (2,146 lines)

13 stages fully implemented in `GoldenPathRunner`:

| # | Stage | Engine Class | Status |
|---|-------|-------------|--------|
| 1 | Input Normalization | `InputNormalizer` | ✅ |
| 2 | Concept Generation | `ConceptGenerator` | ✅ |
| 3 | Concept Evaluation | `ConceptEvaluator` | ✅ |
| 4 | Concept Greenlight | `GoldenPathRunner` (human gate) | ✅ |
| 5 | Spec Generation | `SpecGenerator` / `SpecBuilder` | ✅ |
| 6 | Spec Validation | `SpecValidator` | ✅ |
| 7 | Spec Lock | `SpecLocker` | ✅ |
| 8 | Planning | `PlanningEngine` | ✅ |
| 9 | Drafting | `DraftingEngine` | ✅ |
| 10 | Continuity Update | `ContinuityUpdater` | ✅ |
| 11 | Editorial Review | `QAEvaluator` / `EnhancedQAGate` | ✅ |
| 12 | Revision (optional) | `RevisionPipeline` | ✅ |
| 13 | Export | `ExportBundler` | ✅ |

Two-phase API: `prepare_concepts()` → human greenlight → `complete_from_greenlight()`.
**298 backend tests pass.** Pipeline analytics recorded after every run.

---

## 2. AI Execution Layer — ✅ Working

**Location:** `src/novelwriter/ai/`

| Component | File | Status |
|-----------|------|--------|
| `AIExecutor` | `ai/executor.py` (458 lines) | ✅ |
| `PromptRegistry` | `ai/prompts/registry.py` | ✅ |
| GitHub Models provider | `ai/providers/github_models.py` | ✅ |
| Mock provider | `ai/providers/` | ✅ |

**12 YAML prompt definitions** in `ai/prompts/definitions/`:

| Prompt | Purpose |
|--------|---------|
| `input_normalization.prompt.yml` | Seed → structured input |
| `concept_generation.prompt.yml` | Generate concept candidates |
| `concept_evaluation.prompt.yml` | Score/rank concepts |
| `spec_generation.prompt.yml` | Build novel spec |
| `planning.prompt.yml` | Chapter-level planning |
| `drafting.prompt.yml` | Chapter prose generation |
| `continuity_summary.prompt.yml` | Ledger updates |
| `qa_evaluation.prompt.yml` | Quality assessment |
| `repair_plan.prompt.yml` | Repair strategy |
| `revision_continuity.prompt.yml` | Continuity revision pass |
| `revision_developmental.prompt.yml` | Developmental revision pass |
| `revision_line.prompt.yml` | Line-level revision pass |

**Note:** Drafting in the Golden Path is currently **template-based** (procedural `DraftingEngine`), not AI-driven. The `drafting.prompt.yml` exists but the pipeline uses deterministic chapter generation. AI drafting via `SceneEngine` exists separately but is not wired into the Golden Path.

---

## 3. Evaluation Layer — ✅ Working

**Location:** `src/novelwriter/eval_engine.py` (1,847 lines)

`EvaluatorRegistry.create_default_registry()` registers **17 evaluators**:

| # | Evaluator | Family | What it checks |
|---|-----------|--------|----------------|
| 1 | `PovConsistencyEvaluator` | Continuity | POV shifts within chapters |
| 2 | `RepetitionEvaluator` | Style | Word/phrase repetition |
| 3 | `ContradictionDetector` | Continuity | Factual contradictions via negation patterns |
| 4 | `ContinuityIntegrityEvaluator` | Continuity | Entity/timeline consistency |
| 5 | `PacingEvaluator` | Structure | Sentence length variance, dialogue ratio |
| 6 | `StyleDriftEvaluator` | Style | Consistency of tone/diction parameters |
| 7 | `ObligationFulfillmentEvaluator` | Structure | Checkov's-gun tracking |
| 8 | `PlanFollowingEvaluator` | Structure | Draft adherence to chapter plan |
| 9 | `TimelineConsistencyEvaluator` | Continuity | Chronological ordering |
| 10 | `CharacterKnowledgeEvaluator` | Continuity | Info characters shouldn't know |
| 11 | `ObjectCustodyEvaluator` | Continuity | Physical object tracking |
| 12 | `WorldRuleEvaluator` | Continuity | World-building consistency |
| 13 | `SetupPayoffEvaluator` | Structure | Setup/payoff resolution |
| 14 | `RevealTimingEvaluator` | Structure | Information reveal pacing |
| 15 | `ChapterEndingEvaluator` | Structure | Chapter hook/cliffhanger quality |
| 16 | `PlanAdherenceEvaluator` | Structure | Structural adherence to plan |
| 17 | `ClicheSmooothingEvaluator` | Style | Cliché detection |

All rule-based (no AI calls). `EvalHarness` runs evaluators and aggregates into `EvalReport`.

---

## 4. Revision / Repair — ✅ Working

| Component | File | Lines |
|-----------|------|-------|
| `RevisionPipeline` | `revision_engine.py` | 832 |
| `SpanRepairEngine` | `repair_engine.py` | 1,121 |

`RevisionPipeline` runs multi-pass revision cycles (developmental → continuity → line editing) when editorial review fails. Enabled via `enable_revision=True` on `GoldenPathInput`. `RepairEngine` provides span-level targeted repair with `IssueReportBuilder`.

---

## 5. Continuity Tracking — ✅ Working

| Component | File | Lines |
|-----------|------|-------|
| `ContinuityLedger` model | `models.py` | — |
| `ContinuityUpdater` | `golden_path.py` | — |
| Standalone ledger engine | `continuity_ledger.py` | 459 |

Tracks: entities, timeline events, setup/payoff pairs, unresolved threads, chapter summaries.

---

## 6. Export Engine — ✅ Working

**Location:** `src/novelwriter/export_engine.py` (1,119 lines)

- EPUB generation with metadata, cover, chapter structure
- JSON bundle export (full document graph)
- `ExportBundler` in golden_path.py produces `ExportBundle` with file paths and manifest

---

## 7. Frontend / Web — ✅ Working

**Location:** `frontend/` — React 19 + TypeScript + Vite 8

| Route | Page | Purpose |
|-------|------|---------|
| `/` | Redirect → `/dashboard` | Default entry |
| `/new-run` | `GoldenPathPage` | 5-step guided Workflow (Launch → Concepts → Blueprint Review → Progress → Results) |
| `/dashboard` | `DashboardPage` | Stats, recent runs, quick actions |
| `/runs` | `RunsPage` | Run history with status filtering |
| `/runs/:checkpointId` | `RunDetailPage` | Timeline, graph, issues, documents |
| `/artifacts` | `ArtifactBrowserPage` | Browse/filter documents |
| `/workstation` | `WorkstationPage` | Writing Studio with binder, planning, raw document, and export surfaces |
| `/planning` | Redirect → `/workstation?tab=planning` | Planning Board reentry into Writing Studio |
| `/artifacts/:artifactId` | `ArtifactDetailPage` | Rendered + raw + validation + history + version tree |
| `/editor/:artifactId` | `EditorPage` | JSON editor with structured/raw modes, validate-and-lock |
| `/compare/:a/:b` | `ComparePage` | Version diff |
| `/analytics` | `AnalyticsPage` | Pipeline success rate, editorial review trends, word counts |
| `/runs/:runId/planning` | `PlanningWorkspacePage` | Run-scoped Planning Board workspace |
| `/settings` | `SettingsPage` | Provider configuration |

**State:** Zustand (UI) + TanStack React Query (server). **14 routes; 26 tests pass.**

---

## 8. CLI — ✅ Working

**Location:** `src/novelwriter/cli.py` (552 lines) — Typer-based

| Command | Purpose |
|---------|---------|
| `export-schemas` | Dump Pydantic models as JSON Schema |
| `smoke` | Quick pipeline smoke test |
| `ingest` | Ingest corpus/research material |
| `eval` | Run evaluation on a document |
| `benchmark` | Run eval benchmark suite |
| `export` | Export documents to EPUB/bundle |
| `providers` | List configured AI providers |
| `run-pipeline` | Execute a named pipeline |
| `spec-build` | AI-assisted spec generation |
| `research` | Run research pipeline |
| `editorial-checkpoints` | List editorial checkpoints |
| `editorial-run-report` | Generate run report |
| `editorial-qa-report` | Generate editorial review report |
| `editorial-ledger-report` | Generate continuity report |
| `editorial-context-summary` | Summarize context bundle |
| `run-golden-path` | Execute full Golden Path from CLI |
| `serve` | Start FastAPI web server |

---

## 9. Schema Layer — ✅ Working

**Location:** `src/novelwriter/models.py` (674 lines) — Pydantic v2

Key models: `SeedPacket`, `ConceptPacket`, `ResearchPacket`, `NovelSpec`, `ChapterPlan`, `CharacterProfile`, `StyleControls`, `StoryArchitecture`, `ContinuityLedger`, `QaResults`, `RevisionLog`, `FeedbackPacket`.

All models use `ConfigDict(extra="forbid")` for strict validation. Schema export available via `export-schemas` CLI command.

---

## 10. CI/CD — ✅ Working

**Location:** `.github/workflows/ci.yml`

| Job | Runner | Matrix |
|-----|--------|--------|
| `python-tests` | ubuntu-latest | Python 3.11, 3.12 |
| `frontend-tests` | ubuntu-latest | Node 22 |

Triggers on all pushes and pull requests.

---

## 11. Documentation — 🟡 Partial

| Document | Status | Issue |
|----------|--------|-------|
| `README.md` | ✅ Current | Accurate high-level overview |
| `AI_AGENT_START_HERE.md` | ✅ Current | Correct reading-order protocol |
| `PRODUCT_FOUNDATION.md` | ✅ Current | Vision and theory are stable |
| `SYSTEM_WORKFLOW.md` | 🟡 Partial | Describes north-star; some stages beyond current MVP |
| `Development_Tracker_MVP.md` | 🟡 Partial | Some items marked complete that have caveats |
| `MVP_GOLDEN_PATH.md` | ✅ Current | Matches actual implementation |
| `EXAMPLE_MVP_RUN.md` | 🟡 Partial | Example output may not match current schema |
| `MVP_KNOWN_LIMITATIONS.md` | ✅ Current | Honest about template-based drafting |

**Key drift:** Documentation describes AI-powered drafting as a near-term capability, but the pipeline currently uses deterministic template generation. The `SceneEngine` (1,111 lines) exists but is not integrated into the Golden Path.

---

## 12. Demo / Fixtures — 🟡 Partial

Golden Path fixtures exist for testing. `smoke` CLI command exercises the pipeline. However, there is no curated demo dataset that exercises every evaluator, and no pre-built example output bundle for showcase purposes.

---

## 13. Style Wizard UI — ⬛ Missing

Backend has `StylePreset` enum (literary, thriller, romance, fantasy, scifi, default) with numeric parameter presets for tone/diction/rhythm/narration_distance/content_intensity. `StyleControls` Pydantic model exists. **No dedicated UI** for editing style parameters — the Golden Path launch form accepts only a genre dropdown, not the full style parameter space.

---

## 14. Planning Visibility in UI — 🟨 Partial

`PlanningEngine` generates `PlanningArtifact` with chapter outlines, character arcs, and word targets. The guided Workflow now surfaces planning summaries and Planning Board reentry in `ProgressStep`/`ResultsStep`, but it still does **not** provide a full pre-draft planning-document review/edit checkpoint inside the main wizard.

---

## 15. Export Trigger in UI — ✅ Working

Backend has `GET /api/export-center` and download endpoints, and the Golden Path `ResultsStep` exposes a primary `.zip` package download plus individual export-file downloads from the results view.

---

## 16. SSE Consumption — ✅ Working

Backend exposes SSE endpoints, and the Golden Path `ProgressStep` consumes `GET /api/golden-path/runs/{run_id}/workflow-events` through `EventSource` with React Query polling kept as fallback.

---

## Summary

| Area | Status | Confidence |
|------|--------|------------|
| Golden Path Pipeline | ✅ Working | High — 13 stages, 298 tests |
| AI Execution Layer | ✅ Working | High — executor + 12 prompts + mock mode |
| Evaluation Layer | ✅ Working | High — 17 evaluators, harness, benchmarks |
| Revision / Repair | ✅ Working | High — RevisionPipeline + SpanRepairEngine |
| Continuity Tracking | ✅ Working | High — ledger with entities, timeline, threads |
| Export Engine | ✅ Working | High — EPUB + JSON bundle |
| Frontend / Web | ✅ Working | High — 14 routes, 26 tests |
| CLI | ✅ Working | High — 17 commands including serve |
| Schema Layer | ✅ Working | High — strict Pydantic v2 models |
| CI/CD | ✅ Working | High — 2-job GitHub Actions |
| Documentation | 🟡 Partial | Medium — some doc-to-reality drift |
| Demo / Fixtures | 🟡 Partial | Medium — smoke works, no showcase bundle |
| Style Wizard UI | ⬛ Missing | — |
| Planning Visibility UI | 🟨 Partial | — |
| Export Trigger UI | ✅ Working | — |
| SSE Consumption | ✅ Working | — |
