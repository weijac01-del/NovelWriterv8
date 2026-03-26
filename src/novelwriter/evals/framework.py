"""Stage-aware evaluation framework for NovelWriter AI pipeline.

Runs evaluation cases against AI stage outputs, producing structured
StageScoreResult objects for each case.
"""
from __future__ import annotations

import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, Protocol

from pydantic import BaseModel, Field

from novelwriter.scoring.metrics import Stage, StageScoreResult
from novelwriter.scoring.scorer import StageScorer


class EvalCase(BaseModel):
    """A single evaluation test case for a stage."""
    case_id: str
    stage: Stage
    input_data: dict[str, Any]
    expected_properties: dict[str, Any] = Field(default_factory=dict)
    description: str = ""
    tags: list[str] = Field(default_factory=list)


class EvalSuite(BaseModel):
    """A collection of eval cases for a stage."""
    suite_id: str
    stage: Stage
    cases: list[EvalCase]
    description: str = ""


class StageEvalFunction(Protocol):
    """Protocol for a stage evaluation function.

    Takes the AI output (dict) and the expected properties (dict),
    returns raw metric scores {metric_name: float_score}.
    """
    def __call__(
        self, output: dict[str, Any], expected: dict[str, Any]
    ) -> dict[str, float]: ...


class EvalRun(BaseModel):
    """Result of running an eval suite."""
    suite_id: str
    stage: Stage
    results: list[StageScoreResult]
    summary: dict[str, Any] = Field(default_factory=dict)
    timestamp: str = ""


class EvalRunner:
    """Runs evaluation suites against stage outputs.

    The runner uses a pluggable stage_fn to simulate/call the AI stage,
    and a pluggable eval_fn to score the output.
    """

    def __init__(self, scorer: StageScorer | None = None):
        self._scorer = scorer or StageScorer()
        self._stage_fns: dict[Stage, Callable] = {}
        self._eval_fns: dict[Stage, StageEvalFunction] = {}

    def register_stage_fn(self, stage: Stage, fn: Callable) -> None:
        """Register a function that produces AI output for a stage.

        fn(input_data: dict) -> dict  (the AI output)
        """
        self._stage_fns[stage] = fn

    def register_eval_fn(self, stage: Stage, fn: StageEvalFunction) -> None:
        """Register a function that evaluates AI output for a stage.

        fn(output: dict, expected: dict) -> dict[str, float]
        """
        self._eval_fns[stage] = fn

    def run_case(
        self,
        case: EvalCase,
        *,
        model_id: str | None = None,
        prompt_variant: str | None = None,
    ) -> StageScoreResult:
        """Run a single eval case and return the score."""
        stage_fn = self._stage_fns.get(case.stage)
        eval_fn = self._eval_fns.get(case.stage)
        if stage_fn is None:
            raise ValueError(f"No stage function registered for {case.stage}")
        if eval_fn is None:
            raise ValueError(f"No eval function registered for {case.stage}")

        start = time.monotonic()
        output = stage_fn(case.input_data)
        latency_ms = (time.monotonic() - start) * 1000

        raw_scores = eval_fn(output, case.expected_properties)

        return self._scorer.score(
            case.stage,
            raw_scores,
            latency_ms=latency_ms,
            model_id=model_id,
            prompt_variant=prompt_variant,
            metadata={"case_id": case.case_id},
        )

    def run_suite(
        self,
        suite: EvalSuite,
        *,
        model_id: str | None = None,
        prompt_variant: str | None = None,
    ) -> EvalRun:
        """Run all cases in a suite and aggregate results."""
        from datetime import UTC, datetime

        results = []
        for case in suite.cases:
            result = self.run_case(
                case, model_id=model_id, prompt_variant=prompt_variant,
            )
            results.append(result)

        passed = sum(1 for r in results if r.passed)
        avg_score = (
            sum(r.overall_score for r in results) / len(results)
            if results else 0.0
        )

        return EvalRun(
            suite_id=suite.suite_id,
            stage=suite.stage,
            results=results,
            summary={
                "total_cases": len(results),
                "passed": passed,
                "failed": len(results) - passed,
                "pass_rate": round(passed / len(results), 4) if results else 0.0,
                "avg_score": round(avg_score, 4),
            },
            timestamp=datetime.now(tz=UTC).isoformat(),
        )

    def load_suite_from_file(self, path: Path) -> EvalSuite:
        """Load an EvalSuite from a JSON file."""
        data = json.loads(path.read_text())
        return EvalSuite(**data)
