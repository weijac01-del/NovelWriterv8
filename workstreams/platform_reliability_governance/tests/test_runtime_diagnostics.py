"""Tests for runtime_diagnostics module."""

from __future__ import annotations

from pathlib import Path

import pytest

from workstreams.platform_reliability_governance.runtime_diagnostics import (
    ComponentHealth,
    ComponentStatus,
    DiagnosticsReport,
    ResourceUsage,
    check_artifact_store,
    check_backend_importable,
    check_golden_path_components,
    check_governance_policies,
    check_master_manifest,
    check_schema_definitions,
    check_web_app_importable,
    measure_resource_usage,
    run_diagnostics,
)


class TestCheckBackendImportable:
    def test_all_modules_importable(self):
        result = check_backend_importable()
        assert result.status == ComponentStatus.healthy
        assert result.latency_ms >= 0


class TestCheckWebAppImportable:
    def test_web_app_importable(self):
        result = check_web_app_importable()
        assert result.status == ComponentStatus.healthy


class TestCheckArtifactStore:
    def test_existing_dirs(self, tmp_path):
        d1 = tmp_path / "store1"
        d2 = tmp_path / "store2"
        d1.mkdir()
        d2.mkdir()
        result = check_artifact_store([d1, d2])
        assert result.status == ComponentStatus.healthy

    def test_missing_dirs(self, tmp_path):
        result = check_artifact_store([tmp_path / "nonexistent"])
        assert result.status == ComponentStatus.unhealthy

    def test_mixed_dirs(self, tmp_path):
        d1 = tmp_path / "exists"
        d1.mkdir()
        result = check_artifact_store([d1, tmp_path / "missing"])
        assert result.status == ComponentStatus.degraded


class TestCheckGoldenPathComponents:
    def test_components_available(self):
        result = check_golden_path_components()
        assert result.status == ComponentStatus.healthy


class TestCheckGovernancePolicies:
    def test_repo_governance(self):
        repo = Path(__file__).resolve().parents[3]
        result = check_governance_policies(repo)
        assert result.status == ComponentStatus.healthy

    def test_missing_governance(self, tmp_path):
        result = check_governance_policies(tmp_path)
        assert result.status == ComponentStatus.unhealthy


class TestCheckSchemaDefinitions:
    def test_repo_schemas(self):
        repo = Path(__file__).resolve().parents[3]
        result = check_schema_definitions(repo)
        assert result.status in (ComponentStatus.healthy, ComponentStatus.degraded)

    def test_missing_schemas(self, tmp_path):
        result = check_schema_definitions(tmp_path)
        assert result.status == ComponentStatus.unhealthy


class TestCheckMasterManifest:
    def test_repo_manifest(self):
        repo = Path(__file__).resolve().parents[3]
        result = check_master_manifest(repo)
        assert result.status in (ComponentStatus.healthy, ComponentStatus.degraded)

    def test_missing_manifest(self, tmp_path):
        result = check_master_manifest(tmp_path)
        assert result.status == ComponentStatus.unhealthy

    def test_invalid_json(self, tmp_path):
        (tmp_path / "MASTER_MANIFEST.json").write_text("not json{")
        result = check_master_manifest(tmp_path)
        assert result.status == ComponentStatus.unhealthy


class TestMeasureResourceUsage:
    def test_measures_disk(self):
        usage = measure_resource_usage(artifact_dirs=[])
        assert isinstance(usage, ResourceUsage)
        # disk_total_bytes might be 0 on some CI environments but should be non-negative
        assert usage.disk_total_bytes >= 0

    def test_counts_artifacts(self, tmp_path):
        d = tmp_path / "artifacts"
        d.mkdir()
        (d / "a.json").write_text("{}")
        (d / "b.json").write_text("{}")
        usage = measure_resource_usage(artifact_dirs=[d])
        assert usage.artifact_count == 2


class TestDiagnosticsReport:
    def test_healthy_report(self):
        report = DiagnosticsReport(
            overall_status=ComponentStatus.healthy,
            components=[
                ComponentHealth("a", ComponentStatus.healthy, "ok"),
            ],
        )
        assert report.healthy
        summary = report.summary()
        assert "HEALTHY" in summary

    def test_unhealthy_report(self):
        report = DiagnosticsReport(
            overall_status=ComponentStatus.unhealthy,
            components=[
                ComponentHealth("a", ComponentStatus.unhealthy, "bad"),
            ],
        )
        assert not report.healthy

    def test_to_dict(self):
        report = DiagnosticsReport(
            overall_status=ComponentStatus.healthy,
            components=[
                ComponentHealth("a", ComponentStatus.healthy, "ok"),
            ],
        )
        d = report.to_dict()
        assert d["healthy"] is True
        assert d["overall_status"] == "healthy"


class TestRunDiagnostics:
    def test_full_diagnostics(self):
        repo = Path(__file__).resolve().parents[3]
        report = run_diagnostics(repo_root=repo, include_resources=True)
        assert isinstance(report, DiagnosticsReport)
        assert len(report.components) >= 5
        assert report.resource_usage is not None

    def test_without_resources(self):
        repo = Path(__file__).resolve().parents[3]
        report = run_diagnostics(repo_root=repo, include_resources=False)
        assert report.resource_usage is None
