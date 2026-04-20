# Scene Lexicon Pack Staging Validator Design (Corrective Pass 11)

## Scope

This pass targets the remaining PR #5 blind spot: **plain-English noun-swapped mold reuse** in staged body fields after synthetic labels and named clause systems were already removed.

Targeted fields:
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

## Why prior validator still falsely passed

PR #5/10 layers correctly blocked synthetic codewords and named clause systems, but they did not directly fail repeated plain-English starter molds such as:
- “Treat this record as unready if deleting...”
- “For this revision, isolate a beat...”
- “Flag any passage where setting detail is vivid yet causally idle...”
- “Use this entry to demand non-transferable action...”
- “Aim revision effort at the first transferable beat...”
- continuity-note templates with noun substitution
- repeated family+subtype labels used as uniqueness crutch

These can pass exact-sentence checks and still read like generator programs.

## New detection layer for this pass

### A) Plain-English mold family probes

Regex/phrase-family probes are tracked globally (not same-family-only and not same-subtype-only) for mold families M1–M7.

### B) Family+subtype repetition-crutch detector

For each record/field, detect repeated full family+subtype labels inside the same guidance block.
A high repetition count indicates template uniqueness crutch behavior.

### C) Legacy guard layers (preserved)

- exact sentence reuse (8 sentence-split fields),
- synthetic codeword prefix checks,
- named clause-system checks,
- permutation-keyword checks,
- legacy A–E family probes.

## Acceptance criteria

- M1–M7 probe hits = 0 across staged pack.
- Family+subtype repetition-crutch hits = 0.
- Exact sentence reuse remains 0 repeated sentences (peak 1) in the 8 tracked fields.
- Legacy scaffold and A–E guards stay at zero.

## Limits

- Staging-only; no runtime promotion or live validator wiring claims.
- Human editorial review remains required.
