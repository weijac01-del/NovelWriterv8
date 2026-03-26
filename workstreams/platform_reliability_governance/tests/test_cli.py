"""Tests for CLI entry points."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from workstreams.platform_reliability_governance.cli import (
    cmd_audit_log,
    cmd_check_governance,
    cmd_check_integrity,
    cmd_diagnose,
    cmd_setup_validate,
    cmd_validate_manifest,
    main,
)


class TestMain:
    def test_help(self):
        result = main(["--help"])
        assert result == 0

    def test_no_args(self):
        result = main([])
        assert result == 0

    def test_unknown_command(self):
        result = main(["unknown-command"])
        assert result == 1


class TestCmdSetupValidate:
    def test_runs_successfully(self, capsys):
        repo = Path(__file__).resolve().parents[3]
        result = cmd_setup_validate(repo_root=repo)
        assert result == 0
        captured = capsys.readouterr()
        assert "Setup Validation" in captured.out

    def test_json_output(self, capsys):
        repo = Path(__file__).resolve().parents[3]
        result = cmd_setup_validate(repo_root=repo, output_json=True)
        assert result == 0
        data = json.loads(capsys.readouterr().out)
        assert "passed" in data


class TestCmdDiagnose:
    def test_runs_successfully(self, capsys):
        repo = Path(__file__).resolve().parents[3]
        result = cmd_diagnose(repo_root=repo)
        captured = capsys.readouterr()
        assert "Diagnostics Report" in captured.out

    def test_json_output(self, capsys):
        repo = Path(__file__).resolve().parents[3]
        result = cmd_diagnose(repo_root=repo, output_json=True)
        data = json.loads(capsys.readouterr().out)
        assert "overall_status" in data


class TestCmdValidateManifest:
    def test_repo_manifest(self, capsys):
        repo = Path(__file__).resolve().parents[3]
        manifest = repo / "MASTER_MANIFEST.json"
        if manifest.exists():
            result = cmd_validate_manifest(manifest_path=manifest)
            captured = capsys.readouterr()
            assert "Manifest Validation" in captured.out

    def test_missing_manifest(self, tmp_path, capsys):
        result = cmd_validate_manifest(manifest_path=tmp_path / "missing.json")
        assert result == 1


class TestCmdCheckGovernance:
    def test_no_input(self, capsys):
        result = cmd_check_governance()
        assert result == 0
        captured = capsys.readouterr()
        assert "Governance Check" in captured.out


class TestCmdCheckIntegrity:
    def test_empty_dir(self, tmp_path, capsys):
        result = cmd_check_integrity(directory=tmp_path)
        assert result == 0

    def test_valid_json_files(self, tmp_path, capsys):
        (tmp_path / "test.json").write_text('{"valid": true}')
        result = cmd_check_integrity(directory=tmp_path)
        assert result == 0


class TestCmdAuditLog:
    def test_empty_log(self, capsys):
        result = cmd_audit_log()
        assert result == 0

    def test_invalid_event_type(self, capsys):
        result = cmd_audit_log(event_type="nonexistent")
        assert result == 1
