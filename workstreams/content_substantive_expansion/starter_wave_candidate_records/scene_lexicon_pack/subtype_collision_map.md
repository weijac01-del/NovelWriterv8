# Subtype Collision Map — Sixth Corrective Pass

## Merged-main reinspection

The current merged-main staging pack still showed same-subtype scaffold reuse across families before this corrective pass.

- Strongest same-subtype pair: `SLX-CERM-FALSE-REASSURANCE-V1` / `SLX-TRNS-FALSE-REASSURANCE-V1`
- Shared normalized body-field skeletons: 7
- Shared fields: action_affordances[1], interaction_affordances[0], continuity_risks[1], continuity_risks[2], cliche_or_taboo_signals[0], cliche_or_taboo_signals[1], cliche_or_taboo_signals[2]

This was the slot-substitution defect the prior pass failed to remove: the subtype nouns changed, but the body-field program kept recurring across families.

## Revised staging result

- Strongest same-subtype pair after rewrite: none
- Maximum shared normalized body-field skeletons across any same-subtype pair: 0

The revised staging audit does not find any same-subtype pair reusing a normalized body scaffold in the targeted fields.

## Named cross-family exemplar

`SLX-DOMP-URGENT-INSTRUCTION-V1` vs `SLX-URBN-URGENT-INSTRUCTION-V1`

- Merged main shared skeleton fields: continuity_risks[1], cliche_or_taboo_signals[1], cliche_or_taboo_signals[2]
- Revised shared skeleton fields: none

## What changed

- Removed the repeated subtype triad recipes from action, interaction, and continuity fields.
- Reauthored cliche, repair, and downstream guidance so same-subtype pairs no longer ride the same sentence program with different family nouns.
- Added same-subtype normalized skeleton comparison to the staging audit so noun substitution cannot masquerade as variety.
