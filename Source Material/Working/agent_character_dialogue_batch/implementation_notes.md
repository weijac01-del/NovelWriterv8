# Character Dialogue Batch Implementation Notes

## How to rerun

From repo root:

```bash
python /home/runner/work/NovelWriterv2/NovelWriterv2/Source Material/Working/agent_character_dialogue_batch/normalize_character_dialogue_batch.py
```

## Canonical production outputs

- `batch_manifest.json` is the source inventory plus output index.
- `production_manifest.json` is the canonical downstream-use manifest for this lane.
- `normalized/*.jsonl.gz` are the source-facing normalized records.
- `evidence/*.jsonl.gz` are the canonical abstraction/evidence tables used by later-wave builders.
- `bundles/*.json.gz` are the canonical precursor bundles; they are production-ready only at the abstraction layer described in the manifests.

## Downstream-use rules

- All character/dialogue/interaction outputs in this lane default to `abstraction_only`.
- Raw copied inputs under `inputs/raw/` are provenance-only working copies and are intentionally excluded from downstream production consumption.
- Voice and persona bundles remain human-review gated, especially for IP-heavy sources such as CharacterCodex and CoSER-derived literary dialogue.
- Scene and continuity outputs are safe only as abstract structural evidence, not as expressive text retrieval assets.

## Fixed-contract mapping

- Voice precursors map to the voice-pack later-wave family and include schema-aligned summary fields plus `target_character_id` for character-specific bundles.
- Persona-system evidence is deduplicated into one canonical precursor bundle family instead of scattered archetype/trait/role summaries.
- Dialogue-behavior and scene-lexicon outputs remain separate canonical families so downstream pack-building can consume them without another normalization pass.

## Assumptions

- Raw landing-zone files remain immutable; copied inputs under `inputs/raw/` are the working set.
- Safe-use rules are enforced by storing expressive content only in copied raw inputs while normalized outputs retain hashes, counts, labels, and abstractions.
- CharacterCodex and CoSER-like literary material stay at `abstraction_only` with human-review flags in both evidence records and precursor bundles.
- Speaker-slot CSV datasets are normalized as conversation structures plus aggregated speaker-slot behaviors rather than persistent named characters.

## Remaining refinement

- Add richer relation inference if explicit relation labels land in future source batches.
- Replace heuristic archetype/trait tagging with a governed taxonomy once the repo provides one for later-wave persona systems.
- Promote bundles into final pack assets only after human review and downstream schema alignment decisions recorded outside this lane.
