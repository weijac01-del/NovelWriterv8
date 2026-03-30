"""Human-readable report generation for NovelWriter AI evaluation results."""

from __future__ import annotations

import json
from pathlib import Path

from novelwriter.scoring.metrics import StageScoreResult

from .framework import EvalRun
from .regression import RegressionReport


def format_stage_scorecard(result: StageScoreResult) -> str:
    """Format a single stage score result as a human-readable scorecard."""
    lines = [
        f"═══ Stage Scorecard: {result.stage.value} ═══",
        f"Overall Score : {result.overall_score:.2%}",
        f"Pass/Fail     : {'✅ PASS' if result.passed else '❌ FAIL'}",
        f"Threshold     : {result.threshold:.0%}",
    ]
    if result.model_id:
        lines.append(f"Model         : {result.model_id}")
    if result.prompt_variant:
        lines.append(f"Prompt        : {result.prompt_variant}")
    if result.cost_usd is not None:
        lines.append(f"Cost          : ${result.cost_usd:.4f}")
    if result.latency_ms is not None:
        lines.append(f"Latency       : {result.latency_ms:.0f}ms")

    lines.append("")
    lines.append("Metrics:")
    for m in result.metrics:
        bar = "█" * int(m.score * 20) + "░" * (20 - int(m.score * 20))
        lines.append(f"  {m.name:<25} {m.score:.2f} [{bar}]")
        if m.rationale:
            lines.append(f"    └─ {m.rationale}")

    return "\n".join(lines)


def format_eval_run_summary(run: EvalRun) -> str:
    """Format an eval run as a human-readable summary."""
    lines = [
        f"═══ Eval Run: {run.suite_id} ({run.stage.value}) ═══",
        f"Timestamp: {run.timestamp}",
        f"Cases: {run.summary.get('total_cases', 0)}",
        f"Passed: {run.summary.get('passed', 0)}",
        f"Failed: {run.summary.get('failed', 0)}",
        f"Pass Rate: {run.summary.get('pass_rate', 0):.2%}",
        f"Avg Score: {run.summary.get('avg_score', 0):.4f}",
        "",
    ]
    for i, result in enumerate(run.results, 1):
        status = "✅" if result.passed else "❌"
        case_id = result.metadata.get("case_id", f"case-{i}")
        lines.append(f"  {status} {case_id}: {result.overall_score:.2%}")

    return "\n".join(lines)


def format_regression_report(report: RegressionReport) -> str:
    """Format a regression report as human-readable text."""
    lines = [
        "═══ Regression Report ═══",
        f"Baseline  : {report.baseline_id}",
        f"Candidate : {report.candidate_id}",
        f"Verdict   : {'⛔ BLOCKED' if report.block_merge else '✅ OK'}",
        "",
        report.summary,
        "",
        "Stage Deltas:",
    ]
    for d in report.deltas:
        indicator = "📉" if d.regressed else ("📈" if d.improved else "➖")
        lines.append(
            f"  {indicator} {d.stage.value:<25} "
            f"{d.baseline_score:.2%} → {d.candidate_score:.2%} "
            f"(Δ {d.delta:+.2%})"
        )

    return "\n".join(lines)


def write_json_artifact(data: dict, path: Path) -> None:
    """Write a machine-readable JSON artifact."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str))


def write_text_report(text: str, path: Path) -> None:
    """Write a human-readable text report."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
