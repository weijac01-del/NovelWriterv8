# Validator Design — `repair_precedents`

This validator is designed to fail the two defect classes that mattered in the merged bad package and in the first PR #3 rewrite:
- **same-category cross-severity shell reuse**
- **same-severity cross-category shell reuse**

It must also fail open whenever the evidence is close enough that an integration agent would otherwise have to rediscover the defect class manually.
It now also emits explicit failures when:
- the **severity label changed but the repair posture did not**
- the **defect category changed but the repair logic did not**
- **matrix-style noun-swapped pack behavior** persists across categories

## Normalization

Every textual comparison is normalized the same way:
1. lowercase
2. tokenize with `[a-z0-9']+`
3. remove generic stop words
4. remove canonical category tokens
5. remove the current record's own category tokens
6. remove the severity-variant tokens derived from `record_id`

The validator compares these exact source fields:
- `definition`
- `likely_cause`
- `scope_of_damage`
- `detection_signals[]`
- `repair_steps[]`
- `when_surgical_fix_is_enough`
- `when_regeneration_is_required`
- `continuity_risks[]`
- `validation_checks[]`
- `escalation_rule`
- `genre_specific_notes[]`
- `voice_specific_notes[]`
- `scene_specific_notes[]`
- `human_review_trigger`
- `repair_implication.downstream_use`
- `repair_implication.failure_if_ignored`
- `repair_implication.repair_guidance`
- `downstream_uses[].guidance`
- `linked_constructs[].rationale`
- `provenance.notes`

## Pairwise comparison sets

### Same-category cross-severity
Compare every severity pair within one category.
Expected pair count in the full pack: `10 * C(5,2) = 100`.

### Same-severity cross-category
Compare every category pair within one severity variant.
Expected pair count in the full pack: `5 * C(10,2) = 225`.

### Runtime outputs
Compare promoted runtime summaries and `selection_cues` for every runtime pair.

## Metrics

For each record pair the validator computes:
- semantic signature similarity
- detection-signal similarity
- downstream-use guidance similarity
- repair-step similarity
- validation-check similarity
- escalation similarity
- surgical-threshold similarity
- regeneration-threshold similarity
- averaged repair-implication similarity
- linked-rationale similarity
- provenance-note similarity
- optional-note similarity

## Structural shell checks

Numeric similarity alone is not trusted.
The validator also compares:
- **leading-shape tuples** for detection signals, downstream uses, repair implications, and thresholds
- **role architecture** for detection signals, downstream uses, and thresholds

Leading shape = the first normalized tokens from each field entry.
Role architecture = coarse functional classification such as:
- local scope
- containment map
- reader surface
- cascade map
- baseline conflict
- local / containment / public / cascade / baseline gate-repair-probe roles

These structural checks are what catch the “cleaner wording, same underlying shell” defect class.

## Hard-fail banned patterns

Any occurrence is an immediate failure:
- `matrix_driven_substantive_authoring`
- `staging_substantive_reauthoring`
- `authored for repair category`
- `severity variant`
- `Primary indicator:`
- `Boundary check confirms defect remains localized`
- `Category check:`
- `Severity check:`
- `Downstream check:`
- `Staging re-authored to eliminate matrix boilerplate`

## Pack-level scaffold reuse bans

The validator rejects pack-level reuse of:
- normalized `downstream_uses` tuples
- normalized `repair_implication` tuples
- normalized `repair_steps` tuples
- normalized `detection_signals` leading-shape tuples
- normalized `validation_checks` tuples
- normalized linked-rationale tuples
- normalized threshold-shape tuples
- repeated single-field scaffolds for:
  - `escalation_rule`
  - `when_surgical_fix_is_enough`
  - `when_regeneration_is_required`
  - `provenance.notes`

## Threshold logic

### Same-category numeric fail-open band
- fail: `same_category_score >= 0.56`
- fail-open uncertainty: `same_category_score >= 0.53` and `semantic_similarity >= 0.60`

### Same-severity numeric fail-open band
- fail: `same_severity_score >= 0.58`
- fail-open uncertainty: `same_severity_score >= 0.55` and `semantic_similarity >= 0.60`

### Additional hard-fail combinations

Same-severity still fails if any of these are true:
- `semantic_similarity >= 0.90`
- `repair_steps >= 0.70` and `validation_checks >= 0.70`
- `repair_implication >= 0.90` and `downstream_uses >= 0.88`
- `linked_rationale >= 0.85`
- `provenance >= 0.85`
- four or more of these architecture components remain jointly high:
  - detection `>= 0.72`
  - downstream `>= 0.58`
  - escalation `>= 0.68`
  - surgical threshold `>= 0.60`
  - regeneration threshold `>= 0.60`
  - repair implication `>= 0.48`

### Architecture reuse fails if

#### Same-category cross-severity
- detection leading-shape ratio `>= 0.66` **and** downstream leading-shape ratio `>= 0.66`
- or four or more threshold-shell components remain jointly high:
  - downstream `>= 0.40`
  - escalation `>= 0.40`
  - surgical threshold `>= 0.45`
  - regeneration threshold `>= 0.45`
  - repair implication `>= 0.40`

#### Same-severity cross-category
- detection leading-shape ratio `>= 0.66`
- threshold leading-shape ratio `>= 0.66`
- threshold role tuples identical

#### Role-architecture reuse
- detection-role tuples identical
- downstream-role tuples identical
- and at least one of detection/downstream leading-shape ratios `>= 0.80`

#### Threshold + implication shell reuse
- threshold-role tuples identical
- threshold leading-shape ratio `>= 0.80`
- repair-implication leading-shape ratio `>= 0.33`

## Runtime fail-open logic

Promoted runtime outputs fail if:
- summary similarity `>= 0.58` and at least two `selection_cues` are shared
- fail-open uncertainty: summary similarity `>= 0.55` and at least two `selection_cues` are shared

## What must fail

Examples the validator is expected to reject:
- the pre-fix PR #3 `PREC-VOICE-LOW-LOCAL-V1` / `PREC-VOICE-HIGH-PUBLIC-V1` pair
- the pre-fix PR #3 `PREC-DICT-HIGH-PUBLIC-V1` / `PREC-CONTR-HIGH-PUBLIC-V1` pair
- the pre-fix PR #3 `PREC-RELN-MEDIUM-HOLDING-V1` / `PREC-WORLD-MEDIUM-HOLDING-V1` pair
- the pre-fix PR #3 `PREC-CONT-HIGH2-CASCADE-V1` / `PREC-CONT-MEDIUM-HOLDING-V1` pair
- a severity relabel that keeps the same repair posture
- a category relabel that keeps the same repair logic
- matrix-style noun-swapped template reuse across categories
- any reused escalation scaffold
- any reused validation-check scaffold
- any reused repair-implication scaffold
- any reused downstream-use scaffold
- any reused provenance template scaffold
- any reused linked-construct rationale scaffold
- any promoted runtime summary/cue pair that collides and must fail open

These are covered in `test_regression_cases.json` and exercised by `tests/test_repair_precedent_validator.py`.

## What passes now

The corrected live pack currently audits with:
- `same_category_flagged_pairs = 0`
- `same_severity_flagged_pairs = 0`
- `top_same_category_pair.same_category_score = 0.305`
- `top_same_severity_pair.same_severity_score = 0.499`

Top remaining non-failing comparisons are reported in `live_pack_audit.json` rather than hidden.

## Fail-open behavior

If the validator lands in an uncertainty band or a structural shell check fires, it fails.
It does not silently downgrade the result to a warning.
