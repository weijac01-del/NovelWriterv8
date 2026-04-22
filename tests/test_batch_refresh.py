"""Tests for batch refresh (multi-chapter Flow Through) functionality."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from novelwriter.composition.contracts import (
    BATCH_REFRESH_TARGET_DOCUMENT_TYPE,
)
from novelwriter.composition.read_models import (
    batch_refresh_launch_response,
    batch_refresh_preflight_item,
    batch_refresh_preflight_response,
    batch_refresh_run_lookup_response,
)
from novelwriter.composition.runs import (
    build_batch_refresh_run_record,
    build_batch_refresh_target_record,
    list_batch_refresh_runs_for_project,
    project_active_or_latest_batch_refresh_run,
)


class TestBatchRefreshReadModels:
    """Tests for batch refresh read model functions."""

    def test_batch_refresh_preflight_response(self) -> None:
        """Test building a batch refresh preflight response."""
        response = batch_refresh_preflight_response(
            project_id="proj-123",
            requested_chapter_ids=["ch-1", "ch-2"],
            requested_count=2,
            eligible_count=2,
            ineligible_count=0,
            eligible_chapter_ids=["ch-1", "ch-2"],
            ineligible=[],
            chapter_preflights=[
                batch_refresh_preflight_item(
                    chapter_id="ch-1",
                    packet_id="pkt-1",
                    eligible=True,
                    reason=None,
                    requires_manual_edit_loss_warning=False,
                    manual_word_count=0,
                    manual_added_words=0,
                    active_version_source="ai_composition",
                    active_version_id="ver-1",
                    ai_base_version_id=None,
                ),
            ],
            requires_confirmation=False,
        )

        assert response["project_id"] == "proj-123"
        assert response["requested_count"] == 2
        assert response["eligible_count"] == 2
        assert response["requires_confirmation"] is False
        assert len(response["chapter_preflights"]) == 1

    def test_batch_refresh_preflight_item(self) -> None:
        """Test building a batch refresh preflight item."""
        item = batch_refresh_preflight_item(
            chapter_id="ch-1",
            packet_id="pkt-1",
            eligible=True,
            reason=None,
            requires_manual_edit_loss_warning=True,
            manual_word_count=150,
            manual_added_words=50,
            active_version_source="manual_authoring",
            active_version_id="ver-2",
            ai_base_version_id="ver-1",
        )

        assert item["chapter_id"] == "ch-1"
        assert item["eligible"] is True
        assert item["requires_manual_edit_loss_warning"] is True
        assert item["manual_word_count"] == 150
        assert item["manual_added_words"] == 50
        assert item["active_version_source"] == "manual_authoring"

    def test_batch_refresh_launch_response_success(self) -> None:
        """Test building a successful batch refresh launch response."""
        response = batch_refresh_launch_response(
            run_id="BRRUN-proj-123-1",
            project_id="proj-123",
            status="succeeded",
            initiated_at="2024-01-15T10:00:00Z",
            requested_chapter_ids=["ch-1", "ch-2"],
            requested_count=2,
            first_success_chapter_id="ch-1",
            writing_studio_path="/workstation?chapter_id=ch-1&batch_refresh_run_id=BRRUN-proj-123-1",
            error=None,
        )

        assert response["run_id"] == "BRRUN-proj-123-1"
        assert response["status"] == "succeeded"
        assert response["first_success_chapter_id"] == "ch-1"
        assert response["writing_studio_path"] is not None
        assert response["error"] is None

    def test_batch_refresh_launch_response_failure(self) -> None:
        """Test building a failed batch refresh launch response."""
        response = batch_refresh_launch_response(
            run_id="BRRUN-proj-123-2",
            project_id="proj-123",
            status="failed",
            initiated_at="2024-01-15T10:00:00Z",
            requested_chapter_ids=["ch-1", "ch-2"],
            requested_count=2,
            first_success_chapter_id=None,
            writing_studio_path=None,
            error="All targets failed to refresh.",
        )

        assert response["status"] == "failed"
        assert response["first_success_chapter_id"] is None
        assert response["writing_studio_path"] is None
        assert response["error"] == "All targets failed to refresh."

    def test_batch_refresh_run_lookup_response(self) -> None:
        """Test building a batch refresh run lookup response."""
        batch_run = build_batch_refresh_run_record(
            run_id="BRRUN-proj-123-1",
            project_id="proj-123",
            status="running",
            initiated_at="2024-01-15T10:00:00Z",
            requested_chapter_ids=["ch-1", "ch-2"],
        )

        response = batch_refresh_run_lookup_response(
            batch_run=batch_run,
            targets=[],
            lookup_mode="running",
        )

        assert response["run_id"] == "BRRUN-proj-123-1"
        assert response["status"] == "running"
        assert response["lookup_mode"] == "running"


class TestBatchRefreshRuns:
    """Tests for batch refresh run functions."""

    def test_list_batch_refresh_runs_for_project_empty(self, tmp_path: Path) -> None:
        """Test listing batch refresh runs when none exist."""
        def mock_load(path: Path, **kwargs: Any) -> dict[str, Any]:
            return json.loads(path.read_text())

        runs = list_batch_refresh_runs_for_project(
            artifact_dir=tmp_path,
            project_id="proj-123",
            load_classified_json=mock_load,
        )
        assert runs == []

    def test_list_batch_refresh_runs_for_project_with_runs(self, tmp_path: Path) -> None:
        """Test listing batch refresh runs with existing runs."""
        def mock_load(path: Path, **kwargs: Any) -> dict[str, Any]:
            return json.loads(path.read_text())

        # Create some batch refresh run files
        run1 = build_batch_refresh_run_record(
            run_id="BRRUN-proj-123-1",
            project_id="proj-123",
            status="succeeded",
            initiated_at="2024-01-15T10:00:00Z",
            requested_chapter_ids=["ch-1"],
        )
        run2 = build_batch_refresh_run_record(
            run_id="BRRUN-proj-123-2",
            project_id="proj-123",
            status="running",
            initiated_at="2024-01-15T11:00:00Z",
            requested_chapter_ids=["ch-2", "ch-3"],
        )

        (tmp_path / "BRRUN-proj-123-1.json").write_text(json.dumps(run1))
        (tmp_path / "BRRUN-proj-123-2.json").write_text(json.dumps(run2))

        runs = list_batch_refresh_runs_for_project(
            artifact_dir=tmp_path,
            project_id="proj-123",
            load_classified_json=mock_load,
        )

        assert len(runs) == 2
        assert runs[0]["run_id"] == "BRRUN-proj-123-1"
        assert runs[1]["run_id"] == "BRRUN-proj-123-2"

    def test_project_active_or_latest_batch_refresh_run_none(self, tmp_path: Path) -> None:
        """Test getting active/latest batch run when none exist."""
        def mock_load(path: Path, **kwargs: Any) -> dict[str, Any]:
            return json.loads(path.read_text())

        result = project_active_or_latest_batch_refresh_run(
            artifact_dir=tmp_path,
            project_id="proj-123",
            load_classified_json=mock_load,
        )
        assert result is None

    def test_project_active_or_latest_batch_refresh_run_returns_running(self, tmp_path: Path) -> None:
        """Test getting active batch run when one is running."""
        def mock_load(path: Path, **kwargs: Any) -> dict[str, Any]:
            return json.loads(path.read_text())

        # Create a succeeded run and a running run
        run1 = build_batch_refresh_run_record(
            run_id="BRRUN-proj-123-1",
            project_id="proj-123",
            status="succeeded",
            initiated_at="2024-01-15T10:00:00Z",
            requested_chapter_ids=["ch-1"],
        )
        run2 = build_batch_refresh_run_record(
            run_id="BRRUN-proj-123-2",
            project_id="proj-123",
            status="running",
            initiated_at="2024-01-15T11:00:00Z",
            requested_chapter_ids=["ch-2"],
        )

        (tmp_path / "BRRUN-proj-123-1.json").write_text(json.dumps(run1))
        (tmp_path / "BRRUN-proj-123-2.json").write_text(json.dumps(run2))

        result = project_active_or_latest_batch_refresh_run(
            artifact_dir=tmp_path,
            project_id="proj-123",
            load_classified_json=mock_load,
        )

        assert result is not None
        assert result["status"] == "running"
        assert result["run_id"] == "BRRUN-proj-123-2"

    def test_project_active_or_latest_batch_refresh_run_returns_latest_terminal(self, tmp_path: Path) -> None:
        """Test getting latest terminal batch run when none are running."""
        def mock_load(path: Path, **kwargs: Any) -> dict[str, Any]:
            return json.loads(path.read_text())

        # Create two succeeded runs
        run1 = build_batch_refresh_run_record(
            run_id="BRRUN-proj-123-1",
            project_id="proj-123",
            status="succeeded",
            initiated_at="2024-01-15T10:00:00Z",
            requested_chapter_ids=["ch-1"],
        )
        run2 = build_batch_refresh_run_record(
            run_id="BRRUN-proj-123-2",
            project_id="proj-123",
            status="failed",
            initiated_at="2024-01-15T11:00:00Z",
            requested_chapter_ids=["ch-2"],
        )

        (tmp_path / "BRRUN-proj-123-1.json").write_text(json.dumps(run1))
        (tmp_path / "BRRUN-proj-123-2.json").write_text(json.dumps(run2))

        result = project_active_or_latest_batch_refresh_run(
            artifact_dir=tmp_path,
            project_id="proj-123",
            load_classified_json=mock_load,
        )

        assert result is not None
        assert result["run_id"] == "BRRUN-proj-123-2"  # Latest


class TestBatchRefreshTargetRecord:
    """Tests for batch refresh target record building."""

    def test_build_batch_refresh_target_record_success(self) -> None:
        """Test building a successful target record."""
        target = build_batch_refresh_target_record(
            target_id="BRTGT-BRRUN-1-1",
            run_id="BRRUN-proj-123-1",
            project_id="proj-123",
            requested_order_index=0,
            chapter_id="ch-1",
            packet_id="pkt-1",
            status="succeeded",
            prior_version_id="ver-old",
            compare_version_id="ver-old",
            version_id="ver-new",
            operation_receipt_id="REC-123",
            writing_studio_path="/workstation?chapter_id=ch-1",
        )

        assert target["document_type"] == BATCH_REFRESH_TARGET_DOCUMENT_TYPE
        assert target["target_id"] == "BRTGT-BRRUN-1-1"
        assert target["status"] == "succeeded"
        assert target["chapter_id"] == "ch-1"
        assert target["version_id"] == "ver-new"

    def test_build_batch_refresh_target_record_failure(self) -> None:
        """Test building a failed target record."""
        target = build_batch_refresh_target_record(
            target_id="BRTGT-BRRUN-1-2",
            run_id="BRRUN-proj-123-1",
            project_id="proj-123",
            requested_order_index=1,
            chapter_id="ch-2",
            packet_id="pkt-2",
            status="failed",
            error="Composition failed",
        )

        assert target["status"] == "failed"
        assert target["error"] == "Composition failed"
        assert target["version_id"] is None
        assert target["operation_receipt_id"] is None
