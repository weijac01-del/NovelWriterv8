# Validator Design — Sixth Corrective Pass

## Purpose

The staging audit now targets the actual remaining defect on merged main: body-field chassis reuse after noun substitution.

## Tracked fields

- `action_affordances`
- `interaction_affordances`
- `continuity_risks`
- `cliche_or_taboo_signals`
- `repair_implication.downstream_use`
- `repair_implication.repair_guidance`
- `downstream_uses[].guidance`

## Detection layers

### 1. Legacy triad-family scan
Flag any record that still starts the legacy body programs:
- `Accomplish … / Adapt operations when … / Maintain coherence while …`
- `Navigate authority when … / Manage competing priorities … / Sustain trust when …`
- `Track what characters learn … / Record which relationships shifted … / Preserve the consequences …`

### 2. Five-word starter peaks (secondary signal)
Measure repeated first-five-word peaks per tracked field, but do not treat unique openers as proof of substance. This pass reduced the global peak from 100 on merged main to 10 in the revised staging pack.

### 3. Normalized body-skeleton signatures (primary signal)
For each targeted string:
1. lowercase
2. preserve function words and punctuation
3. replace other lexical items with `X` / `x` placeholders
4. compare the resulting signature across the full pack

This catches sentence-program reuse after family nouns, subtype nouns, or constraint nouns have been swapped.

### 4. Same-family collision check
Compare normalized skeletons pairwise for every same-family pair across all targeted fields.

- Merged-main maximum shared skeleton fields: 9
- Revised maximum shared skeleton fields: 0

### 5. Same-subtype collision check
Compare normalized skeletons pairwise for every same-subtype pair across all targeted fields.

- Merged-main maximum shared skeleton fields: 7
- Revised maximum shared skeleton fields: 0

### 6. Repair/editorial macro check
Apply the same starter-peak and normalized-skeleton logic to:
- `repair_implication.downstream_use`
- `repair_implication.repair_guidance`
- `downstream_uses[].guidance`

This prevents the audit from being satisfied by rotating imperative/editorial macros with new nouns.

## Acceptance rules for this staging package

A revised staged pack passes this corrective audit only if:
1. legacy action/interaction/continuity triad hits are all zero
2. same-family maximum shared normalized skeleton fields is zero
3. same-subtype maximum shared normalized skeleton fields is zero
4. normalized skeleton peak across the targeted fields stays at or below 3 records globally
5. repair/downstream guidance fields do not exceed a normalized skeleton peak of 1

## Current staged result

- Legacy triad hits: 0 / 0 / 0
- Global normalized skeleton peak: 3
- Same-family shared-skeleton maximum: 0
- Same-subtype shared-skeleton maximum: 0
- Repair/downstream normalized skeleton peak: 1

Human editorial review is still required; this validator only addresses structural reuse, not prose quality or runtime effectiveness.
