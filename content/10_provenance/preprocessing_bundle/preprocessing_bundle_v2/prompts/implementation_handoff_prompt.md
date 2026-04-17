# AI Implementation Handoff Prompt

The preprocessing step has already been done.
Do not reinterpret the raw research source files from scratch unless a target asset is obviously broken.

Your job is to wire the product to the approved assets under `product_assets/`.

## Product architecture

- Blueprint defines the book.
- Planning Studio operationalizes the book.
- Writing Studio writes the chapter prose.

## What to build from the assets

### Blueprint
Use `product_assets/blueprint_sections/` to drive:
- section names
- field groups
- field labels
- descriptions
- optional scaffold-specific prompts

### Planning Studio
Use `product_assets/planning_templates/` and `product_assets/structure_models/` to drive:
- chapter packet templates
- scene-card templates
- sequence refinement prompts

### Writing Studio
Use `product_assets/writing_heuristics/` to drive:
- revision checks
- prose feedback
- scene-health diagnostics

Use `product_assets/craft_ontology/` only where it adds practical value.
Do not surface it as a giant visible taxonomy pane.

## Important UI rule

Research must become:
- templates
- scaffolds
- prompts
- checks
- concise reference summaries

Research must not become:
- giant visible theory dumps
- style-pack sludge
- academic craft browsers

## Traceability
If you change the asset shapes, update the schemas and `source_map.json`.
