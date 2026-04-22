from __future__ import annotations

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


def _seed_segment_provenance(
    *,
    app_module,
    chapter_id: str,
    active_version_id: str,
    source_version_id: str,
    driver_keys_by_segment: dict[str, list[str]] | None = None,
    run_id: str = "RRUN-TEST-PROPAGATION",
    snapshot_id: str = "CSNAP-TEST-PROPAGATION",
) -> None:
    segment_authorship = {
        "SEG-INTRO-A": "ai_generated",
        "SEG-SETUP-B": "ai_generated",
        "SEG-TARGET-C": "human_authored",
        "SEG-TAIL-D": "ai_generated",
    }
    for idx, segment_id in enumerate(["SEG-INTRO-A", "SEG-SETUP-B", "SEG-TARGET-C", "SEG-TAIL-D"]):
        upstream_driver_keys = (driver_keys_by_segment or {}).get(segment_id, [])
        block = app_module.build_provenance_block_record(
            block_id=f"PBLK-SEED-{active_version_id}-{segment_id}",
            version_id=active_version_id,
            chapter_id=chapter_id,
            project_id=ARCHIVE_SIEGE_DEMO_PROJECT_ID,
            receipt_id=f"OREC-SEED-{active_version_id}",
            run_id=run_id,
            snapshot_id=snapshot_id,
            pack_references={},
            created_at="2026-04-22T00:00:00+00:00",
            authorship_type=segment_authorship[segment_id],
            granularity="block",
            operation_family="chapter_refresh",
            source_version_id=source_version_id,
            source_segment_id=segment_id,
            target_version_id=active_version_id,
            target_segment_id=segment_id,
            segment={
                "segment_id": segment_id,
                "chapter_id": chapter_id,
                "version_id": active_version_id,
                "block_index": idx,
                "start_offset": 0,
                "end_offset": 40,
                "upstream_driver_keys": upstream_driver_keys,
            },
            ancestry=[
                {
                    "source_version_id": source_version_id,
                    "source_segment_id": segment_id,
                    "target_version_id": active_version_id,
                    "target_segment_id": segment_id,
                    "relation": "copied",
                }
            ],
            migration_state="not_applicable",
            conflict_state="none",
        )
        app_module._write_json(app_module._artifact_path(block["block_id"]), block)


def test_surgical_flow_through_preflight_fails_open_when_segment_lineage_is_missing(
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
        app_module, "_require_chapter_factory_upstream_gates", lambda *_a, **_k: None
    )

    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    composed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert composed.status_code == 200

    original_context = app_module._project_governing_context

    def changed_context(project_id: str):
        context = original_context(project_id)
        context["predraft_refs"] = dict(context["predraft_refs"])
        structure = dict(context["predraft_refs"]["structure_model"])
        structure["revision_id"] = "STRUCT-NO-LINEAGE-001"
        context["predraft_refs"]["structure_model"] = structure
        return context

    monkeypatch.setattr(app_module, "_project_governing_context", changed_context)
    planning_grid = client.get("/api/workstation/planning-grid", params=ws_params).json()
    row_id = planning_grid["rows"][0]["id"]
    assert (
        client.patch(
            f"/api/workstation/planning-grid/{row_id}",
            params=ws_params,
            json={"notes": "trigger stale"},
        ).status_code
        == 200
    )

    preflight = client.post(
        f"/api/planning-studio/chapters/{chapter_id}/flow-through-propagation/preflight",
        params=ws_params,
    )
    assert preflight.status_code == 200
    body = preflight.json()
    assert body["changed_upstream_drivers"]
    assert body["surgical_safe"] is False
    assert body["unresolved_segment_evidence"] or "not covered" in body["reason"].lower()
    assert body["fallback_recommendation"].startswith("Use full refresh")

    execute = client.post(
        f"/api/planning-studio/chapters/{chapter_id}/flow-through-propagation",
        params=ws_params,
        json={"note": "try unsafe"},
    )
    assert execute.status_code == 409
    detail = execute.json()["detail"]
    assert detail["error"] == "surgical_propagation_unsafe"
    assert detail["fallback"]["route"] == "/api/planning-studio/refresh-chapter"


def test_surgical_flow_through_rewrites_only_target_segment_and_persists_segment_provenance(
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
        app_module, "_require_chapter_factory_upstream_gates", lambda *_a, **_k: None
    )

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    source_version_id = compose.json()["version_id"]

    manual_html = "".join(
        [
            "<p>Seg1 baseline.</p>",
            "<p>Seg2 baseline.</p>",
            "<p>Seg3 old planning text.</p>",
            "<p>Seg4 untouched canonical tail.</p>",
        ]
    )
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": manual_html, "note": "setup segments"},
        ).status_code
        == 200
    )
    chapter_after_manual = next(
        item
        for item in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if item["chapter_id"] == chapter_id
    )
    active_version_id = chapter_after_manual["active_version_id"]
    original_context = app_module._project_governing_context

    def changed_context(project_id: str):
        context = original_context(project_id)
        context["predraft_refs"] = dict(context["predraft_refs"])
        structure = dict(context["predraft_refs"]["structure_model"])
        structure["revision_id"] = "STRUCT-SURG-001"
        context["predraft_refs"]["structure_model"] = structure
        return context

    monkeypatch.setattr(app_module, "_project_governing_context", changed_context)
    _seed_segment_provenance(
        app_module=app_module,
        chapter_id=chapter_id,
        active_version_id=active_version_id,
        source_version_id=source_version_id,
        driver_keys_by_segment={
            "SEG-INTRO-A": ["predraft:scene_cards"],
            "SEG-SETUP-B": ["predraft:sequence_notes"],
            "SEG-TARGET-C": ["predraft:structure_model"],
            "SEG-TAIL-D": ["pack:voice_pack_id"],
        },
    )

    planning_grid = client.get("/api/workstation/planning-grid", params=ws_params).json()
    row_id = planning_grid["rows"][0]["id"]
    assert (
        client.patch(
            f"/api/workstation/planning-grid/{row_id}",
            params=ws_params,
            json={"notes": "trigger predraft stale"},
        ).status_code
        == 200
    )

    original_prepare = app_module._prepare_packet_for_refresh

    def targeted_prepare(packet_ref: str, project_id: str, **kwargs):
        packet = original_prepare(packet_ref, project_id, **kwargs)
        packet["manuscript_html"] = "".join(
            [
                "<p>Seg1 regen should not apply.</p>",
                "<p>Seg2 regen should not apply.</p>",
                "<p>Seg3 regenerated planning text.</p>",
                "<p>Seg4 regen should not apply.</p>",
            ]
        )
        return packet

    monkeypatch.setattr(app_module, "_prepare_packet_for_refresh", targeted_prepare)

    preflight = client.post(
        f"/api/planning-studio/chapters/{chapter_id}/flow-through-propagation/preflight",
        params=ws_params,
    )
    assert preflight.status_code == 200
    preflight_body = preflight.json()
    assert preflight_body["surgical_safe"] is True
    assert preflight_body["affected_target_segments"] == [{"segment_id": "SEG-TARGET-C"}]

    execute = client.post(
        f"/api/planning-studio/chapters/{chapter_id}/flow-through-propagation",
        params=ws_params,
        json={"note": "surgical"},
    )
    assert execute.status_code == 200

    chapters_after = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    updated = next(c for c in chapters_after if c["chapter_id"] == chapter_id)
    prose = updated["prose"]
    assert "Seg3 regenerated planning text." in prose
    assert "Seg4 untouched canonical tail." in prose
    assert "Seg1 baseline." in prose

    migration_review = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/migration-review",
        params=ws_params,
    )
    assert migration_review.status_code == 200
    records = migration_review.json()["records"]
    by_segment = {
        record.get("target_segment_id") or (record.get("segment") or {}).get("segment_id"): record
        for record in records
    }
    assert by_segment["SEG-TAIL-D"]["authorship_type"] == "ai_generated"
    assert by_segment["SEG-TARGET-C"]["migration_state"] in {
        "migrated_cleanly",
        "migrated_with_transformation",
        "conflicted",
        "not_migrated",
    }


def test_surgical_flow_through_fails_open_when_durable_segment_mapping_is_ambiguous(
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
        app_module, "_require_chapter_factory_upstream_gates", lambda *_a, **_k: None
    )

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    source_version_id = compose.json()["version_id"]
    active_version_id = compose.json()["version_id"]
    _seed_segment_provenance(
        app_module=app_module,
        chapter_id=chapter_id,
        active_version_id=active_version_id,
        source_version_id=source_version_id,
        driver_keys_by_segment={
            "SEG-INTRO-A": ["predraft:scene_cards"],
            "SEG-SETUP-B": ["predraft:sequence_notes"],
            "SEG-TARGET-C": ["predraft:structure_model"],
            "SEG-TAIL-D": ["pack:voice_pack_id"],
        },
    )

    original_context = app_module._project_governing_context

    def changed_context(project_id: str):
        context = original_context(project_id)
        context["predraft_refs"] = dict(context["predraft_refs"])
        structure = dict(context["predraft_refs"]["structure_model"])
        structure["revision_id"] = "STRUCT-AMBIG-001"
        context["predraft_refs"]["structure_model"] = structure
        return context

    monkeypatch.setattr(app_module, "_project_governing_context", changed_context)
    planning_grid = client.get("/api/workstation/planning-grid", params=ws_params).json()
    row_id = planning_grid["rows"][0]["id"]
    assert (
        client.patch(
            f"/api/workstation/planning-grid/{row_id}",
            params=ws_params,
            json={"notes": "trigger mapping ambiguity"},
        ).status_code
        == 200
    )

    original_prepare = app_module._prepare_packet_for_refresh

    def ambiguous_prepare(packet_ref: str, project_id: str, **kwargs):
        packet = original_prepare(packet_ref, project_id, **kwargs)
        packet["manuscript_html"] = "".join(
            [
                "<p>Extra lead paragraph causing mapping ambiguity.</p>",
                "<p>Regenerated 1.</p>",
                "<p>Regenerated 2.</p>",
                "<p>Regenerated 3.</p>",
                "<p>Regenerated 4.</p>",
            ]
        )
        return packet

    monkeypatch.setattr(app_module, "_prepare_packet_for_refresh", ambiguous_prepare)

    preflight = client.post(
        f"/api/planning-studio/chapters/{chapter_id}/flow-through-propagation/preflight",
        params=ws_params,
    )
    assert preflight.status_code == 200
    assert preflight.json()["surgical_safe"] is True

    execute = client.post(
        f"/api/planning-studio/chapters/{chapter_id}/flow-through-propagation",
        params=ws_params,
        json={"note": "mapping ambiguity"},
    )
    assert execute.status_code == 409
    detail = execute.json()["detail"]
    assert detail["error"] == "surgical_mapping_ambiguous"
    assert detail["fallback"]["route"] == "/api/planning-studio/refresh-chapter"
