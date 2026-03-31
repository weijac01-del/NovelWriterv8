# AGENTS.md — Agent Operating Protocol

> Required for any AI agent operating in this repository.

NovelWriter is a **governed, document-first writing system**. Do not treat this repo as app-shell-first.

The system provides three modes of operation:

- **Workflow** — guided progression through governed stages (research → concept → greenlight → Blueprint → draft → continuity → Editorial Review → revision → export)
- **Writing Studio** — full-control workspace for document editing, Blueprint governance, and version management
- **Quick Draft** — constrained auxiliary mode for rapid generation under existing governance

**Planning Board** is a planning surface reached from Workflow and Writing Studio, not a replacement for either one.

The AI writer is downstream of research and Blueprint governance. Preserve that ordering.

---

## 1) Classify the Task Before You Start

Choose one class first. **Scoped task is the default.** Re-classify only if scope grows.

### A. Scoped task (default)
Examples:
- docs-only wording/structure/navigation update
- copy/UI text/label tweak
- small bug fix in one file or one component
- isolated page/component polish without shared contract changes

### B. Moderate feature task
Examples:
- page-level feature spanning several files in one product surface
- bounded route/API change with matching UI updates
- one-surface refactor touching multiple modules but not shared architecture

### C. Architecture / cross-cutting task
Examples:
- governance/state/schema model changes
- workflow/runtime architecture shifts across surfaces
- shared infra/setup/CI/task-runner changes
- changes that alter canonical document taxonomy/dependency rules

If scope expands into another class, escalate at that point.

**Guardrail:** Architecture / cross-cutting is never a convenience default. Use it only when the change truly affects shared governance, schema, runtime architecture, CI/setup, or cross-surface contracts.

---

## 2) Reading Policy by Task Class

### Scoped (default)
- Read touched files first.
- Read immediate dependencies only as needed.
- Read the minimum governing docs needed for accuracy.
- Do **not** block simple tasks on broad canon sweeps.

### Moderate
- Read impacted implementation files plus relevant architecture/product docs for that surface.
- Expand reading only when assumptions cross boundaries.

### Architecture / cross-cutting
- Use the full canon-heavy reading bar before implementation claims.
- Required order for this class:
  1. `docs/architecture/README.md`
  2. `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  3. `docs/architecture/02_GOVERNANCE_STATE_MODEL.md`
  4. `docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md`
  5. `docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
  6. `docs/architecture/05_WORKFLOW_MODES_SPEC.md`
  7. `docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
  8. `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
  9. `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  10. `README.md`
  11. `docs/guides/AI_AGENT_START_HERE.md`
  12. `docs/product/PRODUCT_FOUNDATION.md`
  13. `docs/product/SYSTEM_WORKFLOW.md`
  14. `docs/project-instructions/Project Overview.md`
  15. `docs/mvp/Development_Tracker_MVP.md`
  16. `docs/mvp/Development_Tracker_Perfect.md`
  17. `docs/project-instructions/Checklist and Status.md`

---

## 3) Validation Policy by Task Class

### Scoped (default)
- Run targeted validation for touched areas only.
- No mandatory full baseline suite for docs-only, copy-only, or small isolated fixes.
- Escalate only if scope expands or shared/high-risk surfaces are touched.
- **Task-relevant validation rules (required):**
  - **Docs task:** validate only markdown structure, links, and directly affected references/claims.
  - **Copy/UI text task:** validate only the touched UI surface (and any directly affected snapshots/tests if present).
  - **Isolated frontend task:** run only relevant frontend checks for touched files/routes/components.
  - **Isolated backend task:** run only relevant backend checks for touched modules/APIs/tests.

### Moderate
- Run broader impacted-layer validation (backend/frontend/type-check/build/tests as relevant).
- Run full suite only when shared contracts/schemas/setup or multiple core surfaces are affected.

### Architecture / cross-cutting
- Run full affected-stack validation, and usually the full repo suite.
- For CI/setup/task-runner/dependency/schema/governance changes, full-suite validation is required before handoff.
- Cross-cutting status must be justified by the actual changed surfaces, not assumed up front.

### Full-suite command set (preserved)
```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```

Repo-native shortcuts remain available: `make install`, `make test`, `make test-frontend`, `make lint`.

---

## 4) Validation Honesty (Non-Negotiable)

- Do **not** claim full validation if you ran only a subset.
- Report exact commands run and their outcomes.
- If a command fails, state whether it appears pre-existing, introduced by your change, or environment-limited.
- Do **not** hide skipped checks; state what was not run and why.

---

## 5) Non-Negotiable Product Rules

- Do not bypass Blueprint governance requirements.
- Do not weaken Editorial Review/continuity/revision stages.
- Do not reintroduce the old universal lock-first pipeline as the whole product truth.
- Preserve accepted direction, current repo reality, migration target, and protected MVP compatibility path as distinct concepts.
- Preserve the current MVP guided Workflow path as a valid governed compatibility path during migration.
- Do not collapse **vision vs current reality vs MVP vs Perfect**.
- Do not optimize local UI/runtime concerns while degrading product intent.
- Do not claim unbuilt features are implemented.
- Do repo-grounded inspection before implementation claims or broad cleanup proposals.
- Follow canonical terminology policy (`docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`) for visible naming.
- Do not rename internal identifiers, schema fields, or compatibility literals unless explicitly required and migration-safe.

If docs and local convenience conflict, follow docs. For architecture/cross-cutting work, architecture canon docs in `docs/architecture/` are controlling authority.
