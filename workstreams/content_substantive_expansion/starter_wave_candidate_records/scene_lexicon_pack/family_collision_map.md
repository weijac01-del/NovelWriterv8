# Family Collision Map — Final Staged Rewrite

## Status

Final staged rewrite complete. The list below shows the highest remaining same-family overlap candidates after rewrite and how they were reviewed.

## Top same-family hotspots

- `SLX-LUXS-FORCED-CONFESSION-V1` vs `SLX-LUXS-STATUS-NEGOTIATION-V1` in `luxury_status_space` — similarity `0.667`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-LUXS-AFTERSHOCK-TRIAGE-V1` vs `SLX-LUXS-STATUS-NEGOTIATION-V1` in `luxury_status_space` — similarity `0.663`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-DOMP-AFTERSHOCK-TRIAGE-V1` vs `SLX-DOMP-STATUS-NEGOTIATION-V1` in `domestic_private` — similarity `0.662`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-URBN-AFTERSHOCK-TRIAGE-V1` vs `SLX-URBN-STATUS-NEGOTIATION-V1` in `public_urban` — similarity `0.662`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-DOMP-FORCED-CONFESSION-V1` vs `SLX-DOMP-STATUS-NEGOTIATION-V1` in `domestic_private` — similarity `0.66`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-DECA-AFTERSHOCK-TRIAGE-V1` vs `SLX-DECA-STATUS-NEGOTIATION-V1` in `decayed_neglected_interior` — similarity `0.66`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-INDH-AFTERSHOCK-TRIAGE-V1` vs `SLX-INDH-STATUS-NEGOTIATION-V1` in `industrial_hazardous` — similarity `0.66`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-INST-AFTERSHOCK-TRIAGE-V1` vs `SLX-INST-STATUS-NEGOTIATION-V1` in `institutional_corridor` — similarity `0.659`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-URBN-FORCED-CONFESSION-V1` vs `SLX-URBN-STATUS-NEGOTIATION-V1` in `public_urban` — similarity `0.658`. Review answer: causality stays subtype-specific and is not portable with minimal edits.
- `SLX-CERM-AFTERSHOCK-TRIAGE-V1` vs `SLX-CERM-STATUS-NEGOTIATION-V1` in `ceremonial_formal` — similarity `0.658`. Review answer: causality stays subtype-specific and is not portable with minimal edits.

## Review standard used

1. Pair-specific causality explicit.
2. Portability fails under family-preserving subtype swaps.
3. Cliché / repair / downstream fields stay operationally distinct.
4. Dialogue / pacing remain subtype-specific inside the shared family clock.
