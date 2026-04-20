# Family Collision Map — Eighth Corrective Pass

## Pre-corrective reinspection (seventh pass state)

The seventh pass fixed dialogue/pacing formula families and extended skeleton tracking to 19 fields, but left sentence-level macro reuse undetected. Each 2-sentence editorial/downstream/cliche field drew its second sentence from a pool of 10 shared closers, producing within-family sentence sharing.

- Same-family skeleton collisions (19 tracked fields): 0
- Same-family sentence-level macro sharing: present (10 closers per field × 8 fields = 80 macros, each reused by 10 records including within-family pairs)
- Example shared sentence: "These notes should make later scenes answerable to the consequences they inherited." (appeared in 10 records across multiple families)

## Revised staging result (19 skeleton-tracked fields + 8 sentence-tracked fields)

- Strongest same-family pair after rewrite: none
- Maximum shared normalized body-field skeletons across any same-family pair: 0 (across all 19 tracked fields)
- Sentence-level macro reuse across same-family pairs: 0 (across all 8 sentence-tracked fields)

The revised pack achieves 100/100 unique full-field values and 200/200 unique individual sentences per editorial/downstream/cliche field, with zero same-family collisions at both skeleton and sentence levels.

## Named same-family exemplar

`SLX-DOMP-URGENT-INSTRUCTION-V1` vs `SLX-DOMP-PUBLIC-MASKING-V1`

- Seventh pass shared skeleton fields: none
- Seventh pass shared sentences: present (pool-of-10 closers)
- Revised shared skeleton fields: none
- Revised shared sentences: none

## Named cross-family exemplar

`SLX-DOMP-PUBLIC-MASKING-V1` vs `SLX-CERM-FORCED-CONFESSION-V1`

- Seventh pass shared skeleton fields: none
- Seventh pass shared sentences: present (pool-of-10 closers)
- Revised shared skeleton fields: none
- Revised shared sentences: none

## What changed

- Eliminated sentence-level macro reuse by parameterizing both S1 and S2 with family-specific constraint phrases × subtype-specific process phrases.
- Each sentence now contains both a family-constraint element and a subtype-process element, making it structurally impossible for two different records to produce the same sentence.
- Added sentence-level reuse detection to the audit so this class of defect cannot recur undetected.
