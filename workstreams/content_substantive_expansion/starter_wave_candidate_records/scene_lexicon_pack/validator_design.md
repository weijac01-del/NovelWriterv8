# Scene Lexicon Pack Staging Validator Design (Corrective Pass 10)

## Scope

This pass validates the PR #5 replacement defect: staged records that looked unique only because they were prefixed with synthetic labels and clause reordering.

Targeted fields (10):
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

## Why PR #5 audit was insufficient

PR #5 used a clause signature based on `(lead_token, pivot_token, tail_token, length_bucket)`.
That can be gamed by:
1. injecting unique synthetic lead prefixes (for example `CipherGate`, `AxiomEdge`, `GasketKnot`),
2. keeping the same clause framework while shuffling clause order.

## Validation layers used in this pass

### 1) Synthetic codeword-prefix detector
- Flags sentence-leading CamelCase codewords and known synthetic label families.
- Goal: prevent audit scaffolding from leaking into staged content records.

### 2) Named clause-system detector
- Detects explicit renamed frameworks such as:
  - `mechanism rule / entry / acceptance test`
  - `repair step one/two/three`
  - `prompt rule / objective / generation check`
  - `continuity dependency rule / invalid-state / ledger requirement`
  - `editorial target / gate / rewrite rule`
  - `dialogue audit / cue / dynamic`
  - `pacing cue / audit / dynamic`

### 3) Permutation-invariant keyword-set detector
- Compares keyword sets (order-insensitive) to catch the same three-clause framework even when clauses are reordered.
- This is explicitly designed to fail the “same mold, shuffled clauses” trick.

### 4) Scaffolding-register detector
- Flags meta-instructional scaffolding style in content fields (label headers and framework-like prefixes).
- Goal: records should read as editorial guidance, not validator script output.

### 5) Legacy gain guards
- Keep checks for old A–E family probes and exact-sentence reuse.
- Exact sentence reuse across the 8 sentence-split fields must stay at peak 1.

## Acceptance criteria

- Synthetic codeword prefix hits = 0.
- Named clause-system phrase hits = 0.
- Permutation-invariant clause-system hits = 0.
- Legacy A–E probes = 0.
- Exact sentence reuse in the 8 tracked fields remains 0 repeated sentences (peak 1).

## Limits

- Staging-only by design; this does not claim runtime promotion.
- Human editorial review is still required for craft quality.
