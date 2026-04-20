# Subtype Collision Map — Final Staged Rewrite

## Status

Final staged rewrite complete. The list below shows the highest remaining same-subtype overlap candidates after rewrite and how they were reviewed.

## Top same-subtype hotspots

- `SLX-CERM-PUBLIC-MASKING-V1` vs `SLX-INDH-PUBLIC-MASKING-V1` in `public_masking` — similarity `0.79`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-SURVEILLANCE-HANDOFF-V1` vs `SLX-TRNS-SURVEILLANCE-HANDOFF-V1` in `surveillance_handoff` — similarity `0.789`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-PUBLIC-MASKING-V1` vs `SLX-TRNS-PUBLIC-MASKING-V1` in `public_masking` — similarity `0.789`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-SURVEILLANCE-HANDOFF-V1` vs `SLX-DOMP-SURVEILLANCE-HANDOFF-V1` in `surveillance_handoff` — similarity `0.788`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-STATUS-NEGOTIATION-V1` vs `SLX-INDH-STATUS-NEGOTIATION-V1` in `status_negotiation` — similarity `0.781`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-FORCED-CONFESSION-V1` vs `SLX-URBN-FORCED-CONFESSION-V1` in `forced_confession` — similarity `0.781`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-BAD-NEWS-WAIT-V1` vs `SLX-TRNS-BAD-NEWS-WAIT-V1` in `bad_news_wait` — similarity `0.78`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-STATUS-NEGOTIATION-V1` vs `SLX-LUXS-STATUS-NEGOTIATION-V1` in `status_negotiation` — similarity `0.78`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-URGENT-INSTRUCTION-V1` vs `SLX-TRNS-URGENT-INSTRUCTION-V1` in `urgent_instruction` — similarity `0.778`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.
- `SLX-CERM-FALSE-REASSURANCE-V1` vs `SLX-URBN-FALSE-REASSURANCE-V1` in `false_reassurance` — similarity `0.777`. Review answer: family mechanics, sensory logic, and downstream debt stay pair-specific.

## Review standard used

1. Pair-specific causality explicit.
2. Portability fails under subtype-preserving family swaps.
3. Cliché / repair / downstream fields stay operationally distinct.
4. Dialogue / pacing remain family-specific inside the shared subtype burden.
