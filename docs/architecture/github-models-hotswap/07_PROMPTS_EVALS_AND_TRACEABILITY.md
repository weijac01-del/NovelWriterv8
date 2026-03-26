# Prompts, Evaluations, and Traceability

## Prompt philosophy

GitHub `.prompt.yml` support is a strong fit for NovelWriter because prompts can live as versioned repo artifacts.

But prompt files should be only one layer in the execution stack.

NovelWriter still needs to own:
- stage semantics
- artifact extraction
- variable assembly
- retrieval and injection policy
- review gates
- routing policy
- repair policy

## Recommended prompt binding schema

```json
{
  "binding_id": "string",
  "stage_id": "scene_drafting",
  "prompt_file_path": "prompts/stages/scene_drafting.prompt.yml",
  "prompt_name": "string",
  "prompt_version": "string",
  "expected_variables": [
    "novel_spec",
    "chapter_packet",
    "scene_packet",
    "continuity_ledger"
  ],
  "artifact_extractors": [
    "spec_summary_v1",
    "chapter_goals_v1",
    "continuity_constraints_v1"
  ],
  "response_contract": {
    "mode": "free_text | json | markdown",
    "schema_ref": "string | null"
  },
  "default_evaluators": [
    "coherence",
    "groundedness",
    "continuity_integrity"
  ]
}
```

## Prompt storage recommendation

Use repo-stored `.prompt.yml` for:
- stage prompt definitions
- comparison variants
- eval datasets
- regression prompt suites

Use NovelWriter-owned metadata for:
- stage mapping
- artifact contracts
- routing constraints
- lock policy
- prompt approval status

## Evaluation strategy

GitHub Models evaluations are useful for:
- model comparisons
- prompt variant comparisons
- stage-level regression checks
- pre-deployment validation

NovelWriter’s own evaluation layer should still own:
- continuity-specific checks
- artifact-faithfulness checks
- lock-preservation checks
- stage success criteria
- quality gating for pipeline progression

## Recommended evaluation stack by stage

### Prompt and model lab
Use GitHub evaluators for:
- similarity
- relevance
- groundedness
- coherence
- fluency
- LLM-as-judge comparisons

### Workflow gate
Use NovelWriter evaluators for:
- spec schema compliance
- continuity contradictions
- locked-constraint violations
- missing packet obligations
- repair necessity
- artifact lineage integrity

## InferenceTrace schema

```json
{
  "trace_id": "string",
  "run_id": "string",
  "stage_id": "string",
  "provider": "github_models",
  "provider_model_id": "string",
  "model_profile_id": "string",
  "routing_decision_id": "string",
  "prompt_binding_id": "string",
  "prompt_file_path": "string",
  "prompt_version": "string",
  "artifact_inputs": [
    {
      "artifact_id": "string",
      "artifact_type": "string",
      "artifact_version": "string"
    }
  ],
  "variables_hash": "string",
  "sampling_parameters": {},
  "request_started_at": "datetime",
  "request_finished_at": "datetime",
  "latency_ms": 0,
  "input_token_count": 0,
  "output_token_count": 0,
  "streamed": false,
  "status": "success | failed | fallback | cancelled",
  "failure_reason": "string | null"
}
```

## Why traceability matters

Without traceability, you cannot answer:
- which model drafted this scene
- which prompt version produced this spec
- which fallback produced the repair candidate
- whether a regression is prompt-related or model-related
- whether a review issue came from routing or generation

## Non-negotiable trace fields

At minimum, every generated artifact must be attributable to:
- model ID
- provider
- stage
- prompt file path
- prompt version
- routing decision
- artifact inputs
- timestamp
- token use
