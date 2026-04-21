# Validator Redesign — Foundation Stack for Final Scene-Lexicon Rewrite

## Purpose

This document replaces the narrow corrective-pass framing with a durable, mutation-resistant validator stack for the final rewrite PR.

This stack is for **staging quality control** and intentionally fails open to manual review when uncertain.

## Principles

1. **Layered detection, not single probes.**
2. **Mutation-aware coverage.** Every detector class must have a sibling detector for paraphrase/mold evolution.
3. **Fail-open semantics.** Unknown/uncertain outputs become `manual_review_required`, never implicit pass.
4. **Per-field and global scoring.** Field-level passes cannot hide global mold monoculture.

---

## Layer map

### L1. Contract and structure checks (deterministic)
- JSON parse, required fields, field type checks, list lengths.
- Supported use-case presence in `downstream_uses`.
- Detect empty/near-empty strings and null-like placeholders.

### L2. Exact repeated sentence reuse (deterministic)
- Sentence splitting on targeted narrative/editorial fields.
- Count any sentence above configurable length threshold.
- Flag if sentence appears in 2+ records where threshold is strict.

### L3. Clause-system detection (heuristic + deterministic features)
- Normalize syntax signatures (function words, punctuation skeleton, dependency-shape proxy).
- Detect recurring clause programs with lexical slot substitution.
- Score by recurrence peaks within field and globally.

### L4. Plain-English mold family detection (heuristic)
- Phrase-family detector for scaffolding intros and editorial macro stems.
- Includes canonical seed phrases and embedding-neighbor expansion.
- Tracks recurrence for stems such as:
  - "Treat this [family subtype] record as unready if..."
  - "For this [family subtype] revision..."
  - "Flag any [family subtype] passage where..."
  - "Use this [family subtype] entry to..."
  - "Aim [family subtype] revision effort at..."

### L5. Family+subtype repetition crutch detection (deterministic)
- Measure repeated co-occurrence patterns where `[scene_family, subtype]` labels anchor identical editorial sentence programs.
- Penalize records where label substitution is the primary source of variance.

### L6. Residue corruption detection (deterministic lint + heuristic)
- Fragment-tail checks (dangling determiners/prepositions, clipped clauses).
- Malformed punctuation/terminal checks.
- “Prompt residue” signatures (meta-instruction leakage, abrupt template shards).

### L7. Scaffolding-register detection (heuristic)
- Classify fields by register:
  - authored scene-craft guidance
  - editorial macro scaffolding
  - synthetic/codeword residue
- Trigger review when macro/scaffold register dominates a field family.

### L8. Hotspot pair review (deterministic selection + manual review)
- Always sample:
  - top collision-score same-family pairs
  - top collision-score same-subtype pairs
  - top residue-lint and scaffolding-register outliers
- Human reviewer confirms whether differences are causal vs lexical.

### L9. Global cross-record mold review (deterministic + manual)
- Build global mold index for all targeted fields.
- Report top repeated starter programs, clause signatures, and register clusters.
- Requires explicit human sign-off if macro dominance exceeds threshold.


### L10. Gold exemplar integrity checks (deterministic + manual)
- Ensure exemplar records do not repeat `definition` = `narrative_function` = `emotional_pressure_profile.baseline`.
- Ensure exemplar `linked_constructs` contains no placeholder IDs.
- Measure exemplar field richness floors for sensory/action/interaction/continuity and downstream/repair guidance.
- Require manual sign-off that exemplars are anchor-quality rather than scaffold variants.


### L11. Foundation artifact anti-template checks (deterministic + heuristic)
- Scan `pair_brief_matrix.json` for matrix-wide review-failure sentence molds.
- Detect subtype-template leakage inside `interaction_only` fields across families.
- Detect slot-swapped `must_not_sound_like` programs where only family/subtype tokens change.
- Enforce minimum structural diversity in `interaction_only` fields (`pair_specific_wrong_version`, `pair_specific_revision_trigger`, `pair_specific_downstream_check`, `pair_specific_continuity_debt`).
- Fail open to manual review if matrix uniqueness is high but interaction-layer semantic diversity is low.

---

## Deterministic vs heuristic check map

## Deterministic checks
- L1 contract/type checks
- L2 exact sentence reuse
- L5 family+subtype crutch recurrence counts
- L6 base residue lint rules
- pairwise/top-k selection logic in L8
- exemplar sentence-equality and placeholder-link checks in L10
- matrix sentence-program and field-diversity checks in L11

## Heuristic checks
- L3 clause-system recurrence scoring
- L4 phrase-family/semantic-neighbor mold detection
- L6 advanced corruption detection beyond strict lint
- L7 scaffolding-register classifier
- L9 global mold clustering interpretation
- exemplar anchor-quality judgment in L10
- matrix mold-cluster judgment in L11

Heuristic outputs **cannot auto-pass a pack**. They can only:
- pass with low risk score, or
- route to mandatory manual review when uncertain/high.

---

## Minimum acceptance for final rewrite PR

A staged pack can be considered foundation-valid only when all are true:

1. L1 deterministic contract checks pass for all records.
2. L2 repeated sentence reuse is within threshold (default strict: zero in high-risk fields).
3. L3/L4 mold scores remain below configured ceilings, with no single clause/macro family dominating >10% of records per field unless explicitly justified.
4. L5 detects no broad `[family subtype]` crutch programs.
5. L6 flags no unreviewed residue corruption.
6. L7 indicates authored register dominance in all high-risk fields.
7. L8 hotspot sample review completed and logged.
8. L9 global mold report reviewed; unresolved concerns block promotion claims.
9. L10 exemplar integrity checks pass with explicit manual sign-off.
10. L11 matrix anti-template checks show no universal sentence-program dominance and no subtype-template leakage in interaction-only payload.

---

## Output artifacts required from validator runs

- `validator_run_summary.json` (machine-readable pass/fail and risk scores)
- `validator_hotspot_pairs.json` (selected pairs + reasons)
- `validator_global_mold_report.md` (human review artifact)
- `validator_residue_findings.json` (all corruption lints and dispositions)
- `validator_exemplar_quality_report.md` (gold exemplar quality and compliance dispositions)
- `validator_matrix_template_report.json` (matrix sentence-program diversity, subtype-leakage findings, and interaction-layer diversity metrics)

These are staging artifacts and must not be interpreted as runtime/promotion readiness by default.

---



### Scaffold/provenance disposition rule (10.7 corrective)

The rerun utility now treats scaffold/provenance repetition as an operational readiness gate, not informational output.

- `repair_implication.downstream_use`: blocker when top repeated stem count `> 12`
- `repair_implication.failure_if_ignored`: blocker when top repeated stem count `> 12`
- `repair_implication.repair_guidance`: blocker when top repeated stem count `> 12`
- `provenance.notes`: blocker when top repeated stem count `> 6`

Disposition behavior:

- If any scaffold/provenance threshold is exceeded, rerun emits explicit `scaffold_repetition_blockers`.
- Any emitted scaffold/provenance blocker forces `readiness_state = not_pack_locally_ready`.
- Readiness cannot be upgraded to lock-pass until those blocker classes are either fixed in staged records or explicitly re-thresholded with documented rationale in this file.

## Pack-local readiness rerun implementation (10.6)

This pack now includes an executable pack-local rerun utility:

- `run_scene_pack_readiness.py`

Implemented checks in that utility:

- staged-vs-live parity hash comparison for all 100 records,
- regression remeasurement for the 8 hotspot cases in `test_regression_cases.json`,
- same-family cross-subtype collision scan,
- same-subtype cross-family collision scan,
- repeated scaffold stem summaries for repair/provenance fields.

Current thresholds used by the rerun utility:

- sequence similarity flag at `>= 0.88`, or
- token-jaccard overlap flag at `>= 0.82`.

Fail-open behavior remains in force:

- Any threshold hit is reported as a blocker,
- uncertain/manual quality judgments remain human-audit work,
- no shared integration wiring is performed by this utility.

