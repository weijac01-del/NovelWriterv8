# Acceptance Tests and Operations

## Acceptance standard

NovelWriter’s hot-swap integration is complete only when:
- model choice is stage-aware
- routing is policy-aware
- overrides are safely constrained
- traces are complete
- UI is intelligible
- evaluations support comparison
- fallbacks are visible
- docs match reality

## Acceptance tests

### A. Catalog sync
1. Sync against GitHub catalog.
2. Persist raw model snapshots.
3. Normalize to internal `ModelProfile`.
4. Show changed and removed models.
5. Alert on profile invalidation.

Pass criteria:
- sync completes
- profiles generated
- removed models marked unavailable, not silently deleted

### B. Stage compatibility
For each core stage:
1. load requirements
2. compute compatible candidates
3. verify each candidate meets hard requirements
4. verify blocked models are annotated

Pass criteria:
- no incompatible model appears as selectable

### C. Override validation
1. choose compatible model
2. verify override succeeds
3. choose incompatible model
4. verify override blocked with explicit reason

Pass criteria:
- no unsafe override accepted

### D. Fallback routing
1. primary model fails
2. fallback candidate selected
3. trace captures fallback depth and reason

Pass criteria:
- run continues if policy allows
- fallback visible in UI and logs

### E. Traceability
1. run stage
2. inspect output artifact
3. verify model, prompt, routing decision, tokens, and timestamp visible

Pass criteria:
- full trace chain present

### F. Compare mode
1. run same stage with two models
2. capture outputs
3. attach evaluator results
4. leave canonical artifact unchanged until chosen

Pass criteria:
- side-by-side comparison possible without destructive mutation

### G. Budget policy
1. simulate low-budget threshold
2. attempt expensive model routing
3. verify block or downgrade according to policy

Pass criteria:
- budget policy enforced deterministically

## Operational runbooks

### Runbook: model disappears from catalog
- mark unavailable
- invalidate future routing
- preserve trace history
- suggest fallback migration

### Runbook: org policy newly blocks model
- remove from selectable set
- warn on projects using the model
- require remapping for defaults

### Runbook: preview model moved to production candidate
- re-evaluate profile
- require approval workflow before enabling globally

### Runbook: inference failures spike
- degrade model health
- prefer fallback group
- surface alert in admin UI

## Monitoring metrics

- catalog sync age
- routing failure rate
- override rejection rate
- fallback rate by stage
- token consumption by stage and model
- latency by stage and model
- compare-mode usage rate
- evaluation pass rate by stage/model pair
