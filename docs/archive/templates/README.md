# Template Layer

## What This Is

This directory contains **writer-facing templates** for the approved templated packs in the NovelWriter system. Each template provides a clean, fillable structure that a writer can use to develop their novel project — from initial story seed through editorial revision and publishing submission.

Not every pack in the system is represented here. Packs 8 and 9 are support and configuration layers, not writer-facing document families, and are intentionally excluded.

## How It Relates to the Other Layers

The template layer sits between two other layers:

- **Above:** The [Definition Layer](../definitions/) defines what each document type is, what fields it contains, and how it fits into the system. Definitions are the authoritative reference.
- **Below:** Implementation (schemas, runtime, UI) will eventually consume these templates to build the working product.

Templates translate definitions into practical, writer-ready documents. They are not code, not schemas, and not runtime configurations. They are the writer's working surface.

## What's Here

- **43 templates** across 8 packs, covering project foundation, structure planning, character development, world building, continuity tracking, editorial assessment, series planning, and publishing submission.
- **8 example files** demonstrating what good, filled-out documents look like — all using one coherent fictional project (*The Silence Itself*).
- **Navigation files** (this README, an INDEX, and a MANIFEST) for easy orientation.

## Pack Structure

| Pack | Folder | Templates |
|------|--------|-----------|
| 01 — Project Foundation | `01_project_foundation/` | 8 |
| 02 — Structure Planning | `02_structure_planning/` | 6 |
| 03 — Character | `03_character/` | 3 |
| 04 — World / Setting / Research | `04_world_setting_research/` | 5 |
| 05 — Continuity Ledger | `05_continuity_ledger/` | 4 |
| 06 — Editorial Assessment + Revision Plan | `06_editorial_assessment_revision_plan/` | 6 |
| 07 — Series Bible | `07_series_bible/` | 3 |
| 10 — Publishing / Submission | `10_publishing_submission/` | 8 |
| — | **Total** | **43** |

## What's Not Here

**Pack 8 — Workflow Mode Bundles** and **Pack 9 — Framework Overlays** are intentionally not templated. They are support and configuration layers — not writer-facing document families. They remain in the definition layer as internal system assets and are out of scope for this template layer.

## Design Principles

- **Writer-facing language everywhere.** Templates read like tools for a serious novel-development studio, not like developer consoles.
- **Faithful to definitions.** Every template traces to a corresponding definition file. Field tiers (Required / Recommended / Optional / Advanced) are preserved.
- **Practical, not exhaustive.** Templates include enough guidance to be useful without becoming instruction manuals. Fill what serves your project.
- **No invented requirements.** Required fields come from the definitions. Nothing was added or promoted.

## Next Steps

This layer enables:
- Source and library mapping
- Runtime-promotion decisions
- UI and surface integration
- Downstream example enrichment
