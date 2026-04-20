# Family Collision Map — Seventh Corrective Pass

## Pre-corrective reinspection (PR #4 state)

The PR #4 staging pack fixed the action/interaction/continuity triad families but left `dialogue_effect` and `pacing_effect` untracked. The audit claimed same-family body collisions were zero, but this was only true for the 17 tracked fields—it missed the dialogue/pacing formula families.

- `dialogue_effect` formula family ("measuring words by weight") present in 5 records across 5 different families
- `pacing_effect` formula family ("Time dilates at decision points") present in the same 5 records
- `dialogue_effect` recurring final-sentence closers: peak of 6 records sharing identical closers
- `pacing_effect` recurring final-sentence closers: peak of 6 records sharing identical closers
- Same-family shared skeleton fields across the 17 previously-tracked fields: 0

## Revised staging result (19 tracked fields including dialogue_effect and pacing_effect)

- Strongest same-family pair after rewrite: none
- Maximum shared normalized body-field skeletons across any same-family pair: 0 (across all 19 tracked fields)

The revised pack achieves 100/100 unique dialogue_effect skeletons and 100/100 unique pacing_effect skeletons, with zero same-family or same-subtype collisions in either field.

## Named same-family exemplar

`SLX-DOMP-URGENT-INSTRUCTION-V1` vs `SLX-DOMP-PUBLIC-MASKING-V1`

- PR #4 shared skeleton fields (17 tracked): none
- Revised shared skeleton fields (19 tracked): none

## Named cross-family exemplar (dialogue/pacing formula pair)

`SLX-DOMP-PUBLIC-MASKING-V1` vs `SLX-CERM-FORCED-CONFESSION-V1`

- PR #4 shared: dialogue_effect formula family, pacing_effect formula family
- Revised shared skeleton fields: none

## What changed

- Removed the slot-substituted dialogue formula family that reused "measuring words by weight" across 5 families.
- Removed the slot-substituted pacing formula family that reused "Time dilates at decision points" across 5 families.
- Eliminated recurring final-sentence closers in both fields (reduced from peak-6 reuse to peak-1).
- Extended the collision check to cover all 19 tracked fields so dialogue/pacing reuse cannot hide outside the audit's scope.
