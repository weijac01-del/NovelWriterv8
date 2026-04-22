from __future__ import annotations

from .conftest import guardrail_xfail


@guardrail_xfail(
    tracker_id="WORKFLOW_STATE_CORRUPTION_MASQUERADE",
    file_ref="src/novelwriter/web/app.py:4937",
    reason="corrupt workflow-state falls back to rebuilt session state",
)
def test_workflow_state_corruption_is_not_masqueraded_as_clean_state(web_client, tmp_path) -> None:
    run_id = "RUN-CORRUPT"
    session_path = tmp_path / "checkpoints" / f"golden-path-session-{run_id}.json"
    workflow_path = tmp_path / "checkpoints" / f"workflow-state-{run_id}.json"

    session_path.write_text(
        '{"run_id":"RUN-CORRUPT","status":"running","created_at":"2026-01-01T00:00:00Z","updated_at":"2026-01-01T00:00:00Z","prepared":{}}',
        encoding="utf-8",
    )
    workflow_path.write_text("{broken", encoding="utf-8")

    response = web_client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert response.status_code >= 500


def test_workflow_state_absent_returns_not_found(web_client) -> None:
    response = web_client.get("/api/golden-path/runs/RUN-MISSING/workflow-state")
    assert response.status_code == 404
