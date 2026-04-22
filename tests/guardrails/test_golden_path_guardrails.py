from __future__ import annotations

import logging

from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

from .conftest import guardrail_xfail


@guardrail_xfail(
    tracker_id="GOLDEN_PATH_ANALYTICS_SIDE_CHANNEL",
    file_ref="src/novelwriter/golden_path.py:2944",
    reason="analytics failure is swallowed with no explicit degradation signal",
)
def test_golden_path_analytics_failure_is_explicitly_surfaced(tmp_path, monkeypatch, caplog) -> None:
    from novelwriter import golden_path as gp

    def _boom(*args, **kwargs):
        raise RuntimeError("analytics write failed")

    monkeypatch.setattr(gp.PipelineAnalytics, "record_run", _boom)

    runner = GoldenPathRunner(output_dir=tmp_path)
    with caplog.at_level(logging.WARNING):
        result = runner.run(GoldenPathInput(seed_idea="A hidden city wakes beneath an inland sea."))

    result_fields = []
    if hasattr(result, "model_dump"):
        result_fields = list(result.model_dump().keys())
    explicit_signal = (
        "analytics" in caplog.text.lower()
        or any("analytics" in field.lower() for field in result_fields)
        or "analytics" in str(getattr(result, "error", "")).lower()
    )
    assert explicit_signal, "analytics side-channel failure should be visible as degraded/error state"
