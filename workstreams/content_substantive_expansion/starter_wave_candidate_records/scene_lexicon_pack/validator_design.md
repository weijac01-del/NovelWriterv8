# Validator Design — scene_lexicon_pack corrective integration spec

## Objective
Detect pseudo-variety even when wording is paraphrased, and block records that still function as family×subtype slot shells.

## Required rules
1. Semantic scaffold clustering for same-subtype cross-family collisions (embedding cosine + feature overlap).
2. Semantic scaffold clustering for same-family cross-subtype collisions.
3. Sentence-architecture dominance detection across definition/narrative/baseline/repair fields.
4. Authoring-meta leakage hard fail (e.g., noun-swap/template/validator directives in content fields).
5. Repair implication semantic over-reuse detection (paraphrase-aware).
6. Downstream-use semantic over-reuse detection (paraphrase-aware).
7. Link-target concentration/topology detection (cycle-pattern and over-concentration checks).
8. Family-mechanics feature completeness check (movement, observability, interaction governance, continuity burden).
9. Subtype-mechanics feature completeness check (objective, pressure progression, consequences).
10. Pack-level grid-shell classifier: fail if records are best explained as slot-substituted family×subtype shells.

## Fail-open behavior
- Return offending IDs, pairwise scores, and triggered rule IDs.
- No silent pass; no warning downgrade.
