# Family Collision Map — Foundation Baseline

## Purpose

This map now serves as a **review planning artifact** for the final rewrite PR, not as a claim that collision risk is solved.

## Collision classes tracked

1. Same-family clause-system collisions (core action/interaction/continuity fields)
2. Same-family editorial macro stem collisions (`cliche_or_taboo_signals`, `repair_implication`, `downstream_uses`)
3. Same-family dialogue/pacing formula collisions
4. Same-family residue corruption collisions (fragment-like malformed outputs)

## Current baseline concern

Even where prior audits reported zero full-field skeleton collisions, current staged records still exhibit broad macro-stem concentration in editorial/repair/downstream fields (e.g., repeated openings such as "The first taboo is...", "This scene routes to repair...", and "Continuity notes for this record...").

This means same-family lexical uniqueness alone is not a reliable safety signal.

## Required same-family hotspot review set for final rewrite

For each family, review at least:
- 2 records with highest clause-system similarity score
- 2 records with highest editorial-macro similarity score
- any record flagged for residue corruption

Minimum sample volume for final rewrite merge: **20 same-family pair reviews total**.

## Disposition policy

- Any hotspot pair that is only noun-substituted variation blocks acceptance.
- Any hotspot pair with macro-register domination routes to rewrite.
- Any unresolved residue/fragment finding routes to rewrite or manual hold.


## Gold exemplar corrective note

PR #6 introduced exemplar-anchor weaknesses (core-field repetition and placeholder links). This corrective pass rewrote all gold exemplars and removed placeholders. Future family-collision audits must include exemplar records in hotspot review to prevent scaffold regression.


## Matrix-source collision note

Family collision review now also inspects pair-matrix artifact rows for sentence-program collapse. If family rows share one portability-test chassis with slot-swapped tokens, treat the matrix as blocked even before record rewrite begins.


Family collision review now also checks whether `interaction_only` payloads collapse into subtype-wide templates inside a family. If interaction rows differ only by subtype label wording, block matrix acceptance.
