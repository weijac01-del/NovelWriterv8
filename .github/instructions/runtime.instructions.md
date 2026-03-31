# Runtime / Orchestration Instructions

Runtime code must implement the product architecture defined in root docs.

## Classification first

### Scoped runtime task (default)
Examples:
- isolated bug fix in one orchestrator module
- narrow logging/error-message update

### Moderate runtime task
Examples:
- bounded workflow behavior update within one subsystem
- targeted API/service coordination changes

### Cross-cutting runtime task
Examples:
- governance gate behavior changes across stages
- schema/state/contract changes shared across runtime surfaces

## Reading policy

### Scoped runtime task (default)
- Read touched runtime files first plus immediate dependencies.
- Read only the minimum product docs needed for the specific behavior.

### Moderate/Cross-cutting
- Read the relevant architecture/product docs for impacted flow.
- Use broad canon reading only for genuinely cross-cutting changes.

## Validation policy

### Scoped runtime task (default)
- Run only backend/runtime checks relevant to touched modules/APIs/tests.
- Do not run frontend setup/tests by default.
- Do not run full baseline/full-suite checks unless shared contracts or cross-surface behavior are affected.

### Moderate runtime task
- Run broader backend/runtime validation for the impacted subsystem and directly connected interfaces.

### Cross-cutting runtime task
- Broader/full validation is appropriate only when governance/schema/CI/runtime architecture or shared dependencies are changed.

## Rules
- Enforce lock-before-draft checks.
- Preserve QA as blocking gates.
- Preserve continuity-ledger canonical updates.
- Preserve traceability metadata and versioning.
- Do not conflate MVP progress with full north-star capability.
