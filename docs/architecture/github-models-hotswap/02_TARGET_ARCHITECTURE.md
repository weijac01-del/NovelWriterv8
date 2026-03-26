# Target Architecture

## Architectural objective

Introduce GitHub Models as the default provider backend while preserving NovelWriter’s internal orchestration contract.

## High-level layers

### 1. Workflow layer
NovelWriter-native stages such as:
- concept generation
- concept critique
- spec generation
- spec validation
- planning
- chapter packet generation
- scene packet generation
- drafting
- continuity extraction
- QA
- revision planning
- repair drafting
- export cleanup

This remains the canonical application layer.

### 2. Stage contract layer
Defines what a stage requires:
- context size
- supported modalities
- structured output needs
- latency and cost targets
- streaming needs
- tool-calling requirements
- determinism preferences
- safety/risk policy
- fallback policy

This layer is encoded through `StageRequirements`.

### 3. Routing layer
Selects the appropriate model for a stage based on:
- stage requirements
- current catalog availability
- org allow-list
- environment policy
- project overrides
- run overrides
- budget policy
- latency/cost policy
- fallback order

This layer produces a `RoutingDecision`.

### 4. Prompt binding layer
Maps a stage to:
- one or more `.prompt.yml` prompt configs
- variable-injection rules
- artifact extraction rules
- prompt version
- evaluator set
- expected response format

This layer produces a `PromptBinding`.

### 5. Provider layer
Responsible for:
- catalog sync
- inference call formatting
- streaming or non-streaming execution
- retry policy
- error normalization
- quota awareness
- response normalization

The default provider implementation is `GitHubModelsProvider`.

### 6. Traceability and observability layer
Persists:
- chosen model
- candidate models considered
- prompt file and version
- artifact inputs
- stage configuration
- token use
- latency
- routing rationale
- evaluation results
- retry chain
- repair chain

This layer produces `InferenceTrace` and `EvaluationTrace`.

## Canonical design rule

NovelWriter stages route through the internal AI layer.
The internal AI layer routes to GitHub Models.
The repo never hard-codes workflow logic directly to a single external model.

## Recommended component map

### Core services
- `CatalogSyncService`
- `ModelRegistryService`
- `StageRequirementsService`
- `PromptBindingService`
- `ModelRouter`
- `InferenceOrchestrator`
- `EvaluationOrchestrator`
- `BudgetPolicyService`
- `FeatureFlagService`

### Storage entities
- `catalog_models`
- `model_profiles`
- `stage_requirements`
- `routing_policies`
- `prompt_bindings`
- `inference_traces`
- `evaluation_traces`
- `model_overrides`
- `model_health_snapshots`

## Provider abstraction

### Required provider interface
```python
class ProviderCatalog(Protocol):
    def sync_catalog(self) -> list[CatalogModel]: ...

class ProviderInference(Protocol):
    def infer(self, request: InferenceRequest) -> InferenceResponse: ...
    def stream(self, request: InferenceRequest) -> Iterator[InferenceChunk]: ...

class ProviderEvaluation(Protocol):
    def run_eval(self, request: EvalRequest) -> EvalResponse: ...
```

### GitHub-specific implementation classes
- `GitHubModelsCatalogClient`
- `GitHubModelsInferenceClient`
- `GitHubPromptRepositoryAdapter`
- `GitHubModelsEvalAdapter`

## Data flow

### Catalog sync flow
1. Poll GitHub Models catalog API.
2. Normalize returned model metadata.
3. Upsert into local `catalog_models`.
4. Recompute compatibility against `StageRequirements`.
5. Update candidate lists and health state.
6. Invalidate or warn on deprecated model bindings.

### Inference flow
1. Stage begins.
2. Stage requirements loaded.
3. Candidate models filtered from local catalog cache.
4. Policy layers applied.
5. Prompt binding selected.
6. Routing decision created.
7. Inference request sent through provider.
8. Response normalized and persisted.
9. Evaluation attached.
10. Artifact updated or review gate opened.

### Override flow
1. User selects project/run/stage override.
2. Router validates compatibility.
3. If valid, override is applied and persisted.
4. If invalid, UI blocks selection and shows why.

## Core architectural decision

Treat `model id` as data, not code.
Treat `stage requirements` as policy, not incidental logic.
Treat GitHub catalog metadata as an input to routing, not the sole router.
