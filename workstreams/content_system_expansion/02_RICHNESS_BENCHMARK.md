# Richness Benchmark

## Purpose

This document defines what counts as a substantively mature content family.

The benchmark exists because several repo-side pack names imply deep content libraries even where the current promoted files are still relatively thin.

## Gold-standard model

The structural gold standard is the governed `fiction_bundle` family.

That family works because its entries are not just labels or summaries. They carry:
- a definition
- a construct kind
- an abstraction level
- a support-strength judgment
- signals/cues
- negative indicators
- linked constructs
- optional and required fields
- repair implications
- provenance

The benchmark for future families is not just "more records." It is "records with real operational depth."

---

## Family maturity standard

A family is mature only if it satisfies all four dimensions below.

### 1. Record count

Minimum first-wave targets:

- `scene_lexicon_pack`: 100+ records
- `diction_pack`: 12+ domain/subdomain records
- `voice_pack`: 24+ archetype records
- `phrase_pattern_pack`: 80+ pattern records
- `repair_precedents`: 50+ precedent records

### 2. Record thickness

Each record should contain:
- a real definition
- at least 3 to 5 usage cues or equivalent
- at least 2 negative indicators or failure signals
- at least 2 linked constructs or related records
- a genuine repair implication or downstream-use note
- provenance/support-strength metadata

A record that is just a label plus one sentence does not count as mature content.

### 3. Variety

A family fails richness if most records cluster in one narrow mode.

Examples:
- `scene_lexicon_pack` cannot be mostly dialogue-exchange records
- `diction_pack` cannot be one cross-domain semantic blob
- `voice_pack` cannot be one composite archetype
- `phrase_pattern_pack` cannot be five variants of the same confrontation move
- `repair_precedents` cannot be a handful of continuity fixes only

### 4. Operational usefulness

A downstream AI system should be able to use the family for one or more of:
- prompt shaping
- retrieval/selection
- diagnostics
- repair
- controlled generation
- constraint enforcement

If a family mostly produces metadata that changes no meaningful behavior, it is still thin.

---

## Richness scoring model

Score each family from 0 to 5 on each dimension:

1. record count
2. record thickness
3. variety
4. machine-usability
5. downstream impact

### Interpretation

- `22–25`: mature
- `18–21`: strong but still expandable
- `12–17`: partial / uneven
- `0–11`: seed-stage or thin

A family should not be presented as substantively mature below 18/25.

---

## Minimum acceptance standard by family

### `scene_lexicon_pack`

Must not just be scene-mode profiles.

Must cover:
- environment families
- sensory logic
- action affordances
- interaction affordances
- pressure profiles
- continuity hazards
- genre overlays

### `diction_pack`

Must not just be one register-governance object.

Must cover:
- multiple domains/subdomains
- insider vs narrator vs dialogue patterns
- confusable/taboo handling
- density rules
- translation-for-reader logic

### `voice_pack`

Must not just be one composite voice setting.

Must cover:
- multiple archetypes
- cadence variance
- status and intimacy behavior
- stress shifts
- false-note handling

### `phrase_pattern_pack`

Must not just be a handful of abstract scaffolds.

Must cover:
- varied pattern families
- different relational dynamics
- escalation and nonresolution shapes
- originality constraints
- negative-indicator logic

### `repair_precedents`

Must not just be a tiny starter list.

Must cover:
- multiple defect categories
- multiple severities
- surgical fix paths
- regeneration thresholds
- validation checks
- escalation rules

---

## Failure conditions

A family should be treated as thin if any of the following are true:
- it has a promising pack name but only one or two records
- its records are mostly metadata wrappers
- it lacks meaningful variety
- it cannot change downstream behavior in a specific way
- it depends on implied depth that is not present in the final promoted files

---

## Practical use

This benchmark is for:
- deciding whether a family is still seed-stage
- setting bulk authoring targets
- deciding promotion readiness
- preventing fake completion

Do not mark a family complete merely because a file exists, or because a runtime wrapper can surface it.
