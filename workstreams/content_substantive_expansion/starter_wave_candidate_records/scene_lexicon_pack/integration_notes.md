# Integration Notes — Fifth Corrective Pass

## Status

**Staging-only.** Not integration-ready. Not promotion-ready.

## What This Pass Changed

1. **Eliminated combinatoric grammar**: The pack no longer uses rotating operator families (`note on`, `warning for`, `pressure on`, `angle on`, `test for`) as field-opening labels.

2. **Eliminated generic closers**: Recurring editorial slogans ("That is the logic this record is trying to preserve", "a good fix writes", etc.) have been removed entirely.

3. **Eliminated stitched-field recipes**: Fields no longer follow a predictable structure of (affordance sentence + continuity-risk sentence + generic closer).

4. **Broke same-subtype cross-family templates**: Records sharing a subtype across families now use genuinely different sentence architectures, not slot-substituted shells.

5. **Broke same-family cross-subtype templates**: Records within a family now use genuinely different approaches, not family-first chassis with subtype variables swapped.

6. **Structural distribution guarantee**: A coprime index distribution ensures no same-subtype and no same-family pair can share the same structural slot.

## What Still Requires Human Review Before Integration

1. **Editorial quality**: Structural diversity is achieved but prose quality, naturalness, and editorial utility have not been independently assessed.

2. **Content accuracy**: The specific claims each record makes about what its family-subtype combination demands have not been verified against external editorial expertise.

3. **Runtime fitness**: Whether the text in each field actually serves its downstream purpose (prompt shaping, continuity tracking, revision targeting) has not been tested in a live pipeline.

4. **Linked construct validity**: The linked_constructs references point to records that may not yet exist in the runtime library.

5. **Provenance trail**: All records carry provenance pointing to the corrective staging pass; promotion would require updating provenance to reflect integration review.

## Integration Blockers

- No integration should occur without human editorial review
- No promotion should occur without runtime validation against the prompt engine
- No live deployment should occur without linked_construct resolution
- The validator specified in `validator_design.md` should be implemented and run as a pre-integration gate

## Path Forward

1. Human reviewer reads a representative sample (minimum: the 3 named exemplar files plus 5 random selections)
2. Validator is implemented and run against the full pack
3. Any editorial quality issues found are addressed
4. Promotion manifest is updated with review evidence
5. Records are promoted to live library paths
