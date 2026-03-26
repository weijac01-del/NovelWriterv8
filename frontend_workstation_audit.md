# Frontend Workstation Audit

> Grounded in code at `frontend/src/`. Assessment of all 10 routes, their alignment with the artifact-first pipeline model, and actionable findings.

---

## 1. Route Inventory

| # | Route | Page Component | Purpose |
|---|---|---|---|
| 1 | `/` | Redirect → `/new-run` | Default entry point |
| 2 | `/new-run` | `GoldenPathPage` | Full pipeline execution wizard |
| 3 | `/dashboard` | `DashboardPage` | Project overview + stats |
| 4 | `/runs` | `RunsPage` | Pipeline run history |
| 5 | `/runs/:checkpointId` | `RunDetailPage` | Individual run inspection |
| 6 | `/artifacts` | `ArtifactBrowserPage` | Artifact search and filtering |
| 7 | `/artifacts/:artifactId` | `ArtifactDetailPage` | Artifact inspection, lock, validate, lineage |
| 8 | `/editor/:artifactId` | `EditorPage` | Structured + raw artifact editing |
| 9 | `/compare/:artifactId/:otherRevision` | `ComparePage` | Revision diff viewer |
| 10 | `/analytics` | `AnalyticsPage` | Pipeline metrics and QA trends |
| 11 | `/settings` | `SettingsPage` | Provider configuration (read-only) |

---

## 2. Per-Route Assessment

### Route 1: `/new-run` — GoldenPathPage

**Alignment: ★★★★★ Excellent**

The golden path wizard is the strongest artifact-first surface. It implements the full pipeline sequence in 4 steps:

| Step | Component | What It Does |
|---|---|---|
| Launch | `LaunchStep` | Collects project name, genre, themes, seed, chapter count |
| Concepts | `ConceptSelectionStep` | Displays 3 generated concepts with scores; user greenlights one |
| Progress | `ProgressStep` | Shows 10 pipeline stages with real-time status |
| Results | `ResultsStep` | Groups produced artifacts by type; offers export |

**Strengths:**
- Enforces the pipeline sequence (seed → concept → spec → draft → QA)
- Concept greenlight is an explicit user decision, not automatic
- Artifact grouping in results (Concepts, Specs, Drafts, QA, Other)
- Pipeline stages map to actual backend stages

**Gaps:**
- No spec review/edit step between spec generation and drafting — the user cannot inspect or edit the spec before the pipeline continues
- No explicit lock step visible in the wizard
- Planning stage is listed in progress but the user has no visibility into the planning artifact before drafting begins
- Export section shows available downloads but does not trigger actual export via the API

### Route 2: `/dashboard` — DashboardPage

**Alignment: ★★★★☆ Good**

Displays 4 stat cards and recent runs. Connects to real backend data.

| Card | Data Source |
|---|---|
| Continuity Warnings | `dashboard.continuity_warnings` |
| Repair Queue | `dashboard.repair_queue` |
| Recent Artifacts | `dashboard.recent_artifacts` |
| Benchmark Runs | `dashboard.benchmark_summary` |

**Strengths:**
- Continuity and repair stats surface pipeline health, not just UI metrics
- Recent runs table with direct navigation

**Gaps:**
- No quick view of current spec lock status
- No view of QA gate status for active projects
- No planning artifact visibility

### Route 3: `/runs` — RunsPage

**Alignment: ★★★★☆ Good**

Lists all pipeline runs with filtering by status and free-text search.

**Strengths:**
- Real data from `getRuns()` API
- Status filter: completed/running/failed/pending
- Token and cost columns provide inference cost visibility

**Gaps:**
- No filtering by pipeline stage reached (e.g. "runs that failed at QA")
- No direct action to resume/retry a failed run

### Route 4: `/runs/:checkpointId` — RunDetailPage

**Alignment: ★★★★★ Excellent**

Multi-tab view with Timeline, Pipeline Graph, Issues, and Artifacts.

**Strengths:**
- Pipeline graph shows per-node status, tokens, cost
- Issues tab surfaces continuity/QA problems directly
- Artifacts tab links to individual artifact detail pages
- Full traceability from run → nodes → artifacts

**Gaps:**
- No repair plan visibility within the run detail (repair is a separate concern)

### Route 5: `/artifacts` — ArtifactBrowserPage

**Alignment: ★★★★★ Excellent**

Advanced filtering with 6 dimensions and batch detail loading.

**Strengths:**
- Type, project, run, lock status, revision status, and search filters
- Lock status fetched via batch detail queries
- URL params persisted for shareable filter states
- Edit and inspect actions per artifact

**Gaps:**
- Artifact type filter uses a static list (`novel_spec, character_sheet, world_bible, chapter_draft, style_guide, plot_outline`) — does not cover all 39 artifact types from the registries
- No dependency graph visualization

### Route 6: `/artifacts/:artifactId` — ArtifactDetailPage

**Alignment: ★★★★★ Excellent**

The most comprehensive artifact surface with 7 tabs.

| Tab | Capability |
|---|---|
| Overview | Metadata, provenance, status, version, tags, depends_on |
| Rendered | Type-specific rendering (special handling for novel_spec) |
| Raw Payload | Full JSON dump |
| Validation | Run validation, show errors |
| History | Revision timeline with compare buttons |
| Lineage | Parent/children/chain navigation |
| Diff / Compare | Select revision, show diff |

**Strengths:**
- Lock/unlock with confirmation dialogs
- Validate-and-lock workflow for specs
- Revision history with diff comparison
- Lineage tracking (parents, children, chain)
- Type-specific rendering for NovelSpec (story architecture, characters, chapter plan, style)

**Gaps:**
- No inline QA results display (must navigate to QA artifact separately)
- No "trigger revision" action from artifact detail

### Route 7: `/editor/:artifactId` — EditorPage

**Alignment: ★★★★★ Excellent**

Full structured and raw editing with lock enforcement.

**Strengths:**
- Structured mode: field-by-field editing with validation errors per field
- NovelSpec gets dedicated sections (Story Architecture, Characters, Settings, Chapter Plan, Style Controls)
- Lock enforcement: locked artifacts offer "Save as Revision" only
- Spec review workflow via `?workflow=spec-review` query parameter
- Validate & Lock Spec button for the spec gate
- Unsaved changes warning on navigation
- `DANGEROUS_KEYS` set blocks prototype pollution

**Gaps:**
- No side-by-side preview while editing
- Style controls use text inputs rather than parameterized sliders (despite the model defining 0–1 float ranges)

### Route 8: `/compare/:artifactId/:otherRevision` — ComparePage

**Alignment: ★★★★☆ Good**

Side-by-side metadata comparison and raw diff.

**Strengths:**
- Revision dropdown to select comparison target
- `DiffPanel` component for content diff
- Metadata comparison table

**Gaps:**
- No semantic diff (field-by-field comparison for structured artifacts)
- Only compares raw payloads, not rendered views

### Route 9: `/analytics` — AnalyticsPage

**Alignment: ★★★★☆ Good**

Pipeline performance metrics and QA trends.

| Section | Content |
|---|---|
| Summary cards | Total runs, success rate, QA pass rate, avg word count, revision rate, top failure stage |
| Stage performance | Per-stage: runs, pass rate, avg duration, P95 duration |
| QA trends | Per-run QA status, pass rate, narrative score, revision flag |
| Genre distribution | Run counts by genre |

**Strengths:**
- Real data from `getPipelineAnalytics()` and `getQATrends()` APIs
- QA trend tracking shows narrative quality progression
- Revision rate metric ties evaluation to repair burden

**Gaps:**
- No cost trend charts (tokens/cost over time)
- No evaluator-level breakdown (which of the 17 evaluators fail most often)

### Route 10: `/settings` — SettingsPage

**Alignment: ★★★☆☆ Adequate**

Read-only provider configuration display.

**Strengths:**
- Lists all configured providers with their settings
- Dynamic field rendering

**Gaps:**
- No editing capability (read-only)
- No AI mode toggle (mock/real/offline)
- No prompt registry inspection
- No export format configuration

---

## 3. Surfaces That Reflect the Artifact-First Model Well

| Surface | Why |
|---|---|
| **GoldenPathPage** | Enforces seed → concept → spec → draft → QA pipeline order |
| **ArtifactDetailPage** | 7 tabs centered on artifact lifecycle (lineage, versioning, validation, lock) |
| **EditorPage** | Lock enforcement, revision tracking, spec review workflow gate |
| **RunDetailPage** | Pipeline graph → artifacts → issues traceability |
| **ArtifactBrowserPage** | Multi-dimensional artifact filtering with lock/revision awareness |

## 4. Surfaces That Reflect It Poorly

| Surface | Issue |
|---|---|
| **SettingsPage** | No artifact or pipeline awareness — just a provider list |
| **DashboardPage** | Shows run-level stats but doesn't surface spec lock or QA gate status |

---

## 5. Dead or Placeholder Surfaces

**None found.** All 10 routes connect to real API endpoints via `frontend/src/api/client.ts` (28 endpoints). No TODO markers, stub data, or placeholder components were detected in any page component.

---

## 6. Missing Workflows

### 6.1 Export Trigger (Priority: High)

The API client defines `getExportCenter()` → `/api/export-center`, but no frontend route or page exposes an export trigger. The `ResultsStep` in the golden path shows export links but only for golden path runs — there is no general-purpose export workflow for arbitrary artifact sets.

**Impact:** Users cannot export artifacts outside of the golden path flow.

### 6.2 Planning Visibility (Priority: Medium)

The pipeline generates planning artifacts (`PlanningArtifact` with chapter outlines), but the golden path wizard does not surface them. Users go from spec generation directly to drafting with no opportunity to review or modify the plan.

**Impact:** Misalignment with the documented pipeline model where planning is a distinct, inspectable stage.

### 6.3 QA Gate in Golden Path (Priority: High)

The golden path `ProgressStep` lists "Quality Evaluation" as a pipeline stage, but there is no user-facing gate where QA results are presented for review before the run completes. QA runs automatically and results are only visible after-the-fact in the results step.

**Impact:** The QA gate, which is a core product invariant, is not surfaced as an interactive decision point.

### 6.4 Repair Plan Visibility (Priority: Medium)

The `RepairPlanner` produces structured repair plans with issue clusters, blast radius estimates, and recommended strategies. No frontend surface displays these. Repair data is only visible if you browse to the raw repair artifact.

**Impact:** The repair pipeline's sophisticated planning output is invisible to users.

### 6.5 Spec Review Before Drafting (Priority: High)

The editor supports a spec review workflow (`?workflow=spec-review`), but the golden path wizard does not include a spec review step. The wizard jumps from spec generation to pipeline execution.

**Impact:** Users cannot inspect or edit the generated spec before committing to drafting — this contradicts the lock-before-draft invariant's intent of human review.

### 6.6 Continuity Ledger Inspection (Priority: Low)

The `ContinuityLedgerV2` tracks entities, relationships, knowledge, object custody, timeline, obligations, and conflicts. No dedicated view surfaces this rich data. Users must find the continuity artifact in the browser and view its raw JSON.

**Impact:** One of the most valuable pipeline outputs has no human-friendly presentation.

---

## 7. Quick Wins for Improvement

| # | Improvement | Effort | Impact |
|---|---|---|---|
| 1 | **Add spec review step to golden path** — insert a step between concept greenlight and pipeline execution that shows the generated spec in the editor with the `?workflow=spec-review` param | Medium | High — enforces lock-before-draft |
| 2 | **Add QA results step to golden path** — show QA results with pass/fail before marking the run complete; offer "revise" action | Medium | High — makes QA gate interactive |
| 3 | **Add export page** — create `/export` route that lists runs and lets users select artifacts for export in any format | Medium | High — missing core feature |
| 4 | **Surface planning artifacts in golden path** — show chapter outlines after spec lock, before drafting begins | Low | Medium — visibility improvement |
| 5 | **Add evaluator breakdown to analytics** — show which of the 17 evaluators fail most often across runs | Low | Medium — actionable quality data |
| 6 | **Expand artifact type filter** — update `ArtifactBrowserPage` filter to include all 39 artifact types instead of the current static list of 6 | Low | Low — completeness |
| 7 | **Add style sliders to editor** — replace text inputs with range sliders for the 5 float-valued style controls (tone, diction, rhythm, narration_distance, content_intensity) | Low | Low — UX polish |
| 8 | **Add settings editing** — allow toggling AI mode (mock/real/offline) and viewing registered prompts | Medium | Low — convenience |
| 9 | **Add continuity ledger view** — render entity table, timeline, obligation tracker from ledger data | Medium | Medium — surfaces valuable data |
| 10 | **Add dashboard QA gate status** — show current spec lock status and most recent QA pass/fail on dashboard | Low | Medium — at-a-glance pipeline health |

---

## 8. API Coverage Assessment

The frontend client (`api/client.ts`) defines 28 endpoints. Coverage:

| API Endpoint | Used By Route | Status |
|---|---|---|
| `GET /api/health` | — | ✅ Available, not surfaced |
| `GET /api/dashboard` | Dashboard | ✅ Connected |
| `GET /api/runs` | Runs | ✅ Connected |
| `POST /api/runs` | — | ✅ Available, not surfaced |
| `POST /api/golden-path/runs` | Golden Path | ✅ Connected |
| `GET /api/golden-path/runs/:id` | Golden Path | ✅ Connected |
| `POST /api/golden-path/runs/:id/greenlight` | Golden Path | ✅ Connected |
| `GET /api/runs/:id` | Run Detail | ✅ Connected |
| `GET /api/artifacts` | Artifact Browser | ✅ Connected |
| `GET /api/artifacts/:id` | Artifact Detail, Browser | ✅ Connected |
| `POST /api/artifacts/:id` | Editor | ✅ Connected |
| `POST /api/artifacts/:id/validate` | Detail, Editor | ✅ Connected |
| `POST /api/artifacts/:id/lock` | Detail, Editor | ✅ Connected |
| `POST /api/artifacts/:id/validate-lock` | Editor | ✅ Connected |
| `POST /api/artifacts/:id/unlock` | Detail, Editor | ✅ Connected |
| `GET /api/artifacts/:id/history` | Detail, Compare | ✅ Connected |
| `GET /api/artifacts/:id/lineage` | Detail | ✅ Connected |
| `GET /api/artifacts/:id/diff/:rev` | Detail, Compare | ✅ Connected |
| `GET /api/search` | — | ⚠️ Defined, no UI surface |
| `GET /api/providers` | Settings | ✅ Connected |
| `GET /api/benchmarks` | — | ⚠️ Defined, no UI surface |
| `GET /api/export-center` | — | ⚠️ Defined, no UI surface |
| `GET /api/examples/novel-spec` | — | ⚠️ Defined, no UI surface |
| `GET /api/analytics/pipeline` | Analytics | ✅ Connected |
| `GET /api/analytics/qa-trends` | Analytics | ✅ Connected |

**4 endpoints** are defined in the client but have no frontend UI: search, benchmarks, export-center, and example novel-spec.
