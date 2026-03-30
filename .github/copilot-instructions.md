# Copilot Instructions — NovelWriter

NovelWriter is **product-theory-first**, not app-shell-first.

Preserve architecture canon as controlling authority, terminology policy for visible language, and the canonical governed lifecycle:

**research → concept → greenlight → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

The writer is downstream of research and Blueprint governance.

---

## Task Classification (Required)

Before coding, classify the task and choose proportional reading + validation.

### 1) Scoped task
Examples: UI polish, isolated component/page changes, narrow docs edits, copy changes, small bug fixes.

### 2) Moderate feature task
Examples: page-level feature work, bounded API/route changes, bounded cross-file frontend/backend work.

### 3) Architecture / cross-cutting task
Examples: governance/model/schema changes, workflow/runtime architecture shifts, CI/setup/task-runner/shared infra changes.

If scope expands, re-classify and escalate.

---

## Reading Policy

### Scoped
- Inspect touched files + immediate dependencies.
- Read only minimum governing docs needed for that task.
- Do **not** require full canon reading before small implementation work.

### Moderate
- Read impacted code paths and the most relevant canon/product docs for that surface.

### Architecture / cross-cutting
- Apply heavy reading bar before implementation claims.
- Required sequence:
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

## Setup Commands

Run setup before claiming validation:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
```

For workstreams tests, ensure import path:

```bash
export PYTHONPATH=.
```

---

## Validation Policy

### Scoped (default)
- Run targeted validation for touched areas.
- No mandatory full baseline sweep before starting implementation.

### Moderate
- Run broader impacted-layer validation across affected backend/frontend/tests/type-check/build surfaces.

### Architecture / cross-cutting + risky final handoff
- Run full affected-stack validation.
- For shared infra/setup/CI/schema/task-runner/dependency changes, full suite is expected before handoff.

### Full-suite command set (preserved)
```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```

Repo-native aliases:

```bash
make install
make test
make test-frontend
make lint
```

`make test` maps to backend pytest only; it does not replace frontend checks.

---

## Validation Honesty Rules (Strict)

- Do **not** claim validation passed if installation failed.
- Do **not** claim full validation if you ran only a subset.
- If a command fails/hangs/is skipped, report the exact command and reason.
- Classify failures as pre-existing, introduced by your change, or environment-limited.

---

## Invariants to Preserve

- Never bypass Blueprint readiness check or governing baseline requirements before drafting.
- Never weaken or hide Editorial Review gate behavior.
- Never reframe style as author imitation.
- Never collapse long-term vision, current reality, MVP, and Perfect into one state.
- Never reintroduce the old universal lock-first worldview as total product truth.
- Preserve the current MVP guided Workflow path as a compatibility path during migration.
- Follow `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` for visible naming; do not rename internal identifiers unless explicitly required.
- Keep changes tightly scoped and repo-grounded; do not overclaim completion.
