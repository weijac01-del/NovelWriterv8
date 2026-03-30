# AGENTS.md — Mandatory Startup Protocol

> Required for any AI agent operating in this repository.

NovelWriter is a **governed, document-first writing system**. Do not treat this repo as app-shell-first.

The system provides three modes of operation:

- **Workflow** — guided progression through governed stages (research → concept → greenlight → Blueprint → draft → continuity → Editorial Review → revision → export)
- **Writing Studio** — full-control workspace for document editing, Blueprint governance, and version management
- **Quick Draft** — constrained auxiliary mode for rapid generation under existing governance

**Planning Board** is a planning surface reached from Workflow and Writing Studio, not a replacement for either one.

The AI writer is downstream of research and Blueprint governance. Preserve that ordering.

---

## Task Classification First

Before you read deeply or choose validation, classify the task:

### Scoped tasks
Examples: UI polish, isolated page/component edits, narrow docs changes, copy/label changes, small bug fixes with limited blast radius.

- Start with the touched files, their immediate dependencies, and the minimum governing docs needed for that surface.
- Read `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md` if you change visible language.
- Do **not** require the full architecture library or full validation suite before starting a scoped task.

### Moderate feature tasks
Examples: page-level feature work, bounded route/API changes, cross-file frontend/backend changes with limited scope.

- Read the touched files plus the most relevant canon/product docs for the impacted surfaces.
- Run broader targeted validation across each affected layer.
- Escalate to the architecture/cross-cutting bar if the change reaches shared setup, CI, schemas, governance, or other high-risk surfaces.

### Architecture / cross-cutting tasks
Examples: product-model, governance, schema, workflow/runtime architecture, shared infra/setup/CI/task-runner changes.

- Complete this broader reading order before making implementation claims or broad changes:
  1. `docs/architecture/README.md` — architecture canon overview (controlling authority)
  2. `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
  3. `docs/architecture/02_GOVERNANCE_STATE_MODEL.md`
  4. `docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md`
  5. `docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
  6. `docs/architecture/05_WORKFLOW_MODES_SPEC.md`
  7. `docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
  8. `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
  9. `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  10. `README.md`
  11. `docs/guides/AI_AGENT_START_HERE.md`
  12. `docs/product/PRODUCT_FOUNDATION.md`
  13. `docs/product/SYSTEM_WORKFLOW.md`
  14. `docs/project-instructions/Project Overview.md`
  15. `docs/mvp/Development_Tracker_MVP.md`
  16. `docs/mvp/Development_Tracker_Perfect.md`
  17. `docs/project-instructions/Checklist and Status.md`

## Validation by Task Class

- **Scoped tasks:** run only targeted checks for the touched area; docs/instruction-only changes may require no automated tests if you say so explicitly.
- **Moderate feature tasks:** run targeted validation across all impacted layers.
- **Architecture / cross-cutting tasks:** run the full affected stack, and use the full repo validation suite for shared setup, CI, schema, governance, or other broad/high-risk changes.
- **Final handoff for risky work:** report exactly what you ran; if you did not run the full suite, say so clearly and explain why.

---

## Non-Negotiable Agent Rules

- Do not bypass Blueprint governance requirements.
- Do not weaken Editorial Review/continuity/revision stages.
- Do not reintroduce the old universal lock-first pipeline as the whole product truth — lock is document-level governing behavior, not universal stage closure.
- Preserve the accepted direction, current repo reality, migration target, and protected MVP compatibility path as distinct concepts.
- Preserve the current MVP guided Workflow path as a valid governed compatibility path during migration.
- Do not collapse **vision vs current reality vs MVP vs Perfect**.
- Do not optimize local UI/runtime concerns while degrading product intent.
- Do not claim unbuilt features are implemented.
- Do repo-grounded inspection before making implementation claims or broad cleanup proposals.
- Follow the canonical terminology policy (`docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`) for all visible naming. Use "Blueprint" (not "Spec"), "Document" (not "Artifact"), "Editorial Review" (not "QA"), "Writing Studio" (not "Workstation"), "Version Tree" (not "Lineage"), and other mappings defined there.
- Do not rename internal identifiers, schema fields, or compatibility literals unless the task explicitly requires a verified migration-safe change.

If docs and local convenience conflict, follow docs. Architecture canon docs in `docs/architecture/` are the controlling authority.

---

## Why This Exists

Historically, contributors over-focused on app/runtime surfaces and underweighted the foundational product model. This protocol prevents that regression.
