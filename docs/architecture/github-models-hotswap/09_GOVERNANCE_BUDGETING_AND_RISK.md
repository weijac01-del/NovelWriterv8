# Governance, Budgeting, and Risk

## Why this matters

GitHub Models is attractive because it offers centralized model access, comparisons, repo-native prompts, and organization-level controls.

But NovelWriter must treat model choice as a governed operational capability, not merely a UI preference.

## Governance layers

### Layer 1: Enterprise and organization restrictions
GitHub supports restricting which models or publishers are available to an organization.

NovelWriter must respect those restrictions automatically.

### Layer 2: Repository policy
A given deployment of NovelWriter may choose:
- allow only approved publishers
- block preview models in production
- restrict high-cost models
- require shadow evaluation before stage adoption

### Layer 3: Stage policy
Each stage can:
- ban preview models
- require long context
- forbid manual override
- require structured output

### Layer 4: Runtime safety policy
At execution time, route based on:
- current quota
- budget thresholds
- model health
- fallback eligibility

## Budget controls

### Required metrics
Track by:
- model
- stage
- project
- run
- environment
- user

### Required thresholds
- soft warning threshold
- hard stop threshold
- high-cost model approval gate
- per-run budget ceiling
- per-stage budget ceiling for experimentation

## Budget policy recommendations

### Production drafting
Permit premium models, but only with traceability and thresholds.

### Evaluation and comparisons
Prefer cheaper models where acceptable, unless stage quality demands premium evaluation.

### Shadow runs
Cap aggressively.

### Repair loops
Prefer balanced or lower-latency models unless repair quality demonstrably suffers.

## Preview and public-preview risk

GitHub documents key parts of GitHub Models as public preview and subject to change.

NovelWriter should therefore:
- keep provider abstraction intact
- maintain local normalized metadata and routing policy
- keep prompt assets portable
- avoid relying on undocumented provider behavior
- support feature flags for provider capabilities

## Content-filter risk

GitHub states that GitHub Models uses content filters that cannot be turned off within the GitHub Models experience.

NovelWriter should explicitly document this because it may affect fiction workflows, especially edgy or mature content scenarios.

## Governance deliverables

Recommended artifacts:
- `model_governance_policy.md`
- `allowed_models.yml`
- `stage_override_policy.yml`
- `budget_policy.yml`
- `provider_feature_flags.yml`

## Risk register

### Risk: provider metadata changes
Mitigation: normalized local schemas and snapshot history.

### Risk: model removed or restricted
Mitigation: fallback groups and sync alerts.

### Risk: preview behavior changes
Mitigation: production block or feature flag.

### Risk: uncontrolled cost growth
Mitigation: per-stage budget rules and usage dashboards.

### Risk: content filters affect outputs
Mitigation: documented limitations, fallbacks, and evaluation policies.

### Risk: manual override chaos
Mitigation: `StageRequirements` enforcement and audit logging.
