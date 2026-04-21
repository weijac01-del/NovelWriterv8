"""Pipeline analytics engine for tracking stage performance and QA trends.

Records per-run metrics, computes aggregate statistics, and provides
trend analysis for pipeline quality monitoring.

Usage::

    from novelwriter.pipeline_analytics import PipelineAnalytics

    analytics = PipelineAnalytics(data_dir=Path("./analytics"))
    analytics.record_run(golden_path_result)
    summary = analytics.get_summary()
"""

from __future__ import annotations

import json
import statistics
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

# ---------------------------------------------------------------------------
# Analytics data models
# ---------------------------------------------------------------------------


class StageMetric(BaseModel):
    """Metrics for a single stage in a single run."""

    model_config = ConfigDict(extra="forbid")

    stage: str
    status: str
    duration_ms: int = 0
    artifact_count: int = 0
    summary: str = ""


class QAMetric(BaseModel):
    """QA-specific metrics for a single run."""

    model_config = ConfigDict(extra="forbid")

    overall_status: str
    checks_total: int = 0
    checks_passed: int = 0
    checks_failed: int = 0
    narrative_score: float | None = None
    high_severity_issues: int = 0
    revision_applied: bool = False
    revision_cycles: int = 0
    post_revision_status: str | None = None
    revision_effectiveness: float | None = None
    parse_warnings: list[str] = Field(default_factory=list)


class RunMetrics(BaseModel):
    """Complete metrics record for a single golden path run."""

    model_config = ConfigDict(extra="forbid")

    run_id: str
    project_id: str | None = None
    project_title: str | None = None
    recorded_at: str
    success: bool
    total_stages: int
    stages_passed: int
    stages_failed: int
    total_duration_ms: int = 0
    stage_metrics: list[StageMetric]
    qa_metric: QAMetric | None = None
    chapter_count: int = 0
    total_word_count: int = 0
    genre: str = ""
    title: str = ""
    error: str | None = None


class StageAggregate(BaseModel):
    """Aggregate statistics for a specific pipeline stage across all runs."""

    model_config = ConfigDict(extra="forbid")

    stage: str
    total_runs: int = 0
    pass_count: int = 0
    fail_count: int = 0
    pass_rate: float = 0.0
    avg_duration_ms: float | None = None
    min_duration_ms: int | None = None
    max_duration_ms: int | None = None
    p95_duration_ms: float | None = None


class QATrend(BaseModel):
    """QA trend data point."""

    model_config = ConfigDict(extra="forbid")

    run_id: str
    recorded_at: str
    overall_status: str
    checks_passed: int
    checks_total: int
    pass_rate: float
    narrative_score: float | None = None
    revision_applied: bool = False


class AnalyticsSummary(BaseModel):
    """Complete analytics summary across all recorded runs."""

    model_config = ConfigDict(extra="forbid")

    total_runs: int = 0
    successful_runs: int = 0
    failed_runs: int = 0
    success_rate: float = 0.0
    avg_word_count: float = 0.0
    avg_chapter_count: float = 0.0
    avg_total_duration_ms: float = 0.0
    qa_pass_rate: float = 0.0
    revision_rate: float = 0.0
    stage_aggregates: list[StageAggregate] = Field(default_factory=list)
    qa_trends: list[QATrend] = Field(default_factory=list)
    genre_distribution: dict[str, int] = Field(default_factory=dict)
    most_common_failure_stage: str | None = None
    last_updated: str = ""
    metrics_completeness: float | None = None
    data_health: str = "healthy"
    data_warnings: list[str] = Field(default_factory=list)


class AnalyticsLoadStatus(BaseModel):
    """Health status for analytics persistence loading/parsing."""

    model_config = ConfigDict(extra="forbid")

    state: str
    warnings: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Analytics Engine
# ---------------------------------------------------------------------------


class PipelineAnalytics:
    """Records and analyses golden path pipeline metrics.

    Stores metrics as a JSON array in ``data_dir/pipeline_analytics.json``.
    """

    _FILENAME = "pipeline_analytics.json"

    def __init__(self, data_dir: Path) -> None:
        self._data_dir = data_dir
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._data_path = self._data_dir / self._FILENAME
        self._load_status = AnalyticsLoadStatus(state="uninitialized")
        self._runs: list[RunMetrics] = self._load()

    @property
    def load_status(self) -> AnalyticsLoadStatus:
        return self._load_status

    # -- persistence --------------------------------------------------------

    def _load(self) -> list[RunMetrics]:
        if not self._data_path.exists():
            self._load_status = AnalyticsLoadStatus(state="no_analytics_yet")
            return []
        try:
            raw = json.loads(self._data_path.read_text(encoding="utf-8"))
            if not isinstance(raw, list):
                self._load_status = AnalyticsLoadStatus(
                    state="corrupt",
                    warnings=["Analytics payload root must be an array of run records."],
                )
                return []
            runs: list[RunMetrics] = []
            warnings: list[str] = []
            for idx, run in enumerate(raw):
                try:
                    runs.append(RunMetrics.model_validate(run))
                except ValueError as exc:
                    warnings.append(f"Skipped invalid analytics record at index {idx}: {exc}")
            self._load_status = AnalyticsLoadStatus(
                state="partial" if warnings else "loaded",
                warnings=warnings,
            )
            return runs
        except json.JSONDecodeError as exc:
            self._load_status = AnalyticsLoadStatus(
                state="corrupt",
                warnings=[f"Analytics JSON decode failed: {exc}"],
            )
            return []
        except OSError as exc:
            self._load_status = AnalyticsLoadStatus(
                state="unreadable",
                warnings=[f"Analytics file unreadable: {exc}"],
            )
            return []
        except ValueError as exc:
            self._load_status = AnalyticsLoadStatus(
                state="corrupt",
                warnings=[f"Analytics validation failed: {exc}"],
            )
            return []

    def _save(self) -> None:
        data = [r.model_dump(mode="json") for r in self._runs]
        self._data_path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

    # -- recording ----------------------------------------------------------

    def record_run(self, result: Any) -> RunMetrics:
        """Extract metrics from a GoldenPathResult and persist.

        Parameters
        ----------
        result:
            A ``GoldenPathResult`` instance (or duck-typed equivalent).

        Returns
        -------
        RunMetrics
            The recorded metrics object.
        """
        stage_metrics: list[StageMetric] = []
        for stage in getattr(result, "stages", []):
            stage_metrics.append(
                StageMetric(
                    stage=stage.stage,
                    status=(
                        stage.status.value if hasattr(stage.status, "value") else str(stage.status)
                    ),
                    duration_ms=getattr(stage, "duration_ms", 0),
                    artifact_count=len(getattr(stage, "artifact_ids", [])),
                    summary=getattr(stage, "summary", ""),
                )
            )

        stages_passed = sum(1 for s in stage_metrics if s.status == "success")
        stages_failed = sum(1 for s in stage_metrics if s.status == "failed")

        # Extract QA metrics
        qa_metric = self._extract_qa_metric(result)

        # Extract draft info
        draft = getattr(result, "draft", None)
        chapter_count = len(draft.chapters) if draft else 0
        total_word_count = draft.total_word_count if draft else 0

        user_input = getattr(result, "input", None)

        metrics = RunMetrics(
            run_id=getattr(result, "run_id", "unknown"),
            project_id=getattr(result, "project_id", None),
            project_title=(
                getattr(result, "project_title", None)
                or (getattr(user_input, "title", None) if user_input else None)
            ),
            recorded_at=datetime.now(UTC).isoformat(),
            success=getattr(result, "success", False),
            total_stages=len(stage_metrics),
            stages_passed=stages_passed,
            stages_failed=stages_failed,
            total_duration_ms=sum(s.duration_ms for s in stage_metrics),
            stage_metrics=stage_metrics,
            qa_metric=qa_metric,
            chapter_count=chapter_count,
            total_word_count=total_word_count,
            genre=getattr(user_input, "genre", "") if user_input else "",
            title=getattr(user_input, "title", "") if user_input else "",
            error=getattr(result, "error", None),
        )

        self._runs.append(metrics)
        self._save()
        return metrics

    @staticmethod
    def _extract_qa_metric(result: Any) -> QAMetric | None:
        """Extract QA-specific metrics from a GoldenPathResult."""
        # Look for QA data in stage results
        qa_stage = None
        for stage in getattr(result, "stages", []):
            if stage.stage == "qa_evaluation":
                qa_stage = stage
                break

        if qa_stage is None:
            return None

        # Parse QA summary to extract counts
        summary = qa_stage.summary
        checks_passed = 0
        checks_total = 0
        parse_warnings: list[str] = []
        if "/" in summary:
            try:
                parts = summary.split(":")[-1].strip().split("/")
                checks_passed = int(parts[0].strip())
                checks_total = int(parts[1].split()[0].strip())
            except (ValueError, IndexError):
                parse_warnings.append(f"Unable to parse checks summary from: {summary}")

        overall_status = "pass" if "PASS" in summary.upper() else "fail"

        # Check for narrative score in summary
        narrative_score = None
        if "narrative score:" in summary.lower():
            try:
                score_part = summary.lower().split("narrative score:")[1]
                narrative_score = float(score_part.split(")")[0].strip())
            except (ValueError, IndexError):
                parse_warnings.append(f"Unable to parse narrative score from: {summary}")

        # Check for revision
        revision_log = getattr(result, "revision_log", None)
        revision_applied = getattr(result, "revision_applied", False)
        revision_cycles = 0
        post_revision_status = None
        revision_effectiveness = None
        if revision_log is not None:
            revision_cycles = getattr(revision_log, "total_passes", 0)
            post_revision_status = getattr(revision_log, "final_qa_status", None)
            # Compute revision effectiveness as ratio of resolved to found
            total_found = getattr(revision_log, "total_issues_found", 0)
            total_resolved = getattr(revision_log, "total_issues_resolved", 0)
            if total_found > 0:
                revision_effectiveness = round(total_resolved / total_found, 4)

        return QAMetric(
            overall_status=overall_status,
            checks_total=checks_total,
            checks_passed=checks_passed,
            checks_failed=checks_total - checks_passed,
            narrative_score=narrative_score,
            high_severity_issues=0,
            revision_applied=revision_applied,
            revision_cycles=revision_cycles,
            post_revision_status=post_revision_status,
            revision_effectiveness=revision_effectiveness,
            parse_warnings=parse_warnings,
        )

    # -- analysis -----------------------------------------------------------

    def get_summary(self, runs: list[RunMetrics] | None = None) -> AnalyticsSummary:
        """Compute aggregate analytics across all recorded runs."""
        source_runs = list(runs) if runs is not None else list(self._runs)

        if not source_runs:
            return AnalyticsSummary(
                last_updated=datetime.now(UTC).isoformat(),
                data_health=self._load_status.state,
                data_warnings=list(self._load_status.warnings),
            )

        total = len(source_runs)
        successful = sum(1 for r in source_runs if r.success)
        failed = total - successful

        word_counts = [r.total_word_count for r in source_runs if r.total_word_count > 0]
        chapter_counts = [r.chapter_count for r in source_runs if r.chapter_count > 0]
        durations = [r.total_duration_ms for r in source_runs if r.total_duration_ms > 0]

        # QA stats
        qa_runs = [r for r in source_runs if r.qa_metric is not None]
        qa_passed = sum(1 for r in qa_runs if r.qa_metric.overall_status == "pass")
        revision_count = sum(1 for r in qa_runs if r.qa_metric.revision_applied)

        # Stage aggregates
        stage_aggregates = self._compute_stage_aggregates(source_runs)

        # QA trends
        qa_trends = self._compute_qa_trends(source_runs)

        # Genre distribution
        genre_dist: dict[str, int] = {}
        for r in source_runs:
            if r.genre:
                genre_dist[r.genre] = genre_dist.get(r.genre, 0) + 1

        # Most common failure stage
        failure_stages: dict[str, int] = {}
        for r in source_runs:
            for s in r.stage_metrics:
                if s.status == "failed":
                    failure_stages[s.stage] = failure_stages.get(s.stage, 0) + 1
        most_common_failure = (
            max(failure_stages, key=lambda s: failure_stages[s]) if failure_stages else None
        )

        total_stage_slots = sum(r.total_stages for r in source_runs)
        complete_stage_slots = sum(
            1
            for r in source_runs
            for sm in r.stage_metrics
            if sm.duration_ms > 0 and sm.status in ("success", "failed")
        )
        metrics_completeness = (
            round(complete_stage_slots / total_stage_slots, 4) if total_stage_slots > 0 else None
        )

        return AnalyticsSummary(
            total_runs=total,
            successful_runs=successful,
            failed_runs=failed,
            success_rate=round(successful / total, 4) if total > 0 else 0.0,
            avg_word_count=round(statistics.mean(word_counts), 1) if word_counts else 0.0,
            avg_chapter_count=round(statistics.mean(chapter_counts), 1) if chapter_counts else 0.0,
            avg_total_duration_ms=round(statistics.mean(durations), 1) if durations else 0.0,
            qa_pass_rate=round(qa_passed / len(qa_runs), 4) if qa_runs else 0.0,
            revision_rate=round(revision_count / len(qa_runs), 4) if qa_runs else 0.0,
            stage_aggregates=stage_aggregates,
            qa_trends=qa_trends,
            genre_distribution=genre_dist,
            most_common_failure_stage=most_common_failure,
            last_updated=datetime.now(UTC).isoformat(),
            metrics_completeness=metrics_completeness,
            data_health=self._load_status.state,
            data_warnings=list(self._load_status.warnings),
        )

    def _compute_stage_aggregates(
        self, runs: list[RunMetrics] | None = None
    ) -> list[StageAggregate]:
        """Compute per-stage aggregate statistics."""
        source_runs = list(runs) if runs is not None else list(self._runs)
        stage_data: dict[str, list[StageMetric]] = {}
        for run in source_runs:
            for sm in run.stage_metrics:
                stage_data.setdefault(sm.stage, []).append(sm)

        aggregates: list[StageAggregate] = []
        # Maintain a stable stage ordering
        seen_order: list[str] = []
        for run in source_runs:
            for sm in run.stage_metrics:
                if sm.stage not in seen_order:
                    seen_order.append(sm.stage)

        for stage_name in seen_order:
            metrics_list = stage_data[stage_name]
            total = len(metrics_list)
            passed = sum(1 for m in metrics_list if m.status == "success")
            failed = total - passed
            durations = [m.duration_ms for m in metrics_list if m.duration_ms > 0]

            p95: float | None = None
            if durations:
                sorted_d = sorted(durations)
                idx = int(0.95 * len(sorted_d))
                p95 = float(sorted_d[min(idx, len(sorted_d) - 1)])

            aggregates.append(
                StageAggregate(
                    stage=stage_name,
                    total_runs=total,
                    pass_count=passed,
                    fail_count=failed,
                    pass_rate=round(passed / total, 4) if total > 0 else 0.0,
                    avg_duration_ms=round(statistics.mean(durations), 1) if durations else None,
                    min_duration_ms=min(durations) if durations else None,
                    max_duration_ms=max(durations) if durations else None,
                    p95_duration_ms=p95,
                )
            )

        return aggregates

    def _compute_qa_trends(self, runs: list[RunMetrics] | None = None) -> list[QATrend]:
        """Build QA trend timeline from recorded runs."""
        source_runs = list(runs) if runs is not None else list(self._runs)
        trends: list[QATrend] = []
        for run in source_runs:
            if run.qa_metric is None:
                continue
            qm = run.qa_metric
            pass_rate = round(qm.checks_passed / qm.checks_total, 4) if qm.checks_total > 0 else 0.0
            trends.append(
                QATrend(
                    run_id=run.run_id,
                    recorded_at=run.recorded_at,
                    overall_status=qm.overall_status,
                    checks_passed=qm.checks_passed,
                    checks_total=qm.checks_total,
                    pass_rate=pass_rate,
                    narrative_score=qm.narrative_score,
                    revision_applied=qm.revision_applied,
                )
            )
        return trends

    def get_runs(
        self,
        project_id: str | None = None,
        run_ids: set[str] | None = None,
    ) -> list[RunMetrics]:
        """Return all recorded run metrics."""
        runs = list(self._runs)
        if run_ids is not None:
            runs = [run for run in runs if run.run_id in run_ids]
        if project_id is not None:
            runs = [run for run in runs if run.project_id == project_id]
        return runs

    def get_run(self, run_id: str) -> RunMetrics | None:
        """Return metrics for a specific run."""
        for r in self._runs:
            if r.run_id == run_id:
                return r
        return None

    def clear(self) -> None:
        """Clear all recorded analytics data."""
        self._runs.clear()
        self._save()
