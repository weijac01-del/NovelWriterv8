# Instructions for Research Workflows

When working on files related to trend harvesting, ingestion, concept pipeline, or style capture:

## Context
Research workflows are upstream of everything else in the NovelWriter pipeline. The quality of trend signals, concept packets, and style palettes determines the quality of the Novel Spec, which determines the quality of the draft. Getting research right is more important than optimizing the writer.

## Rules
- **Provenance is mandatory.** Every research input must have source tracking and rights flags before it enters the system.
- **VCP scoring must use the defined rubric.** See `rubrics/vcp_scoring_rubric.md`. Do not invent ad-hoc scoring.
- **Originality safety is non-negotiable.** Style capture must produce parameterized palettes, not author imitation. See `governance/originality_safe_style_policy.md`.
- **Rights enforcement.** Materials with `rights:unknown` are `analysis_only`. Materials with `rights:restricted` are `blocked`. No exceptions without documented legal waiver.
- **Deduplication before indexing.** Content hashes for exact duplicates, similarity threshold for near duplicates.
- **Only approved sources for trend harvesting.** See `governance/trend_sources_policy.md`.

## Required Reading
Before working on research workflows, read:
1. `SYSTEM_WORKFLOW.md` (Stages 1–5)
2. `workflows/trend_harvester_workflow.md`
3. `workflows/ingestion_playbook.md`
4. `workflows/style_capture_workflow.md`
5. `workflows/concept_pipeline.md`
6. `governance/rights_provenance.md`
7. `governance/originality_safe_style_policy.md`
8. `rubrics/vcp_scoring_rubric.md`
