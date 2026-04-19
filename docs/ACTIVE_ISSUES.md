# ACTIVE_ISSUES

This file is the authoritative open issue ledger for NovelWriter.

| Open issue | Status | Severity | Affected area / concept | Next action | Verification path |
|---|---|---|---|---|---|
| Deferred workflow modes (Heavy Outliner, Discovery, Series) are canon-defined but not operational. | Open | Medium | Workflow mode rollout (backend + frontend) | Keep user/contributor docs explicit that only Hybrid and Quick Draft are operational until rollout lands. | `docs/architecture/05_WORKFLOW_MODES_SPEC.md`; `src/novelwriter/mode_policy.py`; `tests/test_mode_policy.py` |
| Historical docs still contain stale terms (for example Planning Board / Workstation) that can confuse readers who skip authority ordering. | Open | Low | Historical documentation hygiene | Continue demotion labeling and historical index hygiene so stale terms are clearly non-authoritative. | `docs/audits/README.md`; `docs/architecture/README.md`; `README.md` |
| Canon Reset rollout deferred mechanics remain open: surgical Flow Through propagation, automated edit migration, partial-chapter composition, and cross-chapter coherence regeneration. Ledger population awaits first Codex audit under the revised two-layer model. | Open | Medium | Canon Reset rollout follow-through | Track deferred mechanics and schedule first post-reset ledger audit against Layer A and Layer B rules. | `docs/architecture/CANON_RESET_MEMO.md`; `docs/architecture/14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`; `docs/architecture/ledgers/` |
