# Subtype Collision Map — Scene Readiness Rerun

Run timestamp (UTC): `2026-04-21T05:20:24+00:00`.

This map reports **same-subtype cross-family** shell-reuse risk from staged source records.

- Pairs scanned: **450**
- Flagged pairs: **0** (threshold: seq >= 0.88 or jaccard >= 0.82)

## Top collision-risk pairs (by sequence ratio/jaccard)
- `SLX-INDH-AFTERSHOCK-TRIAGE-V1` ↔ `SLX-SUBE-AFTERSHOCK-TRIAGE-V1` — seq=0.6631, jaccard=0.6515, flagged=false
- `SLX-SUBE-AFTERSHOCK-TRIAGE-V1` ↔ `SLX-TRNS-AFTERSHOCK-TRIAGE-V1` — seq=0.6574, jaccard=0.6974, flagged=false
- `SLX-INDH-PREVIOLENCE-HUSH-V1` ↔ `SLX-TRNS-PREVIOLENCE-HUSH-V1` — seq=0.6483, jaccard=0.6755, flagged=false
- `SLX-INDH-PUBLIC-MASKING-V1` ↔ `SLX-SUBE-PUBLIC-MASKING-V1` — seq=0.6450, jaccard=0.6933, flagged=false
- `SLX-INDH-AFTERSHOCK-TRIAGE-V1` ↔ `SLX-TRNS-AFTERSHOCK-TRIAGE-V1` — seq=0.6415, jaccard=0.6549, flagged=false
- `SLX-DOMP-SURVEILLANCE-HANDOFF-V1` ↔ `SLX-WILD-SURVEILLANCE-HANDOFF-V1` — seq=0.6411, jaccard=0.7074, flagged=false
- `SLX-INDH-PREVIOLENCE-HUSH-V1` ↔ `SLX-SUBE-PREVIOLENCE-HUSH-V1` — seq=0.6403, jaccard=0.6537, flagged=false
- `SLX-INDH-BAD-NEWS-WAIT-V1` ↔ `SLX-SUBE-BAD-NEWS-WAIT-V1` — seq=0.6399, jaccard=0.6777, flagged=false
- `SLX-INDH-URGENT-INSTRUCTION-V1` ↔ `SLX-SUBE-URGENT-INSTRUCTION-V1` — seq=0.6396, jaccard=0.7039, flagged=false
- `SLX-DOMP-PUBLIC-MASKING-V1` ↔ `SLX-WILD-PUBLIC-MASKING-V1` — seq=0.6377, jaccard=0.7180, flagged=false
- `SLX-INDH-FALSE-REASSURANCE-V1` ↔ `SLX-SUBE-FALSE-REASSURANCE-V1` — seq=0.6311, jaccard=0.6817, flagged=false
- `SLX-URBN-PUBLIC-MASKING-V1` ↔ `SLX-SUBE-PUBLIC-MASKING-V1` — seq=0.6297, jaccard=0.6607, flagged=false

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
No scaffold/provenance repetition blocker crossed configured thresholds.

## Locked posture + handoff

- Pack-local readiness posture: **locked for later central integration pass**.
- Integration/promotion readiness: **not yet** (deferred by scope).
- Remaining unresolved items: manual editorial distinctiveness audit; shared integration wiring + shared validator/test wiring + promoted-runtime refresh in the central pass.
- Scene-local rewrite remaining: **none**.
