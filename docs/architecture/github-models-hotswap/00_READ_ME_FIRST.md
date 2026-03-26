# NovelWriter GitHub Models Hot-Swap Design Bundle

This bundle defines a production-oriented design for making NovelWriter hot-swappable across GitHub Models while preserving the project's variable-first, artifact-first, spec-first architecture.

## What this bundle covers

- a concrete target architecture
- the `ModelProfile` schema
- the `StageRequirements` schema
- stage-to-model routing logic
- GitHub Models catalog sync design
- prompt and evaluation integration
- UI and control-plane behavior
- governance, safety, and budgeting
- rollout plan, milestones, KPIs, and acceptance tests
- implementation guidance for the current NovelWriter repo

## What this bundle does not do

- editorial-intelligence expansion
- scene lexicon or diction-pack creation
- generic AI-app redesign
- replacing NovelWriter’s orchestration layer with GitHub Models itself

## Recommended reading order

1. `01_EXECUTIVE_SUMMARY.md`
2. `02_TARGET_ARCHITECTURE.md`
3. `03_SCHEMA_MODEL_PROFILE.md`
4. `04_SCHEMA_STAGE_REQUIREMENTS.md`
5. `05_ROUTING_AND_HOTSWAP_POLICY.md`
6. `06_GITHUB_MODELS_INTEGRATION.md`
7. `07_PROMPTS_EVALS_AND_TRACEABILITY.md`
8. `08_FRONTEND_AND_CONTROL_PLANE.md`
9. `09_GOVERNANCE_BUDGETING_AND_RISK.md`
10. `10_IMPLEMENTATION_PLAN_AND_KPIS.md`
11. `11_ACCEPTANCE_TESTS_AND_OPERATIONS.md`
12. `12_APPENDIX_EXAMPLES.md`
13. `13_SOURCES.md`

## Design stance

GitHub Models should be the default provider substrate for NovelWriter, not the whole AI architecture.

NovelWriter should retain its own:
- stage model
- artifact contracts
- routing policy
- trace records
- evaluation policy
- review gates
- bounded regeneration rules

GitHub Models should supply:
- model catalog
- inference API
- prompt files
- model comparison
- evaluations
- organization controls
- billing controls
