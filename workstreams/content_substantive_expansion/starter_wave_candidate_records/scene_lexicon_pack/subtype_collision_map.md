# Subtype Collision Map — Eighth Corrective Pass

## Pre-corrective reinspection (seventh pass state)

The seventh pass fixed dialogue/pacing formula families and extended skeleton tracking to 19 fields, but left sentence-level macro reuse undetected. Same-subtype pairs shared pool-of-10 closer sentences across all 8 editorial/downstream/cliche fields.

- Same-subtype skeleton collisions (19 tracked fields): 0
- Same-subtype sentence-level macro sharing: present (each closer appeared in 10 records, so every same-subtype pair from different families shared closers)
- Example: `SLX-DOMP-URGENT-INSTRUCTION-V1` and `SLX-URBN-URGENT-INSTRUCTION-V1` shared multiple second-sentence closers

## Revised staging result (19 skeleton-tracked fields + 8 sentence-tracked fields)

- Strongest same-subtype pair after rewrite: none
- Maximum shared normalized body-field skeletons across any same-subtype pair: 0 (across all 19 tracked fields)
- Sentence-level macro reuse across same-subtype pairs: 0 (across all 8 sentence-tracked fields)

The revised pack achieves unique sentences for all 100 records across all 8 sentence-tracked fields, with zero same-subtype collisions at both skeleton and sentence levels.

## Named cross-family exemplar

`SLX-DOMP-URGENT-INSTRUCTION-V1` vs `SLX-URBN-URGENT-INSTRUCTION-V1`

- Seventh pass shared skeleton fields: none
- Seventh pass shared sentences: present (pool-of-10 closers)
- Revised shared skeleton fields: none
- Revised shared sentences: none

## What changed

- Eliminated sentence-level macro reuse by parameterizing both S1 and S2 with family-specific constraint phrases × subtype-specific process phrases.
- Same-subtype pairs from different families now use different family-constraint vocabulary in every sentence, making sharing structurally impossible.
- Added sentence-level reuse detection to the subtype collision check.
