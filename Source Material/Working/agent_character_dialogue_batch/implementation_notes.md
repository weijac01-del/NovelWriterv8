# Character Dialogue Batch Implementation Notes

## How to rerun

From repo root:

```bash
python 'Source Material/Working/agent_character_dialogue_batch/normalize_character_dialogue_batch.py'
```

## Assumptions

- Raw landing-zone files remain immutable; copied inputs under `inputs/raw/` are the working set.
- Safe-use rules are enforced by storing expressive content only in copied raw inputs while normalized outputs retain hashes, counts, labels, and abstractions.
- CharacterCodex and CoSER-like literary material are treated as `abstraction_only` with human-review flags.
- Speaker-slot CSV datasets are normalized as conversation structures plus aggregated speaker-slot behaviors rather than persistent named characters.

## Remaining refinement

- Add richer relation inference if explicit relation labels land in future source batches.
- Replace heuristic archetype/trait tagging with a governed taxonomy once the repo provides one for later-wave persona systems.
- Promote bundles into final pack assets only after human review and downstream schema alignment decisions.
