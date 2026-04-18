# Testing Playbook — Current Guidance

> **Active guidance document.**
> This playbook defines the durable testing structure for NovelWriter.
> It is NOT a historical snapshot and IS the current authoritative reference for test taxonomy, fixture discipline, and coverage rules.
> Do not confuse this with historical audit artifacts in `docs/audits/` or `workstreams/Audit/`.

This guide prevents test-suite drift back into stale, duplicated, or brittle coverage.

## 1) Test taxonomy and ownership

### Unit tests
Use unit tests for:
- pure transformations and helpers,
- policy logic (mode policy, schema validation helpers, mapping utilities),
- deterministic domain models with no routing/runtime coupling.

Do not use unit tests to prove route contracts, project context persistence, or governed workflow transitions.

### Integration tests (backend)
Use backend integration tests for:
- API contract truth,
- governance blockers/reconcile/export readiness behavior,
- project scoping and current-project continuity,
- child-document and Blueprint boundary behavior,
- schema/ID/versioning enforcement.

Prefer minimal in-test data builders over broad demo fixtures.

### Semantic UI tests (frontend)
Use semantic UI tests for:
- user-visible behavior and guarded rendering,
- project-first routing and current-project visibility,
- mode guidance and behavior differences,
- anti-leakage constraints (no raw JSON object rendering).

Avoid pseudo-snapshot style tests that pin large copy blocks or page structure unless that structure is itself contract-critical.

### End-to-end style flow tests
Use flow tests sparingly for one clear continuity path that proves writer-facing progression across boundaries (launch -> governed progression -> handoff/readiness surfaces).

Flow tests should verify durable behavior, not every intermediate label.

## 2) Add vs extend decision rule

Add a new test file only when behavior ownership is genuinely different (different subsystem boundary or contract type).

Extend an existing file when:
- the behavior belongs to the same contract surface,
- adding a case improves coverage depth without duplicating assertions from another suite.

## 3) Duplicate coverage prevention

Before adding coverage, search for assertions on the same behavior across:
- project-first routing,
- mode defaults/transitions,
- governance/export blockers,
- child-document boundaries,
- workstation/planning/results continuity.

If the behavior is already covered in a canonical contract suite, add one focused missing edge case there instead of creating a parallel suite.

## 4) Fixture truth discipline

- Treat story/demo fixtures as scenario content only, not canonical contract truth.
- Use purpose-built minimal fixtures for contracts/invariants.
- Keep fixture semantics aligned with current product truth (project-first entry, mode defaults, governance gates).

## 5) Anti-brittleness rules

- Prefer role/semantic assertions over long exact-copy assertions.
- Assert stable affordances (`data-testid`, links, contract keys) only when they represent intentional product contracts.
- Do not assert obsolete historical framing (legacy "Round" labels) when canonical suites already own current truth.

## 6) Core truth checklist for test changes

Any cleanup or additions must preserve visible coverage for:
- project-first navigation and identity,
- no hidden fallback project in normal flows,
- current-project visibility and reentry,
- mode default/persistence/transitions/differences,
- governance blocker and export readiness truth,
- child-document / Blueprint boundary truth,
- schema and ID/versioning truth,
- workstation/planning/results continuity,
- no raw JSON leakage in normal UI,
- Binder behavior where applicable.

## 7) Validation honesty

Always report exactly what you ran, what passed, and what was not run.
Never claim full-suite validation from subset runs.
