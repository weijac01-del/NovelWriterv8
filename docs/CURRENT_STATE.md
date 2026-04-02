# CURRENT_STATE

This is the live source of truth for verified current repository status.

## Canon + source-of-truth layer
- The active documentation surface is:
  - `README.md`
  - `docs/architecture/`
  - `docs/CURRENT_STATE.md`
  - `docs/ACTIVE_ISSUES.md`
- Architecture canon docs are live under `docs/architecture/`.
- `docs/architecture/` controls product model, workflow meaning, and writer-facing terminology.

## Verified current implementation
- Writing Studio is the governed full-control surface in visible UI language, even though some internal route and API names still use `workstation`.
- Opening Writing Studio on `/workstation` without a deeper reentry target now lands on a unified overview hub that gathers Blueprint governance, Planning Board readiness, chapter progress, and export readiness in one place.
- Writing Studio still preserves direct reentry into document, planning, editorial, revision, and export contexts through binder selection and query-parameter handoff targets.
- The active bridge model remains transitional: upstream governed documents are reviewed in Writing Studio, then compiled into locked downstream snapshots for current planning, drafting, and export engines.

## Scope notes
- This file records verified current truth, not a full repo-wide feature audit.
- Historical materials outside the live docs surface remain background-only until explicitly revalidated.
- `revision_pass_brief` is currently canonicalized as a governed standalone document (schema-backed) and intentionally excluded from Blueprint child-document registries and child-document API extraction/roundtrip flows.

