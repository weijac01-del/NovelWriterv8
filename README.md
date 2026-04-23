# NovelWriter

NovelWriter is a governed, document-first writing system with a Python backend and React/Vite frontend.

This file is the front door for contributors. It is not the full canon and is not the implementation ledger. See the documentation authority stack below.

## Product model

- **Blueprint defines the book.**
- **Planning Studio operationalizes the book.**
- **Writing Studio writes the book.**

Surface ownership is strict:
- Blueprint Sections are edited only in **Blueprint**.
- Planning Documents are edited only in **Planning Studio**.
- Chapter prose is edited only in **Writing Studio**.
- Blueprint and Planning materials appear in Writing Studio only as read-only reference.

Compatibility and detail routes (`/artifacts`, `/artifacts/:artifactId`, `/editor/:artifactId`) exist for search, preview, and deep links. They do not change surface ownership — they route edit intent back to the owning surface when ownership is clear.

## Documentation authority stack

Authority resolves top-down. When docs conflict, the higher-ranked source wins.

1. `docs/architecture/README.md` — controlling architecture canon (product model, surface ownership, governance, terminology)
   - Canon expansion includes docs 13 through 16 covering composition, flow-through, provenance, and source-material taxonomy.
2. `docs/CURRENT_STATE.md` — authoritative current implementation truth
3. `docs/ACTIVE_ISSUES.md` — authoritative open issue ledger
4. `README.md`, `CONTRIBUTING.md`, surface READMEs — contributor-entry docs (this file)
5. Historical/audit materials — background only; non-authoritative for current truth

`docs/status/DOC_IMPACT.yaml` is a receipt path for passes with no current-state or active-issues impact; it is not an authority source.

Do not create parallel truth systems. Resolve implementation and documentation impact in the authority stack above.

## Current live surfaces

| Surface | Route | Role |
|---|---|---|
| Project Selection | `/projects` | Choose or switch current project |
| Workflow launch | `/new-run` | Start guided workflow |
| Project Overview | `/dashboard` | Project-level status and next actions |
| Workflow History | `/runs` | Guided workflow history |
| Workflow detail | `/runs/:checkpointId` | Workflow timeline and outputs |
| Blueprint | `/blueprint` | Governing Blueprint Sections (7 sections) |
| Planning Studio | `/planning` | Editable Planning Documents |
| Writing Studio | `/workstation` | Chapter prose editor + read-only reference pane |
| Documents | `/artifacts` | Compatibility/search document browser |
| Document detail | `/artifacts/:artifactId` | Compatibility detail + ownership rerouting |
| Document editor | `/editor/:artifactId` | Compatibility editor path |
| Compare Versions | `/compare/:artifactId/:otherRevision` | Version diff |
| Progress & Quality | `/analytics` | Metrics and quality visibility |
| Settings | `/settings` | Environment and engine settings |

Internal route names are technical. Visible language in the UI must stay canon-aligned.

## Implementation snapshot

- **Backend:** Python (`src/novelwriter/`), managed via `pyproject.toml`; worker queue via RQ/Redis.
- **Frontend:** React/Vite (`frontend/`); see `frontend/README.md` for frontend-specific detail.
- **Operational workflow modes:** Hybrid, Quick Draft. Deferred modes (Heavy Outliner, Discovery, Series) are canon-defined but non-operational.
- **Blueprint:** Seven-section governing design surface (Premise & Positioning, Story Structure, Cast, World & Continuity, Chapter Spine, Style & Editorial Intent, Revision Guardrails).
- **Planning Studio:** Canonical live planning types — Chapter Packets, Scene Cards, Sequence Notes, Planning Notes.
- **Writing Studio:** Prose editor with read-only Blueprint and Planning reference pane; fails closed on missing required data.
- **Content tree:** `content/` holds a governed five-trunk structure (governance, provenance, canonical assets, corpus, runtime). Runtime bundles under `content/40_runtime` are present but not yet consumed by the frontend; the web app uses existing direct-file loading paths.
- **Fail-closed posture:** Display label formatters, lock behavior, mode hydration, editor rendering, and governance badges all fail closed on unmapped or unknown values.

## Repository orientation

```
docs/architecture/    — controlling architecture canon (read this first)
docs/CURRENT_STATE.md — what is implemented now
docs/ACTIVE_ISSUES.md — open issue ledger
frontend/             — React/Vite web frontend
src/novelwriter/      — Python backend
content/              — governed content tree (five-trunk)
tests/                — test suite
scripts/              — tooling and governance scripts
```


## Local implementation maps

For code-level navigation, use the local map files in working directories:

- `frontend/src/README.md`
- `frontend/src/pages/README.md`
- `frontend/src/features/README.md`
- `src/novelwriter/README.md`
- `tests/README.md`

These files do not override canon. They exist to reduce wrong-file edits and compatibility-surface mistakes.

## Contributor quick-start

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
npm ci --prefix frontend
```

Canonical commands: `make test`, `make test-frontend`, `make lint`.

See `CONTRIBUTING.md` for full contributor protocol. See `AGENTS.md` for agent/AI contributor rules.

## Contribution posture

- Architecture canon is the governing truth. Changes that contradict `docs/architecture/` are wrong by definition.
- Align all implementation and documentation impact to the authority stack above.
- Fail closed: unknown states, missing data, and unmapped values must produce explicit errors or blocked states — not permissive defaults or silent fallbacks.
- Do not create parallel truth systems. Do not add duplicate front-door docs.
- Deferred modes remain explicitly non-operational until rollout lands; do not wire them as live.
- Historical documents are non-authoritative. Stale terms in historical docs do not change current canon.
