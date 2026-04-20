# Subtype Collision Map — Foundation Baseline

## Purpose

This map now defines cross-family subtype collision review obligations for the final rewrite PR.

## Collision classes tracked

1. Same-subtype clause-system collisions across families
2. Same-subtype editorial macro stem collisions
3. Same-subtype dialogue/pacing formula collisions
4. Same-subtype residue corruption collisions

## Current baseline concern

Cross-family same-subtype pairs remain susceptible to portability writing: subtype logic is often preserved while family-specific causality is weakened. Macro-stem concentration in editorial/repair/downstream fields can mask this defect even when sentence uniqueness checks pass.

## Required same-subtype hotspot review set for final rewrite

For each subtype, review at least:
- 2 highest-scoring cross-family clause-system collision pairs
- 2 highest-scoring editorial-macro collision pairs
- any residue-flagged records

Minimum sample volume for final rewrite merge: **20 same-subtype pair reviews total**.

## Disposition policy

- If pair differences are mainly vocabulary swaps with unchanged causal logic, rewrite is required.
- If subtype guidance can be transplanted between families with minimal edits, rewrite is required.
- If residue corruption appears in either side of a pair, pair is auto-fail until corrected.


## Gold exemplar corrective note

Subtype collision review now treats the gold exemplar subset as a protected anchor lane. Any subtype-level exemplar drift toward reusable scaffolds should block final-rewrite acceptance until corrected.


## Matrix-source collision note

Subtype collision review now includes pair-matrix anti-template checks. If subtype rows reuse one must-not-sound-like sentence program across families, block final rewrite kickoff until matrix structure is corrected.


Subtype collision review now explicitly tests `interaction_only` payload divergence across families. If a subtype keeps near-identical pair fields across families, block final rewrite kickoff.
