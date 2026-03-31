## START HERE — Project Instructions Bridge

> Updated 2026-03-30. This file is now a **thin bridge/router**. It does not own current-reality status.

### Role boundary

- **Architecture canon authority:** `docs/architecture/*` (model, governance meaning, UI meaning, terminology).
- **Operational implementation truth hub:** `docs/mvp/Development_Tracker_MVP.md`.
- **MVP interpretation/gates:** `docs/mvp/MVP_GOLDEN_PATH.md`, `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`, `docs/mvp/MVP_KNOWN_LIMITATIONS.md`.
- **Historical evidence:** dated audit documents in `docs/audits/`.

### Suggested read order

1. `README.md`
2. `docs/architecture/README.md`
3. `docs/mvp/Development_Tracker_MVP.md`
4. `docs/mvp/MVP_GOLDEN_PATH.md`
5. `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
6. `docs/guides/canonical_quickstart.md`

### Project-instructions scope

- `Project Overview.md` = concept and system-design overview (not the evergreen current-status authority).
- `File Management System (AI-Optimized).md` = structure/naming conventions.
- `Checklist and Status.md` = concise milestone index that defers detailed status to the MVP tracker.

### Current system state (quick summary)

The current MVP guided workflow and project-scoped control plane are implemented:

- **Backend guided workflow** — Golden Path execution, Blueprint governance, planning, drafting, continuity, Editorial Review, revision, and export are wired through the current control plane
- **Web control plane** — FastAPI (`src/novelwriter/web/app.py`) + React frontend with project-first entry, Project Selection, and project-scoped major surfaces
- **CLI** — 17 commands (`novelwriter serve`, `novelwriter smoke`, `novelwriter source-registry`, etc.)
- **Spec system** — SpecBuilder, SpecValidator, SpecLocker all wired into Golden Path
- **QA layer** — 17 evaluators, blocking gate enforced before export
- **Revision** — 3-pass automated revision pipeline (developmental, continuity, line)
- **Export** — EPUB + JSON bundle via ExportBundler
- **Workstreams** — source intelligence, editorial intelligence, and platform reliability modules are present with dedicated tests
- **Navigation / context model** — project-first entry via Project Selection, persistent current project context, and separated global vs current-project navigation rails

For the full audit of what is working, partial, and missing, read:
- `docs/audits/repo_truth_audit.md` — definitive status of every system area
- `docs/project-instructions/Checklist and Status.md` — milestone-by-milestone current state

---

### How the key documents stitch together

**If you are a new contributor**, read in this order:

1. `README.md` — project overview and quick start
2. `docs/guides/AI_AGENT_START_HERE.md` — mandatory context for AI contributors
3. `docs/product/PRODUCT_FOUNDATION.md` — product theory and invariants
4. `docs/product/SYSTEM_WORKFLOW.md` — canonical governed lifecycle (north-star + current MVP compatibility path)
5. `docs/mvp/MVP_GOLDEN_PATH.md` — how the MVP run works today
6. `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md` — what must pass for MVP sign-off
7. `docs/mvp/MVP_KNOWN_LIMITATIONS.md` — honest current caveats
8. `docs/audits/repo_truth_audit.md` — definitive working / partial / missing classification

**Architecture references:**

- `docs/project-instructions/Project Overview.md` — tech-agnostic system design (still valid as vision document)
- `docs/project-instructions/File Management System (AI-Optimized).md` — folder structure and artifact conventions
- `docs/project-instructions/Checklist and Status.md` — current implementation status by milestone

---

### Operating rules for all future work

When producing any new artifact (schema, packet template, spec template, scoring rubric, QA checklist, prompt set), it must:

- fit into the **governed lifecycle** in `docs/product/SYSTEM_WORKFLOW.md`,
- have a clear place in the `pipeline/` folder structure (and be indexable),
- be reflected in `docs/project-instructions/Checklist and Status.md` if it closes a gap.

Do **not** treat any item in the Checklist as pending without first checking whether it is already implemented — as of 2026-03-30, all M0–M7 core items are complete. The remaining product-surface work is now primarily richer style-control UX plus ongoing documentation truth-alignment.

---

### Index of project-instructions documents

- `Project Overview.md` — tech-agnostic system design vision
- `File Management System (AI-Optimized).md` — artifact organization and naming conventions
- `Checklist and Status.md` — milestone status (current reality, not a pre-build to-do list)
