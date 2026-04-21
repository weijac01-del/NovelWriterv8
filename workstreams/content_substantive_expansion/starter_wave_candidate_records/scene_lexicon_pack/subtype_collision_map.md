# Subtype Collision Map — Post-Merge Cleanup Corrective Pass

Manual review still required, but the previously unresolved **same-subtype cross-family hotspots** were rewritten in staged source records during this pass.

## Previously unresolved same-subtype hotspot set (now rewritten in staged source)

- `SLX-WILD-PREVIOLENCE-HUSH-V1` vs `SLX-DOMP-PREVIOLENCE-HUSH-V1` (`previolence_hush`) now diverges on first move and leverage:
  - wilderness = silent relocation/terrain-read survival move,
  - domestic = interior threshold control and witness separation.
- `SLX-WILD-AFTERSHOCK-TRIAGE-V1` vs `SLX-DOMP-AFTERSHOCK-TRIAGE-V1` (`aftershock_triage`) now diverges on triage debt model:
  - wilderness = extraction-order/supply depletion ledger,
  - domestic = caregiver-role redistribution and household-function debt.
- `SLX-WILD-BAD-NEWS-WAIT-V1` vs `SLX-DOMP-BAD-NEWS-WAIT-V1` (`bad_news_wait`) now diverges on delay mechanics:
  - wilderness = route/time-window commitment under uncertainty,
  - domestic = managed disclosure sequencing and consent fallout.
- `SLX-WILD-FORCED-CONFESSION-V1` vs `SLX-DOMP-FORCED-CONFESSION-V1` (`forced_confession`) now diverges on confession purpose:
  - wilderness = survival risk recalibration,
  - domestic = cohabitation boundary restoration.
- `SLX-SUBE-STATUS-NEGOTIATION-V1` vs `SLX-TRNS-STATUS-NEGOTIATION-V1` (`status_negotiation`) now diverges on leverage model:
  - subterranean = route authority/light custody,
  - transit = threshold timing and departure control.
- `SLX-SUBE-EVIDENCE-SEARCH-V1` vs `SLX-TRNS-EVIDENCE-SEARCH-V1` (`evidence_search`) now diverges on extraction model:
  - subterranean = contamination + orientation map custody,
  - transit = rolling witness/data retention windows.

## Preserved prior gain

- `SLX-CERM-FALSE-REASSURANCE-V1` vs `SLX-TRNS-FALSE-REASSURANCE-V1`
- `SLX-CERM-PUBLIC-MASKING-V1` vs `SLX-TRNS-PUBLIC-MASKING-V1`
- `SLX-CERM-SURVEILLANCE-HANDOFF-V1` vs `SLX-TRNS-SURVEILLANCE-HANDOFF-V1`
- `SLX-CERM-BAD-NEWS-WAIT-V1` vs `SLX-TRNS-BAD-NEWS-WAIT-V1`
- `SLX-CERM-URGENT-INSTRUCTION-V1` vs `SLX-TRNS-URGENT-INSTRUCTION-V1`

These remain preserved from PR #9 cleanup and were not rewritten back into shared shells.
