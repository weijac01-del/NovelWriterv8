# Documentation Instructions

Documentation is a first-class product layer in this repository.

## Classification first (required)
Use proportional scope for doc work.

### Docs-only scoped task (default)
Examples:
- wording/grammar fixes
- heading or navigation cleanup
- section reorder for clarity
- docs index/table-of-contents maintenance

### Moderate docs task
Examples:
- adding/updating a workflow guide with concrete behavior claims
- coordinating changes across multiple related docs plus one implementation surface

### Cross-cutting docs task
Examples:
- architecture canon rewrites affecting multiple product surfaces
- governance policy changes that alter runtime expectations

Escalate only if the task actually grows.

## Reading policy for docs tasks

### Docs-only scoped task (default)
- Read touched docs first.
- Read only directly relevant supporting docs for factual alignment.
- Read `docs/CURRENT_STATE.md` and `docs/ACTIVE_ISSUES.md` before doc work that changes live behavior claims, contributor instructions, or repo status.
- Do **not** require broad canon sweeps for ordinary documentation edits.

### Moderate docs task
- Read touched docs + directly related architecture/product docs that support the claims being edited.

### Cross-cutting docs task
- Read full relevant canon for impacted architecture/governance surfaces before making normative changes.

## Validation policy for docs tasks

### Docs-only scoped task (default)
- No backend/frontend dependency installation by default.
- No runtime/build/test validation required for pure wording/structure/navigation/organization edits.
- Run lightweight doc checks only when available and relevant.
- Task-relevant checks only:
  - markdown formatting/structure in touched docs
  - link/path validity for touched links
  - directly affected references/claims only (no repo-wide runtime test sweep)

### Moderate docs task
- Verify concrete implementation claims against code/config where referenced.
- Run targeted validation only for surfaces the doc now claims behavior about.

### Cross-cutting docs task
- Run broader validation when documentation changes assert or depend on cross-surface runtime behavior.

## Rules
- Preserve pipeline-first framing over app-shell framing.
- Preserve writer-downstream framing.
- Preserve distinction between architecture canon, current implementation truth, active issue tracking, archive/history, and future intent.
- Do not weaken lock-before-draft, QA gating, continuity, or revision language.
- Resolve doc impact before handoff by updating `docs/CURRENT_STATE.md`, `docs/ACTIVE_ISSUES.md`, or `docs/status/DOC_IMPACT.yaml`.
- Do not report completion until doc impact is resolved.
- End completion messages with a `Doc impact` section.
- Report exactly what was and was not verified (validation honesty is mandatory).
- Do not trigger full backend/frontend setup from docs-only scoped tasks.
