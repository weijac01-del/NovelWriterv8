from __future__ import annotations

from novelwriter.pipeline_analytics import PipelineAnalytics

from .conftest import guardrail_xfail


def _is_explicitly_degraded(analytics: PipelineAnalytics) -> bool:
    for attr in ("load_status", "degraded", "corrupt_state", "warnings"):
        if hasattr(analytics, attr):
            value = getattr(analytics, attr)
            if isinstance(value, bool) and value:
                return True
            if isinstance(value, str) and value.lower() in {"degraded", "corrupt", "error"}:
                return True
            if isinstance(value, (list, tuple, set)) and len(value) > 0:
                return True
    return False


@guardrail_xfail(
    tracker_id="ANALYTICS_CORRUPTION_MASQUERADE",
    file_ref="src/novelwriter/pipeline_analytics.py:156",
    reason="corrupt analytics currently loads as healthy empty history with no explicit degraded signal",
)
def test_corrupt_analytics_file_is_not_masqueraded_as_healthy_empty_history(
    tmp_path, corrupt_json_file
) -> None:
    corrupt_json_file(tmp_path / "pipeline_analytics.json")

    try:
        analytics = PipelineAnalytics(data_dir=tmp_path)
    except (ValueError, RuntimeError, OSError):
        return

    assert _is_explicitly_degraded(analytics), "corruption must be distinguishable from clean empty"


def test_missing_analytics_file_is_legitimately_empty(tmp_path) -> None:
    analytics = PipelineAnalytics(data_dir=tmp_path)
    assert analytics.get_runs() == []
