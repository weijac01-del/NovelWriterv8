# Evaluation Architecture

> **Terminology note:** This document describes internal evaluation mechanics.
> Internal class names (`QAEvaluator`, `EvalHarness`, `RepairPlanner`) and
> model names are preserved as-is. In writer-facing contexts, these map to
> canonical terms per the terminology policy
> (`docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`):
> Editorial Review (not QA), Editorial Assessment (not Quality Evaluation),
> Readiness Check (not Validation), Blueprint (not Spec), Document (not Artifact),
> Revision Plan (not Repair Plan).

> Grounded in code at `src/novelwriter/eval_engine.py` and `src/novelwriter/golden_path.py`. Describes the actual implementation.

---

## 1. Two-Layer Evaluation Design

NovelWriter uses a two-layer Editorial Review system:

| Layer | Class | Location | Type | Count |
|---|---|---|---|---|
| Structural Review | `QAEvaluator` | `golden_path.py:1318` | 7 rule-based checks | Deterministic |
| Narrative Evaluation | `EvalHarness` + 17 `Evaluator` subclasses | `eval_engine.py` | 17 evaluators | Deterministic (rule-based, no model calls) |

Both layers are combined via `EnhancedQAGate` (`golden_path.py:1470`).

---

## 2. QAEvaluator — 7 Structural Checks

`QAEvaluator` runs deterministic structural checks against the Blueprint, draft, and continuity ledger. All checks are purely rule-based with no model calls.

| # | Check Name | Severity | Logic |
|---|---|---|---|
| 1 | Word count target | medium | Actual/target ratio must be 0.3–2.0× |
| 2 | Chapter count | high | `len(draft.chapters)` must equal `spec.chapter_plan.chapter_count` |
| 3 | Character continuity | high | All Blueprint characters must appear in ledger entities |
| 4 | Timeline completeness | medium | Timeline entry count must match chapter count |
| 5 | POV consistency | high | If "single" POV plan, protagonist name must appear in every chapter |
| 6 | Draft content quality | high | Every chapter must have ≥50 characters of content |
| 7 | Setup/payoff tracking | low | Unresolved threads ≤ Blueprint's planned unresolved threads |

Each check produces a `QaCheckResult` with `status` (pass/fail), `severity` (low/medium/high), `notes`, and `remediation`.

Overall status: `"pass"` only if **all** checks pass.

---

## 3. EvalHarness — 17 Narrative Evaluators

### Abstract Base (`eval_engine.py:94`)

```python
class Evaluator(ABC):
    evaluator_id: str       # Unique ID
    family: EvalFamily      # Evaluation family enum
    pass_threshold: float   # Score threshold (default 0.7)

    @abstractmethod
    def evaluate(target_id, content, context) -> EvalResult
```

Each evaluator returns an `EvalResult` containing a 0.0–1.0 score, pass/fail determination, and a list of `EvalIssue` objects.

### The 17 Evaluators

All evaluators are **deterministic and rule-based** — none make model inference calls.

| # | Class | `evaluator_id` | `EvalFamily` | What It Detects |
|---|---|---|---|---|
| 1 | `PovConsistencyEvaluator` | `pov_consistency` | `pov_consistency` | POV character mentions per paragraph, pronoun consistency |
| 2 | `RepetitionEvaluator` | `repetition` | `repetition` | N-gram frequency analysis, overused phrases |
| 3 | `ContradictionDetector` | `contradiction_detection` | `contradiction_detection` | Negation patterns contradicting established facts |
| 4 | `ContinuityIntegrityEvaluator` | `continuity_integrity` | `continuity_integrity` | Character mention coverage, entity tracking gaps |
| 5 | `PacingEvaluator` | `pacing` | `pacing` | Paragraph length variance, dialogue ratio, scene-break density |
| 6 | `StyleDriftEvaluator` | `style_drift` | `voice_style_drift` | Sentence length variance, vocabulary richness, dialogue proportion |
| 7 | `ObligationFulfillmentEvaluator` | `obligation_fulfillment` | `obligation_fulfillment` | Setup/payoff keyword coverage in text |
| 8 | `PlanFollowingEvaluator` | `plan_following` | `plan_following` | Chapter count and content-length alignment with plan |
| 9 | `TimelineConsistencyEvaluator` | `timeline_consistency` | `continuity_integrity` | Temporal marker ordering, contradicting time references |
| 10 | `CharacterKnowledgeEvaluator` | `character_knowledge` | `character_coherence` | Character knowledge boundaries from ledger data |
| 11 | `ObjectCustodyEvaluator` | `object_custody` | `continuity_integrity` | Object possession tracking via mention analysis |
| 12 | `WorldRuleEvaluator` | `world_rules` | `world_building` | World-rule keywords present/contradicted in text |
| 13 | `SetupPayoffEvaluator` | `setup_payoff` | `obligation_fulfillment` | Setup text and payoff text keyword presence |
| 14 | `RevealTimingEvaluator` | `reveal_timing` | `reveal_timing` | Reveal keyword position and spacing analysis |
| 15 | `ChapterEndingEvaluator` | `chapter_ending` | `chapter_effectiveness` | Ending strength patterns (questions, hooks, tension) |
| 16 | `PlanAdherenceEvaluator` | `plan_adherence` | `plan_following` | Scene objective keyword coverage |
| 17 | `ClicheSmooothingEvaluator` | `cliche_smoothing` | `novelty_cliche` | 35+ banned cliché phrase patterns |

### EvaluatorRegistry (`eval_engine.py:1303`)

`EvaluatorRegistry.create_default_registry()` registers all 17 evaluators. Supports lookup by:
- `get(evaluator_id)` — by ID
- `get_by_family(family)` — all evaluators for a family
- `list_evaluators()` — sorted ID list

---

## 4. EvalHarness Execution (`eval_engine.py:1353`)

### `evaluate_target(target_id, content, context, families=None)`

1. Selects evaluators: all registered, or filtered by `families` list
2. Runs each evaluator's `evaluate()` sequentially
3. Aggregates into `EvalReport` via `_aggregate_report()`

### Report Aggregation

The `_aggregate_report` static method computes:

| Field | Calculation |
|---|---|
| `overall_score` | Mean of all evaluator scores (0.0–1.0) |
| `overall_passed` | `True` only if **every** evaluator passed |
| `issue_count_by_severity` | Count per severity level |
| `repair_recommendations` | Deduplicated `repair_hint` strings from critical/high issues |

### Benchmark Support

`EvalHarness.run_benchmark(scenarios, provider_id)` runs evaluation against `BenchmarkScenario` fixtures. 10 stress-test scenarios exist:

| Scenario | Stress Type | Target Families |
|---|---|---|
| Contradiction stress | contradiction | contradiction_detection |
| POV violation stress | pov_violation | pov_consistency |
| Repetition stress | repetition | repetition |
| Pacing stress | pacing | pacing |
| Timeline drift stress | timeline_drift | continuity_integrity |
| Timeline contradiction | timeline_contradiction | continuity_integrity |
| Dropped setup/payoff | missing_payoff | obligation_fulfillment |
| Location impossibility | impossible_location | continuity_integrity |
| Style flattening | style_drift | voice_style_drift |
| Reveal timing failure | reveal_timing | reveal_timing |

Each scenario provides fixture content and context for targeted evaluation.

---

## 5. EnhancedQAGate Integration (`golden_path.py:1470`)

`EnhancedQAGate` wraps both layers into a single Editorial Review pass:

### Phase 1: Structural Checks
Runs `QAEvaluator.evaluate(spec, draft, ledger)` → 7 structural checks.

### Phase 2: Narrative Evaluation
Concatenates all chapter text, builds context from Blueprint + ledger:
- `facts` — structured entity/attribute/value dicts from ledger entities
- `canonical_facts` — string list from Blueprint continuity plan + ledger entities
- `obligations` — setup/payoff pairs from ledger
- `pov_mode` — from spec chapter plan
- `entities` — entity names
- `entity_details` — entity name/type/details
- `timeline` — event/chapter reference pairs

Runs `EvalHarness.evaluate_target()` with full context → `EvalReport`.

### Phase 3: Result Conversion
Converts each `EvalResult` from the harness into `QaCheckResult` entries with mapped severity (`critical`/`high` → `"high"`, `medium` → `"medium"`, `low`/`info` → `"low"`).

### Phase 4: Overall Determination

```python
structural_pass = all checks pass
narrative_pass  = overall_score >= narrative_pass_threshold (default 0.6)

if fail_on_narrative:
    overall = "pass" if (structural AND narrative) else "fail"
else:
    overall = "pass" if structural else "fail"
```

---

## 6. Scorecard Structure

### EvalResult (per-evaluator)

```
metadata: BaseMetadata        # Artifact metadata
target_id: str                # What was evaluated
evaluator_id: str             # Which evaluator ran
family: EvalFamily            # Category
score: float                  # 0.0–1.0
pass_threshold: float         # Cutoff for pass
passed: bool                  # score >= threshold
issues: list[EvalIssue]       # Specific defects found
evaluation_timestamp: str     # When evaluated
```

### EvalReport (aggregate)

```
metadata: BaseMetadata
run_id: str                          # Evaluation run ID
target_id: str                       # What was evaluated
evaluator_results: list[EvalResult]  # Per-evaluator results
overall_score: float                 # Mean score
overall_passed: bool                 # All evaluators passed
issue_count_by_severity: dict        # {info: N, low: N, medium: N, high: N, critical: N}
repair_recommendations: list[str]    # Deduplicated repair hints from critical/high issues
```

---

## 7. Connection to Revision and Revision Planning

### Evaluation → Revision Planning

`EvalReport.repair_recommendations` are extracted from `EvalIssue.repair_hint` for critical and high severity issues. These feed directly into the `RepairPlanner` which clusters issues and selects revision strategies (see `repair_engine.py`).

### Evaluation → Revision Workflow

`QaResults` from the enhanced gate feed into `RevisionPipeline.run()`, which:
1. Extracts failing checks as `RevisionIssue` objects
2. Categorizes into developmental / continuity / line buckets
3. Runs applicable revision passes
4. Re-evaluates after each pass
5. Loops until Editorial Review passes or max cycles reached

### Severity-to-Ratio Mapping

The `_severity_for_ratio()` function maps a 0–1 "badness" ratio to severity:

| Ratio | Severity |
|---|---|
| ≥ 0.6 | `critical` |
| ≥ 0.4 | `high` |
| ≥ 0.2 | `medium` |
| ≥ 0.1 | `low` |
| < 0.1 | `info` |

---

## 8. Deterministic vs Model-Assisted Checks

**Current state: All evaluation is deterministic.** None of the 17 evaluators or 7 structural checks make AI inference calls. They operate on:

- String matching and regex patterns
- Statistical analysis (n-gram frequency, paragraph length variance)
- Ledger/spec cross-referencing (entity coverage, knowledge boundaries)
- Structural validation (chapter count, word count ratios)

The `qa_evaluation` prompt definition exists for future model-assisted Editorial Review, but the evaluation engine itself is fully rule-based. This makes evaluation reproducible, fast, and free of API cost.
