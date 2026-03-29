# Editorial Packs — Selective Promotion Set

This directory is the bounded promotion target for high-value structured editorial-intelligence assets that were previously only living under `done/production_extraction_layer_v2/assets/framework_populated/...`.

## What was promoted

Only the six pack families that are already selected and surfaced as runtime controls on live `main` were promoted here:

- `voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json`
- `diction_pack/DP-GLOBAL-DICTION-SIGNALS-V1.json`
- `scene_lexicon_pack/SLX-GLOBAL-SCENE-SIGNALS-V1.json`
- `phrase_pattern_pack/PPP-SCENE-MOVE-AGG-V1.json`
- `editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json`
- `narrative_graph/NG-INTERACTION-MOTIFS-V1.json`

## Why this set only

This is a selective triage lane, not a broad recovery lane. These six assets were promoted because they are:

- already runtime-used or runtime-selected on live `main`
- structurally well-formed
- operationally useful now
- provenance-preserving
- safe to keep in abstraction-only mode where rights are unknown

## Rights and downstream use

All promoted packs retain their original provenance metadata. If `rights` is `unknown`, they must remain **structured-abstraction-only** and must not become hidden prose donors or direct expressive-text sources.

## Evidence

See `promotion_manifest.json` in this directory for the explicit promotion reasons, source paths, target paths, runtime roles, and exclusion rationale for non-promoted `done/` content.
