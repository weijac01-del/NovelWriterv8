# Editorial Asset Inventory (WS-8A)

_Last updated: 2026-04-01_

This inventory was first assembled during the historical WS-8A audit track.
Use this file as the live inventory; do not treat `workstreams/Audit/AUDIT_PLAN.md` as an active authority source.
It classifies current editorial asset families into:
- **Operational**
- **High-value-unused**
- **Later-useful**
- **Archive-only**

## Scope audited

- `libraries/editorial_packs/` — 13 files across 6 packs
- `libraries/genre_bundles/` — 31 files
- `libraries/style_presets/` — 35 files
- `libraries/repair_precedents/` — 1 file

## Family classification

| Family | Path | Count | Classification | Rationale |
|---|---|---:|---|---|
| Editorial rule pack | `libraries/editorial_packs/editorial_rule_pack/` | 1 | High-value-unused | Canon-aligned for semantic gating, but not fully wired into evaluator runtime yet. |
| Scene lexicon pack | `libraries/editorial_packs/scene_lexicon_pack/` | 1 | High-value-unused | Explicit target in WS-8B runtime wiring. |
| Narrative graph pack | `libraries/editorial_packs/narrative_graph/` | 1 | High-value-unused | Explicit target in WS-8B runtime wiring. |
| Voice pack | `libraries/editorial_packs/voice_pack/` | 1 | Later-useful | Valuable for style guidance surfacing in editor, not yet required for baseline gating. |
| Diction pack | `libraries/editorial_packs/diction_pack/` | 1 | Later-useful | Supports future stylistic precision and tone enforcement. |
| Phrase pattern pack | `libraries/editorial_packs/phrase_pattern_pack/` | 1 | Later-useful | Useful for nuanced line-level checks after core gating is operationalized. |
| Genre bundles | `libraries/genre_bundles/` | 31 | Later-useful | Broad style/expectation presets; useful once runtime wiring and UI surfacing are stable. |
| Style presets | `libraries/style_presets/` | 35 | Operational | Already directly relevant to writer-facing style controls and editor context. |
| Repair precedents | `libraries/repair_precedents/` | 1 | High-value-unused | Strong leverage for bounded repair plans and revision evidence quality. |

## Operationalization order (recommended)

1. Editorial rule pack (`ERP-SEMANTIC-GATING-V1`) — evaluator gating baseline.
2. Scene lexicon pack (`SLX-GLOBAL-SCENE-SIGNALS-V1`) — scene-level signal enrichment.
3. Narrative graph motifs (`NG-INTERACTION-MOTIFS-V1`) — narrative-relationship intelligence.
4. Repair precedents — improve revision planning quality and consistency.
5. Voice/diction/phrase and broader bundles — incremental writer-facing guidance quality.

## Notes for next agent

- WS-8A inventory baseline is now created; proceed to WS-8B runtime wiring targets in the audit plan.
- Keep this document updated when a family changes classification from High-value-unused/Later-useful to Operational.
