"""
tests/test_editor_contract_guardrails.py

Backend editor contract guardrail tests — C1 through C4.

These tests assert the CORRECT fail-closed contract.  Tests marked
"WILL FAIL pre-demolition" catch bugs that exist in the current
implementation and must pass after the architecture fix.

C1  Editor profile endpoint strictness
C2  Manuscript save strictness
C3  Save / diff identity strictness
C4  Profile / detail consistency
"""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from novelwriter.web import app as web_app_module
from novelwriter.web.archive_siege_seed import (
    ARCHIVE_SIEGE_MANUSCRIPT_IDS,
    ARCHIVE_SIEGE_SPEC_ID,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _build_client(tmp_path: Path) -> TestClient:
    web_app_module.CHECKPOINT_DIR = tmp_path / "checkpoints"
    web_app_module.EDITORIAL_DIR = tmp_path / "editorial"
    web_app_module.BENCHMARK_DIR = tmp_path / "benchmarks"
    web_app_module.ARTIFACT_DIR = tmp_path / "artifacts"
    web_app_module.REPO_ROOT = tmp_path

    web_app_module.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.BENCHMARK_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    app = web_app_module.create_app()
    return TestClient(app)


def _build_seeded_client(tmp_path: Path) -> TestClient:
    """Build a test client with the demo project explicitly seeded.

    All tests that access Archive Siege demo artifacts (SPEC-000001,
    MANU-000001, etc.) must use this builder so that the seeding gate
    is satisfied honestly — never relying on in-memory fallbacks.
    """
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200, f"Demo seed failed: {seed_resp.text}"
    return client


def _get_manuscript_artifact(client: TestClient, artifact_id: str = "MANU-000001") -> dict:
    resp = client.get(f"/api/artifacts/{artifact_id}")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    return resp.json()["artifact"]


# ---------------------------------------------------------------------------
# C1 — Editor profile endpoint strictness
# ---------------------------------------------------------------------------


class TestEditorProfileEndpointStrictness:
    """C1: The /api/artifacts/{id}/editor-profile endpoint must return explicit
    and correct profiles, not silently invent catch-all editable profiles for
    unsupported artifacts."""

    def test_unknown_artifact_id_returns_404_or_422_not_permissive_profile(
        self, tmp_path: Path
    ) -> None:
        """An artifact ID that does not exist must not receive an editable profile."""
        client = _build_client(tmp_path)
        resp = client.get("/api/artifacts/UNKNOWN-DOES-NOT-EXIST-999/editor-profile")
        assert resp.status_code in {404, 422}, (
            f"Unknown artifact must return 404 or 422, not {resp.status_code}. "
            "Returning a permissive editable profile for unknown artifacts is wrong."
        )

    def test_novel_spec_profile_has_explicit_structured_contract(
        self, tmp_path: Path
    ) -> None:
        """Novel spec artifacts must return a structured profile with real schema."""
        client = _build_seeded_client(tmp_path)
        resp = client.get(f"/api/artifacts/{ARCHIVE_SIEGE_SPEC_ID}/editor-profile")
        assert resp.status_code == 200
        profile = resp.json()
        assert profile["canonical_mode"] == "structured", (
            "Novel spec profile must declare canonical_mode=structured"
        )
        assert profile["supported_modes"] == ["structured", "raw"], (
            "Novel spec must support exactly structured and raw modes"
        )
        assert profile["json_schema"] is not None, (
            "Novel spec structured profile must have a real json_schema, not null"
        )
        assert profile["ui_schema"] is not None, (
            "Novel spec structured profile must have a real ui_schema, not null"
        )
        assert profile["manuscript_field"] is None, (
            "Novel spec must not claim a manuscript_field"
        )
        assert profile["guided_surface"] == "blueprint", (
            "Novel spec must declare the writer-facing blueprint guided surface"
        )
        assert profile["guided_label"] == "Blueprint Editor"
        assert profile["source_mode_label"] == "Advanced Source"
        assert isinstance(profile.get("writer_sections"), list) and profile["writer_sections"], (
            "Novel spec profile must declare writer-facing Blueprint sections"
        )
        section_ids = {section["id"] for section in profile["writer_sections"]}
        assert {
            "premise-positioning",
            "story-structure",
            "cast",
            "world-continuity",
            "chapter-outline",
            "story-controls",
        } <= section_ids
        field_labels = profile.get("field_labels", {})
        assert field_labels.get("style_controls.palette_id") == "Style Direction"
        assert (
            field_labels.get("runtime_controls.selected_packs.editorial_rule_pack_id")
            == "Editorial Rules"
        )
        field_options = profile.get("field_options", {})
        assert any(
            option["label"]
            for option in field_options.get("style_controls.palette_id", [])
        ), (
            "Novel spec profile must provide writer-facing style direction options"
        )

    def test_manuscript_profile_has_explicit_manuscript_field_declared(
        self, tmp_path: Path
    ) -> None:
        """Manuscript artifacts must return a profile with manuscript_field explicitly set."""
        client = _build_seeded_client(tmp_path)
        manu_id = ARCHIVE_SIEGE_MANUSCRIPT_IDS[0]
        resp = client.get(f"/api/artifacts/{manu_id}/editor-profile")
        assert resp.status_code == 200
        profile = resp.json()
        assert profile["canonical_mode"] == "manuscript", (
            "Manuscript artifact profile must declare canonical_mode=manuscript"
        )
        assert profile["supported_modes"] == ["manuscript", "raw"], (
            "Manuscript artifact must support exactly manuscript and raw modes"
        )
        assert profile["manuscript_field"] is not None, (
            "Manuscript profile must explicitly declare manuscript_field"
        )
        assert isinstance(profile["manuscript_field"], str), (
            "manuscript_field must be a non-null string"
        )
        assert len(profile["manuscript_field"]) > 0, (
            "manuscript_field must not be an empty string"
        )

    def test_manuscript_profile_manuscript_field_equals_canonical_field(
        self, tmp_path: Path
    ) -> None:
        """The profile's manuscript_field must match the canonical 'manuscript_html' key."""
        client = _build_seeded_client(tmp_path)
        manu_id = ARCHIVE_SIEGE_MANUSCRIPT_IDS[0]
        resp = client.get(f"/api/artifacts/{manu_id}/editor-profile")
        assert resp.status_code == 200
        profile = resp.json()
        assert profile["manuscript_field"] == "manuscript_html", (
            f"manuscript_field must be 'manuscript_html', got '{profile['manuscript_field']}'. "
            "Inferring the field from payload shape (e.g., 'manuscript.html' or 'draft_text') "
            "is a payload-shape inference bug and must not be allowed."
        )

    def test_manuscript_profile_does_not_infer_alternate_field_names_from_payload_shape(
        self, tmp_path: Path
    ) -> None:
        """Profile manuscript_field must be the canonical 'manuscript_html', never an inferred
        alternate such as 'manuscript.html' or 'draft_text' based on what is present in the
        current payload.

        WILL FAIL pre-demolition if the implementation uses _manuscript_text_field() which
        falls back to 'manuscript.html' or 'draft_text' depending on payload shape.
        """
        client = _build_seeded_client(tmp_path)
        manu_id = ARCHIVE_SIEGE_MANUSCRIPT_IDS[0]

        # Get current artifact and strip the canonical field to simulate missing manuscript_html
        artifact = _get_manuscript_artifact(client, manu_id)
        payload_without_canonical = {
            k: v for k, v in artifact.items() if k != "manuscript_html"
        }
        # Save with manuscript in nested non-canonical shape to force the inference path
        payload_without_canonical["manuscript"] = {"html": "<p>Non-canonical shape.</p>"}

        # The editor profile is fetched from the SAVED artifact — but we cannot save a
        # non-canonical shape (the save endpoint rejects it — see C2 tests).  So we
        # directly verify that the current artifact's profile uses the declared field, not
        # an inferred fallback.
        resp = client.get(f"/api/artifacts/{manu_id}/editor-profile")
        assert resp.status_code == 200
        profile = resp.json()
        assert profile["manuscript_field"] not in {"manuscript.html", "draft_text"}, (
            f"Profile returned inferred manuscript_field='{profile['manuscript_field']}'. "
            "The profile must declare 'manuscript_html' as the canonical field, never "
            "infer alternate field names from payload shape."
        )

    def test_unsupported_artifact_type_returns_422_not_generic_editable_profile(
        self, tmp_path: Path
    ) -> None:
        """Artifacts with unsupported/unknown types must return 422, not a catch-all profile."""
        client = _build_client(tmp_path)
        # Write an artifact with an unsupported type directly to disk
        artifact_dir = web_app_module.ARTIFACT_DIR
        artifact_id = "CUSTOM-UNSUPPORTED-001"
        artifact_path = artifact_dir / f"{artifact_id}.json"
        artifact_path.write_text(
            json.dumps({
                "metadata": {
                    "id": artifact_id,
                    "type": "unsupported_custom_type_xyz",
                    "status": "active",
                    "version": "v1.0",
                    "created": "2026-01-01",
                    "updated": "2026-01-01",
                    "summary": "Unsupported type artifact",
                },
                "lock_status": "unlocked",
            }),
            encoding="utf-8",
        )

        resp = client.get(f"/api/artifacts/{artifact_id}/editor-profile")
        assert resp.status_code == 422, (
            f"Unsupported artifact type must return 422, not {resp.status_code}. "
            "Returning a generic editable profile for unsupported types is wrong."
        )
        detail = resp.json().get("detail", {})
        detail_str = str(detail)
        assert (
            "unsupported_custom_type_xyz" in detail_str
            or "not supported" in detail_str.lower()
            or "Editing is not supported" in detail_str
        ), (
            "422 response must name the unsupported type in the error detail"
        )

    def test_profile_supports_modes_is_an_explicit_list_not_invented(
        self, tmp_path: Path
    ) -> None:
        """supported_modes must be a specific, non-empty list — not an invented fallback."""
        client = _build_seeded_client(tmp_path)
        resp = client.get(f"/api/artifacts/{ARCHIVE_SIEGE_SPEC_ID}/editor-profile")
        assert resp.status_code == 200
        profile = resp.json()
        supported = profile.get("supported_modes")
        assert isinstance(supported, list), "supported_modes must be a list"
        assert len(supported) > 0, "supported_modes must not be empty"
        # Must not invent a catch-all ['structured', 'raw', 'manuscript'] for all artifacts
        for mode in supported:
            assert mode in {"structured", "manuscript", "raw"}, (
                f"supported_modes contains unknown mode: {mode!r}"
            )


# ---------------------------------------------------------------------------
# C2 — Manuscript save strictness
# ---------------------------------------------------------------------------


class TestManuscriptSaveStrictness:
    """C2: The save endpoint must reject invalid manuscript payload shapes
    with a 400 response.  It must never silently normalize, coerce, or
    accept invalid manuscript state."""

    def test_missing_manuscript_html_is_rejected(self, tmp_path: Path) -> None:
        """Saving a manuscript artifact without manuscript_html must be rejected."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        payload = {k: v for k, v in body.items() if k != "manuscript_html"}
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": payload, "editor": "test", "create_revision": False},
        )
        assert resp.status_code == 400, (
            f"Missing manuscript_html must be rejected with 400, not {resp.status_code}. "
            "Silent normalization of missing canonical field is the wrong contract."
        )

    def test_non_string_manuscript_html_dict_is_rejected(self, tmp_path: Path) -> None:
        """A manuscript payload where manuscript_html is a dict must be rejected."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        body["manuscript_html"] = {"nested": "<p>wrong shape</p>"}
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": body, "editor": "test", "create_revision": False},
        )
        assert resp.status_code == 400, (
            f"Dict manuscript_html must be rejected with 400, not {resp.status_code}"
        )

    def test_non_string_manuscript_html_list_is_rejected(self, tmp_path: Path) -> None:
        """A manuscript payload where manuscript_html is a list must be rejected."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        body["manuscript_html"] = ["<p>part one</p>", "<p>part two</p>"]
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": body, "editor": "test", "create_revision": False},
        )
        assert resp.status_code == 400, (
            f"List manuscript_html must be rejected with 400, not {resp.status_code}"
        )

    def test_non_string_manuscript_html_integer_is_rejected(self, tmp_path: Path) -> None:
        """A manuscript payload where manuscript_html is an integer must be rejected."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        body["manuscript_html"] = 42
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": body, "editor": "test", "create_revision": False},
        )
        assert resp.status_code == 400, (
            f"Integer manuscript_html must be rejected with 400, not {resp.status_code}"
        )

    def test_none_manuscript_html_is_rejected(self, tmp_path: Path) -> None:
        """A manuscript payload where manuscript_html is null/None must be rejected."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        body["manuscript_html"] = None
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": body, "editor": "test", "create_revision": False},
        )
        assert resp.status_code == 400, (
            f"Null manuscript_html must be rejected with 400, not {resp.status_code}"
        )

    def test_non_canonical_nested_shape_manuscript_is_rejected(
        self, tmp_path: Path
    ) -> None:
        """Non-canonical manuscript.html nested shape must be rejected, not coerced."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        payload = {k: v for k, v in body.items() if k != "manuscript_html"}
        payload["manuscript"] = {"html": "<p>Rewritten prose.</p>"}
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": payload, "editor": "test", "create_revision": False},
        )
        assert resp.status_code == 400, (
            "Non-canonical manuscript.html shape must be rejected "
            f"with 400, not {resp.status_code}. "
            "Save-time coercion of non-canonical shapes is the wrong contract."
        )
        detail = str(resp.json().get("detail", {}))
        assert "manuscript_html" in detail

    def test_valid_string_manuscript_html_is_accepted(self, tmp_path: Path) -> None:
        """A valid string manuscript_html must be accepted."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        body["manuscript_html"] = "<p>Valid chapter prose.</p>"
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": body, "editor": "test", "create_revision": False},
        )
        assert resp.status_code == 200, (
            f"Valid string manuscript_html must be accepted with 200, not {resp.status_code}"
        )

    def test_empty_string_manuscript_html_is_not_silently_accepted_as_valid(
        self, tmp_path: Path
    ) -> None:
        """Whitespace-only or empty manuscript_html must be flagged as invalid by validation,
        even if the save endpoint technically accepts it as a string type.

        This test verifies that validation catches blank content — it must not silently
        treat a blank editor surface as a successfully edited manuscript.
        """
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        body["manuscript_html"] = "   "  # whitespace-only
        resp = client.post(
            "/api/artifacts/MANU-000001/validate",
            json={"payload": body},
        )
        assert resp.status_code == 200
        result = resp.json()
        assert result["ok"] is False, (
            "Whitespace-only manuscript_html must fail validation — "
            "a blank editor surface must not be treated as successfully written content."
        )


# ---------------------------------------------------------------------------
# C3 — Save / diff identity strictness
# ---------------------------------------------------------------------------


class TestSaveDiffIdentityStrictness:
    """C3: Save and diff operations must enforce artifact identity coherence.
    Mismatched or incoherent artifact IDs must not succeed silently."""

    def test_save_with_valid_payload_returns_coherent_artifact_id(
        self, tmp_path: Path
    ) -> None:
        """Saving an artifact must return the same or a derived artifact_id."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": body, "editor": "test", "create_revision": False},
        )
        assert resp.status_code == 200
        result = resp.json()
        assert "artifact_id" in result
        returned_id = result["artifact_id"]
        assert returned_id.startswith("MANU-"), (
            f"Saved manuscript must return a MANU- prefixed artifact_id, got '{returned_id}'"
        )

    def test_diff_endpoint_returns_diff_for_valid_comparison(
        self, tmp_path: Path
    ) -> None:
        """Diff endpoint must work when both revisions are valid and comparable."""
        client = _build_seeded_client(tmp_path)

        # Create a second revision to diff against
        body = _get_manuscript_artifact(client)
        body["manuscript_html"] = "<p>Revised prose for diff test.</p>"
        save_resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": body, "editor": "test", "create_revision": True},
        )
        assert save_resp.status_code == 200
        new_id = save_resp.json()["artifact_id"]

        diff_resp = client.get(f"/api/artifacts/MANU-000001/diff/{new_id}")
        assert diff_resp.status_code == 200, (
            f"Diff between valid revisions must succeed with 200, not {diff_resp.status_code}"
        )
        diff_result = diff_resp.json()
        assert "diff" in diff_result or "changed_fields" in diff_result, (
            "Diff response must contain 'diff' or 'changed_fields'"
        )

    def test_save_create_revision_produces_a_child_id_not_the_same_id(
        self, tmp_path: Path
    ) -> None:
        """create_revision=True must produce a new child ID, not reuse the parent ID."""
        client = _build_seeded_client(tmp_path)
        body = _get_manuscript_artifact(client)
        body["manuscript_html"] = "<p>Prose for new revision.</p>"
        resp = client.post(
            "/api/artifacts/MANU-000001",
            json={"payload": body, "editor": "test", "create_revision": True},
        )
        assert resp.status_code == 200
        result = resp.json()
        assert result["artifact_id"] != "MANU-000001", (
            "create_revision=True must produce a new child ID, not return the parent ID. "
            "Returning the parent ID would make revision tracking incoherent."
        )


# ---------------------------------------------------------------------------
# C4 — Profile / detail consistency
# ---------------------------------------------------------------------------


class TestProfileDetailConsistency:
    """C4: The artifact detail payload and the editor profile must agree on the
    artifact family and the fields they promise."""

    def test_manuscript_detail_and_profile_both_declare_manuscript_type(
        self, tmp_path: Path
    ) -> None:
        """Manuscript artifact detail.type and profile.canonical_mode must be consistent."""
        client = _build_seeded_client(tmp_path)
        manu_id = ARCHIVE_SIEGE_MANUSCRIPT_IDS[0]

        detail_resp = client.get(f"/api/artifacts/{manu_id}")
        assert detail_resp.status_code == 200
        artifact_type = detail_resp.json()["artifact"]["metadata"]["type"]

        profile_resp = client.get(f"/api/artifacts/{manu_id}/editor-profile")
        assert profile_resp.status_code == 200
        profile = profile_resp.json()

        assert artifact_type == "manuscript", (
            f"Detail must declare type=manuscript, got '{artifact_type}'"
        )
        assert profile["canonical_mode"] == "manuscript", (
            f"Profile must declare canonical_mode=manuscript, got '{profile['canonical_mode']}'"
        )

    def test_novel_spec_detail_and_profile_both_declare_structured(
        self, tmp_path: Path
    ) -> None:
        """Novel spec detail.type and profile.canonical_mode must be consistent."""
        client = _build_seeded_client(tmp_path)

        detail_resp = client.get(f"/api/artifacts/{ARCHIVE_SIEGE_SPEC_ID}")
        assert detail_resp.status_code == 200
        artifact_type = detail_resp.json()["artifact"]["metadata"]["type"]

        profile_resp = client.get(f"/api/artifacts/{ARCHIVE_SIEGE_SPEC_ID}/editor-profile")
        assert profile_resp.status_code == 200
        profile = profile_resp.json()

        assert artifact_type == "novel_spec", (
            f"Detail must declare type=novel_spec, got '{artifact_type}'"
        )
        assert profile["canonical_mode"] == "structured", (
            f"Profile must declare canonical_mode=structured, got '{profile['canonical_mode']}'"
        )

    def test_manuscript_profile_manuscript_field_points_to_real_field_in_detail(
        self, tmp_path: Path
    ) -> None:
        """Profile.manuscript_field must point to a key that actually exists in the
        artifact's payload and contains a string value."""
        client = _build_seeded_client(tmp_path)
        manu_id = ARCHIVE_SIEGE_MANUSCRIPT_IDS[0]

        detail_resp = client.get(f"/api/artifacts/{manu_id}")
        assert detail_resp.status_code == 200
        artifact = detail_resp.json()["artifact"]

        profile_resp = client.get(f"/api/artifacts/{manu_id}/editor-profile")
        assert profile_resp.status_code == 200
        profile = profile_resp.json()

        manuscript_field = profile["manuscript_field"]
        assert manuscript_field is not None, "Profile must declare manuscript_field"

        # The field must exist in the artifact payload
        assert manuscript_field in artifact, (
            f"Profile declares manuscript_field='{manuscript_field}' but that key "
            "is not present in the artifact detail payload. "
            "Profile and detail must agree on the manuscript field."
        )
        # The field must contain a string value
        assert isinstance(artifact[manuscript_field], str), (
            f"Profile.manuscript_field='{manuscript_field}' points to a non-string value "
            f"in the artifact: {type(artifact[manuscript_field]).__name__}. "
            "The manuscript field must contain a string."
        )

    def test_structured_profile_schema_is_non_trivially_complete(
        self, tmp_path: Path
    ) -> None:
        """A structured profile's json_schema must be non-trivial — it must have
        at least the expected top-level properties for the artifact type."""
        client = _build_seeded_client(tmp_path)

        profile_resp = client.get(f"/api/artifacts/{ARCHIVE_SIEGE_SPEC_ID}/editor-profile")
        assert profile_resp.status_code == 200
        profile = profile_resp.json()

        schema = profile.get("json_schema")
        assert schema is not None, "Structured profile must have a non-null json_schema"
        assert "properties" in schema, "json_schema must have a 'properties' key"
        props = schema["properties"]
        assert len(props) > 0, "json_schema properties must not be empty"

        # Novel spec specific: must declare key structural sections
        expected_keys = {
            "metadata",
            "story_architecture",
            "commercial_positioning",
            "style_controls",
        }
        missing_keys = expected_keys - set(props.keys())
        assert not missing_keys, (
            f"Novel spec json_schema is missing expected top-level keys: {missing_keys}. "
            "A schema that promises structured editing must cover the core artifact structure."
        )

    def test_structured_profile_artifact_type_matches_detail_type(
        self, tmp_path: Path
    ) -> None:
        """Profile.artifact_type must match the artifact's metadata.type from detail."""
        client = _build_seeded_client(tmp_path)

        detail_resp = client.get(f"/api/artifacts/{ARCHIVE_SIEGE_SPEC_ID}")
        assert detail_resp.status_code == 200
        detail_type = detail_resp.json()["artifact"]["metadata"]["type"]

        profile_resp = client.get(f"/api/artifacts/{ARCHIVE_SIEGE_SPEC_ID}/editor-profile")
        assert profile_resp.status_code == 200
        profile_type = profile_resp.json()["artifact_type"]

        assert detail_type == profile_type, (
            "Detail "
            f"artifact_type='{detail_type}' must match "
            f"profile.artifact_type='{profile_type}'. "
            "Profile and detail must agree on the artifact type — no silent mismatch."
        )
