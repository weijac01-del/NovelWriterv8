# Integration Notes — Eighth Corrective Pass

## Status

**Staging-only.** Not promotion-ready. Not integration-ready.

## What the seventh-pass reinspection found

The seventh corrective pass correctly removed dialogue/pacing formula families and extended skeleton tracking to 19 fields. However, it left a second layer of reuse undetected:

**Sentence-level macro reuse in 8 editorial/downstream/cliche fields.** Each of these fields had exactly 2 sentences. The first sentence was usually unique or nearly unique, but the second sentence was drawn from a shared pool of 10 closers per field. With 10 closers distributed across 100 records, each closer appeared in exactly 10 records.

- Total distinct repeated sentences: 190 (90 in downstream/repair fields + 100 in cliche fields)
- Peak reuse per sentence: 10 records
- Affected fields: `downstream_uses[0-2].guidance`, `repair_implication.downstream_use`, `repair_implication.repair_guidance`, `cliche_or_taboo_signals[0-2]`

Examples of the recurring macros:
- "That keeps scene generation from defaulting to subtype-only muscle memory." (10 records)
- "A vague emotional note is not enough for later contradiction checks." (10 records)
- "These notes should make later scenes answerable to the consequences they inherited." (10 records)
- "Any vivid detail floating free of decision or aftermath should attract editorial attention immediately." (10 records)

The seventh-pass audit did not check for this because it only tracked full-field skeleton signatures, not individual sentence reuse.

## What this corrective pass changed

1. Reauthored both S1 and S2 of all 8 affected fields across all 100 staged records. Each sentence is now parameterized with both a family-specific constraint phrase and a subtype-specific process phrase from vocabularies of 10 phrases per dimension:
   - 10 families × 10 subtypes = 100 unique (family-constraint, subtype-process) pairs
   - Both S1 and S2 incorporate both dimensions, producing 200 unique sentences per field
   - Zero cross-record sentence reuse verified
2. Added sentence-level macro detection to the audit:
   - Splits each field into individual sentences
   - Flags any sentence >30 characters appearing in 2+ records
   - Tracks 8 editorial/downstream/cliche fields
3. Updated acceptance rules to require 0 sentence-level macro reuse (rule 9).
4. Updated manifest, collision maps, validator design, and regression cases.

## Revised staged-audit outcome

- Legacy triad hits: 0 / 0 / 0
- Dialogue formula hits: 0
- Pacing formula hits: 0
- Revised global five-word starter peak (previously-tracked fields): 10
- Revised dialogue/pacing five-word starter peak: 2
- Revised global normalized skeleton peak (previously-tracked fields): 3
- Revised dialogue_effect normalized skeleton peak: 1
- Revised pacing_effect normalized skeleton peak: 1
- Revised dialogue_effect final-sentence peak: 1
- Revised pacing_effect final-sentence peak: 1
- Revised same-family shared-skeleton maximum (19 fields): 0
- Revised same-subtype shared-skeleton maximum (19 fields): 0
- Revised repair/downstream skeleton peak: 2
- Sentence-level macro reuse (8 fields): 0 repeated sentences
- Max sentence reuse: 1x

## What this pass still does **not** claim

- No claim that the pack is live, promoted, or runtime-validated
- No claim that prose quality has been independently editorially approved
- No claim that linked constructs or support-strength values were re-audited outside this staging pass
- No claim that all structural reuse has been eliminated; the claim is bounded: the audit now covers 19 body fields for skeleton reuse and 8 fields for sentence-level macro reuse, and finds zero same-family/same-subtype collisions, zero formula families, zero recurring closers, and zero sentence-level macros across those fields
- The repair/downstream skeleton peak is 2 (not 1), because the parameterized template structure produces a small number of skeleton collisions; this is within acceptable range given 100/100 full-field uniqueness and 0 sentence-level reuse

## Blockers before any future integration work

- Human editorial sample review
- Validator implementation outside this staging artifact set if runtime gating is desired
- Runtime usefulness review against actual prompt/diagnostic consumers
- Linked-construct resolution checks in the live library lanes
