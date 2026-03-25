"""Research / benchmark mode for running reproducible experiments."""

from __future__ import annotations

import json
import secrets
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field

from novelwriter.models import (
    BaseMetadata,
    ArtifactStatus,
    Provenance,
    ProvenanceSource,
    ProvenanceRights,
)
from novelwriter.artifacts import (
    BenchmarkScenario,
    BenchmarkRun,
    ProviderScorecard,
    ProviderBenchmarkResult,
)
from novelwriter.providers import ProviderRegistry, ProviderBenchmarker
from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry, BenchmarkFixtures
from novelwriter.export_engine import ExportEngine, ExportFormat


def _generate_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    experiment_id: str
    name: str
    description: str
    provider_ids: list[str]
    scenario_ids: list[str]
    prompt_variant_ids: list[str] = Field(default_factory=list)
    repeat_count: int = 1
    output_dir: str
    created_at: str


class ExperimentResult(BaseModel):
    experiment_id: str
    benchmark_runs: list[BenchmarkRun]
    provider_scorecards: list[ProviderScorecard]
    comparison_summary: dict[str, Any]
    best_provider_per_task: dict[str, str]
    completed_at: str


# ---------------------------------------------------------------------------
# ScenarioBuilder
# ---------------------------------------------------------------------------


class ScenarioBuilder:
    """Creates BenchmarkScenario instances from parameters."""

    @staticmethod
    def build(
        name: str,
        stress_type: str,
        content: str,
        expected_issues: list[str],
    ) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("SCN"),
            name=name,
            description=f"{stress_type} scenario: {name}",
            stress_type=stress_type,
            fixture_path=content,
            expected_issues=expected_issues,
            expected_families=[stress_type],
        )

    @staticmethod
    def from_fixture_file(path: Path) -> BenchmarkScenario:
        data = json.loads(path.read_text(encoding="utf-8"))
        return BenchmarkScenario(
            scenario_id=data.get("scenario_id", _generate_id("SCN")),
            name=data["name"],
            description=data.get("description", ""),
            stress_type=data["stress_type"],
            fixture_path=str(path),
            expected_issues=data.get("expected_issues", []),
            expected_families=data.get("expected_families", []),
        )

    @staticmethod
    def custom_suite(scenarios: list[dict]) -> list[BenchmarkScenario]:
        results: list[BenchmarkScenario] = []
        for entry in scenarios:
            results.append(
                BenchmarkScenario(
                    scenario_id=entry.get("scenario_id", _generate_id("SCN")),
                    name=entry["name"],
                    description=entry.get("description", ""),
                    stress_type=entry["stress_type"],
                    fixture_path=entry.get("fixture_path", ""),
                    expected_issues=entry.get("expected_issues", []),
                    expected_families=entry.get("expected_families", []),
                )
            )
        return results


# ---------------------------------------------------------------------------
# ComparisonAnalyzer
# ---------------------------------------------------------------------------


class ComparisonAnalyzer:
    """Analyzes experiment results across providers."""

    @staticmethod
    def compare_providers(results: list[BenchmarkRun]) -> dict:
        provider_scores: dict[str, list[float]] = {}
        provider_passed: dict[str, int] = {}
        provider_failed: dict[str, int] = {}

        for run in results:
            pid = run.provider_id
            provider_scores.setdefault(pid, []).append(run.aggregate_score)
            provider_passed[pid] = provider_passed.get(pid, 0) + run.passed_count
            provider_failed[pid] = provider_failed.get(pid, 0) + run.failed_count

        comparison: dict[str, Any] = {}
        for pid, scores in provider_scores.items():
            avg = sum(scores) / len(scores) if scores else 0.0
            comparison[pid] = {
                "average_score": round(avg, 4),
                "total_passed": provider_passed.get(pid, 0),
                "total_failed": provider_failed.get(pid, 0),
                "run_count": len(scores),
            }
        return comparison

    @staticmethod
    def rank_providers(results: list[BenchmarkRun]) -> list[tuple[str, float]]:
        provider_scores: dict[str, list[float]] = {}
        for run in results:
            provider_scores.setdefault(run.provider_id, []).append(
                run.aggregate_score
            )
        ranked = [
            (pid, round(sum(s) / len(s), 4))
            for pid, s in provider_scores.items()
            if s
        ]
        ranked.sort(key=lambda t: t[1], reverse=True)
        return ranked

    @staticmethod
    def find_best_for_task(
        scorecards: list[ProviderScorecard], task_type: str
    ) -> str:
        best_id = ""
        best_score = -1.0
        for card in scorecards:
            for tr in card.task_results:
                if tr.scenario_id == task_type and tr.score > best_score:
                    best_score = tr.score
                    best_id = card.provider_id
        if not best_id:
            for card in scorecards:
                if card.aggregate_score > best_score:
                    best_score = card.aggregate_score
                    best_id = card.provider_id
        return best_id


# ---------------------------------------------------------------------------
# ResearchRunner
# ---------------------------------------------------------------------------


class ResearchRunner:
    """Executes reproducible experiments and persists results."""

    def __init__(self, provider_registry: ProviderRegistry, output_dir: Path) -> None:
        self._registry = provider_registry
        self._output_dir = output_dir
        self._output_dir.mkdir(parents=True, exist_ok=True)
        self._benchmarker = ProviderBenchmarker(provider_registry)
        self._eval_registry = EvaluatorRegistry.create_default_registry()
        self._harness = EvalHarness(self._eval_registry)
        self._export_engine = ExportEngine(output_dir)

    # -- public API ---------------------------------------------------------

    def run_experiment(self, config: ExperimentConfig) -> ExperimentResult:
        self._save_config(config)

        scenarios = self._resolve_scenarios(config.scenario_ids)
        all_runs: list[BenchmarkRun] = []
        all_scorecards: list[ProviderScorecard] = []

        for provider_id in config.provider_ids:
            provider_runs: list[BenchmarkRun] = []
            for _ in range(config.repeat_count):
                run = self._harness.run_benchmark(scenarios, provider_id=provider_id)
                provider_runs.append(run)
                all_runs.append(run)

            scorecard = self._build_scorecard(provider_id, provider_runs)
            all_scorecards.append(scorecard)

        comparison = ComparisonAnalyzer.compare_providers(all_runs)
        best_per_task = self._derive_best_per_task(all_scorecards)

        return ExperimentResult(
            experiment_id=config.experiment_id,
            benchmark_runs=all_runs,
            provider_scorecards=all_scorecards,
            comparison_summary=comparison,
            best_provider_per_task=best_per_task,
            completed_at=datetime.now(timezone.utc).isoformat(),
        )

    def run_benchmark_suite(self, provider_ids: list[str]) -> ExperimentResult:
        scenarios = BenchmarkFixtures.all_scenarios()
        config = ExperimentConfig(
            experiment_id=_generate_id("EXP"),
            name="Full Benchmark Suite",
            description="Runs every built-in benchmark fixture against the given providers.",
            provider_ids=provider_ids,
            scenario_ids=[s.scenario_id for s in scenarios],
            output_dir=str(self._output_dir),
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        return self.run_experiment(config)

    def run_ablation(
        self,
        base_config: ExperimentConfig,
        ablation_dim: str,
        values: list[str],
    ) -> list[ExperimentResult]:
        results: list[ExperimentResult] = []
        for value in values:
            variant = base_config.model_copy(deep=True)
            if ablation_dim == "provider":
                variant.provider_ids = [value]
            elif ablation_dim == "scenario":
                variant.scenario_ids = [value]
            elif ablation_dim == "prompt_variant":
                variant.prompt_variant_ids = [value]
            else:
                variant.provider_ids = [value]

            variant.experiment_id = _generate_id("ABL")
            variant.name = f"{base_config.name} | {ablation_dim}={value}"
            result = self.run_experiment(variant)
            results.append(result)
        return results

    def run_provider_comparison(
        self, task_types: list[str], provider_ids: list[str]
    ) -> ExperimentResult:
        scenarios = BenchmarkFixtures.all_scenarios()
        filtered = [s for s in scenarios if s.stress_type in task_types] or scenarios

        config = ExperimentConfig(
            experiment_id=_generate_id("CMP"),
            name="Provider Comparison",
            description=f"Comparing providers on tasks: {', '.join(task_types)}",
            provider_ids=provider_ids,
            scenario_ids=[s.scenario_id for s in filtered],
            output_dir=str(self._output_dir),
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        return self.run_experiment(config)

    def save_results(self, result: ExperimentResult) -> Path:
        out_path = self._output_dir / f"{result.experiment_id}_results.json"
        out_path.write_text(
            result.model_dump_json(indent=2), encoding="utf-8"
        )
        return out_path

    def generate_report(self, result: ExperimentResult) -> Path:
        artifacts: list[BaseModel] = []
        artifacts.extend(result.benchmark_runs)
        artifacts.extend(result.provider_scorecards)
        manifest = self._export_engine.export(
            artifacts, ExportFormat.html, project_id=result.experiment_id
        )
        return Path(manifest.output_dir)

    # -- private helpers ----------------------------------------------------

    def _save_config(self, config: ExperimentConfig) -> Path:
        cfg_path = self._output_dir / f"{config.experiment_id}_config.json"
        cfg_path.write_text(
            config.model_dump_json(indent=2), encoding="utf-8"
        )
        return cfg_path

    def _resolve_scenarios(
        self, scenario_ids: list[str]
    ) -> list[BenchmarkScenario]:
        all_known = BenchmarkFixtures.all_scenarios()
        id_map = {s.scenario_id: s for s in all_known}

        resolved: list[BenchmarkScenario] = []
        for sid in scenario_ids:
            if sid in id_map:
                resolved.append(id_map[sid])
        if not resolved:
            return all_known
        return resolved

    def _build_scorecard(
        self, provider_id: str, runs: list[BenchmarkRun]
    ) -> ProviderScorecard:
        bench_results: list[ProviderBenchmarkResult] = []
        for run in runs:
            for idx, report in enumerate(run.results):
                sid = run.scenario_ids[idx] if idx < len(run.scenario_ids) else run.scenario_ids[-1] if run.scenario_ids else provider_id
                bench_results.append(
                    ProviderBenchmarkResult(
                        scenario_id=sid,
                        provider_id=provider_id,
                        prompt_variant_id="default",
                        score=report.overall_score,
                        latency_ms=0,
                        tokens_used=0,
                        cost=0.0,
                        output_preview="",
                    )
                )
        return self._benchmarker.build_scorecard(provider_id, bench_results)

    @staticmethod
    def _derive_best_per_task(
        scorecards: list[ProviderScorecard],
    ) -> dict[str, str]:
        task_scores: dict[str, list[tuple[str, float]]] = {}
        for card in scorecards:
            for tr in card.task_results:
                task_scores.setdefault(tr.scenario_id, []).append(
                    (card.provider_id, tr.score)
                )
        best: dict[str, str] = {}
        for task, entries in task_scores.items():
            entries.sort(key=lambda t: t[1], reverse=True)
            best[task] = entries[0][0]
        return best
