# NovelWriter v4 — Full Implementation Audit Plan (v2)

> **Created**: 2026-04-01  
> **Source of truth**: Live repository scan on branch `work` @ `d2e8021`  
> **Supersedes**: `workstreams/Audit/AUDIT_PLAN.md` (v1)

---

## 1) Live Repo Snapshot (v2 Baseline)

This v2 plan is based on the **current checked-out repo state**, not on a historical PR branch.

### Verified in-repo baselines
- Architecture canon remains present under `docs/architecture/` including ADR 0001/0002, governance state model, workflow modes spec, IA behavior, and terminology canon.
- Navigation shell artifacts are present in current paths (`frontend/src/components/layout/AppLayout.tsx`, `frontend/src/store/appStore.ts`, `frontend/src/components/layout/navigationContract.ts`).
- Project-scoped cache invalidation utility is present at `frontend/src/utils/queryInvalidation.ts`.
- Writer-facing labels/terminology helpers are centralized in `frontend/src/utils/displayLabels.ts`.
- Existing workstream directories remain active: `editorial_intelligence_automation`, `platform_reliability_governance`, `source_intelligence_retrieval`.

### Corrected path reality vs. v1 assumptions
v1 referenced several files using stale paths (`frontend/src/layout/...`, `frontend/src/state/...`, `frontend/src/lib/...`).
Current live repo uses:
- `frontend/src/components/layout/...`
- `frontend/src/store/...`
- `frontend/src/utils/...`

---

## 2) Status Refresh by Workstream (Live Repo)

Legend: ✅ complete, 🔶 partial, ⏳ queued

### WS-1 — Project Shell & Navigation
**Status: ✅ complete (foundation established).**

Confirmed present in live repo:
- Two-rail app layout with grouped project navigation sections.
- Deep-workspace-aware project rail behavior.
- Surface tracking/reentry helpers in app store.
- Correct global route contract for Project Selection/New Project.

### WS-2 — Writer-Facing Terminology, Page Purpose & Navigation
**Status: 🔶 materially advanced (previously reported as mostly incomplete).**

Now visible in live repo:
- Writer-facing headers exist across key pages (`Project Overview`, `Workflow Detail`, `Document Library`, `Compare Versions`, `Writing Engine Settings`, etc.).
- `displayLabels.ts` now includes workflow status, queue state, approval/review status, revision lane, and editorial asset label mapping helpers.

Remaining focus:
- Audit any remaining raw ID/value leakage in dense tables or fallback states.
- Ensure all page subtitles/tooltips use canonical terms from architecture terminology policy.

### WS-3 — Workstation & Editor Curation
**Status: 🔶 partial.**

Now visible:
- Editor already exposes writer-facing mode terminology including guided/advanced language.

Remaining focus:
- Workstation information hierarchy simplification (writer actions first, system internals progressively disclosed).
- Advanced/JSON affordances should remain available but visually de-emphasized.

### WS-4 — Results, Export, Re-entry & Compare Trust
**Status: 🔶 partial.**

Now visible:
- Results flow has actionable links (Document Library / Editor handoff).
- Compare page naming aligned to writer-facing framing.

Remaining focus:
- Add explicit provenance context (what versions are compared, when and why produced).
- Tighten export package clarity (primary manuscript vs supporting governance artifacts).

### WS-5 — Observability, Instrumentation & Performance Perception
**Status: 🔶 partial, still a key gap area.**

Now visible:
- Shared loading/empty-state surfaces exist and have recent UX improvements.

Remaining focus:
- Stage-level metric truth model (null vs 0, completeness metadata).
- Run detail/progress timing visibility and polling behavior.
- Explicit distinction between “metric unavailable” and “metric = zero”.

### WS-6 — Seed Fidelity, Planning Quality & Draft Contract
**Status: ⏳ queued (backend quality stream).**

No live evidence yet of:
- Seed-fidelity trace propagation
- Plan specificity scoring
- Placeholder suppression gate

### WS-7 — Semantic QA & Revision Effectiveness
**Status: ⏳ queued (backend quality stream).**

No live evidence yet of:
- Narrative/emotional/dialogue evaluator expansion
- Evidence-linked revision task quality
- Revision effectiveness scoring surfaced in analytics

### WS-8 — Editorial Asset Operationalization
**Status: 🔶 foundational assets exist; operationalization still pending.**

Live repo confirms editorial and source intelligence workstream roots; still needs:
- Formal `ASSET_INVENTORY.md`
- Runtime wiring completion for high-value packs
- Writer-visible explanation of active editorial controls

---

## 3) v2 Execution Plan (Prioritized)

## Phase A — Finish Writer-Facing Surface Consistency (WS-2 + WS-3 overlap)
**Goal:** eliminate remaining machine-facing language on core writer routes.

Tasks:
1. Full copy/label sweep of `WorkstationPage`, `ArtifactDetailPage`, `RunDetailPage`, `ComparePage`, and `EditorPage`.
2. Replace any raw backend enums in UI render paths with `displayLabels` formatters.
3. Add/normalize helper text where writer intent is ambiguous.

Exit criteria:
- No raw enum keys/IDs in primary user-visible tables/cards.
- Canonical terms used consistently across headings, actions, and tooltips.

## Phase B — Results/Compare Trust & Export Clarity (WS-4)
**Goal:** make post-run handoff auditable and confidence-building.

Tasks:
1. Add context banner in Compare (source artifact IDs/timestamps/revision reason).
2. Split Results deliverables into “Primary Deliverable” vs “Supporting Governance Files”.
3. Ensure Workstation/Run Detail provide coherent export entry points.

Exit criteria:
- Writer can answer: “what changed, compared to what, and why” from UI alone.
- Export outcome is understandable without opening raw JSON.

## Phase C — Metrics Truth & Perception (WS-5)
**Goal:** improve accuracy and trust of progress/quality telemetry.

Tasks:
1. Extend API metrics model for completeness semantics.
2. Update Run Detail + Progress surfaces to display unavailable vs zero distinctly.
3. Add controlled polling/refresh indicators for in-flight runs.

Exit criteria:
- Stage metrics render with explicit data quality state.
- No misleading zeros when backend data is unavailable.

## Phase D — Backend Quality Depth (WS-6 + WS-7 + WS-8)
**Goal:** strengthen upstream quality so revisions are meaningful and measurable.

Tasks:
1. Seed fidelity trace + planning specificity scoring in generation pipeline.
2. Add semantic evaluators (voice/emotion/dialogue) and evidence-linked revision tasks.
3. Build editorial asset inventory and wire top-priority packs into runtime evaluators.

Exit criteria:
- Revision quality improvements are quantifiable end-to-end.
- Editorial control surfaces reflect actual runtime behavior.

---

## 4) Dependency / Sequencing (v2)

1. **Phase A** first (low risk, high UX impact, unblocks terminology confidence).
2. **Phase B** next (handoff trust relies on stable writer-facing terminology).
3. **Phase C** in parallel with late Phase B where feasible.
4. **Phase D** after Phase C schema/interface contracts are stabilized.

---

## 5) Validation Policy for This Plan

Because this is a docs planning update, validation remains scoped:

- Validate markdown structure/readability.
- Ensure referenced file paths exist in live repo.
- Do not claim full backend/frontend suite execution for this docs-only change.

Suggested command set for implementation phases (unchanged from repo guidance):

```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```

---

## 6) Immediate Next Action

Start with **Phase A / WS-2+WS-3 copy-contract pass** and treat it as the next scoped implementation batch before deep backend evaluator expansion.
