# NovelWriter — Developer Quickstart

> Minimal install/run path plus task-class validation guidance.

---

## Prerequisites

- Python 3.11+
- Node.js 22+
- npm 10+

---

## Install once

### Option A: Makefile

```bash
git clone <repo-url>
cd NovelWriterv4
make install
```

### Option B: Manual

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
```

---

## Run locally

```bash
make dev
```

Expected endpoints:
- Backend: `http://127.0.0.1:8000`
- Frontend: `http://127.0.0.1:5173`

---

## Validation by task class

Classify first (scoped / moderate / architecture-cross-cutting), then validate proportionally.

### Scoped (default)
Run targeted checks for touched surfaces only (examples):

```bash
pytest tests/<target_file_or_dir> -q
npm test --prefix frontend -- <target test>
ruff check <touched_paths>
```

### Moderate
Run broader impacted-layer checks (examples):

```bash
pytest tests/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit)
```

### Architecture / cross-cutting or high-risk handoff
Run full suite:

```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```

You may also use:

```bash
make test
make test-frontend
make lint
```

---

## Validation honesty

- Report exact commands run.
- Do not claim full validation unless full suite was run.
- Call out failures and whether they are pre-existing, introduced, or environment-limited.

---

## Recommended reading by scope

- **Scoped:** touched files + minimum relevant governing docs.
- **Moderate:** add relevant architecture/product docs for the impacted surface.
- **Architecture / cross-cutting:** read architecture canon plus current-truth docs before implementation claims.

Primary references: `AGENTS.md`, `docs/guides/AI_AGENT_START_HERE.md`, and `docs/mvp/Development_Tracker_MVP.md`.
