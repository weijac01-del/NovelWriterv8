# NovelWriter Extraction Supplement Packet

This packet is a **supplement** to the fixed pack-build packet and schema skeleton packet.

It does **not** replace the locked packet logic.
It sits alongside it.

## Why this supplement exists

The fixed packet correctly keeps the MVP narrow:
- scene lexicon packs
- diction packs

However, for the upcoming extraction round, it is useful to let agents pull **raw structured evidence in one go** from larger source classes that are likely to matter later, including:
- voice packs
- phrase-pattern packs
- giant persona systems
- omnibus scene databases
- massive general-purpose narrative graphs

The purpose of this supplement is to define how those larger source classes should be:
- scoped
- extracted
- normalized
- gated
- and held in a supplemental layer

without corrupting the fixed MVP structure.

## Governing rule

The fixed packet remains authoritative on:
- MVP scope
- pack construction order
- seed-pack-first logic
- originality-safe authoring rules
- source-ingestion philosophy

This supplement only adds a **parallel extraction guidance layer** for later-wave asset families and larger source classes.

## What this supplement is for

This packet answers:
- what voice-pack extraction should target
- what phrase-pattern extraction should target
- how giant persona systems should be normalized
- how omnibus scene databases should be normalized
- how massive general-purpose narrative graphs should be normalized
- what intermediate records agents should extract now so those later-wave layers can be built without another ingestion redesign

## Reading order

1. `01_SUPPLEMENT_POSITION_AND_SCOPE.md`
2. `02_LATER_WAVE_ASSET_FAMILIES.md`
3. `03_LARGE_SOURCE_CLASS_MAP.md`
4. `04_SUPPLEMENTAL_EXTRACTION_TARGET_MODEL.md`
5. `05_AGENT_EXTRACTION_GUIDE.md`
6. `06_GATING_AND_SAFE_USE_RULES.md`
