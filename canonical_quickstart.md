# NovelWriter v2 — Developer Quickstart

> Clone → install → run → test in minimal steps.

---

## Prerequisites

- Python 3.11+ (3.12 recommended)
- Node.js 22+
- npm 10+

---

## Option A: Using Makefile (Recommended)

```bash
git clone <repo-url> && cd NovelWriterv2

# Install everything
make install

# Run all tests
make test            # 298 backend tests (pytest)
make test-frontend   # 26 frontend tests (vitest)

# Start development servers
make dev             # Backend :8000 + Frontend :5173
```

---

## Option B: Manual Steps

### Backend

```bash
# Install Python dependencies (includes dev + web extras)
pip install -r requirements-dev.txt

# Run tests
pytest -q
# Expected: 298 passed

# Start backend server
novelwriter serve
# → FastAPI on http://127.0.0.1:8000
```

### Frontend

```bash
cd frontend

# Install Node dependencies
npm ci

# Run tests
npx vitest run
# Expected: 26 passed (9 test files)

# Start dev server
npm run dev
# → Vite on http://localhost:5173 (proxies /api → :8000)
```

---

## Verify It Works

```bash
# Quick smoke test (runs the full 13-stage Golden Path)
novelwriter smoke

# Run a Golden Path from CLI
novelwriter run-golden-path --seed "A cartographer who draws maps of the future"

# Check available CLI commands
novelwriter --help
```

### Available CLI Commands

| Command | Purpose |
|---------|---------|
| `serve` | Start web server (:8000) |
| `smoke` | Quick pipeline smoke test |
| `run-golden-path` | Execute full Golden Path |
| `run-pipeline` | Execute a named pipeline |
| `spec-build` | AI-assisted spec generation |
| `eval` | Run evaluation on an artifact |
| `benchmark` | Run eval benchmark suite |
| `export` | Export artifacts to EPUB/bundle |
| `export-schemas` | Dump Pydantic models as JSON Schema |
| `providers` | List configured AI providers |
| `research` | Run research pipeline |
| `ingest` | Ingest corpus/research material |
| `editorial-checkpoints` | List editorial checkpoints |
| `editorial-run-report` | Generate run report |
| `editorial-qa-report` | Generate QA report |
| `editorial-ledger-report` | Generate continuity report |
| `editorial-context-summary` | Summarize context bundle |

---

## Project Layout

```
src/novelwriter/
├── golden_path.py       # 13-stage MVP pipeline (2,146 lines)
├── models.py            # Pydantic v2 data models (674 lines)
├── eval_engine.py       # 17 narrative evaluators (1,847 lines)
├── export_engine.py     # EPUB + bundle export (1,119 lines)
├── repair_engine.py     # Span-level repair (1,121 lines)
├── scene_engine.py      # AI scene generation (1,111 lines)
├── orchestrator.py      # Pipeline orchestration (1,081 lines)
├── revision_engine.py   # Multi-pass revision (832 lines)
├── spec_builder.py      # AI spec builder (673 lines)
├── cli.py               # Typer CLI (552 lines)
├── continuity_ledger.py # Continuity tracking (459 lines)
├── ai/
│   ├── executor.py      # AIExecutor (458 lines)
│   ├── providers/       # GitHub Models + mock providers
│   └── prompts/
│       └── definitions/ # 12 YAML prompt definitions
└── web/
    └── app.py           # FastAPI server (1,361 lines)

frontend/
├── src/
│   ├── App.tsx          # React Router (11 routes)
│   ├── api/client.ts    # Fetch-based API client (25+ endpoints)
│   ├── pages/           # 10 page components
│   ├── components/
│   │   ├── shared/      # 13 reusable components
│   │   └── golden-path/ # 5 workflow step components
│   ├── store/           # Zustand stores (app + editor)
│   └── test/            # 9 test files
├── package.json         # React 19 + Vite 8 + TanStack Query
└── vite.config.ts       # Dev server :5173, proxy /api → :8000
```

---

## CI

GitHub Actions (`.github/workflows/ci.yml`):
- **Job 1:** Python tests on 3.11 + 3.12
- **Job 2:** Frontend tests on Node 22

Triggers on all pushes and pull requests.

---

## Lint

```bash
make lint
# Runs: ruff check src tests && black --check src tests
```

---

## Configuration

### AI Provider (Optional)

The pipeline works in mock/template mode by default. For AI-powered features:

```bash
export GITHUB_TOKEN="your-github-token"
```

Then use flags like `--use-ai-spec-builder` on CLI commands, or toggle AI options in the web UI launch form.

### Check Providers

```bash
novelwriter providers
```
