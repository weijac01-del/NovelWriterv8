# Family Collision Map — Post-Merge Cleanup After PR #7

Manual review remains required. These are the strongest same-family hotspots after this cleanup re-audit.

- `SLX-INDH-STATUS-NEGOTIATION-V1` vs `SLX-INDH-EVIDENCE-SEARCH-V1` (`industrial_hazardous`) — similarity `0.820`.
- `SLX-INST-STATUS-NEGOTIATION-V1` vs `SLX-INST-EVIDENCE-SEARCH-V1` (`institutional_corridor`) — similarity `0.820`.
- `SLX-TRNS-STATUS-NEGOTIATION-V1` vs `SLX-TRNS-EVIDENCE-SEARCH-V1` (`transport_transit`) — similarity `0.815`.
- `SLX-URBN-EVIDENCE-SEARCH-V1` vs `SLX-URBN-STATUS-NEGOTIATION-V1` (`public_urban`) — similarity `0.814`.
- `SLX-SUBE-EVIDENCE-SEARCH-V1` vs `SLX-SUBE-STATUS-NEGOTIATION-V1` (`subterranean_enclosed`) — similarity `0.814`.
- `SLX-CERM-EVIDENCE-SEARCH-V1` vs `SLX-CERM-STATUS-NEGOTIATION-V1` (`ceremonial_formal`) — similarity `0.813`.

Resolved merged same-family hotspot in this pass:

- `SLX-CERM-AFTERSHOCK-TRIAGE-V1` vs `SLX-CERM-FORCED-CONFESSION-V1` dropped to `0.391` after field-architecture rewrite.
