"""End-to-end API route tests for V2 Planning-Document Import (Wave 1: Chapter Packets).

Tests the real HTTP endpoints: /api/planning/v2/import, /api/planning/v2/commit,
and /api/planning/v2/generate-prompt.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = REPO_ROOT / "workstreams" / "import_system" / "fixtures" / "v2"


def _load_fixture(kind: str, filename: str) -> bytes:
    """Load a fixture file as bytes."""
    path = FIXTURE_DIR / kind / filename
    return path.read_bytes()


def _valid_chapter_packet_envelope(
    document_id: str = "CHPK-ARCHIVE-001",
    title: str = "The Siege Begins",
) -> dict:
    """Build a valid V2 envelope for a chapter packet."""
    return {
        "contract_version": "v2.planning_import.v1",
        "target_document": {
            "kind": "chapter_packet",
            "label": title,
            "template_asset_id": "chapter_packet",
            "document_id": document_id,
        },
        "result_status": "ok",
        "fields": {
            "title": title,
            "chapter_job": "Establish the siege and introduce the defenders under pressure from the approaching army.",
            "opening_state": "The garrison receives word that the enemy has crossed the river.",
            "closing_state": "The gates are sealed; there is no retreat.",
            "irreversible_change": "The outer farms are burned to deny cover.",
            "chapter_end_pull": "A lone messenger arrives with an ultimatum.",
            "planned_scenes": [
                {
                    "scene_label": "The Warning Beacon",
                    "pov": "Captain Mirren",
                    "scene_job": "Introduce the protagonist watching the beacon flare.",
                    "pressure_source": "Time — the army is closer than expected.",
                    "turn_or_reveal": "The beacon was lit by a traitor.",
                    "exit_state": "Mirren orders the gates shut.",
                }
            ],
            "goal_conflict_chain": "Defend the walls vs. save the outer settlers.",
            "continuity_checks": ["River crossing established in chapter outline."],
            "writing_studio_emphasis": "Tight pacing, limited POV.",
        },
        "open_questions": [],
        "warnings": [],
        "unmapped_source_material": [],
    }


def _rewrite_fixture_document_id(fixture_bytes: bytes, new_document_id: str) -> bytes:
    """Rewrite a fixture's target_document.document_id."""
    data = json.loads(fixture_bytes)
    data["target_document"]["document_id"] = new_document_id
    return json.dumps(data).encode()


@pytest.fixture()
def seeded_client(tmp_path, monkeypatch):
    """Create a TestClient with seeded demo data and bootstrapped chapter packets."""
    from novelwriter.web import app as web_app_module
    from fastapi.testclient import TestClient

    monkeypatch.setenv("NOVELWRITER_QUEUE_MODE", "degraded_threadpool")
    monkeypatch.setattr(web_app_module, "CHECKPOINT_DIR", tmp_path / "checkpoints")
    monkeypatch.setattr(web_app_module, "EDITORIAL_DIR", tmp_path / "editorial")
    monkeypatch.setattr(web_app_module, "BENCHMARK_DIR", tmp_path / "benchmarks")
    monkeypatch.setattr(web_app_module, "ARTIFACT_DIR", tmp_path / "artifacts")
    monkeypatch.setattr(web_app_module, "REPO_ROOT", tmp_path)

    for d in [
        web_app_module.CHECKPOINT_DIR,
        web_app_module.EDITORIAL_DIR,
        web_app_module.BENCHMARK_DIR,
        web_app_module.ARTIFACT_DIR,
    ]:
        d.mkdir(parents=True, exist_ok=True)

    app = web_app_module.create_app()
    client = TestClient(app)

    # Seed demo project + bootstrap chapter packets
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    boot_resp = client.post(
        "/api/workstation/chapter-packets/bootstrap",
        params={"project_id": "PROJ-001"},
    )
    assert boot_resp.status_code == 200

    return client


def _first_packet_id(client) -> str:
    """Get the first chapter packet ID from the demo project."""
    resp = client.get(
        "/api/workstation/chapter-packets",
        params={"project_id": "PROJ-001"},
    )
    assert resp.status_code == 200
    packets = resp.json()["packets"]
    assert len(packets) > 0
    return packets[0]["packet_id"]


class TestV2ImportRoute:
    """Tests for POST /api/planning/v2/import."""

    def test_valid_chapter_packet_import(self, seeded_client):
        """A valid chapter packet fixture produces an acceptable review artifact."""
        packet_id = _first_packet_id(seeded_client)
        content = _load_fixture("chapter_packet", "valid_rich.json")
        content = _rewrite_fixture_document_id(content, packet_id)
        resp = seeded_client.post(
            "/api/planning/v2/import",
            params={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
            },
            files={"file": ("result.json", content, "application/json")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "review_artifact" in data
        artifact = data["review_artifact"]
        assert artifact["classification"] == "acceptable"
        assert data["envelope"] is not None

    def test_malformed_envelope_returns_malformed(self, seeded_client):
        """A malformed envelope is classified as malformed at the import route."""
        packet_id = _first_packet_id(seeded_client)
        content = _load_fixture("chapter_packet", "malformed_envelope.json")
        # Malformed fixture may have mismatched doc_id — rewrite to match
        try:
            data = json.loads(content)
            if "target_document" in data and isinstance(data["target_document"], dict):
                data["target_document"]["document_id"] = packet_id
            content = json.dumps(data).encode()
        except (json.JSONDecodeError, KeyError):
            pass  # Truly malformed — leave as-is
        resp = seeded_client.post(
            "/api/planning/v2/import",
            params={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
            },
            files={"file": ("bad.json", content, "application/json")},
        )
        # Route may return 200 with malformed classification, or 422 if identity check fails
        if resp.status_code == 200:
            data = resp.json()
            assert data["review_artifact"]["classification"] == "malformed"
            assert data["envelope"] is None
        else:
            assert resp.status_code == 422

    def test_incomplete_result(self, seeded_client):
        """A result with minimal required fields but shallow content still parses."""
        packet_id = _first_packet_id(seeded_client)
        content = _load_fixture("chapter_packet", "incomplete_generic_summary.json")
        content = _rewrite_fixture_document_id(content, packet_id)
        resp = seeded_client.post(
            "/api/planning/v2/import",
            params={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
            },
            files={"file": ("incomplete.json", content, "application/json")},
        )
        assert resp.status_code == 200
        data = resp.json()
        # Fixture has required fields present, so it parses; classification
        # depends on the classifier's semantic checks
        assert data["review_artifact"]["classification"] in ("acceptable", "incomplete")

    def test_ambiguous_multi_chapter(self, seeded_client):
        """A multi-chapter result is classified as ambiguous."""
        packet_id = _first_packet_id(seeded_client)
        content = _load_fixture("chapter_packet", "ambiguous_multi_chapter.json")
        content = _rewrite_fixture_document_id(content, packet_id)
        resp = seeded_client.post(
            "/api/planning/v2/import",
            params={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
            },
            files={"file": ("ambiguous.json", content, "application/json")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["review_artifact"]["classification"] == "ambiguous"

    def test_requires_document_kind(self, seeded_client):
        """Missing document_kind returns 422."""
        resp = seeded_client.post(
            "/api/planning/v2/import",
            params={"project_id": "PROJ-001", "document_id": "cp-001"},
            files={"file": ("result.json", b'{}', "application/json")},
        )
        assert resp.status_code == 422

    def test_requires_document_id(self, seeded_client):
        """Missing document_id returns 422."""
        resp = seeded_client.post(
            "/api/planning/v2/import",
            params={"project_id": "PROJ-001", "document_kind": "chapter_packet"},
            files={"file": ("result.json", b'{}', "application/json")},
        )
        assert resp.status_code == 422

    def test_rejects_non_chapter_packet_kind(self, seeded_client):
        """Wave 1 only supports chapter_packet; scene_card returns 422."""
        resp = seeded_client.post(
            "/api/planning/v2/import",
            params={
                "project_id": "PROJ-001",
                "document_kind": "scene_card",
                "document_id": "sc-001",
            },
            files={"file": ("result.json", b'{}', "application/json")},
        )
        assert resp.status_code == 422
        assert "Wave 1" in resp.json()["detail"]

    def test_envelope_document_id_mismatch_returns_422(self, seeded_client):
        """If envelope document_id does not match request, 422 is returned."""
        packet_id = _first_packet_id(seeded_client)
        content = _load_fixture("chapter_packet", "valid_rich.json")
        # Don't rewrite — fixture has document_id 'cp-003', which won't match packet_id
        resp = seeded_client.post(
            "/api/planning/v2/import",
            params={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
            },
            files={"file": ("result.json", content, "application/json")},
        )
        assert resp.status_code == 422
        assert "document_id" in resp.json()["detail"].lower()


class TestV2CommitRoute:
    """Tests for POST /api/planning/v2/commit."""

    def test_commit_requires_envelope(self, seeded_client):
        """Commit without envelope returns 422."""
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": "CHPK-ARCHIVE-001",
            },
        )
        assert resp.status_code == 422
        assert "envelope" in resp.json()["detail"].lower()

    def test_commit_rejects_non_chapter_packet(self, seeded_client):
        """Wave 1 only supports chapter_packet; scene_card returns 422."""
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "scene_card",
                "document_id": "sc-001",
                "envelope": _valid_chapter_packet_envelope(),
            },
        )
        assert resp.status_code == 422
        assert "Wave 1" in resp.json()["detail"]

    def test_commit_rejects_document_id_mismatch(self, seeded_client):
        """Envelope document_id must match request document_id."""
        packet_id = _first_packet_id(seeded_client)
        envelope = _valid_chapter_packet_envelope(document_id="wrong-id")
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
                "envelope": envelope,
            },
        )
        assert resp.status_code == 422
        assert "document_id" in resp.json()["detail"].lower()

    def test_commit_rejects_incomplete_classification(self, seeded_client):
        """Incomplete results cannot be committed — only acceptable."""
        packet_id = _first_packet_id(seeded_client)
        envelope = _valid_chapter_packet_envelope(document_id=packet_id)
        # Remove required fields to make it incomplete
        envelope["fields"] = {"title": "Short"}
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
                "envelope": envelope,
            },
        )
        assert resp.status_code == 422
        assert "acceptable" in resp.json()["detail"].lower()

    def test_commit_real_save_path(self, seeded_client):
        """A valid commit uses the real _update_packet_planning() save path."""
        packet_id = _first_packet_id(seeded_client)

        # Get packet state before commit
        before_resp = seeded_client.get(
            "/api/workstation/chapter-packets",
            params={"project_id": "PROJ-001"},
        )
        before_title = None
        for p in before_resp.json()["packets"]:
            if p["packet_id"] == packet_id:
                before_title = p["title"]
                break

        # Commit with new title
        envelope = _valid_chapter_packet_envelope(document_id=packet_id)
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
                "envelope": envelope,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["committed_fields"]["title"] == "The Siege Begins"
        assert "planning_notes" in data["committed_fields"]
        assert "packet" in data

        # Verify the packet was actually updated by re-reading
        after_resp = seeded_client.get(
            "/api/workstation/chapter-packets",
            params={"project_id": "PROJ-001"},
        )
        for p in after_resp.json()["packets"]:
            if p["packet_id"] == packet_id:
                assert p["title"] == "The Siege Begins"
                break
        else:
            pytest.fail(f"Packet {packet_id} not found after commit")

    def test_commit_nonexistent_packet_fails(self, seeded_client):
        """Committing to a non-existent packet returns 404."""
        envelope = _valid_chapter_packet_envelope(document_id="nonexistent-packet")
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": "nonexistent-packet",
                "envelope": envelope,
            },
        )
        assert resp.status_code == 404

    def test_commit_stale_envelope_blocked(self, seeded_client):
        """An invalid/malformed envelope in the commit payload is rejected."""
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": "CHPK-ARCHIVE-001",
                "envelope": {"bad": "data"},
            },
        )
        assert resp.status_code == 422

    def test_no_fake_success_on_failed_commit(self, seeded_client):
        """Frontend should never see success=True if the commit did not actually write."""
        # Attempt to commit to a non-existent packet — must get an error, not success
        envelope = _valid_chapter_packet_envelope(document_id="nonexistent")
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": "nonexistent",
                "envelope": envelope,
            },
        )
        assert resp.status_code != 200 or resp.json().get("success") is not True


class TestV2GeneratePromptRoute:
    """Tests for POST /api/planning/v2/generate-prompt."""

    def test_generate_prompt_returns_content_and_filename(self, seeded_client):
        """Prompt generation returns Markdown content and a filename."""
        packet_id = _first_packet_id(seeded_client)
        resp = seeded_client.post(
            "/api/planning/v2/generate-prompt",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "content" in data
        assert "filename" in data
        assert data["filename"].endswith(".md")
        assert len(data["content"]) > 0

    def test_generate_prompt_uses_real_blueprint_context(self, seeded_client):
        """Prompt content includes real project data, not empty placeholder context."""
        packet_id = _first_packet_id(seeded_client)
        resp = seeded_client.post(
            "/api/planning/v2/generate-prompt",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
            },
        )
        assert resp.status_code == 200
        content = resp.json()["content"]
        # The prompt should contain Blueprint context, not just empty placeholders
        # At minimum, a real spec should produce some section content
        assert "Blueprint" in content or "blueprint" in content

    def test_generate_prompt_rejects_non_chapter_packet(self, seeded_client):
        """Wave 1 only supports chapter_packet."""
        resp = seeded_client.post(
            "/api/planning/v2/generate-prompt",
            json={
                "project_id": "PROJ-001",
                "document_kind": "scene_card",
                "document_id": "sc-001",
            },
        )
        assert resp.status_code == 422
        assert "Wave 1" in resp.json()["detail"]

    def test_generate_prompt_fails_for_nonexistent_packet(self, seeded_client):
        """Prompt generation fails with 404 when the chapter packet does not exist."""
        resp = seeded_client.post(
            "/api/planning/v2/generate-prompt",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": "nonexistent-packet-id",
            },
        )
        assert resp.status_code == 404

    def test_generate_prompt_requires_document_id(self, seeded_client):
        """Missing document_id returns 422."""
        resp = seeded_client.post(
            "/api/planning/v2/generate-prompt",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
            },
        )
        assert resp.status_code == 422

    def test_generate_prompt_target_identity_is_authoritative(self, seeded_client):
        """Target identity in the prompt is derived from the real packet, not client label."""
        resp = seeded_client.post(
            "/api/planning/v2/generate-prompt",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": "CHPK-ARCHIVE-001",
                # Client sends a fake label — must not appear as authoritative identity
                "target_label": "SPOOFED_LABEL_SHOULD_NOT_APPEAR",
            },
        )
        assert resp.status_code == 200
        content = resp.json()["content"]
        # The prompt must NOT use the spoofed client label as authoritative identity
        assert "SPOOFED_LABEL_SHOULD_NOT_APPEAR" not in content

    def test_commit_round_trip_persists_title_and_notes(self, seeded_client):
        """A full commit round-trip persists both title and planning_notes."""
        packet_id = _first_packet_id(seeded_client)
        envelope = _valid_chapter_packet_envelope(
            document_id=packet_id,
            title="Round-Trip Title Check",
        )
        resp = seeded_client.post(
            "/api/planning/v2/commit",
            json={
                "project_id": "PROJ-001",
                "document_kind": "chapter_packet",
                "document_id": packet_id,
                "envelope": envelope,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["committed_fields"]["title"] == "Round-Trip Title Check"
        assert len(data["committed_fields"]["planning_notes"]) > 0

        # Re-read and verify both fields persisted
        after = seeded_client.get(
            "/api/workstation/chapter-packets",
            params={"project_id": "PROJ-001"},
        )
        for p in after.json()["packets"]:
            if p["packet_id"] == packet_id:
                assert p["title"] == "Round-Trip Title Check"
                # Planning notes should be populated in the snapshot
                snapshot = p.get("planning_snapshot", {})
                notes = snapshot.get("planning_notes", "")
                assert len(notes) > 0
                break
        else:
            pytest.fail(f"Packet {packet_id} not found after commit")

    def test_generate_prompt_requires_project_id(self, seeded_client):
        """Missing project_id returns 422."""
        resp = seeded_client.post(
            "/api/planning/v2/generate-prompt",
            json={
                "document_kind": "chapter_packet",
                "document_id": "cp-001",
            },
        )
        assert resp.status_code == 422
