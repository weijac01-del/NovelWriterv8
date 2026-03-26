# Frontend and Control Plane Design

## UX objective

Make model hot-swapping visible, safe, understandable, and traceable.

The UI must preserve NovelWriter’s artifact-first workflow and avoid becoming a generic “pick any model” interface.

## Where model controls belong

### 1. Settings: global defaults
- default model family per stage class
- allowed preview model behavior
- cost and latency preference
- org restrictions summary

### 2. Project settings
- project-level model policy
- preferred drafting family
- preferred planning family
- override permissions

### 3. Run creation flow
- optional run-wide override
- explanation of compatibility constraints
- preview of selected stage defaults

### 4. Stage detail pane
- actual selected model
- why it was selected
- fallback chain
- prompt version
- traceability link
- evaluation results

### 5. Manual override dialog
Show:
- compatible models
- best match badge
- cheaper alternative badge
- faster alternative badge
- blocked models with reasons

## Required UI artifacts

### Model badge
For every AI-backed stage output, show:
- display name
- publisher
- quality/cost/latency band
- trace details link

### Routing rationale panel
Show:
- selected by default or override
- stage requirements summary
- rejected candidate reasons
- fallback status if used

### Compare models panel
Allow stage-level side-by-side evaluation in non-destructive mode.

### Audit trail panel
For a generated artifact, show:
- prompt file
- prompt version
- model
- token counts
- latency
- evaluation results
- rerun options

## UX rules

### Good rule
Default to safe choices.

### Better rule
Explain why a model is or is not available.

### Required rule
Do not let the UI imply that all models are interchangeable.

## Suggested screens

### Admin / Model Registry
- synced model catalog
- current allow/block state
- performance labels
- notes
- health state
- last sync status

### Stage Policy Editor
- per-stage requirements
- per-stage defaults
- fallback policy
- manual override policy

### Run Inspector
- every stage’s chosen model
- whether primary or fallback used
- cost and latency summary
- compare rerun option

## Control-plane API endpoints

Suggested endpoints:
- `GET /api/models/catalog`
- `GET /api/models/profiles`
- `POST /api/models/catalog/sync`
- `GET /api/stages/requirements`
- `PUT /api/stages/{stage_id}/requirements`
- `GET /api/routing/decision/{decision_id}`
- `POST /api/runs/{run_id}/stage/{stage_id}/override-model`
- `GET /api/traces/inference/{trace_id}`

## Frontend acceptance criteria

- user can see selected model for every AI stage
- user can override model only where permitted
- incompatible models are explained, not hidden without explanation
- fallback events are visible
- every generated artifact links to its inference trace
