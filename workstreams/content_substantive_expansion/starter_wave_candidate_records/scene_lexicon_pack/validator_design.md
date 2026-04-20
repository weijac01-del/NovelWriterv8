# Validator Design — Eighth Corrective Pass

## Purpose

The staging audit targets body-field chassis reuse at two levels: (1) normalized body-skeleton reuse across 19 tracked fields, and (2) sentence-level macro reuse across 8 editorial/downstream/cliche fields. The seventh pass missed the second layer: each 2-sentence field drew its second sentence from a pool of 10 shared closers, producing 190 distinct macro sentences each reused across 2–10 records.

## Tracked fields

### Skeleton-level tracking (19 fields)

- `action_affordances[0..2]`
- `interaction_affordances[0..2]`
- `continuity_risks[0..2]`
- `cliche_or_taboo_signals[0..2]`
- `repair_implication.downstream_use`
- `repair_implication.repair_guidance`
- `downstream_uses[0..2].guidance`
- `dialogue_effect`
- `pacing_effect`

### Sentence-level tracking (8 fields)

- `downstream_uses[0].guidance`
- `downstream_uses[1].guidance`
- `downstream_uses[2].guidance`
- `repair_implication.downstream_use`
- `repair_implication.repair_guidance`
- `cliche_or_taboo_signals[0]`
- `cliche_or_taboo_signals[1]`
- `cliche_or_taboo_signals[2]`

## Detection layers

### 1. Legacy triad-family scan
Flag any record that still starts the legacy body programs:
- `Accomplish … / Adapt operations when … / Maintain coherence while …`
- `Navigate authority when … / Manage competing priorities … / Sustain trust when …`
- `Track what characters learn … / Record which relationships shifted … / Preserve the consequences …`

### 2. Dialogue/pacing formula-family scan
Flag any record whose `dialogue_effect` or `pacing_effect` still contains slot-substituted formula programs. The PR #4 formula families were:
- dialogue: `Speech in [family] under the pressure of [X] should feel like characters are measuring words by weight…`
- pacing: `Time dilates at decision points and compresses during execution—[X] makes every choice feel slower…`

Also flag recurring final-sentence closers reused across more than 1 record.

### 3. Sentence-level macro reuse scan (NEW in eighth pass)
Split each of the 8 sentence-tracked fields into individual sentences at sentence boundaries. For any sentence >30 characters, count its occurrences across all 100 records. Flag any sentence appearing in 2+ distinct records.

This catches the class of defect where full-field strings look unique but individual sentences (especially closing macros) are drawn from a shared pool.

The seventh pass had:
- 190 distinct sentences reused across 2–10 records
- Peak reuse: 10 records per sentence
- Examples: "That keeps scene generation from defaulting to subtype-only muscle memory." (10 records), "Any vivid detail floating free of decision or aftermath should attract editorial attention immediately." (10 records)

### 4. Five-word starter peaks (secondary signal)
Measure repeated first-five-word peaks per tracked field. Current peak across previously-tracked fields: 10. Dialogue/pacing peak: 2.

### 5. Normalized body-skeleton signatures (primary signal)
For each targeted string:
1. lowercase
2. preserve function words and punctuation
3. replace other lexical items with `X` / `x` placeholders
4. compare the resulting signature across the full pack

This catches sentence-program reuse after family nouns, subtype nouns, or constraint nouns have been swapped.

### 6. Same-family collision check
Compare normalized skeletons pairwise for every same-family pair across all 19 tracked fields.

- Pre-corrective maximum shared skeleton fields: 9
- Revised maximum shared skeleton fields: 0

### 7. Same-subtype collision check
Compare normalized skeletons pairwise for every same-subtype pair across all 19 tracked fields.

- Pre-corrective maximum shared skeleton fields: 7
- Revised maximum shared skeleton fields: 0

### 8. Repair/editorial macro check
Apply the same starter-peak and normalized-skeleton logic to:
- `repair_implication.downstream_use`
- `repair_implication.repair_guidance`
- `downstream_uses[].guidance`

This prevents the audit from being satisfied by rotating imperative/editorial macros with new nouns.

### 9. Dialogue/pacing skeleton uniqueness check
Apply the same normalized-skeleton logic to:
- `dialogue_effect`
- `pacing_effect`

This prevents the audit from being satisfied while these fields carry slot-substituted sentence programs or recurring final-sentence closers.

## Acceptance rules for this staging package

A revised staged pack passes this corrective audit only if:
1. legacy action/interaction/continuity triad hits are all zero
2. dialogue/pacing formula-family hits are all zero
3. same-family maximum shared normalized skeleton fields is zero (across all 19 tracked fields)
4. same-subtype maximum shared normalized skeleton fields is zero (across all 19 tracked fields)
5. normalized skeleton peak across the previously-tracked fields stays at or below 3 records globally
6. repair/downstream guidance fields do not exceed a normalized skeleton peak of 2
7. dialogue_effect and pacing_effect do not exceed a normalized skeleton peak of 1
8. dialogue_effect and pacing_effect final-sentence reuse does not exceed 1
9. sentence-level macro reuse across the 8 sentence-tracked fields is zero (no sentence appears in 2+ records)

## Current staged result

- Legacy triad hits: 0 / 0 / 0
- Dialogue formula hits: 0
- Pacing formula hits: 0
- Global normalized skeleton peak (previously-tracked fields): 3
- Dialogue_effect normalized skeleton peak: 1
- Pacing_effect normalized skeleton peak: 1
- Dialogue_effect final-sentence peak: 1
- Pacing_effect final-sentence peak: 1
- Same-family shared-skeleton maximum (19 fields): 0
- Same-subtype shared-skeleton maximum (19 fields): 0
- Repair/downstream normalized skeleton peak: 2
- Sentence-level macro reuse (8 fields): 0 repeated sentences
- Max sentence reuse: 1x

Human editorial review is still required; this validator only addresses structural reuse, not prose quality or runtime effectiveness.
