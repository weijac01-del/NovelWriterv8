# Family Collision Map — Scene Readiness Rerun

Run timestamp (UTC): `2026-04-21T04:35:26+00:00`.

This map reports **same-family cross-subtype** shell-reuse risk from staged source records.

- Pairs scanned: **450**
- Flagged pairs: **0** (threshold: seq >= 0.88 or jaccard >= 0.82)

## Top collision-risk pairs (by sequence ratio/jaccard)
- `SLX-DECA-EVIDENCE-SEARCH-V1` ↔ `SLX-DECA-STATUS-NEGOTIATION-V1` — seq=0.7746, jaccard=0.7633, flagged=false
- `SLX-INDH-BAD-NEWS-WAIT-V1` ↔ `SLX-INDH-FORCED-CONFESSION-V1` — seq=0.7506, jaccard=0.7350, flagged=false
- `SLX-INST-FALSE-REASSURANCE-V1` ↔ `SLX-INST-URGENT-INSTRUCTION-V1` — seq=0.7418, jaccard=0.7463, flagged=false
- `SLX-LUXS-EVIDENCE-SEARCH-V1` ↔ `SLX-LUXS-PUBLIC-MASKING-V1` — seq=0.7355, jaccard=0.7180, flagged=false
- `SLX-URBN-EVIDENCE-SEARCH-V1` ↔ `SLX-URBN-STATUS-NEGOTIATION-V1` — seq=0.7337, jaccard=0.7713, flagged=false
- `SLX-WILD-FALSE-REASSURANCE-V1` ↔ `SLX-WILD-URGENT-INSTRUCTION-V1` — seq=0.7251, jaccard=0.7656, flagged=false
- `SLX-DECA-BAD-NEWS-WAIT-V1` ↔ `SLX-DECA-FORCED-CONFESSION-V1` — seq=0.7242, jaccard=0.7212, flagged=false
- `SLX-URBN-BAD-NEWS-WAIT-V1` ↔ `SLX-URBN-FORCED-CONFESSION-V1` — seq=0.7238, jaccard=0.7076, flagged=false
- `SLX-SUBE-FALSE-REASSURANCE-V1` ↔ `SLX-SUBE-URGENT-INSTRUCTION-V1` — seq=0.7234, jaccard=0.7217, flagged=false
- `SLX-LUXS-BAD-NEWS-WAIT-V1` ↔ `SLX-LUXS-FORCED-CONFESSION-V1` — seq=0.7193, jaccard=0.6923, flagged=false
- `SLX-LUXS-EVIDENCE-SEARCH-V1` ↔ `SLX-LUXS-STATUS-NEGOTIATION-V1` — seq=0.7184, jaccard=0.7667, flagged=false
- `SLX-SUBE-BAD-NEWS-WAIT-V1` ↔ `SLX-SUBE-FORCED-CONFESSION-V1` — seq=0.7125, jaccard=0.7412, flagged=false

## Readiness implication
No same-family cross-subtype pairs crossed the pack-local shell-reuse threshold in this rerun.
Scaffold/provenance blocker(s) are active in validator_run_summary/live_pack_audit.
