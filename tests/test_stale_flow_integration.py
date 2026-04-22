import os
from pathlib import Path

from fastapi.testclient import TestClient

from novelwriter.web.archive_siege_seed import ARCHIVE_SIEGE_DEMO_PROJECT_ID


def _build_client(tmp_path: Path) -> TestClient:
    import novelwriter.web.app as web_app_module

    repo_root = Path(__file__).resolve().parents[1]
    example_dir = repo_root / "pipeline" / "03_PIPELINE" / "schemas" / "examples"

    os.environ["NOVELWRITER_QUEUE_MODE"] = "degraded_threadpool"
    web_app_module.CHECKPOINT_DIR = tmp_path / "checkpoints"
    web_app_module.EDITORIAL_DIR = tmp_path / "editorial"
    web_app_module.BENCHMARK_DIR = tmp_path / "benchmarks"
    web_app_module.ARTIFACT_DIR = tmp_path / "artifacts"
    web_app_module.REPO_ROOT = tmp_path
    web_app_module.EXAMPLE_DIR = example_dir

    web_app_module.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.BENCHMARK_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    app = web_app_module.create_app()
    return TestClient(app)


def test_stale_flow_through_provenance_end_to_end_truthful_integration(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    chapters = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    chapter_id = chapters[0]["chapter_id"]
    warning_chapter_id = chapters[1]["chapter_id"]

    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    compose_body = compose.json()
    assert compose_body["status"] == "succeeded"
    composed_version_id = compose_body["version_id"]
    assert composed_version_id

    # Manual-edit-loss warning path uses a second chapter so stale queue truth
    # for the refresh target remains AI-source driven.
    warning_compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": warning_chapter_id},
    )
    assert warning_compose.status_code == 200
    assert warning_compose.json()["status"] == "succeeded"

    manual_save = client.patch(
        f"/api/writing-studio/chapters/{warning_chapter_id}",
        params=ws_params,
        json={
            "prose": (
                "<p>Manual layering text added after composition for truthful integration checks, "
                "including substantially changed wording that should exceed the preflight "
                "manual-delta warning threshold.</p>"
            ),
            "note": "Manual integration edit",
        },
    )
    assert manual_save.status_code == 200

    preflight = client.get(
        f"/api/planning-studio/chapters/{warning_chapter_id}/refresh-preflight",
        params=ws_params,
    )
    assert preflight.status_code == 200
    preflight_body = preflight.json()
    assert preflight_body["requires_manual_edit_loss_warning"] is True
    assert preflight_body["manual_added_words"] >= 20

    original_context = app_module._project_governing_context

    def changed_context(project_id: str):
        context = original_context(project_id)
        context["governed_revision"] = "SPEC-INTEGRATION-STALE-001"
        context["predraft_refs"] = dict(context["predraft_refs"])
        structure = dict(context["predraft_refs"]["structure_model"])
        structure["revision_id"] = "STRUCT-INTEGRATION-STALE-001"
        context["predraft_refs"]["structure_model"] = structure
        controls = dict(context["runtime_controls"])
        selected = dict(controls.get("selected_packs") or {})
        selected["voice_pack_id"] = "VP-INTEGRATION-STALE-001"
        controls["selected_packs"] = selected
        context["runtime_controls"] = controls
        return context

    monkeypatch.setattr(app_module, "_project_governing_context", changed_context)
    planning_grid = client.get("/api/workstation/planning-grid", params=ws_params).json()
    row_id = planning_grid["rows"][0]["id"]
    assert (
        client.patch(
            f"/api/workstation/planning-grid/{row_id}",
            params=ws_params,
            json={"notes": "Trigger upstream downstream-driving sync"},
        ).status_code
        == 200
    )

    stale = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/stale-state",
        params=ws_params,
    )
    assert stale.status_code == 200
    stale_body = stale.json()
    assert stale_body["state"] in {"impacted", "stale", "conflicting"}
    assert stale_body["changes"]

    queue = client.get("/api/planning-studio/stale-queue", params=ws_params)
    assert queue.status_code == 200
    queue_body = queue.json()
    queue_row = next(item for item in queue_body["chapters"] if item["chapter_id"] == chapter_id)
    assert queue_row["state"] in {"impacted", "stale", "conflicting"}
    assert queue_row["changes"]

    refresh = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert refresh.status_code == 200
    refresh_body = refresh.json()
    assert refresh_body["status"] in {"succeeded", "committed_pending_finalization"}
    assert refresh_body["version_id"]
    assert refresh_body["writing_studio_path"]
    assert f"refresh_run_id={refresh_body['run_id']}" in refresh_body["writing_studio_path"]
    assert f"compare_to={composed_version_id}" in refresh_body["writing_studio_path"]

    refreshed_summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params=ws_params,
    )
    assert refreshed_summary.status_code == 200
    refreshed_summary_body = refreshed_summary.json()
    assert refreshed_summary_body["version_source"] == "ai_refresh"
    assert refreshed_summary_body["operation_family"] == "chapter_refresh"
    assert (
        refreshed_summary_body["operation_receipt_id"] == refresh_body["operation_receipt_id"]
    )

    receipt = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/operation-receipt",
        params=ws_params,
    )
    assert receipt.status_code == 200
    receipt_body = receipt.json()["operation_receipt"]
    assert receipt_body is not None
    assert receipt_body["operation_family"] == "chapter_refresh"
    assert receipt_body["prior_version_id"] == composed_version_id

    records = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params=ws_params,
    )
    assert records.status_code == 200
    record_list = records.json()["provenance_records"]
    assert record_list
    assert any(record["authorship_type"] == "ai_generated" for record in record_list)

    # Compare/revert coverage via revert endpoint + provenance lineage.
    revert_after_refresh = client.post(
        f"/api/writing-studio/chapters/{chapter_id}/revert",
        params=ws_params,
        json={"version_id": composed_version_id},
    )
    assert revert_after_refresh.status_code == 200
    chapter_after_revert = client.get("/api/writing-studio/chapters", params=ws_params).json()[
        "chapters"
    ][0]
    active_revert_version_id = chapter_after_revert["active_version_id"]
    active_revert_version = next(
        version
        for version in chapter_after_revert["versions"]
        if version["version_id"] == active_revert_version_id
    )
    assert active_revert_version["source"] == "revert"
    assert active_revert_version["reverted_to_version_id"] == composed_version_id

    revert_summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params={**ws_params, "version_id": active_revert_version_id},
    )
    assert revert_summary.status_code == 200
    revert_summary_body = revert_summary.json()
    assert revert_summary_body["version_source"] == "revert"
    assert revert_summary_body["authorship_mix"]["ai_generated"] == 1
    assert revert_summary_body["authorship_mix"]["human_authored"] == 0
