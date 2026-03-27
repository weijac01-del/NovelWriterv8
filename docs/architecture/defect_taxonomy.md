# Defect Taxonomy

> Grounded in code at `src/novelwriter/artifacts.py` (EvalFamily, EvalSeverity, EvalIssue), `src/novelwriter/eval_engine.py` (evaluators), and `src/novelwriter/repair_engine.py` (strategy mapping). Describes what is actually implemented.

---

## 1. Defect Categories (EvalFamily Enum)

Defined in `artifacts.py:246`. Every defect detected by the evaluation engine belongs to one of 18 families:

| # | Family | Code Value | Scope |
|---|---|---|---|
| 1 | `narrative_consistency` | `"narrative_consistency"` | Cross-chapter plot logic |
| 2 | `contradiction_detection` | `"contradiction_detection"` | Facts contradicting established canon |
| 3 | `continuity_integrity` | `"continuity_integrity"` | Entity tracking, timeline, object custody |
| 4 | `obligation_fulfillment` | `"obligation_fulfillment"` | Setup/payoff completion |
| 5 | `pacing` | `"pacing"` | Paragraph length, dialogue ratio, scene density |
| 6 | `voice_style_drift` | `"voice_style_drift"` | Tone/diction/rhythm departure from spec |
| 7 | `pov_consistency` | `"pov_consistency"` | POV character adherence |
| 8 | `character_coherence` | `"character_coherence"` | Character knowledge and behavior consistency |
| 9 | `chapter_effectiveness` | `"chapter_effectiveness"` | Chapter ending strength, hooks |
| 10 | `arc_progression` | `"arc_progression"` | Story arc advancement |
| 11 | `commercial_positioning` | `"commercial_positioning"` | Market fit and genre alignment |
| 12 | `originality` | `"originality"` | Uniqueness of content |
| 13 | `structure_quality` | `"structure_quality"` | Structural completeness |
| 14 | `reveal_timing` | `"reveal_timing"` | Information reveal placement and spacing |
| 15 | `prose_issues` | `"prose_issues"` | General prose quality problems |
| 16 | `repetition` | `"repetition"` | Overused phrases and n-gram patterns |
| 17 | `novelty_cliche` | `"novelty_cliche"` | Cliché and tired expression usage |
| 18 | `plan_following` | `"plan_following"` | Adherence to chapter outlines |

### Narrative Failure Categories (`NarrativeFailureCategory`)

A higher-level grouping in `eval_engine.py:35`:

| Category | Encompasses |
|---|---|
| `timeline_plot_logic` | Timeline, contradiction, continuity |
| `characterization` | Character coherence, POV, knowledge |
| `world_building` | World rules, setting consistency |
| `factual_detail_consistency` | Contradiction, continuity integrity |
| `narrative_style` | Style drift, pacing, prose issues |
| `inter_agent_coordination` | Plan following, obligation fulfillment |
| `semantic_collapse_cliche` | Cliché, repetition, novelty |

---

## 2. Severity Levels (EvalSeverity Enum)

Defined in `artifacts.py:267`:

| Level | Code | Numeric Rank | Meaning |
|---|---|---|---|
| `info` | `"info"` | 0 | Observation only, no action needed |
| `low` | `"low"` | 1 | Minor issue, optional fix |
| `medium` | `"medium"` | 2 | Should be addressed in revision |
| `high` | `"high"` | 3 | Must be fixed before publication |
| `critical` | `"critical"` | 4 | Blocks pipeline progression |

### Severity Assignment

Evaluators assign severity using `_severity_for_ratio()` which maps a 0–1 "badness" ratio:

| Badness Ratio | Assigned Severity |
|---|---|
| ≥ 0.6 | `critical` |
| ≥ 0.4 | `high` |
| ≥ 0.2 | `medium` |
| ≥ 0.1 | `low` |
| < 0.1 | `info` |

---

## 3. Defect Structure (EvalIssue)

Every detected defect is represented as an `EvalIssue` (`artifacts.py:274`):

```
issue_id: str           # Unique identifier
family: EvalFamily      # Which category
severity: EvalSeverity  # How bad
description: str        # Human-readable description
evidence: str           # Text excerpt or data supporting the finding
location_ref: str       # Where in the manuscript (chapter, paragraph, etc.)
repair_hint: str        # Suggested remediation action
```

---

## 4. Defect Detection by Evaluator

### Category: Continuity & Consistency

| Evaluator | Family | What Triggers Defects | Severity Logic |
|---|---|---|---|
| `ContradictionDetector` | contradiction_detection | Negation patterns near established facts | By ratio of contradicted facts |
| `ContinuityIntegrityEvaluator` | continuity_integrity | Missing entity mentions in text | By ratio of unmentioned entities |
| `TimelineConsistencyEvaluator` | continuity_integrity | Time markers out of order, contradicting temporal references | By count of violations |
| `CharacterKnowledgeEvaluator` | character_coherence | Characters referencing knowledge they shouldn't have | By ratio of violated knowledge items |
| `ObjectCustodyEvaluator` | continuity_integrity | Object mentioned without established custody chain | By ratio of untracked objects |

### Category: Structure & Planning

| Evaluator | Family | What Triggers Defects | Severity Logic |
|---|---|---|---|
| `PlanFollowingEvaluator` | plan_following | Chapter count mismatch, thin chapters | By ratio of non-compliant chapters |
| `PlanAdherenceEvaluator` | plan_following | Scene objectives not reflected in text | By ratio of missed objectives |
| `ObligationFulfillmentEvaluator` | obligation_fulfillment | Setup keywords present but payoff keywords missing | By ratio of unfulfilled obligations |
| `SetupPayoffEvaluator` | obligation_fulfillment | Setup text or payoff text absent from manuscript | By ratio of missing pairs |
| `RevealTimingEvaluator` | reveal_timing | Reveals clustered too tightly or placed poorly | By spacing analysis |
| `ChapterEndingEvaluator` | chapter_effectiveness | Chapters ending without hooks, questions, or tension | By ratio of weak endings |

### Category: Style & Prose

| Evaluator | Family | What Triggers Defects | Severity Logic |
|---|---|---|---|
| `PovConsistencyEvaluator` | pov_consistency | POV character not referenced, wrong pronouns | By ratio of non-conforming paragraphs |
| `RepetitionEvaluator` | repetition | N-gram frequency exceeding threshold | By ratio of overused n-grams |
| `StyleDriftEvaluator` | voice_style_drift | Sentence length variance, vocabulary richness deviation, dialogue proportion shift | Composite score from 3 dimensions |
| `PacingEvaluator` | pacing | Paragraph length outliers, low/high dialogue ratio, insufficient scene breaks | Composite from 3 sub-scores |
| `ClicheSmooothingEvaluator` | novelty_cliche | Matches against 35+ banned cliché patterns | By count of matches |
| `WorldRuleEvaluator` | world_building | World-rule keywords contradicted or absent | By ratio of violated rules |

---

## 5. Repair Recommendation Mapping

Defined in `repair_engine.py:88` as `_FAMILY_TO_STRATEGIES`. Each defect family maps to an ordered list of `RepairStrategy` options:

| Defect Family | Primary Strategy | Secondary Strategy |
|---|---|---|
| `narrative_consistency` | `fix_contradiction` | `patch_continuity` |
| `contradiction_detection` | `fix_contradiction` | `regenerate_scene` |
| `continuity_integrity` | `patch_continuity` | `regenerate_scene` |
| `obligation_fulfillment` | `regenerate_scene` | `rewrite_chapter_packet` |
| `pacing` | `rewrite_chapter_packet` | `regenerate_scene` |
| `voice_style_drift` | `regenerate_scene` | `rewrite_chapter_packet` |
| `pov_consistency` | `repair_pov` | `regenerate_scene` |
| `character_coherence` | `regenerate_scene` | `fix_contradiction` |
| `chapter_effectiveness` | `rewrite_chapter_packet` | `rewrite_ending` |
| `arc_progression` | `rewrite_chapter_packet` | `regenerate_scene` |
| `commercial_positioning` | `escalate_human` | — |
| `originality` | `regenerate_scene` | `escalate_human` |
| `structure_quality` | `rewrite_chapter_packet` | `regenerate_scene` |
| `reveal_timing` | `fix_reveal_timing` | `rewrite_ending` |
| `prose_issues` | `regenerate_scene` | `patch_continuity` |
| `repetition` | `regenerate_scene` | `patch_continuity` |
| `novelty_cliche` | `regenerate_scene` | `escalate_human` |
| `plan_following` | `regenerate_scene` | `rewrite_chapter_packet` |

### Repair Strategies (RepairStrategy Enum)

| Strategy | Description |
|---|---|
| `regenerate_scene` | Fully regenerate the affected scene |
| `patch_continuity` | Targeted patch to fix continuity data |
| `rewrite_ending` | Rewrite chapter ending for stronger hooks |
| `fix_contradiction` | Targeted fix for specific contradiction |
| `repair_pov` | Fix POV violations in affected sections |
| `fix_reveal_timing` | Adjust reveal placement/spacing |
| `rewrite_chapter_packet` | Rewrite chapter-level planning packet |
| `escalate_human` | Flag for human review (too complex for automation) |

### Strategy Selection Logic (`RepairStrategySelector`)

For each issue cluster:
1. Collect strategies from all issues in the cluster via `_FAMILY_TO_STRATEGIES`
2. Deduplicate while preserving order
3. If no strategies found → `escalate_human`
4. Pick recommended strategy:
   - If any critical issue and `escalate_human` available → escalate
   - Otherwise preference order: `rewrite_chapter_packet` > `fix_contradiction` > `patch_continuity` > first available

---

## 6. Defect Flow into Revision Pipeline

### Path: Eval → QA → Revision

1. `EnhancedQAGate` produces `QaResults` with all failing checks
2. `RevisionPipeline.run()` extracts issues from `QaResults`
3. Issues are categorized into three buckets:

| Bucket | Check Names Included |
|---|---|
| **Developmental** | Word count, chapter count, draft content quality, plan adherence |
| **Continuity** | Character continuity, timeline completeness, setup/payoff, contradiction |
| **Line** | POV consistency, style drift, repetition, cliché |

4. Three revision passes execute in order:
   - **Pass 1: Developmental** — structural/content fixes
   - **Pass 2: Continuity** — entity/timeline/obligation fixes
   - **Pass 3: Line** — POV/style/prose fixes
5. QA re-evaluates after each pass; pipeline stops early if QA passes

### Path: Eval → Repair (Advanced)

For complex failures, the `RepairPlanner` takes a different path:
1. Extract all `EvalIssue` objects from `EvalReport`
2. `IssueClustering` groups issues by family into `IssueCluster` objects with inferred root causes
3. `BlastRadiusAnalyzer` estimates affected scenes, chapters, downstream artifacts, and regen token cost
4. `RepairStrategySelector` picks the best strategy per cluster
5. Output: `RepairPlan` with clusters, candidate fixes, blast radius, and approval status

The repair path is separate from the revision pipeline — repair handles structural/planning-level defects, while revision handles draft-text-level defects.
