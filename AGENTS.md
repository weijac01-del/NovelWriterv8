# AGENTS.md — Agent Operating Protocol

> Required for any AI agent operating in this repository.

NovelWriter is a **governed, document-first writing system**. Do not treat this repo as app-shell-first.

The system provides three modes of operation:

- **Workflow** — guided progression through governed stages (research → concept → greenlight → Blueprint → draft → continuity → Editorial Review → revision → export)
- **Writing Studio** — full-control workspace for document editing, Blueprint governance, and version management
- **Quick Draft** — constrained auxiliary mode for rapid generation under existing governance

**Planning Studio** is a planning surface reached from Workflow and Writing Studio, not a replacement for either one.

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
- Read `docs/CURRENT_STATE.md` and `docs/ACTIVE_ISSUES.md` before work that can change live behavior, current implementation claims, or open issue status.
- Do **not** block simple tasks on broad canon sweeps.

### Moderate
- Read impacted implementation files plus relevant architecture/product docs for that surface.
- Read `docs/CURRENT_STATE.md` and `docs/ACTIVE_ISSUES.md` before implementation or contributor-truth changes.
- Expand reading only when assumptions cross boundaries.

### Architecture / cross-cutting
- Use the full canon-heavy reading bar before implementation claims.
- Required order for this class:
  1. `docs/architecture/README.md`
  2. `docs/CURRENT_STATE.md`
  3. `docs/ACTIVE_ISSUES.md`
  4. `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  5. `docs/architecture/02_GOVERNANCE_STATE_MODEL.md`
  6. `docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md`
  7. `docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
  8. `docs/architecture/05_WORKFLOW_MODES_SPEC.md`
  9. `docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
  10. `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
  11. `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  12. `docs/architecture/09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`
  13. `README.md`

---


## Local map rule

If a touched folder contains a local `README.md` map file, read it before editing files in that folder.

Examples:
- `frontend/src/README.md`
- `frontend/src/pages/README.md`
- `frontend/src/features/README.md`
- `src/novelwriter/README.md`
- `tests/README.md`

Local map files do not override canon or current-state docs. They exist to prevent wrong-file edits, ownership drift, and compatibility-surface mistakes.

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

---

## 6) Documentation Governance / Doc Impact Resolution

- `docs/CURRENT_STATE.md` is the authoritative current implementation truth.
- `docs/ACTIVE_ISSUES.md` is the authoritative open issue ledger.
- Before relevant work, read those status docs in addition to the proportional reading required by task class.
- As the final repo-editing step, resolve doc impact by doing exactly one of the following:
  - update `docs/CURRENT_STATE.md`
  - update `docs/ACTIVE_ISSUES.md`
  - update `docs/status/DOC_IMPACT.yaml` with `result: no_doc_impact` and a concrete justification
- Do **not** report completion until doc impact is resolved.
- Final completion messages must include a `Doc impact` section that states which path was taken.
- Do **not** create parallel status trackers or leave stale authority references behind.
