# Schema: StageRequirements

## Purpose

`StageRequirements` defines what a workflow stage needs from the model layer.

This schema is the key to safe hot-swapping.

Without it, users can select inappropriate models and silently degrade workflow integrity.

## Core rule

Every major NovelWriter workflow stage must have an explicit requirements contract.

## Canonical stage list

At minimum:
- `concept_generation`
- `concept_comparison`
- `concept_critique`
- `spec_generation`
- `spec_revision`
- `spec_validation`
- `arc_planning`
- `chapter_packet_generation`
- `scene_packet_generation`
- `scene_drafting`
- `chapter_assembly`
- `continuity_extraction`
- `continuity_conflict_analysis`
- `qa_review`
- `revision_planning`
- `repair_drafting`
- `export_cleanup`

## Canonical schema

```json
{
  "stage_id": "string",
  "display_name": "string",
  "description": "string",

  "hard_requirements": {
    "min_input_tokens": 0,
    "min_output_tokens": 0,
    "required_input_modalities": ["text"],
    "required_output_modalities": ["text"],
    "requires_streaming": false,
    "requires_tool_calling": false,
    "requires_structured_output": false,
    "requires_json_mode": false
  },

  "soft_preferences": {
    "preferred_quality_band": "balanced | premium | frontier",
    "preferred_latency_band": "low | medium | high",
    "preferred_cost_band": "low | medium | high",
    "preferred_publishers": ["string"],
    "preferred_tags": ["string"],
    "discouraged_tags": ["string"]
  },

  "operational_policy": {
    "allow_manual_override": true,
    "allow_project_override": true,
    "allow_run_override": true,
    "allow_stage_override": true,
    "fallback_enabled": true,
    "fallback_order_strategy": "quality_first | latency_first | cost_first | balanced"
  },

  "safety_policy": {
    "allow_preview_models": false,
    "allow_reasoning_verbose_models": true,
    "allow_shadow_models": false
  },

  "artifact_policy": {
    "input_artifact_classes": ["spec", "chapter_packet", "continuity_ledger"],
    "output_artifact_class": "scene_draft",
    "must_preserve_locked_inputs": true,
    "requires_trace_record": true
  },

  "evaluation_policy": {
    "required_evaluators": ["coherence", "groundedness"],
    "requires_post_generation_review": true,
    "requires_auto_repair_candidate": false
  }
}
```

## Hard vs soft requirements

### Hard requirements
A model must satisfy these to be selectable.

Examples:
- minimum context window
- required modality
- required streaming support
- required tool-calling support

### Soft preferences
Used to rank compatible candidates.

Examples:
- prefer premium quality for spec generation
- prefer lower latency for iterative repair
- prefer low-cost models for compare-only critique

## Recommended requirements by stage

### Concept generation
- High creative quality
- Moderate to high context
- No structured output hard requirement unless concept schema is strict
- Manual override allowed
- Preview models allowed only in experimentation mode

### Spec generation
- High instruction following
- Long context strongly preferred
- Structured output or schema discipline preferred
- Locked-upstream artifact preservation required
- Post-generation review required

### Scene drafting
- High narrative quality
- Strong long-context support
- Continuity artifact ingestion
- Streaming preferred
- Override allowed, but only among compatible drafting models

### Continuity extraction
- Reliable structured output strongly preferred
- Lower creative variance
- Determinism preferred
- Lower cost acceptable if extraction quality is stable

### QA review
- Compare-focused
- Structured scoring preferred
- Fast retry useful
- May use cheaper or specialized evaluator models if quality is adequate

### Repair drafting
- High instruction following
- Strong bounded-edit behavior
- Input lock preservation required
- Lower latency preferred for iteration loops

## Validation algorithm

A candidate model is selectable for a stage only if:
1. all hard requirements are met,
2. model is allowed by org and environment policy,
3. model is not explicitly disallowed for the stage,
4. budget and safety policy permit use.

If multiple models pass, ranking follows soft preferences.

## Strategic importance

This schema is what makes hot-swapping safe instead of chaotic.
