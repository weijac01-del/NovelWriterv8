# Integration Notes — Post-Merge Hard Corrective Pass

## Status

**Staged hotspot rewrites completed for all pairs listed as unresolved blockers in the prior manifest. Integration and promotion readiness remain withheld (fail-open).**

## What this pass changed

1. Completed source-level rewrites for all unresolved same-subtype hotspot pairs:
   - wilderness/domestic: `previolence_hush`, `aftershock_triage`, `bad_news_wait`, `forced_confession`
   - subterranean/transport: `status_negotiation`, `evidence_search`
2. Completed source-level rewrites for all unresolved same-family hotspot pairs:
   - `industrial_hazardous`: `status_negotiation` vs `evidence_search`
   - `institutional_corridor`: `status_negotiation` vs `evidence_search`
   - `transport_transit`: `status_negotiation` vs `evidence_search`
   - `ceremonial_formal`: `status_negotiation` vs `evidence_search`
3. Updated staged support artifacts (`implementation_manifest.json`, `live_pack_audit.json`, collision maps, and regression cases) so unresolved-blocker language matches the rewritten staged source.

## Preserved prior gains from PR #9

The previously improved pairs remained untouched in their corrected posture:

- `SLX-CERM-FALSE-REASSURANCE-V1` vs `SLX-TRNS-FALSE-REASSURANCE-V1`
- `SLX-CERM-PUBLIC-MASKING-V1` vs `SLX-TRNS-PUBLIC-MASKING-V1`
- `SLX-CERM-SURVEILLANCE-HANDOFF-V1` vs `SLX-TRNS-SURVEILLANCE-HANDOFF-V1`
- `SLX-CERM-BAD-NEWS-WAIT-V1` vs `SLX-TRNS-BAD-NEWS-WAIT-V1`
- `SLX-CERM-URGENT-INSTRUCTION-V1` vs `SLX-TRNS-URGENT-INSTRUCTION-V1`
- `SLX-CERM-AFTERSHOCK-TRIAGE-V1` vs `SLX-CERM-FORCED-CONFESSION-V1`

## What remains intentionally withheld

- No runtime promotion or live integration actions.
- No changes under `src/novelwriter/library_content/`.
- No changes under `tests/`.
- No readiness claim upgrade until independent validator rerun + manual review confirms post-rewrite collision posture.

## Remaining items before implementation-ready

- [ ] Independent validator rerun to confirm collision deltas.
- [ ] Manual audit of all 100 staged records for final quality sign-off.
- [ ] Integration verification in development environment.
