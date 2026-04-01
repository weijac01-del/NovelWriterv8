# Field Definition Package Index


**Project:** PMJAK/NovelWriterv3
**Date:** 2026-03-29
**Scope:** Field structure only. No schema files, templates, populated examples, manifests, or implementation outputs.
**Authority order:** Architecture canon > current repo reality > deep research outputs > migration safety.

**Terminology note:** Internal repo names (e.g. `novel_spec`, `chapter_packet`) are preserved where they reference existing code objects. Writer-facing names (e.g. Blueprint, Chapter Brief) follow the Canonical Terminology Policy. Each child document heading states both where they differ.

**Field tiers:**
- **Required** = must be populated for the document to be valid
- **Recommended** = should be populated in standard use; omission degrades utility
- **Optional** = useful in some projects or modes; never gating
- **Advanced** = professional, series, or deep-mode use only
- **Excluded** = explicitly rejected; do not add these fields

---


## Package Overview

This field-definition package provides the complete specification of all documents and fields used in the NovelWriter system. It defines the structure and content of each document type without prescribing implementation details, templates, or schema files. The package is organized into ten thematic packs, each covering a different aspect of novel planning, writing, and publication.

## Packs Overview

- **Pack 1: Project Foundation Pack**  \
  Capture the book's identity, promise, market lane, and creative seed before planning begins. These are project-scoped, largely stable after early development, and feed downstream into the Blueprint aggregate shell.  (see [02_PROJECT_FOUNDATION_PACK.md](02_PROJECT_FOUNDATION_PACK.md))
- **Pack 2: Macro Structure + Chapter + Scene Planning Packs**  \
  Shape the arc from project level down to scene level. Three distinct layers: macro structure (whole-book arc), chapter planning (chapter-level execution), and scene planning (atomic scene units).  (see [03_STRUCTURE_PLANNING_PACK.md](03_STRUCTURE_PLANNING_PACK.md))
- **Pack 3: Character Pack**  \
  Model characters as narrative engines with motive, contradiction, pressure behavior, relationships, voice, and continuity-critical traits.  (see [04_CHARACTER_PACK.md](04_CHARACTER_PACK.md))
- **Pack 4: World / Setting / Research Pack**  \
  Model the world's rules, settings, research inputs, and verified facts. Four logical layers: foundational world rules, setting/location reference, research notes and source tracking, and canonized facts.  (see [05_WORLD_SETTING_RESEARCH_PACK.md](05_WORLD_SETTING_RESEARCH_PACK.md))
- **Pack 5: Continuity Ledger Pack**  \
  Track what the manuscript has made true. A live, persistent, append-oriented document. Not a world bible (which describes how the world works) and not a series bible (which preserves cross-book canon).  (see [06_CONTINUITY_LEDGER_PACK.md](06_CONTINUITY_LEDGER_PACK.md))
- **Pack 6: Editorial Assessment + Revision Plan Pack**  \
  Convert diagnosis into action. Separate the editorial assessment (diagnostic, external, static) from the revision plan (prescriptive, internal, live) from the pass brief (scoped, per-pass, ephemeral).  (see [07_EDITORIAL_ASSESSMENT_AND_REVISION_PLAN_PACK.md](07_EDITORIAL_ASSESSMENT_AND_REVISION_PLAN_PACK.md))
- **Pack 7: Series Bible Pack**  \
  Preserve cross-book canon and future-book obligations. A coordination artifact, not a writing artifact. It answers: what must remain consistent and what must be established before book N+1 begins?  (see [08_SERIES_BIBLE_PACK.md](08_SERIES_BIBLE_PACK.md))
- **Pack 8: Workflow Mode Bundles**  \
  Modes are configuration layers, not documents. They determine which documents appear, which fields are pre-populated, what governance posture applies, and what reentry behavior the writer experiences. No mode creates entirely different document types.  (see [09_WORKFLOW_MODE_BUNDLES.md](09_WORKFLOW_MODE_BUNDLES.md))
- **Pack 9: Framework Overlays**  \
  Overlays add framework-specific field sets to universal planning documents without replacing the base mode stack. They are configuration additions, not separate modes or document types.  (see [10_FRAMEWORK_OVERLAYS.md](10_FRAMEWORK_OVERLAYS.md))
- **Pack 10: Publishing / Submission Pack**  \
  Path-aware publishing artifacts. Traditional, indie, and hybrid publishing require overlapping but materially different documents. These appear only when the project has a publishing-path choice or export objective.  (see [11_PUBLISHING_AND_SUBMISSION_PACK.md](11_PUBLISHING_AND_SUBMISSION_PACK.md))


*Note*: Pack 8 (Workflow Mode Bundles) is a configuration-layer pack, and Pack 9 (Framework Overlays) is an overlay-layer pack; these are not ordinary document families.

## How to Use This Package

1. Begin with this index to understand the scope and purpose of each pack.
2. Consult [01_SHARED_FIELD_GOVERNANCE.md](01_SHARED_FIELD_GOVERNANCE.md) for cross-pack governance rules, metadata expectations, and shared exclusion policies.
3. Open the specific pack file listed above to view the detailed field definitions, tables, notes, and guidance for that part of the model.
4. Refer back to this index whenever you need to navigate between packs or understand the overall structure.

## File Reference

This package consists of the following files:

- [01_SHARED_FIELD_GOVERNANCE.md](01_SHARED_FIELD_GOVERNANCE.md)
- [02_PROJECT_FOUNDATION_PACK.md](02_PROJECT_FOUNDATION_PACK.md)
- [03_STRUCTURE_PLANNING_PACK.md](03_STRUCTURE_PLANNING_PACK.md)
- [04_CHARACTER_PACK.md](04_CHARACTER_PACK.md)
- [05_WORLD_SETTING_RESEARCH_PACK.md](05_WORLD_SETTING_RESEARCH_PACK.md)
- [06_CONTINUITY_LEDGER_PACK.md](06_CONTINUITY_LEDGER_PACK.md)
- [07_EDITORIAL_ASSESSMENT_AND_REVISION_PLAN_PACK.md](07_EDITORIAL_ASSESSMENT_AND_REVISION_PLAN_PACK.md)
- [08_SERIES_BIBLE_PACK.md](08_SERIES_BIBLE_PACK.md)
- [09_WORKFLOW_MODE_BUNDLES.md](09_WORKFLOW_MODE_BUNDLES.md)
- [10_FRAMEWORK_OVERLAYS.md](10_FRAMEWORK_OVERLAYS.md)
- [11_PUBLISHING_AND_SUBMISSION_PACK.md](11_PUBLISHING_AND_SUBMISSION_PACK.md)
