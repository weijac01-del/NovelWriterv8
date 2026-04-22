from __future__ import annotations

from .conftest import guardrail_xfail


@guardrail_xfail(
    tracker_id="WEB_PROJECT_RECORD_CORRUPTION_MASQUERADE",
    file_ref="src/novelwriter/web/app.py:4361",
    reason="corrupt project record is treated as absent project state",
)
def test_project_spec_read_path_distinguishes_corrupt_from_absent(web_client, tmp_path) -> None:
    project_id = "PROJ-CORRUPT"
    path = tmp_path / "checkpoints" / f"project-record-{project_id}.json"
    path.write_text("{not-json", encoding="utf-8")

    response = web_client.get(f"/api/projects/{project_id}")
    assert response.status_code >= 500


def test_mode_readiness_does_not_report_healthy_when_required_state_load_fails(
    web_client, monkeypatch
) -> None:
    created = web_client.post(
        "/api/projects",
        json={"title": "Readiness Guardrail", "workflow_mode": "quick_draft", "context": {}},
    )
    project_id = created.json()["project_id"]

    from novelwriter.web import app as web_app_module

    def _boom(*args, **kwargs):
        raise ValueError("required state unreadable")

    monkeypatch.setattr(web_app_module, "_project_spec_payload", _boom)

    original_load = web_app_module._load_classified_json

    def _conditional_load(path, *, allow_non_live, context):
        if str(context).startswith("Project mode readiness artifact"):
            raise ValueError("required state unreadable")
        return original_load(path, allow_non_live=allow_non_live, context=context)

    monkeypatch.setattr(web_app_module, "_load_classified_json", _conditional_load)

    response = web_client.get(f"/api/projects/{project_id}/mode/readiness")
    if response.status_code >= 500:
        return
    body = response.json()
    assert not body.get("drafting_ready", False)
    assert body.get("blockers"), "readiness load failure must not masquerade as healthy readiness"


def test_runtime_controls_absent_spec_returns_structured_empty_only_for_legit_absence(web_client):
    created = web_client.post(
        "/api/projects",
        json={"title": "Guardrail", "workflow_mode": "hybrid", "context": {}},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]
    response = web_client.get(
        "/api/workstation/runtime-controls/catalog",
        params={"project_id": project_id},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["spec_id"] is None
    assert payload["controls"] == []
