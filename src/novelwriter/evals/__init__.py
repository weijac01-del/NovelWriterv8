"""Evaluation framework for NovelWriter AI pipeline stages.

Provides structured eval cases, regression detection, and human-readable
report generation tied to the stage scoring system.
"""

from .framework import EvalCase, EvalRun, EvalRunner, EvalSuite, StageEvalFunction
from .regression import RegressionDetector, RegressionReport, StageDelta
from .reports import (
    format_eval_run_summary,
    format_regression_report,
    format_stage_scorecard,
    write_json_artifact,
    write_text_report,
)

__all__ = [
    # framework
    "EvalCase",
    "EvalRun",
    "EvalRunner",
    "EvalSuite",
    "StageEvalFunction",
    # regression
    "RegressionDetector",
    "RegressionReport",
    "StageDelta",
    # reports
    "format_eval_run_summary",
    "format_regression_report",
    "format_stage_scorecard",
    "write_json_artifact",
    "write_text_report",
]
