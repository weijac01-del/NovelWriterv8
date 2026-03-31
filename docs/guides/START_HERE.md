---
id: DOC-START-HERE
type: policy
status: active
version: v1.3
created: 2025-01-28
updated: 2026-03-31
depends_on:
  - DOC-ARCH-CANON
  - DOC-MVP-TRACKER
  - DOC-MVP-GOLDEN-PATH
tags: [entrypoint, onboarding, router]
provenance:
  source: curated
  rights: owned
summary: Human onboarding router for NovelWriter. Points contributors to canon, current-reality truth, MVP compatibility docs, and historical snapshots without mixing them.
---

# START HERE (Repository Router)

This page is a **routing/orientation surface**, not a competing truth hub.

## Authority split

1. **Architecture canon:** `docs/architecture/*`
2. **Current implementation truth hub:** `docs/mvp/Development_Tracker_MVP.md`
3. **MVP compatibility path and pass/fail layer:** `docs/mvp/MVP_GOLDEN_PATH.md`, `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`, `docs/mvp/MVP_KNOWN_LIMITATIONS.md`
4. **Historical evidence only:** dated files in `docs/audits/` and demoted legacy planning docs

## Read order for a new contributor

1. `README.md`
2. `docs/architecture/README.md`
3. `docs/mvp/Development_Tracker_MVP.md`
4. `docs/product/PRODUCT_FOUNDATION.md`
5. `docs/product/SYSTEM_WORKFLOW.md`
6. `docs/mvp/MVP_GOLDEN_PATH.md`
7. `docs/guides/canonical_quickstart.md`

## What the live product is

NovelWriter is a **project-first control plane** for a governed writing lifecycle.

Current top-level product behavior:

- users enter through **Project Selection**
- selecting a project establishes persistent **current project context**
- active project surfaces are **Project Overview, Workflow History, Documents, Writing Studio, Planning Board, and Progress & Quality**
- export/readiness is integrated across project state, Workflow results, document readiness, governance readiness, and Writing Studio controls
- Workflow, Writing Studio, and Quick Draft are real and mode-aware
- Blueprint governance, continuity, Editorial Review, revision, and export all belong to the same governed project lifecycle

## What the MVP currently proves

The current MVP compatibility path proves that a user can:

1. start a project,
2. generate and evaluate concepts,
3. greenlight a concept,
4. build and govern a Blueprint,
5. run readiness and establish the governing baseline,
6. plan and draft under governed constraints,
7. run continuity and Editorial Review,
8. apply structured revision,
9. and export a traceable package.

## What remains partial or deferred

These are active gaps or future enhancements, not unresolved architecture migration:

- richer style-control UX,
- deeper upstream automation,
- deeper retrieval/corpus automation,
- deferred rollout of Heavy Outliner, Discovery, and Series modes.

## Historical docs rule

If you land in a dated audit or old planning file:

- treat it as **historical evidence**,
- do **not** treat it as current truth,
- route back to `README.md` and `docs/mvp/Development_Tracker_MVP.md` for live status.
