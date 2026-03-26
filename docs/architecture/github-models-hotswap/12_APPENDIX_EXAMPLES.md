# Appendix: Concrete Examples

## Example 1: ModelProfile YAML

```yaml
id: profile.openai.gpt41.premium
provider: github_models
provider_model_id: openai/gpt-4.1
display_name: OpenAI GPT-4.1
publisher: OpenAI
registry: azure-openai
availability_status: active
org_policy_status: allowed
environment_status: production_candidate

capabilities:
  supports_streaming: true
  supports_tool_calling: true
  supports_json_mode: false
  supports_structured_output: false
  supports_image_input: true
  supports_audio_input: true
  supports_multimodal_input: true

modalities:
  input: [text, image, audio]
  output: [text]

limits:
  max_input_tokens: 1048576
  max_output_tokens: 32768

performance_tier:
  quality_band: frontier
  latency_band: medium
  cost_band: high
  rate_limit_tier: high

routing_tags:
  - drafting
  - long_context
  - planning
  - premium

recommended_for_stages:
  - spec_generation
  - scene_drafting
  - chapter_assembly

disallowed_for_stages: []

fallback_group: premium_drafting_primary
health_status: healthy
```

## Example 2: StageRequirements YAML

```yaml
stage_id: scene_drafting
display_name: Scene Drafting
description: Generate a governed scene draft from scene packet plus locked upstream artifacts.

hard_requirements:
  min_input_tokens: 64000
  min_output_tokens: 6000
  required_input_modalities: [text]
  required_output_modalities: [text]
  requires_streaming: true
  requires_tool_calling: false
  requires_structured_output: false
  requires_json_mode: false

soft_preferences:
  preferred_quality_band: premium
  preferred_latency_band: medium
  preferred_cost_band: medium
  preferred_publishers: []
  preferred_tags:
    - drafting
    - long_context
  discouraged_tags:
    - eval_only

operational_policy:
  allow_manual_override: true
  allow_project_override: true
  allow_run_override: true
  allow_stage_override: true
  fallback_enabled: true
  fallback_order_strategy: quality_first

safety_policy:
  allow_preview_models: false
  allow_reasoning_verbose_models: true
  allow_shadow_models: true

artifact_policy:
  input_artifact_classes:
    - novel_spec
    - chapter_packet
    - scene_packet
    - continuity_ledger
  output_artifact_class: scene_draft
  must_preserve_locked_inputs: true
  requires_trace_record: true

evaluation_policy:
  required_evaluators:
    - coherence
    - groundedness
    - continuity_integrity
  requires_post_generation_review: true
  requires_auto_repair_candidate: false
```

## Example 3: Pseudocode router

```python
def route_model(stage_id: str, scope: RoutingScope) -> RoutingDecision:
    req = stage_requirements_repo.get(stage_id)
    catalog = model_registry.get_active_models()

    compatible = []
    rejected = []

    for model in catalog:
        reason = validate_model_against_stage(model, req, scope.policy)
        if reason is None:
            compatible.append(model)
        else:
            rejected.append({"provider_model_id": model.provider_model_id, "reason": reason})

    compatible = apply_policy_filters(compatible, scope)
    compatible = rank_candidates(compatible, req, scope.preferences)

    selected = resolve_override_or_default(compatible, scope)
    decision = persist_routing_decision(
        stage_id=stage_id,
        selected=selected,
        compatible=compatible,
        rejected=rejected,
        source=scope.selection_source,
    )
    return decision
```

## Example 4: Suggested repo file layout

```text
config/
  stage_requirements/
    concept_generation.yml
    spec_generation.yml
    scene_drafting.yml
    qa_review.yml
  model_profiles/
    publisher_defaults.yml
  provider_policies/
    github_models.yml

prompts/
  stages/
    concept_generation.prompt.yml
    spec_generation.prompt.yml
    scene_drafting.prompt.yml
    qa_review.prompt.yml

src/novelwriter/ai/
  catalog_models.py
  model_profiles.py
  stage_requirements.py
  router.py
  prompt_bindings.py
  traces.py
  github_models_catalog.py
  github_models_inference.py
```
