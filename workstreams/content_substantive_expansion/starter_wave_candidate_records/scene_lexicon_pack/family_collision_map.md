# Family Collision Map — Scene Readiness Rerun

Run timestamp (UTC): `2026-04-21T05:20:24+00:00`.

This map reports **same-family cross-subtype** shell-reuse risk from staged source records.

- Pairs scanned: **450**
- Flagged pairs: **0** (threshold: seq >= 0.88 or jaccard >= 0.82)

## Top collision-risk pairs (by sequence ratio/jaccard)
- `SLX-DOMP-EVIDENCE-SEARCH-V1` ↔ `SLX-DOMP-STATUS-NEGOTIATION-V1` — seq=0.8263, jaccard=0.7989, flagged=false
- `SLX-INST-FALSE-REASSURANCE-V1` ↔ `SLX-INST-URGENT-INSTRUCTION-V1` — seq=0.7545, jaccard=0.7812, flagged=false
- `SLX-INDH-BAD-NEWS-WAIT-V1` ↔ `SLX-INDH-FORCED-CONFESSION-V1` — seq=0.7511, jaccard=0.7500, flagged=false
- `SLX-SUBE-FALSE-REASSURANCE-V1` ↔ `SLX-SUBE-URGENT-INSTRUCTION-V1` — seq=0.7494, jaccard=0.7637, flagged=false
- `SLX-WILD-FALSE-REASSURANCE-V1` ↔ `SLX-WILD-URGENT-INSTRUCTION-V1` — seq=0.7468, jaccard=0.8118, flagged=false
- `SLX-DECA-EVIDENCE-SEARCH-V1` ↔ `SLX-DECA-PUBLIC-MASKING-V1` — seq=0.7371, jaccard=0.7574, flagged=false
- `SLX-LUXS-FALSE-REASSURANCE-V1` ↔ `SLX-LUXS-URGENT-INSTRUCTION-V1` — seq=0.7318, jaccard=0.7607, flagged=false
- `SLX-SUBE-BAD-NEWS-WAIT-V1` ↔ `SLX-SUBE-FORCED-CONFESSION-V1` — seq=0.7281, jaccard=0.7818, flagged=false
- `SLX-URBN-BAD-NEWS-WAIT-V1` ↔ `SLX-URBN-FORCED-CONFESSION-V1` — seq=0.7268, jaccard=0.7445, flagged=false
- `SLX-DECA-FALSE-REASSURANCE-V1` ↔ `SLX-DECA-URGENT-INSTRUCTION-V1` — seq=0.7244, jaccard=0.7534, flagged=false
- `SLX-URBN-EVIDENCE-SEARCH-V1` ↔ `SLX-URBN-STATUS-NEGOTIATION-V1` — seq=0.7212, jaccard=0.7797, flagged=false
- `SLX-DOMP-EVIDENCE-SEARCH-V1` ↔ `SLX-DOMP-PUBLIC-MASKING-V1` — seq=0.7114, jaccard=0.7513, flagged=false

## Readiness implication

No same-family cross-subtype pairs crossed the pack-local shell-reuse threshold in this rerun.
No scaffold/provenance repetition blocker crossed configured thresholds.

## Locked posture + handoff

- Pack-local readiness posture: **locked for later central integration pass**.
- Integration/promotion readiness: **not yet** (deferred by scope).
- Remaining unresolved items: manual editorial distinctiveness audit; shared integration wiring + shared validator/test wiring + promoted-runtime refresh in the central pass.
- Scene-local rewrite remaining: **none**.
