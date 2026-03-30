# Copilot Instructions — NovelWriter

NovelWriter is **product-theory-first**, not app-shell-first.

If you are an AI assistant, your first responsibility is to preserve the architecture canon as controlling authority, the terminology policy as binding for visible language, and the canonical product model:

**research → concept → greenlight → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

The writer is downstream of research and Blueprint governance.

---

## Task Classification Before Implementation Work

Before reading deeply or choosing validation, classify the task:

### 1. Scoped tasks
Examples: UI polish, isolated frontend component/page edits, narrow docs edits, copy/label changes, small bug fixes with limited blast radius.

- Read the touched files, their immediate dependencies, and only the minimum governing docs needed for that surface.
- Read `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` if you change visible naming.
- Do **not** assume a full canon reading sweep or full baseline validation is required before starting.

### 2. Moderate feature tasks
Examples: page-level feature work, one-route API changes, bounded cross-file frontend/backend work.

- Read the touched files plus the most relevant canon/product docs for the impacted surface.
- Expand validation across the affected layers.
- Escalate to the architecture/cross-cutting bar if the scope grows into shared infrastructure, schemas, governance, CI, or setup.

### 3. Architecture / cross-cutting tasks
Examples: product-model changes, governance/model/schema changes, workflow/runtime architecture changes, shared infra/setup/CI/task-runner changes.

- Read the broader canon and product stack before proposing or making changes:
  1. `README.md`
  2. `docs/guides/AI_AGENT_START_HERE.md`
  3. `docs/product/PRODUCT_FOUNDATION.md`
  4. `docs/product/SYSTEM_WORKFLOW.md`
  5. `docs/project-instructions/Project Overview.md`
  6. `docs/mvp/Development_Tracker_MVP.md`
  7. `docs/mvp/Development_Tracker_Perfect.md`
  8. `docs/project-instructions/Checklist and Status.md`
- Use the heavier validation bar described below.

---

## Repo Operating Truth

- Remote canonical default branch: `main`
- Backend/runtime: Python package in `src/novelwriter/` with FastAPI + Typer
- Frontend: React + TypeScript app in `frontend/`
- Backend dependency install mechanism used by the repo today: `python -m pip install -r requirements-dev.txt`
- Frontend dependency install mechanism used by the repo today: `npm ci --prefix frontend`
- Existing CI lives in `.github/workflows/ci.yml` and runs backend pytest, frontend Vitest, frontend TypeScript type-check, and frontend production build

Treat the remote default branch as source of truth. Before starting work, verify that your branch is based on current `origin/main` rather than assuming local branch state is current.

Recommended branch-truth check:

```bash
git remote show origin
git fetch origin main
git rev-parse HEAD
git rev-parse refs/remotes/origin/main
git rev-list --left-right --count HEAD...refs/remotes/origin/main
```

Keep changes tightly scoped to the task. Do not broaden a setup/docs change into unrelated runtime cleanup.

---

## Required Setup Commands

Run these before claiming repo validation, or before executing backend/frontend checks that require installed dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
```

For workstreams tests, the repo root must be importable:

```bash
export PYTHONPATH=.
```

---

## Validation Policy by Task Class

Choose validation based on scope and risk. Full-repo baseline sweeps are **not** the default for every task.

### Scoped tasks

- Run only the checks needed for the touched area.
- For docs/copy/instruction-only changes, command-based validation may be unnecessary; if so, say that explicitly.
- Examples:
  - backend bug fix in one module: `pytest tests/... -q`
  - frontend component change: `npm test --prefix frontend -- --run ...` or the nearest existing targeted frontend check
  - docs-only change: no test command, but report that no automated validation was run because only docs/instructions changed

### Moderate feature tasks

- Run targeted validation across each impacted layer.
- Examples:
  - backend + frontend surface change: affected backend tests plus relevant frontend tests/type-check
  - route/API surface change: touched-layer tests and any impacted integration or build checks

### Architecture / cross-cutting tasks

- Run the full affected stack, and use the full validation set for shared setup, dependency, validation, schema, CI, or broad multi-surface changes.
- Full validation set:

```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```

### Final pre-merge / high-risk validation

- Before final handoff on broad, risky, or shared-surface work, run the full validation set above unless blocked.
- If you do not run the full suite, say exactly what you ran and why the remaining commands were not required or were blocked.

Repo-native command aliases also exist:

```bash
make install
make test
make test-frontend
make lint
```

`make test` maps to backend pytest only. It does not replace frontend validation.

---

## Validation Honesty Rules

- Do **not** claim validation passed if dependency installation failed.
- Do **not** claim validation passed if a command failed, hung, or you skipped it.
- If validation fails, report the exact command that failed and whether it appears to be:
  - a pre-existing repo failure,
  - a failure introduced by your change,
  - blocked by missing secrets/services,
  - or blocked by environment limitations.
- If you only ran a subset of validations, say exactly which subset you ran.

---

## Secrets and External Services

- Standard backend/frontend validation does **not** require hardcoded secrets.
- Real GitHub Models integration tests are gated by `GITHUB_MODELS_TOKEN`; do not invent or hardcode it.
- Live queue mode may use Redis/Valkey via `NOVELWRITER_REDIS_URL`, but ordinary repo validation can run without Redis. Tests set degraded threadpool mode where needed.

---

## Invariants to Preserve

- Never bypass Blueprint readiness check or governing baseline requirements before drafting.
- Never weaken or hide Editorial Review gate behavior.
- Never reframe style as author imitation.
- Never collapse long-term vision, current reality, MVP, and Perfect into one state.
- Never reintroduce the old universal lock-first worldview as the whole product truth.
- Preserve the current MVP guided Workflow path as a protected compatibility path during migration.
- Follow `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` for visible naming, but do not rename internal identifiers just to force terminology changes.
- Require repo-grounded inspection before implementation claims, scope changes tightly, and do not overclaim completion.
- Never optimize local UI/runtime convenience at the expense of product intent.

When in doubt: prefer documented product architecture over local implementation convenience.
