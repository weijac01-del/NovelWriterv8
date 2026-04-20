# Subtype Collision Map — Seventh Corrective Pass

## Pre-corrective reinspection (PR #4 state)

The PR #4 staging pack fixed the action/interaction/continuity triad families but left `dialogue_effect` and `pacing_effect` untracked. Five records sharing the same subtype with different families all carried identical dialogue/pacing formula programs.

- `dialogue_effect` formula family present in 5 records, each from a different family
- `pacing_effect` formula family present in the same 5 records
- Recurring dialogue final-sentence closers: peak of 6 records reusing the same closer
- Recurring pacing final-sentence closers: peak of 6 records reusing the same closer
- Same-subtype shared skeleton fields across the 17 previously-tracked fields: 0

## Revised staging result (19 tracked fields including dialogue_effect and pacing_effect)

- Strongest same-subtype pair after rewrite: none
- Maximum shared normalized body-field skeletons across any same-subtype pair: 0 (across all 19 tracked fields)

The revised pack achieves unique dialogue_effect and pacing_effect skeletons for all 100 records, with zero same-subtype collisions.

## Named cross-family exemplar

`SLX-DOMP-URGENT-INSTRUCTION-V1` vs `SLX-URBN-URGENT-INSTRUCTION-V1`

- PR #4 shared skeleton fields (17 tracked): none
- Revised shared skeleton fields (19 tracked): none

## What changed

- Removed the slot-substituted dialogue/pacing formula families that appeared across different families sharing the same subtype.
- Eliminated recurring final-sentence closers that were reused across same-subtype pairs.
- Extended the subtype collision check from 17 to 19 tracked fields so dialogue_effect and pacing_effect scaffold reuse cannot pass through undetected.
