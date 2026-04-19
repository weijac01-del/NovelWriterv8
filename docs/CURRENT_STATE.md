# CURRENT_STATE

This file is the authoritative current implementation truth for NovelWriter.

Use it for what is live now. Do not use it as architecture canon or historical archive.

## Scope

- Covers: implemented surfaces, runtime behavior that materially affects contributors, and active documentation authority posture.
- Does not cover: enduring canon rules in `docs/architecture/`, open-issue tracking in `docs/ACTIVE_ISSUES.md`, or historical-only context.

## Last verified

- Branch: PR #5 working branch
- Verified on: 2026-04-19
- Basis: direct repo inspection of `frontend/src`, `src/novelwriter`, `src/novelwriter/library_content`, `src/novelwriter/repair/precedents.py`, `tests/test_content_pipeline.py`, `tests/test_library_content.py`, `tests/test_repair_precedent_planner.py`, `tests/test_web_app.py`, and active docs.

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

### Blueprint implementation truth
- Blueprint is implemented as a seven-section governing design surface (Premise & Positioning, Story Structure, Cast, World & Continuity, Chapter Spine, Style & Editorial Intent, Revision Guardrails).
- New projects now auto-provision an unlocked Blueprint shell artifact at project creation, and Blueprint also exposes an explicit on-surface "Create Blueprint" provisioning action for legacy/fresh projects that still have no Blueprint artifact.
- Blueprint section editing uses full-screen modal takeover behavior with explicit section-state semantics (not-started / in-progress / complete).
- Blueprint preserves structured spec-field richness behind writer-facing sections using `novel_spec` + related structured data instead of collapsing to shallow section placeholders.
- Readiness routing for Blueprint-owned issues targets concrete writer-editable controls where available; advanced/source fallback remains secondary.

### Planning Studio implementation truth
- Planning Studio is implemented as list-plus-editor planning workflow.
- Canonical live planning types are present as editable planning documents: Chapter Packets, Scene Cards, Sequence Notes, Planning Notes.
- Chapter Packets are treated as operational drafting briefs; lighter planning note types remain bounded to planning use.
- Planning completeness/readiness semantics are type-aware (stronger expectations for Chapter Packets than generic note types).
- Chapter Packet AI-import controls are now explicitly deferred/disabled in-product during the pre-AI alignment phase to prevent misleading non-operational AI affordances.

### Writing Studio implementation truth
- Writing Studio edits chapter prose/chapter drafts and does not expose normal editable Blueprint/Planning controls.
- Writing Studio reference pane consumes Blueprint + Planning inventories plus compact governed writing cues as read-only context and provides owner-aware edit guidance.
- Writing Studio reference entries now include explicit owner-surface route-outs (Blueprint/Planning Studio) while keeping reference content read-only.
- Writing Studio fail-closed behavior includes explicit retry/blocked messaging when required chapter, planning, Blueprint, or reference data fails.
- Writing Studio now carries chapter-draft-version groundwork on chapter packets (`chapter_draft_versions`, active draft version pointer, chapter freshness field) and exposes chapter-scoped compare/revert groundwork directly in the chapter editor.
- **V1 Chapter Draft Import is live**: when a chapter is open in Writing Studio, an "Import Chapter Draft" button appears in the editor header. Writers can upload one `.txt`, `.md`, or `.docx` file, preview extracted prose, choose Replace or Append mode, then commit via the normal chapter save path. The latest selected file owns preview state (stale async responses are ignored), failed append-save retries reuse the same composed content instead of duplicating imported prose, sanitized zero-word imports are rejected as unusable, and the Writing Studio page now consumes governed bundles through the current `useGovernedContent` hook in `frontend/src/hooks/useGovernedContentContext.ts`. No AI involvement, no PDF, no multi-file upload, no mutation of Blueprint/Planning. Backend endpoint: `POST /api/workstation/chapter-import/preview`. Implementation: `src/novelwriter/imports/chapter_import.py`, `src/novelwriter/web/app.py`, `frontend/src/features/imports/ChapterDraftImportModal.tsx`, `frontend/src/pages/WorkstationPage.tsx`. 55 backend tests, 17 frontend import tests.
- **V2 Planning-Document Import — Wave 1 (Chapter Packets) is live end-to-end**: The V2 prompt-pack and import system is fully operational for Chapter Packets only. The live Wave 1 path provides: prompt generation using real project Blueprint context (fails explicitly when spec/packet is unavailable), file upload with parse/validate/classify review flow, and real commit through the `_update_packet_planning()` save path (the same path used by the Planning Studio manual editor). Server-side re-parses, re-classifies, and re-maps the envelope on commit — never trusts client-supplied mapped_fields. Only `acceptable` classification allows commit. Envelope `document_id` mismatch is enforced as a hard 422 on both import and commit. Three API endpoints (Wave 1 chapter_packet only): `POST /api/planning/v2/generate-prompt`, `POST /api/planning/v2/import`, `POST /api/planning/v2/commit`. Frontend: V2ImportModal, PromptGenerationAction with ExtraContextModal, mounted in ChapterPacketEditorPanel inside PlanningHubPage.tsx. Post-commit editor state refreshes immediately. Shared V2 platform scaffolding (types, parser, classifier, context assembly, prompt generator, per-kind ERC→IAC mappers for all four document families) exists in `src/novelwriter/imports/v2/` but only Chapter Packets are wired through the live API routes and frontend. Scene Cards, Planning Notes, and Sequence Notes have mappers, fixtures, and unit tests but are not live end-to-end — all three routes reject non-chapter_packet kinds with explicit Wave 1 error messages. Contract version: `v2.planning_import.v1`. V2 spec status: adopted.

### Fail-closed and governance-safety behavior
- Display label formatters fail closed for unmapped statuses with explicit unknown-key labeling rather than silent title-casing.
- Lock behavior is fail-closed for unknown `lock_status` values (non-`unlocked` treated as locked).
- Mode hydration avoids marking fallback assumptions as fully hydrated canonical mode truth.
- Editor rendering blocks guided editing when required source/editor contracts are invalid or missing.
- Governance badges treat unknown freshness/reconcile/severity values as warning-level urgency.

### Project-context and state authority behavior
- Project context resolution avoids treating string-only provisional project context as fully resolved project records.
- Project switch handling rewrites project-scoped return links to avoid stale-project replay.
- Missing/deleted project handling prevents stale project-ID re-persistence during reentry.
- Project handoff/progress state derives from durable evidence (Blueprint/planning/chapter/revision/export artifacts) rather than guided-session status alone.
- Project Overview / handoff truth treats a newly auto-provisioned unlocked Blueprint shell as Blueprint-in-progress, recommends Blueprint as the next owner surface, and routes legacy no-Blueprint projects to Blueprint creation rather than implying Guided Workflow is required.

### Document detail and export behavior
- Document Detail and compatibility editor routes are enforced as inspection/deep-link surfaces for owner-typed documents (Blueprint/planning/chapter prose), with edit/governance actions deferred to owning surfaces.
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
