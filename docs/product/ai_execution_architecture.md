# AI Execution Architecture

> Grounded in code at `src/novelwriter/ai/`. This document describes the actual implementation, not aspirational design.

---

## 1. AIExecutor Overview

**File:** `src/novelwriter/ai/executor.py`

`AIExecutor` is the single entry-point for all AI inference in the pipeline. It:
- Resolves the provider for each call via `AIProviderRegistry`
- Renders prompts from the `PromptRegistry`
- Captures every call as a structured `InferenceRecord`
- Persists records to disk when configured
- Tracks aggregate usage via `RunUsageSummary`

### Constructor

```python
AIExecutor(
    config: AILayerConfig | None = None,
    *,
    provider_registry: AIProviderRegistry | None = None,
    prompt_registry: PromptRegistry | None = None,
)
```

If registries are omitted, the executor auto-configures them based on `AILayerConfig.mode`.

---

## 2. Provider Abstraction

### Base ABC (`ai/providers/base.py`)

```python
class AIProvider(ABC):
    provider_id -> str           # Unique ID (e.g. "github-models", "mock-ai")
    model_name -> str            # Default model target
    complete(**kwargs) -> dict    # Returns {text, input_tokens, output_tokens, latency_ms, model, raw_metadata}
    is_available() -> bool       # Whether provider is configured and reachable
    supports_structured_output() -> bool  # Default: False
```

### GitHubModelsProvider (`ai/providers/github_models.py`)

| Property | Value |
|---|---|
| `provider_id` | `"github-models"` |
| Default model | `"gpt-4o-mini"` |
| API endpoint | `https://models.inference.ai.azure.com/chat/completions` |
| Auth | Bearer token from `$GITHUB_TOKEN` env var |
| Retry policy | Up to `max_retries` (default 2) with exponential backoff |
| Timeout | Configurable, default 120s |
| Structured output | Yes |

**Retry behavior:**
- HTTP 429 (rate limit): retry with `2^attempt` delay
- HTTP 5xx: retry with `2^attempt` delay
- Timeout: retry with 1s delay
- HTTP 401: raise immediately (no retry)

### MockAIProvider (`ai/providers/mock.py`)

| Property | Value |
|---|---|
| `provider_id` | `"mock-ai"` |
| Default model | `"mock-deterministic-v1"` |
| Availability | Always `True` |
| Latency | Simulated (default 25ms) |

Returns stage-aware deterministic responses keyed by `stage_hint`. Pre-defined mock responses exist for all 9 pipeline stages that return structured output:

| Stage Hint | Response Format |
|---|---|
| `concept_generation` | JSON — 3 concepts with title, logline, themes, risk_flags |
| `concept_evaluation` | JSON — scored evaluations with recommendation |
| `spec_generation` | JSON — full NovelSpec fields (title, genre, acts, characters, chapters) |
| `planning` | JSON — chapter outlines with word targets |
| `drafting` | Plain text — prose paragraph |
| `continuity_summary` | JSON — entities tracked, timeline events, issues |
| `qa_evaluation` | JSON — 5 checks with status/severity |
| `repair_plan` | JSON — repair actions with severity and targets |
| `input_normalization` | JSON — themes, characters, setting, conventions |

Token counts are estimated from message length (`len / 4`).

### Provider Registry (`ai/providers/registry.py`)

`AIProviderRegistry` manages instances and selection:
- `register(provider, default=True)` — adds to registry
- `get_available()` — returns first available, preferring default
- `get(provider_id)` — direct lookup
- `list_ids()` — sorted provider IDs

---

## 3. Provider Auto-Configuration

`AIExecutor._build_providers()` configures based on `AILayerConfig.mode`:

| Mode | Default Provider | Fallback |
|---|---|---|
| `AIMode.mock` | MockAIProvider | — |
| `AIMode.real` | GitHubModelsProvider | MockAIProvider |
| `AIMode.offline` | MockAIProvider | — |

In `real` mode, mock is always registered as fallback.

---

## 4. Prompt Registry and 12 YAML Definitions

**File:** `src/novelwriter/ai/prompts/registry.py`

`PromptRegistry` loads prompt definitions from YAML files in `ai/prompts/definitions/`. Each definition is a `PromptDefinition` model with:

| Field | Description |
|---|---|
| `prompt_id` | Unique identifier matching the YAML filename |
| `version` | Semantic version (e.g. `"v1.0"`) |
| `stage` | Pipeline stage this prompt serves |
| `system_template` | System message with `{variable}` interpolation |
| `user_template` | User message with `{variable}` interpolation |
| `output_format` | `"text"` or `"json"` |
| `variables` | List of expected variable names |

### The 12 Prompt Definitions

| # | Prompt ID | Stage | Output | Variables |
|---|---|---|---|---|
| 1 | `input_normalization` | input_normalization | json | `seed_idea` |
| 2 | `concept_generation` | concept_generation | json | `themes, characters, setting, genre_conventions` |
| 3 | `concept_evaluation` | concept_evaluation | json | `concepts_json` |
| 4 | `spec_generation` | spec_generation | json | `concept_json, target_word_count` |
| 5 | `planning` | planning | json | `spec_json` |
| 6 | `drafting` | drafting | text | `chapter_outline, previous_context, style_guide, chapter_number, total_chapters` |
| 7 | `continuity_summary` | continuity_summary | json | `chapter_text, existing_ledger_json` |
| 8 | `qa_evaluation` | qa_evaluation | json | `draft_summary, spec_json, continuity_json` |
| 9 | `repair_plan` | repair_plan | json | `qa_result_json, draft_summary` |
| 10 | `revision_developmental` | revision_developmental | json | `qa_result_json, spec_json, draft_summary, chapter_outlines_json` |
| 11 | `revision_continuity` | revision_continuity | json | `qa_result_json, spec_json, draft_summary, continuity_json` |
| 12 | `revision_line` | revision_line | json | `qa_result_json, spec_json, draft_summary, style_controls_json` |

### Rendering

`PromptRegistry.render(prompt_id, variables)` returns `(system_message, user_message)`. Uses `_SafeFormatDict` so missing variables render as `{variable_name}` rather than raising.

---

## 5. Stage-to-Prompt Mapping

The executor resolves prompts in `run_stage()` via `_resolve_prompt()`:

1. Look up `prompt_id` in registry → render templates with variables
2. If not found: build inline fallback — `"You are an expert novel-writing assistant. Current stage: {stage_name}."` with variables as key-value pairs

This ensures the executor never crashes on missing prompt definitions.

---

## 6. InferenceRecord Traceability

**File:** `src/novelwriter/ai/models.py`

Every AI call produces an `InferenceRecord`:

| Field | Type | Purpose |
|---|---|---|
| `record_id` | str | Unique `inf-{hex12}` identifier |
| `run_id` | str | Parent pipeline run linkage |
| `stage_name` | str | Pipeline stage that triggered the call |
| `provider_id` | str | Which provider handled it |
| `model_name` | str | Actual model used |
| `prompt_id` | str | Prompt definition identifier |
| `prompt_version` | str | Prompt version (default `"v1.0"`) |
| `input_payload` | str | Rendered user message sent to model |
| `output_payload` | str | Raw model response text |
| `parsed_result` | dict \| None | Structured output if JSON parsing succeeded |
| `status` | InferenceStatus | Outcome enum |
| `error_message` | str \| None | Error details if failed |
| `latency_ms` | int | Wall-clock latency |
| `input_tokens` | int | Prompt tokens |
| `output_tokens` | int | Completion tokens |
| `total_tokens` | int | Sum of input + output |
| `cost_estimate_usd` | float | Estimated cost |
| `timestamp` | str | ISO 8601 timestamp |

### InferenceStatus Enum

| Status | Meaning |
|---|---|
| `success` | Call completed successfully |
| `fallback_used` | Primary failed, mock succeeded |
| `provider_auth_failure` | Auth error (401) |
| `inference_failure` | General provider error |
| `parsing_failure` | Output parsing failed |
| `schema_failure` | Schema validation failed |
| `timeout` | Request timed out |
| `no_provider` | No provider available |

---

## 7. Fallback and Error Handling

### Fallback Logic (`run_stage`)

1. Call primary provider (from `get_available()`)
2. If primary returns non-success **and** `stage_config.fallback_to_mock is True` **and** primary was not already mock:
   - Log warning
   - Attempt same call via `"mock-ai"` provider
   - If mock succeeds → set status to `fallback_used`
   - Keep both records (failed primary + fallback)
3. If no provider available → return record with `no_provider` status

### Error Classification (`_call_provider`)

Catches `RuntimeError` and classifies:
- `"auth"` or `"401"` in message → `provider_auth_failure`
- `"timeout"` in message → `timeout`
- Everything else → `inference_failure`

All other exceptions → `inference_failure` with `"Unexpected error: ..."` message.

### Output Parsing

If `stage_config.output_parser` is not `"text"` or `"inline"`, the executor attempts `json.loads()` on the response. Failures are silently caught (`parsed_result` stays `None`).

---

## 8. Run Usage Tracking

`get_usage_summary(run_id="")` computes `RunUsageSummary`:

| Field | Aggregation |
|---|---|
| `total_calls` | Count of all records |
| `successful_calls` | Count where status is `success` or `fallback_used` |
| `failed_calls` | Everything else |
| `total_input_tokens` | Sum of all `input_tokens` |
| `total_output_tokens` | Sum of all `output_tokens` |
| `total_tokens` | Sum of all `total_tokens` |
| `total_latency_ms` | Sum of all `latency_ms` |
| `total_cost_usd` | Sum of all `cost_estimate_usd` |
| `stage_breakdown` | Per-stage dict of `{calls, tokens, latency_ms, cost_usd}` |

### Cost Estimation

Static method `_estimate_cost()` uses approximate GPT-4o-mini pricing:
- Input: $0.15 per 1M tokens
- Output: $0.60 per 1M tokens

### Record Persistence

When `AILayerConfig.persist_records` is `True` (default), each record is written to `{records_dir}/{record_id}.json` as pretty-printed JSON. Default directory: `06_EXPORTS/inference_records/`. Failures are logged at debug level and swallowed.

---

## 9. Configuration (`AILayerConfig`)

| Parameter | Default | Description |
|---|---|---|
| `mode` | `AIMode.mock` | Execution mode |
| `default_model` | `"gpt-4o-mini"` | Fallback model |
| `github_token_env` | `"GITHUB_TOKEN"` | Env var for auth token |
| `api_base_url` | `https://models.inference.ai.azure.com` | GitHub Models endpoint |
| `persist_records` | `True` | Write records to disk |
| `records_dir` | `06_EXPORTS/inference_records` | Persistence directory |
| `timeout_seconds` | `120` | HTTP timeout |
| `max_retries` | `2` | Retry count |

## 10. StageConfig

| Parameter | Default | Description |
|---|---|---|
| `stage_name` | — | Pipeline stage identifier |
| `model_id` | — | Model to use |
| `prompt_id` | — | Prompt definition to render |
| `temperature` | `0.7` | Sampling temperature (0.0–2.0) |
| `max_tokens` | `4096` | Max output tokens |
| `top_p` | `1.0` | Nucleus sampling (0.0–1.0) |
| `fallback_to_mock` | `True` | Enable mock fallback |
| `output_parser` | `"text"` | How to parse output |
