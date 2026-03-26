# Executive Summary

## Decision

NovelWriter should support **contract-aware hot-swapping** across GitHub Models.

That means a user can swap models at the:
- global level
- environment level
- project level
- run level
- stage level
- retry or repair level

But only among models that satisfy the requirements for the relevant workflow stage.

## Core principle

Hot-swapping must not mean “blindly choose any model from a dropdown.”

Instead, NovelWriter should expose only the models that are:
1. available through GitHub Models,
2. allowed by organization or repository policy,
3. compatible with the current stage’s capability contract,
4. within budget and rate policy,
5. acceptable for the artifact and control constraints of the current run.

## Why this design fits NovelWriter

The governing project packet defines NovelWriter as:
- variable-first
- artifact-first
- spec-first
- workflow-governed
- continuity-aware
- evaluation-aware
- revision-aware

That means the AI layer cannot be treated as a generic chat interface.

Every model call must be tied to:
- a workflow stage
- a governing artifact set
- a prompt contract
- a routing decision
- a trace record
- a downstream evaluation or approval path

## Why GitHub Models is a good fit

GitHub Models now provides:
- a model catalog API
- a chat-completions inference API
- prompt files stored as `.prompt.yml`
- side-by-side comparison tools
- evaluators such as similarity, relevance, groundedness, coherence, and fluency
- command-line evaluation support with `gh models eval`
- organization controls for allowed models and publishers
- billing and budget controls
- optional BYOK support in public preview for some custom model cases

These features make GitHub Models a strong substrate for NovelWriter’s provider layer.

## Strategic conclusion

GitHub Models solves:
- model availability discovery
- baseline inference access
- prompt versioning
- comparison workflows
- evaluation tooling
- organization policy and billing controls

GitHub Models does **not** solve the most important NovelWriter-specific problem:

How research, libraries, dictionaries, constraints, ledgers, and locked artifacts are selected, prioritized, normalized, and injected into generation and evaluation at the correct stage.

That remains NovelWriter’s core moat.

## Best immediate move

Build and adopt the following foundation first:

1. `ModelProfile`
2. `StageRequirements`
3. `RoutingDecision`
4. `CatalogModel`
5. `InferenceTrace`
6. `PromptBinding`
7. `PolicyLayer`
8. `ModelRouter`
9. `CatalogSyncService`

That gives NovelWriter safe hot-swapping, traceability, and future portability.
