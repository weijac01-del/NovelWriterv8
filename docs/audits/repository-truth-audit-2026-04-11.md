# Repository Truth Audit — 2026-04-11  [HISTORICAL SNAPSHOT]

> **⚠ HISTORICAL SNAPSHOT — point-in-time audit only, not current state.**
> This document records findings as of 2026-04-11 and must not be used as:
> - a current state assessment of the repository,
> - actionable guidance for code changes or cleanup,
> - a product truth reference, or
> - evidence of current test coverage or runtime behavior.
> Some or all findings below may have been remediated since this audit was written.
> Use `docs/architecture/README.md`, `docs/CURRENT_STATE.md`, and `docs/ACTIVE_ISSUES.md` for active truth.


## Bottom-line judgment

**Partially coherent but contains material truth-model risks.**

## Scope audited

- Backend API and runtime orchestration (`src/novelwriter/web/app.py`, governance persistence, child document APIs)
- Frontend route/surface wiring, state stores, adapters, and representative UX states
- Test posture and realism indicators in backend + frontend tests

## What appears genuinely real and sound

1. **Core persistence is file-backed and durable across restarts** for governance state, artifact payloads, project records, and workstation state (not purely in-memory view state).
2. **Project creation path persists canonical setup metadata** and initializes project-scoped workstation state, rather than leaving it ephemeral.
3. **Many mutation paths do write-through persistence** (planning rows, chapter packet transitions, artifact save/revision), suggesting there is real model mutation underneath most primary UI flows.
4. **The codebase explicitly tracks project/workflow context and governance metadata** instead of reducing everything to a single ad hoc frontend store.

## What looks cosmetic, incomplete, suspicious, or fake

1. **Execution runtime defaults to mock provider wiring** in web app engine creation. This means a user can run apparently complete workflow surfaces without a real model backend, while UI language still implies robust AI generation.
2. **Guided workflow checkpoint review statuses are partially synthetic** (`research`/`concept` auto-approved, `draft` becomes `defaulted` when incomplete) and may overstate true stage completion semantics.
3. **Planning board is auto-seeded from generated/coerced rows** when missing; this can make planning appear canonically authored when it may only be inferred scaffold data.
4. **Chapter drafting/revision flows are deterministic template logic**, not necessarily real model output, while naming still implies operational drafting pipeline.
5. **Frontend child-document payload builder hardcodes optimistic governance/freshness metadata** (`fresh`, `governing`, `not_required`, `ready_with_warnings`) at construction time, before any backend reconcile/evaluation process proves those states.
6. **Route-level demotions redirect old surfaces to new ones**, which improves shell coherence but can also hide unresolved feature ownership on demoted routes.

## Likely truth-model failures

1. **Fake state / pre-earned status risk**
   - Child docs are born with optimistic governance and dependency freshness status from frontend defaults.
   - Guided checkpoint review dictionary can mark stages approved/defaulted based run status heuristics, not independent per-stage durable evidence.

2. **Fallback/derived state presented as authoritative risk**
   - Planning artifact auto-generation and row coercion creates a full-looking planning board even when writer-authored planning is absent.
   - Handoff status merges session + artifact evidence with broad fallback branches; governance unavailability is swallowed and may silently degrade posture quality.

3. **Dead-wired or semantics-over-code mismatch risk**
   - UX copy advertises AI drafting/fallback behavior, but baseline engine wiring is explicitly mock-first in default app construction.
   - Redirect-based IA cleanup can mask broken or de-scoped ownership rather than resolving underlying route contracts.

4. **Permissive adapter/coercion risk**
   - Frontend normalizers coerce IDs/types and fill synthetic defaults to maintain shape validity, which can preserve UI continuity while mutating semantic meaning.

## API and state-boundary risks

1. **Canonical ownership split across session artifacts + workstation state + generated defaults** means "truth" for a concept can come from multiple sources depending on code path.
2. **Broad exception swallowing in governance/handoff paths** can downgrade hard failures into soft behavior without clear hard-stop signaling.
3. **Child-document export-readiness policy treats missing docs as non-blocking** by design; this may be valid for migration, but also makes "ready" easier to claim under partial model completeness.
4. **Frontend project context persistence is strong, but still capable of replaying stale UX assumptions** via stored `lastSurface/lastProjectId` until server resolution catches up.

## Test integrity review

1. **Coverage breadth is high**, including many backend invariants and truth-guardrail tests.
2. **But frontend test style is heavily mocked**, often validating route/store behavior against mocked client responses instead of live API contracts.
3. **Real model-provider integration is optional and skipped without token**, so CI can pass without proving true external inference path reliability.
4. Overall: tests protect many contracts, but significant surface confidence still depends on mocked assumptions rather than full-stack truth verification.

## Highest-priority manual verification flows

1. Create a brand-new non-demo project, never run guided workflow, then open Planning Board and Workstation:
   - verify no authored planning is misrepresented as canonical.
2. Run guided workflow with and without real AI provider configuration:
   - compare generated chapter outputs, statuses, and review labels for semantic honesty.
3. Create/edit child documents from Blueprint UI and inspect saved payloads directly:
   - verify governance/freshness/readiness fields are earned by backend evaluation, not merely injected defaults.
4. Break governance dependencies intentionally (stale/conflicting linkage) and inspect handoff/export readiness:
   - verify hard blockers surface as blockers, not softened warnings.
5. Exercise demoted routes (`/runs`, `/artifacts`, `/analytics`) and inspect whether redirected surfaces preserve equivalent capabilities or merely hide absent behavior.
6. Run QA/revision loops on chapter packets and validate that status transitions reflect real checks, not deterministic template progression.

## Final conclusion

The repository is **not outright fake**, but it is **not fully trustworthy as a truth model** yet. It has real persistence and meaningful governance scaffolding, but also multiple areas where generated defaults, synthetic status assignment, mock-first execution wiring, and UI-friendly coercions can make system state look more complete/healthy than what has been durably and semantically earned.
