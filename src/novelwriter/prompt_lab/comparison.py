"""Prompt comparison engine for NovelWriter Prompt Lab.

Compares prompt variants by running them against eval suites and
producing comparative results including winners and regressions.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from novelwriter.evals.framework import EvalRun, EvalRunner, EvalSuite
from novelwriter.scoring.metrics import Stage

from .registry import PromptRegistry


class VariantResult(BaseModel):
    """Result for a single prompt variant across all cases in a suite."""

    variant_id: str
    stage: Stage
    avg_score: float
    pass_rate: float
    case_scores: list[float]
    eval_run: EvalRun


class ComparisonResult(BaseModel):
    """Result of comparing multiple prompt variants for a stage."""

    stage: Stage
    variant_results: list[VariantResult]
    winner_id: str | None = None
    baseline_id: str | None = None
    regressions: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)


class PromptComparison:
    """Compares prompt variants by running them against eval suites."""

    def __init__(self, runner: EvalRunner, registry: PromptRegistry) -> None:
        self._runner = runner
        self._registry = registry

    def compare_variants(
        self,
        stage: Stage,
        suite: EvalSuite,
        variant_ids: list[str] | None = None,
        model_id: str | None = None,
    ) -> ComparisonResult:
        """Compare prompt variants for a stage against an eval suite.

        If *variant_ids* is ``None``, all registered variants for the
        stage are used.
        """
        if variant_ids:
            variants = [
                self._registry.get(stage, vid) for vid in variant_ids
            ]
            variants = [v for v in variants if v is not None]
        else:
            variants = self._registry.list_variants(stage)

        if not variants:
            return ComparisonResult(stage=stage, variant_results=[])

        variant_results: list[VariantResult] = []
        baseline = self._registry.get_baseline(stage)
        baseline_score = 0.0

        for variant in variants:
            run = self._runner.run_suite(
                suite,
                model_id=model_id,
                prompt_variant=variant.variant_id,
            )
            avg = run.summary.get("avg_score", 0.0)
            pr = run.summary.get("pass_rate", 0.0)
            case_scores = [r.overall_score for r in run.results]

            vr = VariantResult(
                variant_id=variant.variant_id,
                stage=stage,
                avg_score=round(avg, 4),
                pass_rate=round(pr, 4),
                case_scores=case_scores,
                eval_run=run,
            )
            variant_results.append(vr)

            if baseline and variant.variant_id == baseline.variant_id:
                baseline_score = avg

        # Sort by avg_score descending to find winner
        variant_results.sort(key=lambda r: r.avg_score, reverse=True)
        winner_id = variant_results[0].variant_id if variant_results else None

        # Detect regressions/improvements vs baseline
        regressions: list[str] = []
        improvements: list[str] = []
        if baseline:
            for vr in variant_results:
                if vr.variant_id == baseline.variant_id:
                    continue
                delta = vr.avg_score - baseline_score
                if delta < -0.05:
                    regressions.append(vr.variant_id)
                elif delta > 0.03:
                    improvements.append(vr.variant_id)

        return ComparisonResult(
            stage=stage,
            variant_results=variant_results,
            winner_id=winner_id,
            baseline_id=baseline.variant_id if baseline else None,
            regressions=regressions,
            improvements=improvements,
        )

    def format_comparison(self, result: ComparisonResult) -> str:
        """Format a comparison result as human-readable text."""
        lines = [
            f"═══ Prompt Comparison: {result.stage.value} ═══",
            "",
        ]
        if result.baseline_id:
            lines.append(f"Baseline: {result.baseline_id}")
        if result.winner_id:
            lines.append(f"Winner  : {result.winner_id}")
        lines.append("")

        lines.append("Variant Rankings:")
        for i, vr in enumerate(result.variant_results, 1):
            marker = " 🏆" if vr.variant_id == result.winner_id else ""
            base = " (baseline)" if vr.variant_id == result.baseline_id else ""
            lines.append(
                f"  {i}. {vr.variant_id}{base}{marker}"
                f"  avg={vr.avg_score:.2%}  pass_rate={vr.pass_rate:.2%}"
            )

        if result.regressions:
            lines.append(
                f"\n⚠️  Regressions vs baseline: {', '.join(result.regressions)}"
            )
        if result.improvements:
            lines.append(
                f"📈 Improvements vs baseline: {', '.join(result.improvements)}"
            )

        return "\n".join(lines)
