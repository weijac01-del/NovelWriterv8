# NovelWriter — Developer Quickstart

> Minimal install, run, and verification path for the current repo.

---

## Prerequisites

- Python 3.11+
- Node.js 22+
- npm 10+

---

## Choose a Startup Path by Task Scope

- **Scoped task:** inspect the touched files first, install or run only what the touched area needs, and use targeted validation only.
- **Moderate feature task:** install the impacted stack and run broader targeted validation across each affected layer.
- **Architecture / cross-cutting or high-risk task:** use the full setup and full validation path below.

This guide preserves the full validation commands, but they are **not** mandatory before every small task.

---

## Option A: Full local setup / broad validation path

```bash
git clone <repo-url>
cd NovelWriterv3

make install
make test
make test-frontend
make dev
```

Expected local endpoints:
- Backend: `http://127.0.0.1:8000`
- Frontend: `http://127.0.0.1:5173`

---

## Option B: Manual Steps

### Backend

```bash
pip install -r requirements-dev.txt
pytest -q
novelwriter serve
```

### Frontend

```bash
cd frontend
npm ci
npx vitest run
npm run dev
```

---

## Validation Guidance

- For **scoped docs/copy/instruction-only tasks**, no automated test command may be necessary; report that honestly.
- For **scoped code tasks**, run only the nearest existing checks for the touched area.
- For **moderate feature tasks**, run targeted checks across each impacted layer.
- For **architecture / cross-cutting / shared setup / CI changes**, run the full backend + frontend validation path.

Full validation command set:

```bash
ruff check src tests && black --check src tests
pytest tests/ -q
export PYTHONPATH=.
pytest workstreams/ -q
npm test --prefix frontend
(cd frontend && npx tsc -b --noEmit && npx vite build && npm run lint)
```

---

## Verify the Current Repo Reality

### 1. Smoke-test the CLI path

```bash
novelwriter smoke
novelwriter --help
```

### 2. Verify the one-shot backend Golden Path

```bash
novelwriter run-golden-path --seed-idea "A cartographer who draws maps of the future"
```

### 3. Verify the current web Golden Path

Open the frontend and use the current gated flow:
1. start a new run,
2. enter the launch inputs,
3. wait for concept candidates,
4. greenlight one concept,
5. observe pipeline progression to results.

Important: in the **current web flow**, concept selection is an explicit checkpoint.

---

## Current Web Flow Reality

The current repo supports:
- Golden Path project creation,
- paused project state awaiting concept greenlight,
- continuation after greenlight,
- document browsing and inspection,
- editor/version/version tree/diff surfaces,
- analytics views.

The current repo does **not yet** fully solve:
- rich Blueprint review/edit inside the wizard before downstream execution,
- complete live progress UX,
- direct export download UX,
- or strong planning visibility in the project flow.

---

## Useful CLI Commands

| Command | Purpose |
|---------|---------|
| `serve` | Start web server |
| `smoke` | Quick pipeline smoke test |
| `run-golden-path` | Execute full Golden Path |
| `run-pipeline` | Execute a named pipeline |
| `spec-build` | AI-assisted spec generation |
| `eval` | Run evaluation on content/artifacts |
| `benchmark` | Run benchmark suite |
| `export` | Export artifacts |
| `export-schemas` | Dump JSON Schemas |
| `providers` | List configured AI providers |
| `research` | Run research pipeline |
| `ingest` | Ingest corpus/research material |
| `editorial-checkpoints` | List editorial checkpoints |
| `editorial-run-report` | Generate run report |
| `editorial-qa-report` | Generate QA report |
| `editorial-ledger-report` | Generate continuity report |
| `editorial-context-summary` | Summarize context bundle |

---

## Repo Areas Most Relevant to Current MVP

```text
src/novelwriter/
├── golden_path.py
├── web/app.py
├── eval_engine.py
├── revision_engine.py
├── export_engine.py
├── spec_builder.py
├── cli.py
├── continuity_ledger.py
└── ai/

frontend/
├── src/pages/
├── src/components/golden-path/
├── src/components/shared/
├── src/api/client.ts
└── src/test/
```

---

## Recommended Reading After Setup

1. `docs/architecture/README.md` — architecture canon (controlling authority)
2. `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` — terminology policy
3. `README.md`
4. `docs/guides/AI_AGENT_START_HERE.md`
5. `docs/mvp/MVP_GOLDEN_PATH.md`
6. `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
7. `docs/mvp/Development_Tracker_MVP.md`
8. `docs/mvp/updated_mvp_execution_plan.md`

---

## Operator Note

Use this quickstart to understand **what the repo actually does now**.
Do not use it to infer that every documented north-star feature is already implemented.
