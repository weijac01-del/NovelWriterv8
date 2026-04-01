# Development Tracker — MVP

> **Status:** Active implementation truth hub.
> **Role:** Current-reality owner below architecture canon.
> **Updated:** 2026-03-31.

---

## Interpretation guardrail

Use this file for **current implementation truth**.

Use other layers for different questions:

- **Architecture canon:** `docs/architecture/*`
- **MVP compatibility path / pass-fail gate:** `MVP_GOLDEN_PATH.md`, `MVP_ACCEPTANCE_CRITERIA.md`, `MVP_INPUT_OUTPUT_CONTRACT.md`
- **North-star destination:** `Development_Tracker_Perfect.md`
- **Historical evidence:** dated audits and superseded planning docs

This file should stay believable against the live repo.

---

## MVP definition

The MVP proves that NovelWriter can carry a user through a coherent governed path:

**research/input → concept generation → concept evaluation → human greenlight → Blueprint build → readiness check → governing baseline → planning → drafting → continuity → Editorial Review → revision → export**

The MVP is not the whole north-star product, but it is no longer a thin demo. It is the working proof that the governed architecture holds across continuous project surfaces.

---

## Settled product truths

The following are now settled current reality:

- project-first entry and persistent current-project context
- current-project navigation for **Project Overview, Workflow History, Documents, Writing Studio, Planning Board, and Progress & Quality**
- export/readiness integrated across project state, Workflow results, document readiness, governance readiness, and Writing Studio controls
- real **Workflow / Writing Studio / Quick Draft** operating model
- Blueprint governance before drafting
- planning, drafting, continuity, Editorial Review, revision, and export within one continuous project lifecycle
- governance, impact propagation, and reconcile behavior available through the live control plane
- contributor-facing truth docs aligned to the active product story

---

## Milestone status

### Navigation / project context ✅

| Item | Status | Notes |
|---|---|---|
| Project-first app entry | ✅ Done | `/` redirects to `/projects` |
| Project Selection as first-class surface | ✅ Done | Dedicated surface and top-level global-nav entry |
| Persistent current-project context | ✅ Done | Project surfaces reopen against explicit selected context |
| Two-level navigation | ✅ Done | Global rail + current-project rail |
| Major project surfaces | ✅ Done | Project Overview, Workflow History, Documents, Writing Studio, Planning Board, Progress & Quality |
| Export/readiness continuity | ✅ Done | Integrated across project state, Workflow results, governance readiness, document readiness, and Writing Studio |
| Silent fallback to default/flagship project | ✅ Removed | Explicit project context is required |

### M0 — Foundations / governance ✅

| Item | Status | Notes |
|---|---|---|
| Core models and schema authority | ✅ Done | Runtime models and schema/export flows are present |
| Governance state model | ✅ Done | Governance semantics are live in runtime and API surfaces |
| Stable IDs / versioning conventions | ✅ Done | Durable document identity and version behavior present |
| CLI / runtime control plane | ✅ Done | Backend and CLI runtime are established |

### M1 — Knowledge vault / retrieval 🟡

| Item | Status | Notes |
|---|---|---|
| Ingestion formats, provenance, and rights tracking | ✅ Done | Source registry and source-governance pieces are live |
| Source promotion / source intelligence workstreams | ✅ Done | Workstreams and tests are present |
| Automated retrieval depth | 🟨 Partial | Retrieval foundations exist, but full automation depth remains unfinished |
| Dense retrieval wiring into guided flow | ⬜ Deferred | Not required for the current MVP bar |

### M2 — Trend research automation 🟡

| Item | Status | Notes |
|---|---|---|
| Research/trend workflow definitions | ✅ Done | Product/workflow docs and runtime pieces exist |
| Concept-supporting research pipeline pieces | ✅ Done | Research modules exist in runtime |
| Fully automated external-source collection | ⬜ Deferred | Future automation layer |

### M3 — Style system ✅ / 🟡

| Item | Status | Notes |
|---|---|---|
| Style presets and originality-safe policy | ✅ Done | Presets, bundles, and policy docs exist |
| Style controls in Blueprint/runtime | ✅ Done | Style guidance participates in governed flow |
| Rich style-control UX | 🟨 Partial | Full parameter-editing UX remains a live gap |

### M4 — Blueprint / concept workflow ✅

| Item | Status | Notes |
|---|---|---|
| Guided concept generation and evaluation | ✅ Done | Candidate generation, scoring, and greenlight exist |
| Blueprint build | ✅ Done | Concept-to-Blueprint generation is live |
| Readiness check and governing baseline | ✅ Done | Explicit readiness and govern-before-draft behavior is present |
| Blueprint review/edit/lock flows | ✅ Done | Guided Workflow and document surfaces support Blueprint governance |

### M5 — Drafting / continuity / Editorial Review ✅

| Item | Status | Notes |
|---|---|---|
| Governed planning and drafting | ✅ Done | Planning and drafting sit downstream of governing inputs |
| Continuity updates | ✅ Done | Continuity is part of the active lifecycle |
| Editorial Review gating | ✅ Done | Blocking review posture remains in place |
| Project handoff / next-step state | ✅ Done | Project Overview and handoff surfaces reflect blockers and readiness |

### M6 — Revision ✅

| Item | Status | Notes |
|---|---|---|
| Structured revision flow | ✅ Done | Revision is a live governed stage |
| Revision logging / change tracking | ✅ Done | Versioned revision behavior is present |

### M7 — Output / export ✅

| Item | Status | Notes |
|---|---|---|
| Export packaging | ✅ Done | Export engine and download flows exist |
| Export readiness visibility | ✅ Done | Project state and Writing Studio surface readiness/export posture |
| Workflow result downloads | ✅ Done | Guided Workflow exposes export results |

---

## What remains partial

- richer style-control UX,
- fuller retrieval depth,
- fully automated external trend/source collection,
- operational rollout of Heavy Outliner, Discovery, and Series modes.

---

## What is no longer an active gap

The following should no longer appear as active contributor-facing migration debt:

- project-first identity and continuity,
- Writing Studio / Planning Board / Workflow surface split,
- Blueprint governance before drafting,
- Workflow-to-project continuity,
- contributor-facing truth alignment across README/onboarding/trackers.

---

## Current critical path

1. **Style-control UX depth**
2. **Upstream automation depth**
3. **Retrieval and corpus-automation depth**
4. **Deferred mode rollout beyond Hybrid and Quick Draft**
