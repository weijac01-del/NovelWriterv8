# Scene Lexicon Pack Staging Validator Design (Corrective Pass 9)

## Scope

This staging validator design targets **global cross-record sentence-program reuse** in the prepared scene lexicon pack.

It extends prior checks (exact sentence reuse, normalized skeleton collisions, same-family pair checks, same-subtype pair checks) with a global program-signature layer that works across all records regardless of family/subtype.

## Why prior audit missed this defect

Prior passes proved:
- no exact repeated sentences in 8 targeted fields,
- no same-family shared skeleton collisions,
- no same-subtype shared skeleton collisions.

But those checks could still pass when different records reused the same rhetorical program with noun substitution (e.g., swapping process and constraint phrases).

## New detection layer

### Program-signature normalization

For each targeted field, derive a per-text program signature:
1. split into clauses by sentence punctuation,
2. lowercase and normalize record IDs,
3. remove stopwords,
4. map each clause to `(lead_token, pivot_token, tail_token, length_bucket)`,
5. compare signatures globally across all records.

This catches repeated structural programs even when exact strings differ.

### Targeted fields

- `repair_implication.downstream_use`
- `repair_implication.repair_guidance`
- `downstream_uses[0].guidance`
- `downstream_uses[1].guidance`
- `downstream_uses[2].guidance`
- `cliche_or_taboo_signals[0]`
- `cliche_or_taboo_signals[1]`
- `cliche_or_taboo_signals[2]`
- `dialogue_effect`
- `pacing_effect`

### Program-family regression probes

The validator must also explicitly test for legacy mold families:
- Family A: `until [constraint] participates in mechanics` downstream-route mold
- Family B: `identify the beat where...` repair-guidance mold
- Family C: `constraint reshaped process` continuity-note mold
- Family D: `editorial attention should focus on paragraph` revision-targeting mold
- Family E: taboo three-step mold (courtesy/subtype-only/catalog-without-causality)

## Acceptance criteria for this pass

- Known program family hits A-E = 0 across the staged pack.
- Program-signature peak reuse = 1 in all 10 targeted fields.
- Exact sentence reuse peak = 1 across the 8 sentence-split fields.

## Remaining limits

- This remains staging-only validation documentation; no live runtime validator integration is claimed.
- Program signatures are still heuristic and require human editorial review for prose quality decisions.
