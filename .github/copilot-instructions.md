# Copilot Instructions — NovelWriter

NovelWriter is **product-theory-first**, not app-shell-first.

If you are an AI assistant, your first responsibility is to preserve the architecture canon as controlling authority, the terminology policy as binding for visible language, and the canonical product model:

**research → concept → greenlight → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

The writer is downstream of research and Blueprint governance.

---

## Required Reading Before Implementation Work

Read in this order before proposing or making code changes:

1. `README.md`
2. `docs/guides/AI_AGENT_START_HERE.md`
3. `docs/product/PRODUCT_FOUNDATION.md`
4. `docs/product/SYSTEM_WORKFLOW.md`
5. `docs/project-instructions/Project Overview.md`
6. `docs/mvp/Development_Tracker_MVP.md`
7. `docs/mvp/Development_Tracker_Perfect.md`
8. `docs/project-instructions/Checklist and Status.md`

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

Run these before claiming you can validate anything:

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

## Validation Commands

### Run before changes to establish the baseline

```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```

### Run after changes

Re-run every command affected by your changes. If you touch shared setup, dependency, validation, backend, or frontend integration surfaces, rerun the full command set above.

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
