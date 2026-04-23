# CURRENT_STATE

This file is the authoritative current implementation truth for NovelWriter.

Use it for what is live now. Do not use it as architecture canon or historical archive.

## Scope

- Covers: implemented surfaces, runtime behavior that materially affects contributors, and active documentation authority posture.
- Does not cover: enduring canon rules in `docs/architecture/`, open-issue tracking in `docs/ACTIVE_ISSUES.md`, or historical-only context.

## Last verified

- Branch: work
- Verified on: 2026-04-22
- Basis: direct repo inspection of `frontend/src`, `src/novelwriter`, `src/novelwriter/models.py`, `src/novelwriter/web/app.py`, `tests/test_web_app.py`, and active docs.
- Includes: batch refresh (multi-chapter Flow Through) milestone implementation

## What is true now

- NovelWriter is a governed, document-first system with a Python backend and React/Vite frontend.
- Documentation authority is layered as: architecture canon -> current state -> active issues -> contributor/front-door docs -> historical audits.
- `docs/status/DOC_IMPACT.yaml` and `scripts/check_doc_impact.py` are present for doc-impact governance receipts/checks.

## Implemented now (high-signal)

### Product surfaces and ownership
- Frontend primary writer-facing surfaces include Project Selection, Workflow launch/detail, Project Overview, Blueprint, Planning Studio, Writing Studio, Documents browser/detail compatibility routes, Progress & Quality, and Settings.
- Surface ownership model is implemented in live routing/copy behavior:
  - Blueprint (`/blueprint`) for Blueprint Section authoring.
  - Planning Studio (`/planning`) for Planning Document authoring.
  - Writing Studio (`/workstation`) for chapter prose drafting with read-only Blueprint/Planning references.
- Compatibility routes (`/artifacts`, `/artifacts/:artifactId`, `/editor/:artifactId`) remain available for search/detail/deep links and route edit intent back to owning surfaces when ownership is clear.
  - Chapter-text compatibility route-outs now deep-link to Writing Studio with chapter-resolving identifiers (`chapter_id` preferred, then `packet_id`, then `artifact_id` as the last fallback). Writing Studio resolves those identifiers deterministically (artifact-id resolution maps through chapter-packet ownership data) and shows an explicit unresolved deep-link error when no truthful chapter mapping exists.
- Workflow surfaces are now framed as guided setup and routing surfaces (not downstream operational consoles); Workflow does not own export readiness checking, editorial review gating, revision plan management, or download actions. The ResultsStep is a routing summary that identifies what was produced and routes the user into owning surfaces (Blueprint, Planning Studio, Writing Studio, Export). Workflow stage labels use checkpoint/status language (Planning Checkpoint, Draft Checkpoint, Continuity Checkpoint, Editorial Checkpoint, Revision Checkpoint, Export Checkpoint) to make clear these are status reads, not operational lifecycle drivers. All editing, governance, and export actions belong to the owning surfaces.

### Blueprint implementation truth
- Blueprint is implemented as a seven-section governing design surface (Premise & Positioning, Story Structure, Cast, World & Continuity, Chapter Spine, Style & Editorial Intent, Revision Guardrails).
- New projects now auto-provision an unlocked Blueprint shell artifact at project creation, and Blueprint also exposes an explicit on-surface "Create Blueprint" provisioning action for legacy/fresh projects that still have no Blueprint artifact.
- Blueprint section editing uses full-screen modal takeover behavior with explicit section-state semantics (not-started / in-progress / complete).
- Blueprint section browser now always renders all seven canonical sections (mode policy no longer hides section cards), surfaces Blueprint-owned next-step guidance, and distinguishes no-Blueprint state vs empty auto-provisioned shell vs substantively started Blueprint state.
- Blueprint full-screen modal now enforces dirty-exit protection on close/cancel/escape/backdrop dismiss, renders canonical section icons in the modal header, and preserves truthful save lifecycle behavior for composite sections (no success close/toast until both spec + section-document writes complete).
- Blueprint section-status fail-closed cards now expose source-granular failure truth (spec fields vs section docs vs legacy fallback source) with source-specific retry actions; legacy fallback presence is also signaled at section-card and modal context.
- Blueprint preserves structured spec-field richness behind writer-facing sections using `novel_spec` + related structured data instead of collapsing to shallow section placeholders.
- Readiness routing for Blueprint-owned issues targets concrete writer-editable controls where available; advanced/source fallback remains secondary.

### Planning Studio implementation truth
- Planning Studio is implemented as list-plus-editor planning workflow.
- Planning Studio is the **canonical and only** initiation surface for Compose Chapter (ADR 0003). The backend composition endpoint `POST /api/planning-studio/compose-chapter` is live and enforces this contract, and Planning Studio now invokes it from the Chapter Packet composition controls to launch compose runs and route successful outcomes into Writing Studio.
- Planning Studio now renders the live stale-chapters queue from `GET /api/planning-studio/stale-queue?project_id=<PROJECT_ID>` and surfaces impacted / stale / conflicting chapters, active AI version source, and changed upstream references for each queue row.
- Planning Studio now uses chapter-scoped run recovery contracts for truthful non-clean run handling after initiation (`GET /api/planning-studio/chapters/{chapter_id}/compose-run` and `GET /api/planning-studio/chapters/{chapter_id}/refresh-run`) so initiation errors or non-clean initiation responses can recover durable run truth instead of collapsing to generic failure messaging.
- Planning Studio now initiates Flow Through refresh from live backend contracts (`GET /api/planning-studio/chapters/{chapter_id}/refresh-preflight` and `POST /api/planning-studio/refresh-chapter`), shows backend-provided manual-edit-loss warnings before writer-triggered refresh when applicable, surfaces residual durable run states (including `committed_pending_finalization`) truthfully, and routes recoverable run outcomes into Writing Studio via backend `writing_studio_path`.
- Canonical live planning types are present as editable planning documents: Chapter Packets, Scene Cards, Sequence Notes, Planning Notes.
- Chapter Packets are treated as operational drafting briefs; lighter planning note types remain bounded to planning use.
- Planning completeness/readiness semantics are type-aware with tighter semantic boundaries: Chapter Packets require non-trivial title AND >50 words of notes to be "ready" (title-only is "in_progress"); Scene Cards require scene intent/purpose content (title-only is "not_started"); Planning Notes surface a bounded-scope note when content exceeds 2000 words.
- Chapter Packet AI-import controls are explicitly disabled in-product during the pre-AI alignment phase to prevent misleading non-operational AI affordances. Backend V2 planning import routes (`/api/planning/v2/*`) are backend-operational but intentionally not exposed in writer-facing UI during pre-AI alignment; the backend handlers perform prompt generation, import mapping/validation, and commit logic while Planning Studio exposes no writer-facing AI affordances and remains manual-only.

### Composition infrastructure implementation truth (first-pass serial backbone)

- **New first-class schema entities** are defined in `src/novelwriter/models.py`:
  - `CompositionSnapshotRecord` — immutable upstream-state capture taken at compose initiation (before gates run).
  - `CompositionRunRecord` — record of one Chapter Composition operation family 2 run (ADR 0003). Full lifecycle states: `queued | running | succeeded | failed | cancelled`. First-pass serial backbone immediately transitions to terminal state.
  - `AIOperationReceiptRecord` — receipt for any AI operation that produces or modifies manuscript text. For `chapter_refresh` operations, the receipt also carries `prior_version_id` (the chapter draft version replaced by the refresh) as a canonically modeled field. Live refresh behavior now uses a truthful staged receipt lifecycle: the receipt is first persisted as `status: "running"` while the chapter packet commit is still pending, then rewritten to terminal `succeeded` or `failed` after `_persist_packet_revision(...)` either succeeds or fails. If post-commit finalization retries are still incomplete when a committed refresh version is observed, refresh read paths synthesize `committed_pending_finalization` rather than surfacing the stale pre-commit `running` state as though the commit had not happened.
  - `ManuscriptProvenanceBlockRecord` — authorship record for a manuscript text range. Live refresh behavior now also carries `commit_state: pending_commit | committed | commit_failed` so a precomputed version reference can be staged truthfully without being misrepresented as already committed chapter truth. If a committed refresh version is observed while the stored block is still `pending_commit`, provenance read paths synthesize `commit_state: committed_pending_finalization` so committed chapter truth is not misread as pre-commit staging.
  - `ChapterDraftVersionRecord` — extended with composition linkage fields (`composition_run_id`, `composition_snapshot_id`, `operation_receipt_id`, `provenance_block_id`) that are populated for `ai_composition` and `ai_refresh` sources. A `reverted_to_version_id` field is now also stored for `revert` source versions, enabling truthful revert-lineage resolution. Provenance is attached directly to canonical chapter-draft truth, not only in sidecar records.
  - All four composition entities registered in `SCHEMA_MODEL_REGISTRY`.

- **Backend composition endpoint (canonical initiation path)**:
  - `POST /api/planning-studio/compose-chapter?project_id=<PROJECT_ID>` — accepts `chapter_id` (preferred) or `packet_id` (migration compatibility mirror), with optional `note`. Enforces Blueprint lock, planning approval, and predraft gates. Persists snapshot first, then a `running` compose run record, then terminal records. On success: creates receipt and provenance block, persists composition linkage into the resulting `ChapterDraftVersionRecord` through `_persist_packet_revision` (forced new version per successful compose run), and returns `version_id` (canonical stable identifier), `packet_id`, and `writing_studio_path` (`/workstation?chapter_id=<ID>&compose_run_id=<RUN_ID>&focus=provenance`). On failure: records a `status: "failed"` terminal run and receipt, returns `version_id: null`, `writing_studio_path: null`.
  - `GET /api/planning-studio/compose-runs/{run_id}?project_id=<PROJECT_ID>` — retrieves run record with embedded snapshot. Enforces project ownership (403/403 if mismatched, 404 if absent).
  - `GET /api/planning-studio/chapters/{chapter_id}/compose-run?project_id=<PROJECT_ID>` — chapter-scoped discoverability/recovery endpoint. Returns the currently `running` run when present; otherwise returns the latest terminal run (`lookup_mode: running | latest_terminal`). This enables truthful polling and lost-response recovery without requiring the caller to already know `run_id`.
  - `POST /api/planning-studio/refresh-chapter?project_id=<PROJECT_ID>` — initiates Family 3 Chapter Refresh / Flow Through as a truthful writer-initiated downstream regenerate operation. On initiation it persists a new snapshot and a `running` refresh run (`operation_family: "chapter_refresh"`). The live refresh lifecycle is now a staged truthful sequence designed to satisfy both invariants simultaneously: (1) gate checks + in-memory packet preparation (`_prepare_packet_for_refresh`); (2) pre-computation of the would-be next version_id (`_precompute_refresh_version_id`) for internal staging only; (3) durable write of a non-success authoritative staging chain — receipt `status: "running"` plus provenance block `commit_state: "pending_commit"`; (4) chapter version commit via `_persist_packet_revision(...)`; if this commit fails, the route rewrites the staged receipt to `failed`, rewrites the staged provenance block to `commit_state: "commit_failed"`, rewrites the run to terminal `failed`, returns HTTP 500, and does NOT mutate the current active chapter version; (5) only after the packet commit succeeds does the route write durable success truth by rewriting the receipt to `succeeded`, the provenance block to `commit_state: "committed"`, and the run to terminal `succeeded`; these post-commit finalization writes and commit-failure rewrites now retry in-request so transient write failures are repaired before the route returns; (6) if a committed refresh version is ever observed with still-staged sidecars, refresh read paths surface `committed_pending_finalization` rather than misreporting the state as still pre-commit `running`; (7) `_refresh_release_projection(...)` remains the only non-authoritative fail-open derivative step. Canonical provenance read paths expose only `commit_state: "committed"` blocks for fully finalized success, while committed-but-not-yet-fully-finalized refreshes are surfaced truthfully through the synthesized `committed_pending_finalization` state. Gate/preparation failures still return the existing truthful `status: "failed"` response without mutating chapter state.
  - `GET /api/planning-studio/refresh-runs/{run_id}?project_id=<PROJECT_ID>` and `GET /api/planning-studio/chapters/{chapter_id}/refresh-run?project_id=<PROJECT_ID>` — refresh-run retrieval and lost-response recovery endpoints aligned to the durable run model used by compose.
  - `GET /api/planning-studio/chapters/{chapter_id}/refresh-preflight?project_id=<PROJECT_ID>` — preflight inspection contract for manual-edit-loss warning detection. Warns when active chapter prose is `manual_authoring` layered on an AI ancestor and the word-level delta (words added or replaced vs the AI base, computed via `SequenceMatcher`) meets a material threshold (≥ 20 added/changed words). Trivial edits to long chapters do not produce false-positive warnings.
  - `GET /api/planning-studio/chapters/{chapter_id}/stale-state?project_id=<PROJECT_ID>` — chapter-scoped stale-state read API. Reconciles and persists chapter/active-version stale annotations durably before returning canonical stale context.
  - `GET /api/planning-studio/stale-queue?project_id=<PROJECT_ID>` — Planning Studio stale queue API for impacted/stale/conflicting AI-composed or AI-refreshed chapters. Returns chapter identity, active version source/id, stale state, and changed upstream references for truthful action/warning rendering.

### Batch Refresh (Multi-chapter Flow Through) implementation truth

- **New batch refresh schema entities** defined in `src/novelwriter/models.py`:
  - `BatchRefreshRunRecord` — record of one multi-chapter batch refresh run. Lifecycle states: `queued | running | succeeded | failed | cancelled | partially_succeeded | committed_pending_finalization`. Tracks requested chapters, target count, success/failure counts, and per-target outcomes.
  - `BatchRefreshTargetRecord` — record of a single chapter target within a batch run. Captures per-chapter status, version linkage, and error truth. Enables mixed-outcome handling where some chapters succeed and others fail within the same batch.
  - Both registered in `SCHEMA_MODEL_REGISTRY`.

- **Backend batch refresh endpoints** (project-scoped multi-chapter Flow Through):
  - `POST /api/planning-studio/refresh-chapters/preflight?project_id=<PROJECT_ID>` — batch preflight inspection for multi-chapter selection. Reuses single-chapter preflight logic per target, preserves requested order, rejects duplicate requested chapter IDs, aggregates eligibility/manual-edit-loss warnings/confirmation requirements, and returns unknown/fresh/manual-only targets as explicit ineligible rows rather than silently dropping them.
  - `POST /api/planning-studio/refresh-chapters?project_id=<PROJECT_ID>` — batch refresh launch. Accepts `chapter_ids` array and optional `note`. Creates one project-scoped parent snapshot, one parent `BatchRefreshRunRecord` with `status: "running"`, executes eligible targets in requested order through `_execute_batch_refresh_target` using the same authoritative chapter refresh commit/receipt/provenance lifecycle, records ineligible or failed targets as durable `BatchRefreshTargetRecord` failures, and determines final batch status: `succeeded` (all targets succeeded), `failed` (all targets failed), or `partially_succeeded` (mixed outcomes). Successful targets preserve `prior_version_id` / compare truth, version ID, receipt ID, and Writing Studio entry path; failed targets do not mutate active chapter truth.
  - `GET /api/planning-studio/batch-refresh-runs/{run_id}?project_id=<PROJECT_ID>` — retrieve batch refresh run by ID with parent snapshot and ordered target details embedded.
  - `GET /api/planning-studio/batch-refresh-run?project_id=<PROJECT_ID>` — project-scoped recovery endpoint. Returns currently `running` batch run when present; otherwise returns latest terminal batch run (`lookup_mode: running | latest_terminal`). Enables recovery when batch launch response is lost.

- **Frontend batch refresh support** in `frontend/src/api/client.ts`:
  - `getBatchRefreshPreflight()` — calls batch preflight endpoint.
  - `launchBatchRefresh()` — initiates batch refresh launch (`batchRefreshChapters()` remains as a compatibility alias).
  - `getBatchRefreshRun()` — retrieves specific batch run by ID.
  - `getProjectBatchRefreshRun()` — project-scoped recovery for lost launch responses.
  - TypeScript interfaces defined in `frontend/src/types/api.ts`: `BatchRefreshPreflightRequest`, `BatchRefreshPreflightItem`, `BatchRefreshPreflightResponse`, `BatchRefreshLaunchRequest`, `BatchRefreshLaunchResponse`, `BatchRefreshRunRecord`, `BatchRefreshTargetRecord`, `ProjectBatchRefreshRunLookupResponse`, `BatchRefreshReviewContext`.
  - Implementation is now split across dedicated backend seam modules under `src/novelwriter/composition/` (`contracts.py`, `runs.py`, `snapshots.py`, `provenance.py`, `versions.py`, `read_models.py`) with route orchestration retained in `src/novelwriter/web/app.py`. `_persist_packet_revision` delegates chapter-draft version persistence/linkage writes through the composition versions seam.
  - Durable stale-state classification is now implemented in `src/novelwriter/composition/stale_state.py` and is wired into packet persistence plus the real predraft/governing sync path (`_sync_chapter_packets_from_predraft`) so upstream version promotions update downstream chapter stale annotations without silently rewriting chapter prose.
- **Writing Studio provenance/read-model endpoints (backend-only)**:
  - `GET /api/writing-studio/chapters/{chapter_id}/provenance-summary?project_id=<PROJECT_ID>[&version_id=<VERSION_ID>]` — returns per-chapter selected-version provenance summary (active version by default) with truthful linkage fields for authorship mix, operation family, run, snapshot, receipt, and provenance block IDs. Summary derives granularity/authorship from all stored provenance records for the selected version when those records exist.
  - `GET /api/writing-studio/chapters/{chapter_id}/provenance-records?project_id=<PROJECT_ID>[&version_id=<VERSION_ID>]` — returns all stored provenance records for the selected version (active by default). When no stored provenance block exists, both this endpoint and `provenance-summary` derive authorship from the selected version's lineage using a single shared derivation path: `manual_authoring` → `human_authored`; `ai_composition` / `ai_refresh` → `ai_generated`; `revert` → follows `reverted_to_version_id` to inherit the reverted-to version's source (resolves one level); unresolvable revert → `unknown` (fail open). The derived fallback record has `derived: true`, granularity `chapter`, and no fabricated span/block overlays. Both endpoints agree for the same selected version (internally consistent).
  - `GET /api/writing-studio/chapters/{chapter_id}/operation-receipt?project_id=<PROJECT_ID>[&version_id=<VERSION_ID>]` — returns operation-receipt detail for current/selected chapter version when a linked receipt exists; otherwise returns `operation_receipt: null`.
  - **Granularity truth for this slice**: currently exposed manuscript provenance is chapter-level for compose/refresh-linked records and chapter-version-source-derived for manual/revert versions. No span-level provenance is fabricated.

- **Frontend shared contracts** (frozen canonical backbone shape):
  - `ComposeChapterRequest`, `ComposeChapterResponse`, `CompositionSnapshotRecord`, `CompositionRunRecord`, and `ChapterComposeRunLookupResponse` defined in `frontend/src/types/api.ts`.
  - `composeChapter(projectId, body)`, `getComposeRun(runId, projectId)`, and `getChapterComposeRun(chapterId, projectId)` defined in `frontend/src/api/client.ts`.
  - `CompositionRunRecord.status` is `'queued' | 'running' | 'succeeded' | 'failed' | 'cancelled'`.
  - `ComposeChapterResponse.version_id` is the canonical stable version identifier (not `chapter_draft_version_id`).

- **Batch Flow Through (first-pass multi-chapter refresh) is now implemented with explicit batch contracts**:
  - `POST /api/planning-studio/refresh-chapters/preflight` performs inspection-only eligibility checks and returns mixed eligible/ineligible rows with reasons.
  - `POST /api/planning-studio/refresh-chapters` hard-rejects unknown/ineligible chapter IDs (no silent filtering), executes launchable targets only, and persists a distinct parent batch run (`BRRUN-*`) plus one target record per launched chapter.
  - `GET /api/planning-studio/batch-refresh-runs/{run_id}` returns full run-with-targets retrieval shape.
  - `GET /api/planning-studio/batch-refresh-run` returns project-scoped active/latest lookup with explicit `lookup_mode`.
  - Parent batch status is truthful (`succeeded`, `failed`, `partially_succeeded`) from per-target outcomes; failed targets do not mutate active chapter truth because target execution delegates to existing no-mutation-on-failure single refresh behavior.
- **Still deferred as part of this slice**: automatic edit migration, partial-chapter composition, cross-chapter coherence regeneration, and surgical propagation.
- Deferred capabilities are explicitly surfaced in Planning Studio copy: Flow Through remains full-chapter replace/regenerate and does not imply automatic manual-edit migration; partial-chapter composition is called out as deferred.


### Writing Studio implementation truth
- Writing Studio edits chapter prose/chapter drafts and does not expose normal editable Blueprint/Planning controls.
- Writing Studio reference pane consumes Blueprint + Planning inventories plus compact governed writing cues as read-only context and provides owner-aware edit guidance.
- Writing Studio reference entries now include explicit owner-surface route-outs (Blueprint/Planning Studio) while keeping reference content read-only.
- Writing Studio fail-closed behavior includes explicit retry/blocked messaging when required chapter, planning, Blueprint, or reference data fails.
- Writing Studio now uses chapter-oriented surface endpoints (`/api/writing-studio/chapters*`) for live chapter list/save/revert behavior. Persistence currently maps through the chapter-packet backend bridge during migration.
- Writing Studio chapter list now renders stale/freshness status from the backend stale-state contract (`GET /api/planning-studio/chapters/{chapter_id}/stale-state`) and shows per-chapter provenance summary chips from `GET /api/writing-studio/chapters/{chapter_id}/provenance-summary`.
- Writing Studio chapter editor now exposes provenance summary, provenance record inspection, and operation-receipt detail (`provenance-summary`, `provenance-records`, `operation-receipt`) for the active chapter version.
- Writing Studio now supports truthful refresh-review landing context from refresh deep links (`refresh_run_id`, `compare_to`) using explicit chapter-scoped review state (deep-link params are consumed then cleared). Review context does not leak across chapter navigation, and refresh preflight reads only run for the active review-target chapter.
- Writing Studio now supports truthful batch refresh review landing from `batch_refresh_run_id`. It fetches the parent batch run from backend truth, derives an ordered review queue from successful targets only, excludes failed targets entirely, preserves each target's prior-version compare context while navigating next/previous, and finishes batch review by clearing local review context only (no aggregate acceptance mutation).
- Writing Studio refresh review now has explicit lifecycle controls: writers can either revert via the existing chapter version-history revert path (`POST /api/writing-studio/chapters/{chapter_id}/revert`) or keep the refreshed draft via a no-mutation "finish review" action that exits review mode.
- Writing Studio refresh-review context now surfaces manual-edit-loss warning signals truthfully from backend preflight (`GET /api/planning-studio/chapters/{chapter_id}/refresh-preflight`) when available and preserves explicit warning copy when the replaced version is manual-authored.
- Writing Studio refresh-review provenance context now fetches and displays both prior-version and refreshed-version provenance/receipt truth through version-scoped contracts (`version_id` query parameter on provenance summary/records/operation-receipt endpoints).
- Writing Studio provenance/staleness review cards and chapter-list signals now fail closed with explicit "unavailable" messaging when provenance/stale/preflight contracts cannot be read, rather than silently pretending data is known.
- Composition snapshot persistence now records explicit `load_health` / `load_warnings` when required spec or runtime-control reads fail during chapter compose/refresh snapshot capture, instead of silently coercing failed required reads into fake-empty upstream truth.
- Writing Studio version history is persisted with deduplication: a new version is only created when `manuscript_html` content changes versus the currently active version. Versions are capped at 50 per chapter packet using `chapter_draft_versions[-50:]`.
- Chapter prose provenance is now written consistently at version creation time across save/revert routes: manual prose saves produce `source = "manual_authoring"` and reverts produce `source = "revert"` with a `reverted_to_version_id` field pointing to the version that was restored. This enables truthful revert-lineage resolution in provenance endpoints: a revert that restores an AI-composed version inherits AI authorship rather than being mislabelled as human-authored.
- `compareVersionId` resets to the active version when the user switches between chapters/packets, and also resets if the selected version no longer exists in the current version list.
- Revert to a selected version requires a `window.confirm()` dialog before applying, preventing accidental overwrites of unsaved editor content.
- **V1 Chapter Draft Import is live**: when a chapter is open in Writing Studio, an "Import Chapter Draft" button appears in the editor header. Writers can upload one `.txt`, `.md`, or `.docx` file, preview extracted prose, choose Replace or Append mode, then commit via the normal chapter save path. The latest selected file owns preview state (stale async responses are ignored), failed append-save retries reuse the same composed content instead of duplicating imported prose, sanitized zero-word imports are rejected as unusable, and the Writing Studio page now consumes governed bundles through the current `useGovernedContent` hook in `frontend/src/hooks/useGovernedContentContext.ts`. No AI involvement, no PDF, no multi-file upload, no mutation of Blueprint/Planning. Backend endpoint: `POST /api/workstation/chapter-import/preview`. Implementation: `src/novelwriter/imports/chapter_import.py`, `src/novelwriter/web/app.py`, `frontend/src/features/imports/ChapterDraftImportModal.tsx`, `frontend/src/pages/WorkstationPage.tsx`. 55 backend tests, 17 frontend import tests.
- **V2 Planning import routes are backend-operational but intentionally not exposed in writer-facing UI during pre-AI alignment**: `/api/planning/v2/*` routes exist with backend handlers that perform prompt generation, import mapping/validation, and commit logic, but Planning Studio exposes no writer-facing AI import or prompt affordances during the pre-AI phase. All writer-facing AI import controls are disabled.

### Fail-closed and governance-safety behavior
- Display label formatters fail closed for unmapped statuses with explicit unknown-key labeling rather than silent title-casing.
- Lock behavior is fail-closed for unknown `lock_status` values (non-`unlocked` treated as locked).
- Mode hydration avoids marking fallback assumptions as fully hydrated canonical mode truth.
- Editor rendering blocks guided editing when required source/editor contracts are invalid or missing.
- Governance badges treat unknown freshness/reconcile/severity values as warning-level urgency.
- Orchestrator preferred-provider routing misses are now surfaced on step records (warning detail retained in execution truth) instead of silently downgrading to task routing with no trace.
- Golden Path analytics remains non-blocking, but analytics write failures now surface as explicit run warnings rather than being silently swallowed.
- AI layer defaults now require explicit mock intent (`AILayerConfig.mode` defaults to `real`; `StageConfig.fallback_to_mock` defaults to `False`), real mode no longer auto-registers mock fallback, and missing prompt definitions in real mode fail explicitly instead of silently using generic inline prompts.
- Governance persistence and pipeline analytics loading now expose explicit load-health states (missing vs loaded vs loaded_with_warnings vs corrupt/unreadable) with warnings so corrupt state is not silently represented as clean empty state.
- Golden Path session/workflow-state reads now fail closed on missing/corrupt/invalid-root/invalid-shape persisted state and explicitly surface `session_state_health` / `workflow_state_health` instead of reconstructing healthy run truth from session-only fallback payloads.
- `/api/runs` no longer fails wholesale when one persisted Golden Path session file is corrupt; it returns healthy rows plus an explicit non-authoritative `golden_path_unavailable` row for the bad run with surfaced session health/warnings.

### Project-context and state authority behavior
- Project context resolution avoids treating string-only provisional project context as fully resolved project records.
- Project switch handling rewrites project-scoped return links to avoid stale-project replay.
- Missing/deleted project handling prevents stale project-ID re-persistence during reentry.
- Project handoff/progress state derives from durable evidence (Blueprint/planning/chapter/revision/export artifacts) rather than guided-session status alone.
- Project Overview / handoff truth treats a newly auto-provisioned unlocked Blueprint shell as Blueprint-in-progress, recommends Blueprint as the next owner surface, and routes legacy no-Blueprint projects to Blueprint creation rather than implying Guided Workflow is required.

### Document detail and export behavior
- Document Detail and compatibility editor routes are enforced as inspection/deep-link surfaces for owner-typed documents (Blueprint/planning/chapter prose), with edit/governance actions deferred to owning surfaces.
  - Owner-scoped compatibility editor contexts fail open to read-only even when project linkage is missing/incomplete, with explicit explanatory copy instead of silently enabling edits.
- Export blocker routing is deterministic by metadata classification (owning surface + blocker class), not regex over human-readable text.
- Governance blocking reasons remain hard blockers (not downgraded to warnings).

### Runtime and validation footprint
- Backend governance/runtime controls for mode policy, propagation, evaluation/repair, and truth guardrails are present.
- Repo includes backend/frontend test infrastructure, frontend type-check/build/lint scripts, and CI integrations.
- Repo now includes a governed five-trunk content tree under `content/` with separate governance, provenance, canonical asset, corpus, and runtime layers.
- Canonical content is normalized as one-file-per-asset JSON envelopes, with product-asset micro-pass overlays applied by exact-path replacement and enforced conflict checks.
- Runtime-facing content is emitted as compact surface bundles and registries under `content/40_runtime`. The web app **now consumes these bundles live** for the four phase-one surfaces detailed in `docs/content_pipeline.md#live-governed-surface-integrations`.
- Repo-side substantive library families are now live for `scene_lexicon_pack`, `diction_pack`, `voice_pack`, `phrase_pattern_pack`, and `repair_precedents`. Each family is authored as a one-record-per-file library with machine-enforced contracts, richness validation, and promotion gating.
- The current repo record counts are: `scene_lexicon_pack` 100, `diction_pack` 12, `voice_pack` 24, `phrase_pattern_pack` 80, `repair_precedents` 50.
- The repo-side library validator now checks cross-family linked-construct integrity, promoted-output/source-record coherence, runtime-catalog coherence, and stale manifest/runtime drift before a promoted lane is considered valid.
- `build_content_tree()` / `validate_content_tree()` now also exercise the repo-side substantive library lane and emit `content/00_governance/repo_library_content_report.json`.
- Runtime control selectors no longer glob raw source records for the target promoted scene library. The live promoted selector/runtime-consumer path currently applies to `scene_lexicon_pack` only.
- `voice_pack`, `diction_pack`, and `phrase_pattern_pack` are still promoted repo-side, but they are not currently surfaced as live runtime-control selectors because this branch does not claim a truthful downstream consumer for them yet.
- `scene_engine.py` now consumes one selected/default promoted scene lexicon record and uses substantive fields (sensory/action/interaction/pressure/continuity) instead of collapsing the whole promoted family into generic labels.
- Repair precedents no longer load from a two-entry aggregate JSON stub. `src/novelwriter/repair/precedents.py` now loads the record library under `libraries/repair_precedents/` and matches by defect category + severity.
- Backend exposes two governed API endpoints: `GET /api/governed-content/surface-bundle/{surface}` and `GET /api/governed-content/framework-registry`.
- Frontend `GovernedContentProvider` loads all five surface bundles on mount via `Promise.allSettled`; individual bundle failures are error-per-surface, not all-or-nothing.
- Guided Workflow now passes governed structure model asset IDs (e.g. `save_the_cat`) to the backend rather than freetext labels.
- Guided Workflow launch-state hydration normalizes legacy structure-model query/setup values (legacy aliases, old labels, and governed IDs) into governed IDs, re-hydrates late-arriving governed option matches, and stops prop-driven reseeding after the writer explicitly changes the selector.
- Legacy framework IDs (`save-the-cat`, `4-act`, etc.) are resolved to governed IDs at backend ingestion via `_resolve_framework_id`; Archive Siege fixture data still contains the old IDs and is not retroactively rewritten.
- LitBank is staged only as corpus manifest rows and pilot entity samples under `content/30_corpus`; no normalized entity output and no visible LitBank UI content is shipped in phase one.

## Not yet real now

- Deferred workflow modes (`heavy_outliner`, `discovery`, `series`) remain canon-defined but non-operational.
- Some internal technical route/object names (`/workstation`, `artifact`, `novel_spec`) remain in code/contracts and are intentionally distinct from writer-facing canonical labels.
- Historical audit documents can still include superseded naming; they are explicitly non-authoritative for current truth.

## Current implementation lane

- Keep the project-first control plane aligned to strict surface ownership.
- Preserve Hybrid + Quick Draft as operational modes while deferred modes remain explicitly non-operational.
- Continue fail-closed governance posture and compatibility-route ownership deferral.
- Keep contributor truth centralized in architecture canon + this file + active issues ledger.
