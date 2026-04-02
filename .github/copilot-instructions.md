# Copilot Instructions — NovelWriter

NovelWriter is **product-theory-first**, not app-shell-first.

Preserve architecture canon as controlling authority, terminology policy for visible language, and the canonical governed lifecycle:

**research → concept → greenlight → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

The writer is downstream of research and Blueprint governance.

---

## Task Classification (Required)

Before coding, classify the task and choose proportional reading + validation.
**Scoped task is the default.**

### 1) Scoped task (default)
Examples:
- docs-only wording/structure/navigation edits
- copy/UI text/label updates
- isolated component/page polish
- small bug fix constrained to one surface

### 2) Moderate feature task
Examples:
- page-level feature spanning multiple files
- bounded API/route + UI integration in one product surface
- cross-file refactor that does not change shared architecture/contracts

### 3) Architecture / cross-cutting task
Examples:
- governance/model/schema changes
- workflow/runtime architecture shifts across surfaces
- CI/setup/task-runner/shared infra changes
- canonical taxonomy/dependency model changes

If scope expands, re-classify and escalate then.

Do not use architecture / cross-cutting as a lazy default. Use it only when the change actually impacts shared governance, schema, CI/setup, runtime architecture, or cross-surface contracts.

---

## Reading Policy

### Scoped (default)
- Inspect touched files + immediate dependencies first.
- Read only minimum governing docs needed for that task.
- Read `docs/CURRENT_STATE.md` and `docs/ACTIVE_ISSUES.md` before work that can change live behavior, current implementation claims, or open issue status.
- Do **not** require broad canon reading before simple tasks.

### Moderate
- Read impacted code paths and the most relevant canon/product docs for affected surfaces.
- Read `docs/CURRENT_STATE.md` and `docs/ACTIVE_ISSUES.md` before implementation or contributor-truth changes.

### Architecture / cross-cutting
- Apply heavy reading bar before implementation claims.
- Required sequence:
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

## Setup Policy

- Do **not** assume backend + frontend installs are required for every task.
- Install only what the chosen task class and changed files require.
- For docs-only/copy-only tasks, no runtime dependency installation is required by default.
- For code tasks, install only the relevant stack(s) needed for commands you actually run.

Common optional commands when needed:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
export PYTHONPATH=.
```

---

## Validation Policy

### Scoped (default)
- Run targeted validation for touched areas.
- No mandatory full baseline sweep for docs-only/copy-only/small isolated tasks.
- Enforce task-relevant checks only:
  - **Docs task:** validate markdown, links, and directly affected references/claims only.
  - **Copy/UI text task:** validate only the touched UI surface.
  - **Isolated frontend task:** run only relevant frontend checks for touched routes/components/files.
  - **Isolated backend task:** run only relevant backend checks for touched modules/APIs/tests.

### Moderate
- Run broader impacted-layer validation across affected backend/frontend/tests/type-check/build surfaces.

### Architecture / cross-cutting + risky final handoff
- Run full affected-stack validation.
- For shared infra/setup/CI/schema/task-runner/dependency changes, full suite is expected.
- Cross-cutting scope must be explicitly justified by the actual change set.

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

## Documentation Governance / Doc Impact Resolution

- `docs/CURRENT_STATE.md` is the authoritative current implementation truth.
- `docs/ACTIVE_ISSUES.md` is the authoritative open issue ledger.
- Before relevant work, read those status docs in addition to the task-class reading bar.
- Final repo-editing step: either update `docs/CURRENT_STATE.md`, update `docs/ACTIVE_ISSUES.md`, or update `docs/status/DOC_IMPACT.yaml` with `result: no_doc_impact` plus a concrete justification.
- Do not report completion until doc impact is resolved.
- Final completion messages must include a `Doc impact` section.
- Do not create parallel status trackers or leave stale authority references behind.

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
