# Subtype Collision Map — Scene Readiness Rerun

Run timestamp (UTC): `2026-04-21T04:35:26+00:00`.

This map reports **same-subtype cross-family** shell-reuse risk from staged source records.

- Pairs scanned: **450**
- Flagged pairs: **0** (threshold: seq >= 0.88 or jaccard >= 0.82)

## Top collision-risk pairs (by sequence ratio/jaccard)
- `SLX-INDH-PREVIOLENCE-HUSH-V1` ↔ `SLX-TRNS-PREVIOLENCE-HUSH-V1` — seq=0.6492, jaccard=0.6427, flagged=false
- `SLX-INDH-URGENT-INSTRUCTION-V1` ↔ `SLX-SUBE-URGENT-INSTRUCTION-V1` — seq=0.6441, jaccard=0.6793, flagged=false
- `SLX-INDH-PREVIOLENCE-HUSH-V1` ↔ `SLX-SUBE-PREVIOLENCE-HUSH-V1` — seq=0.6417, jaccard=0.6284, flagged=false
- `SLX-SUBE-AFTERSHOCK-TRIAGE-V1` ↔ `SLX-TRNS-AFTERSHOCK-TRIAGE-V1` — seq=0.6384, jaccard=0.6695, flagged=false
- `SLX-INDH-FALSE-REASSURANCE-V1` ↔ `SLX-SUBE-FALSE-REASSURANCE-V1` — seq=0.6359, jaccard=0.6571, flagged=false
- `SLX-SUBE-PREVIOLENCE-HUSH-V1` ↔ `SLX-TRNS-PREVIOLENCE-HUSH-V1` — seq=0.6336, jaccard=0.6619, flagged=false
- `SLX-SUBE-FORCED-CONFESSION-V1` ↔ `SLX-TRNS-FORCED-CONFESSION-V1` — seq=0.6332, jaccard=0.6648, flagged=false
- `SLX-INDH-BAD-NEWS-WAIT-V1` ↔ `SLX-SUBE-BAD-NEWS-WAIT-V1` — seq=0.6322, jaccard=0.6398, flagged=false
- `SLX-INDH-FORCED-CONFESSION-V1` ↔ `SLX-TRNS-FORCED-CONFESSION-V1` — seq=0.6305, jaccard=0.6446, flagged=false
- `SLX-INDH-PUBLIC-MASKING-V1` ↔ `SLX-SUBE-PUBLIC-MASKING-V1` — seq=0.6249, jaccard=0.6694, flagged=false
- `SLX-INDH-AFTERSHOCK-TRIAGE-V1` ↔ `SLX-TRNS-AFTERSHOCK-TRIAGE-V1` — seq=0.6238, jaccard=0.6216, flagged=false
- `SLX-INDH-FORCED-CONFESSION-V1` ↔ `SLX-SUBE-FORCED-CONFESSION-V1` — seq=0.6219, jaccard=0.6462, flagged=false

## Regression hotspot results
- `SLX-REG-001` `SLX-WILD-PREVIOLENCE-HUSH-V1` ↔ `SLX-DOMP-PREVIOLENCE-HUSH-V1` — seq=0.2396, jaccard=0.2426, flagged=false
- `SLX-REG-002` `SLX-WILD-AFTERSHOCK-TRIAGE-V1` ↔ `SLX-DOMP-AFTERSHOCK-TRIAGE-V1` — seq=0.2096, jaccard=0.1865, flagged=false
- `SLX-REG-003` `SLX-SUBE-EVIDENCE-SEARCH-V1` ↔ `SLX-TRNS-EVIDENCE-SEARCH-V1` — seq=0.1223, jaccard=0.1676, flagged=false
- `SLX-REG-004` `SLX-INDH-STATUS-NEGOTIATION-V1` ↔ `SLX-INDH-EVIDENCE-SEARCH-V1` — seq=0.2028, jaccard=0.2293, flagged=false
- `SLX-REG-005` `SLX-INST-STATUS-NEGOTIATION-V1` ↔ `SLX-INST-EVIDENCE-SEARCH-V1` — seq=0.1869, jaccard=0.1296, flagged=false
- `SLX-REG-006` `SLX-CERM-STATUS-NEGOTIATION-V1` ↔ `SLX-CERM-EVIDENCE-SEARCH-V1` — seq=0.1518, jaccard=0.2742, flagged=false
- `SLX-REG-007` `SLX-SUBE-STATUS-NEGOTIATION-V1` ↔ `SLX-TRNS-STATUS-NEGOTIATION-V1` — seq=0.5422, jaccard=0.4921, flagged=false
- `SLX-REG-008` `SLX-WILD-FORCED-CONFESSION-V1` ↔ `SLX-DOMP-FORCED-CONFESSION-V1` — seq=0.5359, jaccard=0.2333, flagged=false

## Readiness implication
No same-subtype cross-family pairs crossed the pack-local shell-reuse threshold in this rerun.
Scaffold/provenance blocker(s) are active in validator_run_summary/live_pack_audit.
