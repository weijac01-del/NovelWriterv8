# scene_lexicon_pack staging package (one-shot preparation)

This directory contains a staging-only, integration-ready rewrite package for `scene_lexicon_pack`.

## Deliverables
- `live_pack_audit.json`: full 100-record live audit with keep/rewrite/replace verdicts.
- `family_collision_map.md`: irreducible family constraints.
- `subtype_collision_map.md`: subtype constants vs family-varying mechanics.
- `validator_design.md`: explicit anti-template validator requirements for integration pass.
- `test_regression_cases.json`: regression fixtures for known failure classes.
- `prepared_source_tree/.../scene_lexicon_pack`: rewritten one-record-per-file staged records.
- `integration_notes.md`: integration choreography and limitations.
- `implementation_manifest.json`: final staged summary and counts.

## Scope guarantees
- No live library implementation files were modified.
- No runtime promotion artifacts were modified.
- No tests or pipeline source files were modified.

## Corrective pass (PR #27 feedback)
- Rebuilt all 100 staged records with pair-specific scene causality.
- Removed authoring-meta leakage from scene content fields.
- Rebuilt audit and validator spec to detect paraphrased scaffold reuse.
