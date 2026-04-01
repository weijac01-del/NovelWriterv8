# Editorial Intelligence Schema Skeleton Pack — Revised v2

This folder contains the revised markdown wrappers for the Editorial Intelligence schema skeletons.

Files:

- `01_editorial_asset_base_schema.md`
- `02_scene_lexicon_pack_schema.md`
- `03_diction_pack_schema.md`
- `04_editorial_rule_pack_schema.md`
- `05_voice_pack_schema.md`
- `06_phrase_pattern_pack_schema.md`
- `07_editorial_asset_registry_schema.md`

## What changed in v2

This revision implements the hardening feedback from the review pass:

- tighter controlled vocabularies for recurring fields
- stronger reusable `$defs`
- `uniqueItems` on repeatable identifier/tag arrays
- reduced family-schema redundancy using `unevaluatedProperties: false`
- `metadata.type` fixed per schema with `const`
- conditional validation in `voice_pack` for `character_specific`
- tighter registry path and integrity fields
- stronger minimum-viable requirements for core arrays

## Intended posture

These remain schema skeletons, not final frozen production schemas. The goal is a high-quality, repo-ready v2 foundation with materially better data hygiene and internal consistency than v1.
