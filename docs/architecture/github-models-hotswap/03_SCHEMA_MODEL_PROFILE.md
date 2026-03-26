# Schema: ModelProfile

## Purpose

`ModelProfile` is NovelWriter’s internal model abstraction.

It sits above raw GitHub catalog records and below workflow routing.

It translates raw provider metadata into a stable internal contract that the rest of NovelWriter can rely on, even if GitHub changes field names, capabilities, or availability.

## Why not use GitHub catalog records directly?

Because NovelWriter needs more than raw provider metadata.

It needs:
- workflow-safe naming
- quality positioning
- use-case guidance
- policy metadata
- operational status
- fallback grouping
- override eligibility
- routing tags
- review notes
- internal lifecycle state

## Canonical schema

```json
{
  "id": "string",
  "provider": "github_models",
  "provider_model_id": "string",
  "display_name": "string",
  "publisher": "string",
  "registry": "string | null",
  "version": "string | null",
  "summary": "string | null",
  "html_url": "string | null",

  "availability_status": "active | preview | deprecated | disabled | unavailable",
  "org_policy_status": "allowed | blocked | restricted | shadow_only",
  "environment_status": "dev_only | nonprod | production_candidate | production_blocked",

  "capabilities": {
    "supports_streaming": true,
    "supports_tool_calling": false,
    "supports_json_mode": false,
    "supports_structured_output": false,
    "supports_image_input": false,
    "supports_audio_input": false,
    "supports_multimodal_input": false
  },

  "modalities": {
    "input": ["text"],
    "output": ["text"]
  },

  "limits": {
    "max_input_tokens": 0,
    "max_output_tokens": 0
  },

  "performance_tier": {
    "quality_band": "economy | balanced | premium | frontier",
    "latency_band": "low | medium | high | variable",
    "cost_band": "low | medium | high | variable",
    "rate_limit_tier": "low | medium | high | unknown"
  },

  "routing_tags": [
    "drafting",
    "planning",
    "evaluation",
    "repair",
    "long_context",
    "fast_retry"
  ],

  "recommended_for_stages": [
    "concept_generation",
    "spec_generation",
    "chapter_drafting"
  ],

  "disallowed_for_stages": [
    "continuity_extraction"
  ],

  "fallback_group": "string | null",
  "health_status": "healthy | degraded | failing | unknown",

  "notes": {
    "strengths": ["string"],
    "weaknesses": ["string"],
    "routing_cautions": ["string"]
  },

  "source_of_truth": {
    "catalog_snapshot_id": "string",
    "last_synced_at": "datetime"
  }
}
```

## Required fields

### `provider_model_id`
This must match the GitHub model identifier, for example:
- `openai/gpt-4.1`

### `availability_status`
Internal lifecycle status, not merely provider availability.

### `org_policy_status`
Needed because GitHub allows organizations to restrict available models and publishers.

### `performance_tier`
Needed because stage routing should usually select by policy bands, not direct model names.

### `routing_tags`
NovelWriter-specific semantic tags used by the router.

## Derived fields

The following fields can be computed from GitHub catalog metadata plus local policy:

- `supports_streaming`
- `supports_tool_calling`
- `supports_multimodal_input`
- `max_input_tokens`
- `max_output_tokens`
- `rate_limit_tier`

The following fields should be NovelWriter-owned, not computed blindly:
- `quality_band`
- `latency_band`
- `cost_band`
- `recommended_for_stages`
- `disallowed_for_stages`
- `routing_cautions`
- `fallback_group`

## Recommended storage strategy

Store both:
1. raw `CatalogModel` snapshots
2. normalized `ModelProfile` records

This preserves auditability while keeping routing stable.

## Practical guidance

Do not expose raw GitHub model IDs as the only user-facing abstraction.

Expose:
- display name
- publisher
- stage suitability
- context window class
- cost/latency band
- caution flags
- approval status

That makes hot-swapping safe and understandable.
