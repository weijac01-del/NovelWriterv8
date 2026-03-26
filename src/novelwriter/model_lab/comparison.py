"""Model comparison engine for NovelWriter Model Lab.

Compares model configurations per stage by running them against
eval suites and producing comparative scorecards.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from novelwriter.scoring.metrics import Stage, StageScoreResult
from novelwriter.evals.framework import EvalRun, EvalRunner, EvalSuite
from .registry import ModelConfig, ModelRegistry


class ModelStageResult(BaseModel):
    """Result for a single model on a single stage."""
    config_id: str
    model_name: str
    stage: Stage
    avg_score: float
    pass_rate: float
    avg_latency_ms: float | None = None
    total_cost_usd: float | None = None
    eval_run: EvalRun


class ModelComparisonResult(BaseModel):
    """Result of comparing multiple models for a stage."""
    stage: Stage
    model_results: list[ModelStageResult]
    best_quality: str | None = None
    best_cost: str | None = None
    best_speed: str | None = None
    best_balanced: str | None = None


class ModelComparison:
    """Compares model configurations against eval suites."""

    def __init__(self, runner: EvalRunner, registry: ModelRegistry):
        self._runner = runner
        self._registry = registry

    def compare_models(
        self,
        stage: Stage,
        suite: EvalSuite,
        config_ids: list[str] | None = None,
        prompt_variant: str | None = None,
    ) -> ModelComparisonResult:
        """Compare model configs for a stage against an eval suite."""
        if config_ids:
            configs = [self._registry.get(cid) for cid in config_ids]
            configs = [c for c in configs if c is not None]
        else:
            configs = self._registry.list_configs()

        if not configs:
            return ModelComparisonResult(stage=stage, model_results=[])

        model_results: list[ModelStageResult] = []

        for config in configs:
            run = self._runner.run_suite(
                suite,
                model_id=config.config_id,
                prompt_variant=prompt_variant,
            )
            avg = run.summary.get("avg_score", 0.0)
            pr = run.summary.get("pass_rate", 0.0)

            latencies = [
                r.latency_ms for r in run.results if r.latency_ms is not None
            ]
            avg_latency = (
                sum(latencies) / len(latencies) if latencies else None
            )

            costs = [
                r.cost_usd for r in run.results if r.cost_usd is not None
            ]
            total_cost = sum(costs) if costs else None

            model_results.append(ModelStageResult(
                config_id=config.config_id,
                model_name=config.model_name,
                stage=stage,
                avg_score=round(avg, 4),
                pass_rate=round(pr, 4),
                avg_latency_ms=round(avg_latency, 1) if avg_latency else None,
                total_cost_usd=round(total_cost, 6) if total_cost else None,
                eval_run=run,
            ))

        # Determine best-in-class
        best_quality = max(model_results, key=lambda r: r.avg_score).config_id if model_results else None

        costed = [r for r in model_results if r.total_cost_usd is not None and r.avg_score > 0.5]
        best_cost = min(costed, key=lambda r: r.total_cost_usd).config_id if costed else None

        speedy = [r for r in model_results if r.avg_latency_ms is not None and r.avg_score > 0.5]
        best_speed = min(speedy, key=lambda r: r.avg_latency_ms).config_id if speedy else None

        # Balanced: normalize quality, cost, speed and pick best composite
        best_balanced = self._pick_balanced(model_results)

        return ModelComparisonResult(
            stage=stage,
            model_results=model_results,
            best_quality=best_quality,
            best_cost=best_cost,
            best_speed=best_speed,
            best_balanced=best_balanced,
        )

    def _pick_balanced(self, results: list[ModelStageResult]) -> str | None:
        """Pick balanced model using normalized scoring."""
        if not results:
            return None

        scored: list[tuple[str, float]] = []
        for r in results:
            # Quality component (0-1, weight 0.5)
            quality = r.avg_score * 0.5
            # Cost component (invert, normalize, weight 0.25)
            cost_score = 0.25  # default if no cost data
            if r.total_cost_usd is not None and r.total_cost_usd > 0:
                max_cost = max(
                    (x.total_cost_usd for x in results if x.total_cost_usd), default=1.0
                )
                cost_score = (1.0 - r.total_cost_usd / max_cost) * 0.25 if max_cost > 0 else 0.25
            # Speed component (invert, normalize, weight 0.25)
            speed_score = 0.25
            if r.avg_latency_ms is not None and r.avg_latency_ms > 0:
                max_lat = max(
                    (x.avg_latency_ms for x in results if x.avg_latency_ms), default=1.0
                )
                speed_score = (1.0 - r.avg_latency_ms / max_lat) * 0.25 if max_lat > 0 else 0.25

            scored.append((r.config_id, quality + cost_score + speed_score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[0][0] if scored else None

    def format_comparison(self, result: ModelComparisonResult) -> str:
        """Format model comparison as human-readable text."""
        lines = [
            f"═══ Model Comparison: {result.stage.value} ═══",
            "",
            "Rankings by Quality:",
        ]
        sorted_by_quality = sorted(
            result.model_results, key=lambda r: r.avg_score, reverse=True
        )
        for i, mr in enumerate(sorted_by_quality, 1):
            badges = []
            if mr.config_id == result.best_quality:
                badges.append("🏆quality")
            if mr.config_id == result.best_cost:
                badges.append("💰cost")
            if mr.config_id == result.best_speed:
                badges.append("⚡speed")
            if mr.config_id == result.best_balanced:
                badges.append("⚖️balanced")
            badge_str = f"  [{', '.join(badges)}]" if badges else ""

            cost_str = f"${mr.total_cost_usd:.4f}" if mr.total_cost_usd else "n/a"
            lat_str = f"{mr.avg_latency_ms:.0f}ms" if mr.avg_latency_ms else "n/a"

            lines.append(
                f"  {i}. {mr.config_id} ({mr.model_name})"
                f"  score={mr.avg_score:.2%}"
                f"  pass={mr.pass_rate:.0%}"
                f"  cost={cost_str}"
                f"  latency={lat_str}"
                f"{badge_str}"
            )

        lines.append("")
        lines.append("Recommendations:")
        if result.best_quality:
            lines.append(f"  Best Quality  : {result.best_quality}")
        if result.best_cost:
            lines.append(f"  Best Cost     : {result.best_cost}")
        if result.best_speed:
            lines.append(f"  Best Speed    : {result.best_speed}")
        if result.best_balanced:
            lines.append(f"  Best Balanced : {result.best_balanced}")

        return "\n".join(lines)
