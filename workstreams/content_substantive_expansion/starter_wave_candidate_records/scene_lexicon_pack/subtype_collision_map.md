# Subtype Collision Map — Post-Merge Cleanup After PR #7

Manual review remains required. These are the strongest same-subtype hotspots after this cleanup re-audit.

- `SLX-WILD-PREVIOLENCE-HUSH-V1` vs `SLX-DOMP-PREVIOLENCE-HUSH-V1` (`previolence_hush`) — similarity `0.749`.
- `SLX-WILD-AFTERSHOCK-TRIAGE-V1` vs `SLX-DOMP-AFTERSHOCK-TRIAGE-V1` (`aftershock_triage`) — similarity `0.739`.
- `SLX-WILD-BAD-NEWS-WAIT-V1` vs `SLX-DOMP-BAD-NEWS-WAIT-V1` (`bad_news_wait`) — similarity `0.737`.
- `SLX-WILD-FORCED-CONFESSION-V1` vs `SLX-DOMP-FORCED-CONFESSION-V1` (`forced_confession`) — similarity `0.729`.
- `SLX-SUBE-STATUS-NEGOTIATION-V1` vs `SLX-TRNS-STATUS-NEGOTIATION-V1` (`status_negotiation`) — similarity `0.727`.
- `SLX-SUBE-EVIDENCE-SEARCH-V1` vs `SLX-TRNS-EVIDENCE-SEARCH-V1` (`evidence_search`) — similarity `0.726`.

Resolved merged same-subtype hotspots in this pass:

- `SLX-CERM-FALSE-REASSURANCE-V1` vs `SLX-TRNS-FALSE-REASSURANCE-V1` dropped to `0.250`.
- `SLX-CERM-PUBLIC-MASKING-V1` vs `SLX-TRNS-PUBLIC-MASKING-V1` dropped to `0.369`.
- `SLX-CERM-SURVEILLANCE-HANDOFF-V1` vs `SLX-TRNS-SURVEILLANCE-HANDOFF-V1` dropped to `0.379`.
- `SLX-CERM-BAD-NEWS-WAIT-V1` vs `SLX-TRNS-BAD-NEWS-WAIT-V1` dropped to `0.397`.
- `SLX-CERM-URGENT-INSTRUCTION-V1` vs `SLX-TRNS-URGENT-INSTRUCTION-V1` dropped to `0.382`.
