# NovelWriter preprocessing bundle

This bundle is a self-contained handoff package for an AI agent to preprocess the approved writing-craft and story-structure sources into structured product assets for the NovelWriter app.

## What is in this zip

- `prompts/implementation_handoff_prompt.md`
  - A follow-on prompt for a coding agent after preprocessing is complete.
- `schemas/`
  - Human-readable schema specifications for each asset family.
- `product_assets/`
  - Starter JSON skeletons for the target asset families.
- `product_assets/source_index/source_map.json`
  - Traceability map connecting sources to target assets.
- `sources/`
  - Copies of the useful source files supplied by the user.
- `README/runtime_explanation.md`
  - Plain-English explanation of what these assets become in the app at runtime.
- `README/source_to_surface_mapping.md`
  - Which sources inform Blueprint, Planning Studio, and Writing Studio.

## Intended workflow

1. Give this whole zip to an AI agent working outside the repo.
2. Give it the preprocessing prompt separately in chat.
3. Have it fill in / normalize the JSON assets under `product_assets/`.
4. Review the generated JSON assets manually.
5. Add the approved assets into the repo.
6. Then hand the repo to a coding agent and instruct it to wire the product to these assets rather than rereading the raw PDFs/text from scratch.

## Important rule

The sources are not meant to become giant visible educational panes in the product.
They should be converted into:
- templates
- scaffolds
- prompts
- heuristics
- light ontology
