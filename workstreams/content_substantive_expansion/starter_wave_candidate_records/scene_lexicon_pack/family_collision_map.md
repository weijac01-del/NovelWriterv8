# Family Collision Map — Post-Merge Cleanup Corrective Pass

Manual review still required, but the previously unresolved **same-family status_negotiation vs evidence_search hotspots** were rewritten in source records during this pass.

## Previously unresolved same-family hotspot set (now rewritten in staged source)

- `SLX-INDH-STATUS-NEGOTIATION-V1` vs `SLX-INDH-EVIDENCE-SEARCH-V1` (`industrial_hazardous`) — rewritten with split forced-change model:
  - status path now forces permit/liability ratification,
  - evidence path now forces machine-state forensic reconstruction.
- `SLX-INST-STATUS-NEGOTIATION-V1` vs `SLX-INST-EVIDENCE-SEARCH-V1` (`institutional_corridor`) — rewritten with split forced-change model:
  - status path now forces credential/priority reassignment,
  - evidence path now forces partitioned-record reconciliation.
- `SLX-TRNS-STATUS-NEGOTIATION-V1` vs `SLX-TRNS-EVIDENCE-SEARCH-V1` (`transport_transit`) — rewritten with split forced-change model:
  - status path now forces threshold/timetable authority commitments,
  - evidence path now forces moving-custody capture tradeoffs.
- `SLX-CERM-STATUS-NEGOTIATION-V1` vs `SLX-CERM-EVIDENCE-SEARCH-V1` (`ceremonial_formal`) — rewritten with split forced-change model:
  - status path now forces witnessed precedence reallocation,
  - evidence path now forces admissibility choreography under protocol sequence.

## Additional high-similarity watchlist (not promoted, still fail-open)

- `SLX-URBN-EVIDENCE-SEARCH-V1` vs `SLX-URBN-STATUS-NEGOTIATION-V1` (`public_urban`) — remains a watch candidate pending future pass.
- `SLX-SUBE-EVIDENCE-SEARCH-V1` vs `SLX-SUBE-STATUS-NEGOTIATION-V1` (`subterranean_enclosed`) — remains a watch candidate pending future pass.

## Preserved prior gain

- `SLX-CERM-AFTERSHOCK-TRIAGE-V1` vs `SLX-CERM-FORCED-CONFESSION-V1` remains in resolved state from PR #9 cleanup and was not regressed in this pass.
