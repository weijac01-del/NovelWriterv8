# Instructions for Runtime / Orchestration Code

When working on files in `src/novelwriter/`:

## Context
The runtime implements the NovelWriter pipeline: context engineering, graph orchestration, scene generation, evaluation, repair, continuity ledger, and editorial control. Every runtime component must respect the pipeline architecture.

## Rules
- **Spec locking is non-negotiable.** The draft engine must verify that a locked spec exists before generating any prose. Never bypass this check.
- **QA gates must block, not warn.** Failed QA checks should prevent pipeline progression, not just log warnings.
- **Continuity ledger updates use propose → validate → commit.** Do not write facts directly; use the structured update protocol.
- **Traceability is required.** Every generation call must log spec reference, style palette, generation parameters, and retry count.
- **Bounded regeneration only.** Failed chapters are regenerated within spec constraints — the spec is never changed during drafting.
- **Immutable outputs.** Draft artifacts are write-once. Revisions create new version files.

## Required Reading
Before making runtime changes, read:
1. `PRODUCT_FOUNDATION.md` (product architecture and non-negotiable principles)
2. `SYSTEM_WORKFLOW.md` (pipeline stages — especially Stages 9–12)
3. `workflows/draft_engine_chapter_loop.md`
4. `workflows/continuity_update_rules.md`
5. `governance/drafting_logging_and_traceability.md`
