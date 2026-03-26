# Agent 3 Semantic / Diction / Supplemental Batch — Implementation Notes

## Scope handled
This batch isolates and normalizes only the semantic-backbone, diction-support, and later-wave supplemental source family assigned to Agent 3:

- Open English WordNet-style semantic files (`noun.*`, `verb.*`, `adj.*`, `adv.*`)
- Open English WordNet entry indexes (`entries-*.json`)
- abstract frame templates (`frames.json`)
- persona-system precursor source (`character_codex.json`)
- omnibus scene / narrative-graph supplemental sources (`test_set.json`, `train 2.csv`)

The batch intentionally does **not** copy or normalize the book/chunk corpora that belong to other agents.

## How to rerun
From the repo root:

```bash
python "/home/runner/work/NovelWriterv2/NovelWriterv2/Source Material/Working/agent_3_semantic_diction_supplemental_batch/normalize_batch.py"
```

The script reads only from this batch's `raw_inputs/` folder and rewrites only this batch's `outputs/` and `manifests/` folders.

## What the script produces
- copied raw inputs under `raw_inputs/`
- normalized raw tables under `outputs/raw_normalized/`
- evidence / candidate tables under `outputs/evidence_candidates/`
- synthesis-ready precursor bundles under `outputs/synthesis_bundles/`
- canonical downstream-safe copies under `outputs/production_ready/`
- gated downstream copies under `outputs/gated/`
- `manifests/source_registry.json`
- `manifests/batch_manifest.json`
- `manifests/production_manifest.json`

## Canonical production output layer
- `outputs/production_ready/` is the canonical downstream source-of-truth layer for this lane. It contains only production-ready evidence tables and bundles that are labeled `direct_structured_ingestion` and do not require human review.
- `outputs/gated/` contains the governed supplemental outputs that remain `abstraction_only` and/or require human review before any downstream promotion.
- `manifests/production_manifest.json` is the authoritative map for future maintainers. It explicitly separates canonical outputs, gated outputs, and intentionally excluded working layers.
- The original `outputs/evidence_candidates/` and `outputs/synthesis_bundles/` directories remain as reproducible working layers, but they are no longer the canonical downstream consumption surface.

## Assumptions
1. Semantic backbone and dictionary index files are treated as `direct_structured_ingestion`, but still flagged for attribution / license confirmation before wider promotion.
2. Persona, scene-database, and voice-support sources are treated as `abstraction_only` because they are IP-bearing and the supplement requires stronger gating.
3. Narrative-graph structure is treated as `direct_structured_ingestion` only for graph shape / speaker-transition structure; any text-bearing evidence remains abstracted.
4. The later-wave outputs are precursor bundles and evidence layers, not final shared pack assets.

## Remaining integration work
- Confirm the precise license posture for the semantic and entry-index sources before promoting them into shared registries.
- Human-review the persona, scene, and voice precursor bundles before any downstream pack authoring.
- Decide which gated diction / scene / voice candidates should graduate into the shared fixed packet families after editorial review.
