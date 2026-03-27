# Framework Target Analysis

Generated: 2026-03-27

## Conceptual frameworks
- `docs/project-instructions/*`
- `docs/build-packet/*`

These lock product intent, extraction policies, and phase ordering, but are not directly executable runtime schemas.

## Close-to-production framework targets
- `docs/schema-skeletons/*`

These files already encode JSON schema skeletons and target repo paths; they are near-production templates requiring concrete populated assets.

## Production runtime frameworks
- `src/novelwriter/*` (models, builders, orchestration, eval/QA/control-plane modules)

These are executable surfaces and represent current implementation framework behavior.

## Content-to-framework mapping outcomes
- Style presets (`libraries/style_presets/sp_*`) mapped into canonical normalized JSON assets in `done/assets/style_presets/`.
- Genre bundles (`libraries/genre_bundles/gb_*`) mapped into canonical normalized JSON assets in `done/assets/genre_bundles/`.
- Supplemental synthesis bundles from working source material were copied and normalized in `done/assets/supplemental_synthesis_bundles/`.

## Ambiguities and non-invented truth boundaries
- Schema skeletons define diction/scene/voice/phrase/editorial-rule pack structures, but available markdown presets mostly target style + genre guidance; full field-level population for diction/voice/phrase families remains partially blocked by source-format mismatch.
- Raw source corpora in `Source Material/Raw Data` include potentially copyrighted or heterogeneous inputs; these were classified as `archive-only` unless explicitly converted bundles were already present.
