"""Tests for manifest_validator module."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from workstreams.platform_reliability_governance.manifest_validator import (
    ManifestValidationReport,
    ValidationFinding,
    ValidationSeverity,
    validate_artifact_metadata,
    validate_dependency_graph,
    validate_export_manifest,
    validate_master_manifest,
    validate_stable_id,
    validate_version_string,
)


class TestValidateStableId:
    def test_valid_ids(self):
        for valid_id in ["SEED-001", "CONCEPT-42", "SPEC-1A", "QA-REPORT-001"]:
            findings = validate_stable_id(valid_id)
            assert len(findings) == 0, f"'{valid_id}' should be valid"

    def test_invalid_ids(self):
        for invalid_id in ["seed-001", "concept 42", "", "spec_1a"]:
            findings = validate_stable_id(invalid_id)
            assert len(findings) > 0, f"'{invalid_id}' should be invalid"

    def test_empty_id(self):
        findings = validate_stable_id("")
        assert findings[0].severity == ValidationSeverity.error


class TestValidateVersionString:
    def test_valid_versions(self):
        for ver in ["v1.0", "v2.3", "v10.99"]:
            findings = validate_version_string(ver)
            assert len(findings) == 0, f"'{ver}' should be valid"

    def test_invalid_versions(self):
        for ver in ["1.0", "v1", "version1.0", ""]:
            findings = validate_version_string(ver)
            assert len(findings) > 0, f"'{ver}' should be invalid"


class TestValidateArtifactMetadata:
    def test_complete_metadata(self):
        meta = {
            "id": "SPEC-001",
            "type": "novel_spec",
            "status": "active",
            "version": "v1.0",
            "created": "2025-01-01",
            "updated": "2025-01-01",
            "depends_on": ["SEED-001"],
            "tags": ["genre:fantasy"],
            "provenance": {"source": "generated", "rights": "owned"},
            "summary": "Test spec",
        }
        findings = validate_artifact_metadata(meta)
        errors = [f for f in findings if f.severity == ValidationSeverity.error]
        assert len(errors) == 0

    def test_missing_fields(self):
        meta = {"id": "SPEC-001"}
        findings = validate_artifact_metadata(meta)
        errors = [f for f in findings if f.severity == ValidationSeverity.error]
        assert len(errors) >= 5  # Many required fields missing

    def test_invalid_status(self):
        meta = {
            "id": "SPEC-001",
            "type": "novel_spec",
            "status": "bogus",
            "version": "v1.0",
            "created": "2025-01-01",
            "updated": "2025-01-01",
            "depends_on": [],
            "tags": [],
            "provenance": {"source": "generated", "rights": "owned"},
            "summary": "Test",
        }
        findings = validate_artifact_metadata(meta)
        status_errors = [f for f in findings if f.category == "invalid_status"]
        assert len(status_errors) == 1

    def test_invalid_provenance_source(self):
        meta = {
            "id": "SPEC-001",
            "type": "novel_spec",
            "status": "active",
            "version": "v1.0",
            "created": "2025-01-01",
            "updated": "2025-01-01",
            "depends_on": [],
            "tags": [],
            "provenance": {"source": "unknown_source", "rights": "owned"},
            "summary": "Test",
        }
        findings = validate_artifact_metadata(meta)
        prov_warnings = [f for f in findings if f.category == "invalid_provenance"]
        assert len(prov_warnings) == 1

    def test_deps_not_list(self):
        meta = {
            "id": "SPEC-001",
            "type": "novel_spec",
            "status": "active",
            "version": "v1.0",
            "created": "2025-01-01",
            "updated": "2025-01-01",
            "depends_on": "SEED-001",  # Should be list
            "tags": [],
            "provenance": {"source": "generated", "rights": "owned"},
            "summary": "Test",
        }
        findings = validate_artifact_metadata(meta)
        type_errors = [f for f in findings if f.category == "invalid_type"]
        assert len(type_errors) == 1


class TestValidateMasterManifest:
    def test_valid_manifest(self, tmp_path):
        data = {
            "version": "1.0",
            "entries": [
                {
                    "id": "SPEC-001",
                    "type": "novel_spec",
                    "status": "active",
                    "version": "v1.0",
                    "created": "2025-01-01",
                    "updated": "2025-01-01",
                    "depends_on": [],
                    "tags": [],
                    "provenance": {"source": "generated", "rights": "owned"},
                    "summary": "Test",
                }
            ],
        }
        path = tmp_path / "manifest.json"
        path.write_text(json.dumps(data))
        report = validate_master_manifest(path)
        assert report.valid
        assert report.artifacts_checked == 1

    def test_missing_manifest(self, tmp_path):
        report = validate_master_manifest(tmp_path / "nonexistent.json")
        assert not report.valid

    def test_invalid_json(self, tmp_path):
        path = tmp_path / "manifest.json"
        path.write_text("not json{}")
        report = validate_master_manifest(path)
        assert not report.valid

    def test_repo_manifest(self):
        repo = Path(__file__).resolve().parents[3]
        manifest_path = repo / "MASTER_MANIFEST.json"
        if manifest_path.exists():
            report = validate_master_manifest(manifest_path)
            assert isinstance(report, ManifestValidationReport)


class TestValidateExportManifest:
    def test_complete_export(self, tmp_path):
        (tmp_path / "manuscript.json").write_text("{}")
        manifest = {
            "export_id": "EXP-001",
            "project_id": "PROJ-001",
            "format": "json",
            "artifacts_exported": ["SPEC-001", "DRAFT-001"],
            "exported_at": "2025-01-01T00:00:00Z",
            "files_created": ["manuscript.json"],
        }
        report = validate_export_manifest(manifest, output_dir=tmp_path)
        assert report.valid

    def test_missing_fields(self):
        manifest = {"export_id": "EXP-001"}
        report = validate_export_manifest(manifest)
        assert not report.valid

    def test_missing_file(self, tmp_path):
        manifest = {
            "export_id": "EXP-001",
            "project_id": "PROJ-001",
            "format": "json",
            "artifacts_exported": ["SPEC-001"],
            "exported_at": "2025-01-01T00:00:00Z",
            "files_created": ["nonexistent.json"],
        }
        report = validate_export_manifest(manifest, output_dir=tmp_path)
        errors = [f for f in report.findings if f.severity == ValidationSeverity.error]
        assert len(errors) > 0


class TestValidateDependencyGraph:
    def test_valid_graph(self):
        artifacts = [
            {"id": "SEED-001", "depends_on": []},
            {"id": "CONCEPT-001", "depends_on": ["SEED-001"]},
            {"id": "SPEC-001", "depends_on": ["CONCEPT-001"]},
        ]
        report = validate_dependency_graph(artifacts)
        assert report.valid

    def test_dangling_reference(self):
        artifacts = [
            {"id": "CONCEPT-001", "depends_on": ["NONEXISTENT"]},
        ]
        report = validate_dependency_graph(artifacts)
        dangling = [f for f in report.findings if f.category == "dangling_reference"]
        assert len(dangling) == 1

    def test_circular_dependency(self):
        artifacts = [
            {"id": "A", "depends_on": ["B"]},
            {"id": "B", "depends_on": ["A"]},
        ]
        report = validate_dependency_graph(artifacts)
        cycles = [f for f in report.findings if f.category == "circular_dependency"]
        assert len(cycles) > 0

    def test_empty_graph(self):
        report = validate_dependency_graph([])
        assert report.valid


class TestManifestValidationReport:
    def test_summary(self):
        report = ManifestValidationReport(
            findings=[
                ValidationFinding(
                    severity=ValidationSeverity.error,
                    category="test",
                    message="test error",
                )
            ]
        )
        assert "INVALID" in report.summary()

    def test_to_dict(self):
        report = ManifestValidationReport(
            findings=[], artifacts_checked=5, files_checked=3
        )
        d = report.to_dict()
        assert d["valid"] is True
        assert d["artifacts_checked"] == 5
