# AI Agent — Start Here

> Required onboarding for AI agents. Use this with `AGENTS.md`.

NovelWriter is a **governed, document-first writing system** with three modes:
- **Workflow** (guided governed progression)
- **Writing Studio** (full document control)
- **Quick Draft** (constrained auxiliary drafting)

The writer is downstream of research, concept selection, and Blueprint governance.

Current app navigation reality to preserve in docs/code updates:
- app entry is **project-first** (root route enters through Project Selection),
- **Project Selection** is a first-class top-level surface,
- **current project context** is explicit and persisted in app state,
- navigation is conceptually two-level: **global nav** and **current-project nav**,
- major project surfaces are project-scoped (Project Overview, Workflow History, Documents, Writing Studio, Planning Board, Progress & Quality).

---

## Fast Operating Rule (Tiered)

Before implementation, classify the task and match reading + validation effort to scope:

1. **Scoped** (small/local, low blast radius)
2. **Moderate** (bounded multi-file / cross-layer surface)
3. **Architecture/Cross-cutting** (governance/schema/model/CI/setup/shared infra)

If scope grows, re-classify and escalate reading/validation.

Detailed rules live in `AGENTS.md` and `.github/copilot-instructions.md`.

---

## Reading Policy

### Scoped
Read touched files + immediate dependencies + only minimum controlling docs for that surface.

### Moderate
Read impacted implementation + relevant canon/product docs for that feature area.

### Architecture/Cross-cutting
Read the architecture canon broadly before implementation claims:
- `docs/architecture/README.md`
- `docs/architecture/01_...` through `08_...`
- then `README.md`, product docs, and current tracker/status docs.

---

## Validation Policy

### Scoped
Run targeted checks for touched surfaces. No mandatory full baseline suite before coding.

### Moderate
Run broader impacted-layer checks (tests/type-check/build/lint as applicable).

### Architecture/Cross-cutting or high-risk handoff
Run full affected-stack validation, typically full repo suite.

Full-suite commands are preserved in `.github/copilot-instructions.md` and `AGENTS.md`.

---

## Validation Honesty (Strict)

- State exactly what you ran.
- Do not claim full validation unless full suite was actually run.
- Report failures/blockers/environment limitations explicitly.
- Distinguish pre-existing failures from regressions introduced by your change.

---

## Non-Negotiable Product Invariants

- Do not bypass Blueprint governance/readiness requirements.
- Do not weaken continuity, Editorial Review, or revision gates.
- Do not collapse vision/current reality/MVP/Perfect into one status.
- Use canonical terminology for visible naming (Blueprint, Document, Editorial Review, Writing Studio, Version Tree).
- Keep changes repo-grounded and scoped; do not overclaim implementation status.
