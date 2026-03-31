# Frontend Instructions

The frontend is a delivery and control surface for the pipeline, not the product definition source.

## Classification first

### Scoped frontend task (default)
Examples:
- copy/label/UI text updates
- isolated component styling/polish
- one-page bug fix with no shared contract changes

### Moderate frontend task
Examples:
- page-level feature spanning multiple frontend modules
- bounded frontend integration with one API route

### Cross-cutting frontend task
Examples:
- shared state model changes across major surfaces
- changes coupled to governance/schema/architecture decisions

## Reading policy

### Scoped frontend task (default)
- Read touched files and immediate dependencies first.
- Read only directly relevant docs needed for alignment.

### Moderate/Cross-cutting
- Read the relevant architecture/product docs for impacted behavior.
- Use broader canon only when task scope truly requires it.

## Validation policy

### Scoped frontend task (default)
- Validate only the touched frontend surface (relevant component/page tests, lint, or type-check scope when available).
- Do not run backend setup/tests by default.
- Do not run full frontend suite unless the task actually spans shared frontend contracts.

### Moderate frontend task
- Run broader frontend checks for impacted modules/routes and any directly integrated API surface.

### Cross-cutting frontend task
- Broader validation is allowed when changes truly cross shared contracts/state/governance boundaries.

## Rules
- Do not make the repository/app interpretation UI-first.
- Preserve spec review/edit/lock as the central user control path.
- Preserve visibility of QA and continuity outputs.
- Keep style controls parameterized; no author-imitation framing.
- If frontend convenience conflicts with canonical workflow, workflow wins.
