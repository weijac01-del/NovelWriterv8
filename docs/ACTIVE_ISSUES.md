# ACTIVE_ISSUES

This file is the authoritative open issue ledger for NovelWriter.

Use it for issues that are still open now. Do not use it for canon, implementation summaries, or historical postmortems.

| Open issue | Status | Severity | Affected area / concept | Next action | Verification path |
|---|---|---|---|---|---|
| Deferred workflow modes are still not operational. | Open | Medium | Workflow mode rollout, backend mode policy, frontend mode presentation | Keep all contributor-facing docs and UI explicit that only `hybrid` and `quick_draft` are operational until deeper rollout work lands. | `docs/architecture/05_WORKFLOW_MODES_SPEC.md`; `src/novelwriter/mode_policy.py`; `tests/test_mode_policy.py` |
| Child-document read paths still create project directories on GET-only flows even though they avoid materializing the JSON store file. | Open | Medium | Child-document state purity and anti-fake-state behavior | Move directory creation behind explicit write paths so read-only access stays side-effect free. | `tests/test_truth_guardrails_backend.py` |
| Library and support-content references still mention `Project Overview.md` as an upstream concept even though that repo doc does not exist. | Open | Low | `libraries/` support content and source-intelligence reference material | Inventory remaining references and decide whether they should point to a future canonical project brief doc, be rewritten against live repo truth, or be marked as historical/internal content. | `git grep -n "Project Overview.md" libraries/ workstreams/source_intelligence_retrieval/reference` |
