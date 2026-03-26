# NovelWriter

**A variable-first, artifact-first novel generation system.**

NovelWriter produces commercially viable, human-feeling novels through a structured pipeline of research, concept evaluation, specification locking, controlled drafting, and evidence-based revision.

---

## What NovelWriter Is

NovelWriter is a **multi-phase pipeline** that turns market research, style parameters, and structured specifications into novel-length fiction. The core insight is that novel generation is a **specification and control problem**, not a writing problem.

The system:
- Ingests curated knowledge corpora (craft rules, style parameters, market variables, literary examples).
- Runs trend and premise discovery to identify commercially viable topics.
- Synthesizes and scores concept candidates.
- Populates a comprehensive variable set (the **Novel Spec**) that the user reviews, edits, and locks.
- Drafts chapter by chapter within the locked spec's constraints.
- Runs structured QA, continuity tracking, and multi-pass revision.
- Exports publish-ready manuscripts with full audit trails.

## What NovelWriter Is Not

- **Not "an AI that writes books."** The AI writer is a downstream executor. The product value is in the research, specification, and quality control pipeline upstream of the writer.
- **Not a prompt-and-pray system.** Every generation decision is governed by a locked specification, not ad-hoc prompting.
- **Not a style imitator.** Style is parameterized through measurable variables (tone, diction, rhythm, POV distance), never through author imitation.

---

## Core Workflow

```
Market Research → Input Collection → Normalization → Concept Generation →
Concept Evaluation → Novel Spec Creation → Validation & Lock →
Planning → Drafting → Continuity Update → QA Evaluation →
Revision → Export
```

| Stage | What Happens |
|-------|-------------|
| **Research** | Discover and score topics with commercial potential using the VCP rubric. |
| **Input Collection** | Structure user seeds, research materials, and feedback into typed packets. |
| **Concept Generation** | Synthesize trend signals + seeds + market model into scored Concept Packets. |
| **Concept Evaluation** | Score concepts for commercial fit, freshness, feasibility, and risk. |
| **Spec Building** | Populate the full Novel Spec from the selected concept: commercial positioning, story architecture, characters, settings, chapter plan, style controls, continuity ledger. |
| **Validation & Lock** | Validate the spec for completeness and consistency. Lock it. **No drafting without a locked spec.** |
| **Drafting** | Generate chapter packets one at a time within the locked spec's constraints. |
| **QA & Continuity** | Run objective pass/fail checks per chapter. Update the Continuity Ledger. |
| **Revision** | Three structured passes: developmental, continuity, and line editing. Each with change logs and QA gates. |
| **Export** | Assemble publish-ready package with manuscript, metadata, spec snapshot, and audit trail. |

For the full stage-by-stage breakdown, see [`SYSTEM_WORKFLOW.md`](SYSTEM_WORKFLOW.md).

---

## Current State vs. Long-Term Vision

### What exists now
- Schema foundations (Pydantic models, JSON Schema, golden examples).
- All workflow definitions, governance policies, and QA suites.
- Narrative runtime: context engine, graph orchestrator, scene engine, eval engine, repair engine, continuity ledger v2, editorial control plane.
- CLI (`novelwriter`) for pipeline execution, editorial inspection, and local web UI.
- React + TypeScript + Vite frontend.
- Style preset library (31 presets) and genre bundle library (28 bundles).

### What the system is building toward
- Fully automated trend harvesting with live market signal collection.
- End-to-end concept pipeline: synthesis → assessment → greenlight.
- Automated spec population, validation, and locking with rich review UI.
- Full QA gating in the draft engine chapter loop.
- Automated multi-pass revision pipeline.
- Export packaging with multi-format output and audit bundles.

See [`Development_Tracker_MVP.md`](Development_Tracker_MVP.md) for the near-term bar and [`Development_Tracker_Perfect.md`](Development_Tracker_Perfect.md) for the north-star destination.

---

## Repository Reading Order

Whether you are a human contributor or an AI agent, follow this reading order:

| Order | Document | Purpose |
|-------|----------|---------|
| **1** | **You are here** (`README.md`) | Project overview and navigation |
| **2** | [`AI_AGENT_START_HERE.md`](AI_AGENT_START_HERE.md) | Mandatory rules for AI agents (humans benefit too) |
| **3** | [`PRODUCT_FOUNDATION.md`](PRODUCT_FOUNDATION.md) | Original product thesis, architecture, and non-negotiable principles |
| **4** | [`SYSTEM_WORKFLOW.md`](SYSTEM_WORKFLOW.md) | Canonical pipeline lifecycle (13 stages with inputs/outputs/rules) |
| **5** | [`Project Instructions/Project Overview.md`](Project%20Instructions/Project%20Overview.md) | The original complete product vision document |
| **6** | [`Development_Tracker_MVP.md`](Development_Tracker_MVP.md) | MVP execution tracker |
| **7** | [`Development_Tracker_Perfect.md`](Development_Tracker_Perfect.md) | North-star vision tracker |
| **8** | Workflow docs in `workflows/` | Detailed stage-level workflow definitions |
| **9** | Source code in `src/`, `frontend/` | Runtime implementation |

---

## Repository Structure

```
├── README.md                          ← You are here
├── PRODUCT_FOUNDATION.md              ← Product thesis and architecture
├── SYSTEM_WORKFLOW.md                 ← Pipeline lifecycle reference
├── AI_AGENT_START_HERE.md             ← AI agent mandatory reading
├── AGENTS.md                          ← Agent startup protocol
├── Development_Tracker_MVP.md         ← MVP execution tracker
├── Development_Tracker_Perfect.md     ← North-star tracker
│
├── Project Instructions/              ← Original planning documents (authoritative)
│   ├── START HERE README.md
│   ├── Project Overview.md
│   ├── File Management System (AI-Optimized).md
│   └── Checklist and Status.md
│
├── workflows/                         ← Pipeline stage workflow definitions
├── governance/                        ← Governance policies (rights, originality, traceability)
├── qa/                                ← QA suites and test cases
├── rubrics/                           ← Scoring rubrics (VCP)
├── schemas/                           ← Schema documentation
├── libraries/                         ← Style presets and genre bundles
├── indexes/                           ← Navigation indexes
├── templates/                         ← Artifact templates
├── proposals/                         ← Design proposals
│
├── 00_ADMIN/ through 99_ARCHIVE/      ← Canonical folder structure for artifacts
├── src/                               ← Python runtime (CLI, pipeline, engines)
├── frontend/                          ← React + TypeScript + Vite frontend
├── tests/                             ← Python test suite
└── fixtures/                          ← Test fixtures
```

---

## Key Documents

| Category | Documents |
|----------|-----------|
| **Product definition** | `PRODUCT_FOUNDATION.md`, `Project Instructions/Project Overview.md` |
| **Pipeline lifecycle** | `SYSTEM_WORKFLOW.md`, `workflows/` directory |
| **Data models** | `M0_SCHEMA_BLUEPRINT.md`, `03_PIPELINE/schemas/` |
| **Governance** | `governance/` directory, `SAFETY_ORIGINALITY.md` |
| **QA** | `qa/` directory |
| **Development status** | `Development_Tracker_MVP.md`, `Development_Tracker_Perfect.md`, `Project Instructions/Checklist and Status.md` |
| **Style system** | `libraries/style_presets/`, `libraries/genre_bundles/`, `workflows/style_capture_workflow.md` |
| **AI agent instructions** | `AI_AGENT_START_HERE.md`, `AGENTS.md`, `.github/copilot-instructions.md` |

---

## Quickstart (Development)

```bash
# Install dependencies
pip install -e ".[dev,web]"

# Run tests
pytest

# Run a smoke test
novelwriter smoke

# Run the full pipeline
novelwriter run-pipeline --pipeline full --project-id PROJ-001

# Inspect editorial control plane
novelwriter editorial-checkpoints

# Launch the web UI
novelwriter serve --host 127.0.0.1 --port 8000
```

---

## Non-Negotiable Principles

1. **Variable-first:** The Novel Spec is locked before drafts.
2. **Research-before-writing:** Trend signals, concept evaluation, and spec building precede the draft engine.
3. **Traceability:** Every artifact includes provenance, version, and input references.
4. **Immutable outputs:** Drafts, specs, and exports are write-once; revisions create new versions.
5. **Originality-safe:** Style is parameterized, not imitated. No author copying.
6. **QA is first-class:** Objective checks gate every pipeline transition.
7. **Lock-before-draft:** No prose generation without a validated, locked spec.

---

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for contribution guidelines.

Before making changes, read the foundational documents listed in the reading order above.
