# Routing and Hot-Swap Policy

## Goal

Allow flexible model switching without sacrificing workflow correctness.

## Routing hierarchy

NovelWriter should resolve model choice in this order:

1. hard stage compatibility
2. org or repository policy
3. environment policy
4. project-level defaults
5. stage-level defaults
6. run-level override
7. manual user override
8. fallback chain if selected model fails

## Override scope model

### Global default
Repository-wide or deployment-wide preferred model per stage class.

### Environment override
Different defaults for:
- local dev
- staging
- production

### Project override
A project can choose a drafting family or planning family.

### Run override
A single run can swap a model for experimentation or retry.

### Stage override
Most granular override. Strongest user-facing control.

## Allowed override rule

An override is accepted only if:
- candidate model is catalog-present
- candidate model is org-allowed
- candidate model meets stage hard requirements
- candidate model is not blocked by safety or budget rules

## Fallback strategy

Each stage should have at least:
- primary model
- secondary fallback
- tertiary fallback

Fallback groups should be defined semantically, not by arbitrary ranking.

Example:
- `premium_drafting_primary`
- `balanced_drafting_backup`
- `fast_retry_backup`

## Routing decision schema

```json
{
  "decision_id": "string",
  "stage_id": "scene_drafting",
  "selected_model_profile_id": "string",
  "selected_provider_model_id": "string",
  "selection_source": "default | project_override | run_override | stage_override | fallback",
  "compatible_candidates": ["string"],
  "rejected_candidates": [
    {
      "provider_model_id": "string",
      "reason": "insufficient_context | policy_blocked | preview_disallowed | budget_blocked"
    }
  ],
  "routing_rationale": {
    "hard_requirements_passed": true,
    "quality_match_score": 0.0,
    "latency_match_score": 0.0,
    "cost_match_score": 0.0,
    "policy_score": 0.0
  },
  "fallback_depth": 0,
  "created_at": "datetime"
}
```

## UI behavior for hot-swap

### Good behavior
Show only compatible models by default.

### Better behavior
Allow “show incompatible models” toggle for admins, but mark them:
- blocked by context
- blocked by org policy
- blocked by preview policy
- blocked by required capability
- blocked by budget rule

### Required behavior
Never silently coerce to a different model without logging the routing decision.

## Shadow mode

NovelWriter should support optional shadow comparison:
- primary model generates official output
- secondary model runs in background for comparison
- results feed evaluation data
- no artifact change occurs automatically

This is the cleanest way to improve routing over time.

## Anti-patterns to avoid

- One global model dropdown for the entire app
- Hard-coding model IDs into workflow code
- Allowing incompatible manual overrides
- Hiding fallbacks from trace logs
- Letting front-end UI present all models equally without stage qualification
