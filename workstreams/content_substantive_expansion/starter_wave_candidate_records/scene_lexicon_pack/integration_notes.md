# Integration Notes — Post-Merge Cleanup After PR #7

## Status

**Staged cleanup applied. Integration and promotion readiness remain withheld.**

## What this cleanup changed

1. Re-audited all 100 staged records for deep field choreography reuse (not noun-only overlap).
2. Reworked the required merged hotspots directly, including:
   - `SLX-CERM-FALSE-REASSURANCE-V1` vs `SLX-TRNS-FALSE-REASSURANCE-V1`
   - `public_masking`, `surveillance_handoff`, `bad_news_wait`, `urgent_instruction` ceremonial/transit pairs
   - strongest same-family merged pair `SLX-CERM-AFTERSHOCK-TRIAGE-V1` vs `SLX-CERM-FORCED-CONFESSION-V1`
3. Updated staging audit/collision/regression artifacts to reflect the post-merge state truthfully.

## What remains out of scope

- No runtime promotion or live integration actions.
- No changes under `src/novelwriter/library_content/`.
- No test-suite or validator implementation changes.

## Remaining blockers

- High-similarity same-subtype lanes still exist (notably wilderness/domestic pairs).
- High-similarity same-family status/evidence shells still exist across several families.
- Additional staged rewrites are still required before integration readiness can be reconsidered.
