# Implementation Plan and KPIs

## Objective

Ship safe hot-swapping across GitHub Models for NovelWriter without compromising the workflow-governed architecture.

## Delivery phases

### Phase 1: Foundations
Build:
- `CatalogModel`
- `ModelProfile`
- `StageRequirements`
- `RoutingDecision`
- `InferenceTrace`
- `PromptBinding`

Code deliverables:
- local schemas
- persistence layer
- migration files
- admin read APIs

### Phase 2: Catalog sync and registry
Build:
- GitHub catalog sync
- normalization logic
- org-policy ingestion
- model registry UI

Code deliverables:
- `CatalogSyncService`
- sync job
- admin catalog screen
- compatibility matrix

### Phase 3: Router and stage binding
Build:
- stage requirements service
- candidate filtering
- ranking and fallback
- routing decision persistence

Code deliverables:
- `ModelRouter`
- policy engine
- override validation
- stage compatibility tests

### Phase 4: Inference integration
Build:
- GitHub inference client
- prompt binding resolution
- trace capture
- fallback invocation

Code deliverables:
- provider adapter
- trace persistence
- stage execution refactors
- retry and fallback tests

### Phase 5: UI controls
Build:
- model registry admin screen
- stage policy editor
- run inspector
- stage override dialog
- inference trace viewer

Code deliverables:
- frontend screens
- API wiring
- UX validations
- component tests

### Phase 6: Evaluation and experimentation
Build:
- GitHub eval integration
- stage compare mode
- shadow runs
- model experiment reports

Code deliverables:
- compare APIs
- evaluation traces
- regression dataset support
- reporting screens

## Specific code changes recommended for the current repo

### Backend
- add `src/novelwriter/ai/catalog_models.py`
- add `src/novelwriter/ai/model_profiles.py`
- add `src/novelwriter/ai/stage_requirements.py`
- add `src/novelwriter/ai/router.py`
- add `src/novelwriter/ai/traces.py`
- add `src/novelwriter/ai/github_models_catalog.py`
- add `src/novelwriter/ai/github_models_inference.py`
- add `src/novelwriter/ai/prompt_bindings.py`

### Config and schemas
- add `config/stage_requirements/*.yml`
- add `config/model_profiles/*.yml`
- add `config/provider_policies/github_models.yml`

### Frontend
- add model registry page
- add per-stage override dialog
- add inference trace panel
- add stage routing rationale card

### Tests
- unit tests for schema validation
- router tests
- catalog normalization tests
- override validation tests
- trace persistence tests
- stage-level integration tests
- UI tests for blocked versus compatible model choices

## KPIs

### Routing correctness
- 100 percent of AI-backed stages have explicit `StageRequirements`
- 100 percent of model selections produce persisted `RoutingDecision`
- 100 percent of generated artifacts have `InferenceTrace`
- 0 silent model substitutions

### Safety and governance
- 100 percent of incompatible override attempts blocked with explanation
- 100 percent of org-blocked models excluded from compatible choices
- 100 percent of production runs respect preview-model policy

### Observability
- 100 percent of AI-generated artifacts display model and prompt lineage
- 100 percent of fallback executions visible in run history
- median routing decision visibility under 1 click from artifact detail

### Product quality
- model override success rate greater than 95 percent on compatible choices
- no core stage regression caused by manual hot-swap in acceptance suite
- stage-level compare mode available for at least concept, spec, drafting, and QA

### Operational
- catalog sync success rate greater than 99 percent over rolling 7 days
- stale catalog age below 24 hours in production
- budget overrun incidents reduced to 0 after policy launch
