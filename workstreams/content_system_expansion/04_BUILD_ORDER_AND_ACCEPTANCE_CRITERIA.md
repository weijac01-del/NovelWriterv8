# Build Order and Acceptance Criteria

## Purpose

This document defines the execution order for substantive content expansion and the criteria for calling a family complete enough for promotion or serious runtime use.

## Strategic rule

This work should be treated as a content product build, not as a cleanup pass.

Do not spread effort evenly across all content families.
Do not spend time polishing runtime wrappers before the canonical families are genuinely substantive.

---

## Priority order

### Priority 1

- `scene_lexicon_pack`
- `diction_pack`
- `voice_pack`
- `phrase_pattern_pack`
- `repair_precedents`

These are the families whose names imply depth but whose current promoted files are still relatively thin.

### Priority 2

- cross-family linking
- genre overlays
- tone overlays
- intensity overlays
- repair routing into heuristics and diagnostics

### Priority 3

- runtime presentation refinement
- picker UX
- search/retrieval tuning
- bundle reduction tuning

Runtime polish should not come first.

---

## Execution phases

### Phase 1: Freeze contracts

For each target family:
- finalize record contract
- finalize authoring rules
- finalize required vs optional fields
- finalize the minimum first-wave record count

### Phase 2: Build coverage matrices

For each target family:
- lock rows
- lock columns
- identify coverage gaps
- make sure the family cannot be completed by overfilling one narrow cluster

### Phase 3: Bulk canonical authoring

Author the real record libraries into the appropriate canonical/seed layers.

Rules:
- author the substance first
- do not build rich content directly into runtime bundles
- dedupe aggressively
- refuse pseudo-variety
- avoid records that are just renamings of each other

### Phase 4: Validation

For each family, validate:
- record count
- thickness standard
- variety standard
- machine-usability
- downstream usefulness
- internal consistency
- anti-pattern coverage

### Phase 5: Promotion

Only after a family is genuinely substantive should reduced runtime forms be promoted into:
- bundle summaries
- picker registries
- reference views
- selection metadata

---

## Acceptance criteria by family

### `scene_lexicon_pack`

A first-wave build is acceptable only if:
- it has at least 100 records
- it spans at least 10 distinct scene/environment families
- no single scene family exceeds 20 percent of the total corpus
- every record includes sensory, action, interaction, continuity, and pressure logic
- the family is no longer describable as just a scene-mode profile pack

### `diction_pack`

A first-wave build is acceptable only if:
- it has at least 12 real domain/subdomain records
- each domain has meaningful core/support/confusable depth
- the family contains distinct insider/narrator/dialogue patterns
- the family is no longer describable as one cross-domain semantic control object

### `voice_pack`

A first-wave build is acceptable only if:
- it has at least 24 archetype records
- archetypes are behaviorally distinct, not just relabeled
- each record contains cadence, lexical bias, status behavior, intimacy behavior, stress shift, and false-note signals
- the family is no longer describable as a single composite voice profile

### `phrase_pattern_pack`

A first-wave build is acceptable only if:
- it has at least 80 pattern records
- it spans at least 10 pattern families
- no one interaction family dominates the corpus
- the patterns remain abstraction-only and originality-safe
- the family is no longer describable as a few generic scaffolds

### `repair_precedents`

A first-wave build is acceptable only if:
- it has at least 50 precedents
- it spans at least 10 defect categories
- each category has meaningful severity handling
- records distinguish surgical fix cases from regeneration cases
- the family is no longer describable as a tiny seed set

---

## Cross-family acceptance rules

A family should not be marked ready if any of the following are true:
- the record count target is missed
- most records are just labels plus one sentence
- variety is fake or shallow
- the family does not change downstream behavior in a clear way
- the family still depends on implied depth not present in the actual records

---

## Anti-fake-completion rules

Do not count any of the following as substantive expansion:
- wrapper files
- runtime summaries
- registries or index entries
- one composite file pretending to be a library
- dozens of nearly duplicate records
- metadata inflation without record depth

Completion means actual record depth, record diversity, and operational usefulness.

---

## Recommended build order

1. freeze contracts
2. freeze coverage matrices
3. bulk author canonical records
4. validate richness/coverage
5. promote reduced forms into runtime layers

That order is mandatory if the repo is going to become materially richer rather than merely more decorated.
