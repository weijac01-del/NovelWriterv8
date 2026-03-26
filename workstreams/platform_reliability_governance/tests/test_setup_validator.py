"""Tests for setup_validator module."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from workstreams.platform_reliability_governance.setup_validator import (
    CheckResult,
    CheckStatus,
    SetupReport,
    check_canonical_files,
    check_env_config,
    check_governance_files,
    check_novelwriter_importable,
    check_optional_packages,
    check_python_version,
    check_required_packages,
    check_writable_directories,
    run_setup_validation,
)


class TestCheckPythonVersion:
    def test_current_version_passes(self):
        result = check_python_version()
        assert result.status == CheckStatus.passed
        assert "Python" in result.message

    def test_high_version_requirement_fails(self):
        result = check_python_version(min_major=99, min_minor=0)
        assert result.status == CheckStatus.failed

    def test_exact_version_passes(self):
        v = sys.version_info
        result = check_python_version(min_major=v.major, min_minor=v.minor)
        assert result.status == CheckStatus.passed


class TestCheckRequiredPackages:
    def test_known_packages_available(self):
        results = check_required_packages([("pydantic", "pydantic")])
        assert len(results) == 1
        assert results[0].status == CheckStatus.passed

    def test_missing_package_fails(self):
        results = check_required_packages([("nonexistent_pkg", "nonexistent_pkg_xyz_999")])
        assert len(results) == 1
        assert results[0].status == CheckStatus.failed
        assert "remediation" in results[0].remediation.lower() or "pip" in results[0].remediation.lower()


class TestCheckOptionalPackages:
    def test_missing_optional_is_warning(self):
        results = check_optional_packages([("missing_opt", "missing_opt_xyz_999")])
        assert results[0].status == CheckStatus.warning


class TestCheckEnvConfig:
    def test_no_required_vars(self):
        results = check_env_config(required_vars=[])
        # Should return advisory vars (warnings) only
        assert all(r.status in (CheckStatus.passed, CheckStatus.warning) for r in results)

    def test_missing_required_var_fails(self):
        results = check_env_config(required_vars=["NOVELWRITER_TEST_NONEXISTENT_VAR"])
        required_results = [r for r in results if r.name == "env_NOVELWRITER_TEST_NONEXISTENT_VAR"]
        assert required_results[0].status == CheckStatus.failed


class TestCheckWritableDirectories:
    def test_existing_dir_passes(self, tmp_path):
        results = check_writable_directories([tmp_path])
        assert results[0].status == CheckStatus.passed

    def test_nonexistent_dir_warns(self, tmp_path):
        results = check_writable_directories([tmp_path / "nonexistent"])
        assert results[0].status == CheckStatus.warning


class TestCheckNovelwriterImportable:
    def test_novelwriter_importable(self):
        result = check_novelwriter_importable()
        assert result.status == CheckStatus.passed


class TestCheckCanonicalFiles:
    def test_repo_root_has_files(self):
        repo = Path(__file__).resolve().parents[3]
        results = check_canonical_files(repo)
        # At least README.md should exist
        readme_results = [r for r in results if "README" in r.name]
        assert readme_results[0].status == CheckStatus.passed

    def test_empty_dir_warns(self, tmp_path):
        results = check_canonical_files(tmp_path)
        assert all(r.status == CheckStatus.warning for r in results)


class TestCheckGovernanceFiles:
    def test_repo_governance_exists(self):
        repo = Path(__file__).resolve().parents[3]
        results = check_governance_files(repo)
        passed = [r for r in results if r.status == CheckStatus.passed]
        assert len(passed) >= 6

    def test_missing_governance_dir_fails(self, tmp_path):
        results = check_governance_files(tmp_path)
        assert results[0].status == CheckStatus.failed


class TestSetupReport:
    def test_all_passed(self):
        report = SetupReport(
            checks=[
                CheckResult("a", CheckStatus.passed, "ok"),
                CheckResult("b", CheckStatus.passed, "ok"),
            ]
        )
        assert report.passed
        assert report.passed_count == 2
        assert report.failed_count == 0

    def test_one_failed(self):
        report = SetupReport(
            checks=[
                CheckResult("a", CheckStatus.passed, "ok"),
                CheckResult("b", CheckStatus.failed, "bad"),
            ]
        )
        assert not report.passed
        assert report.failed_count == 1

    def test_warnings_dont_fail(self):
        report = SetupReport(
            checks=[
                CheckResult("a", CheckStatus.passed, "ok"),
                CheckResult("b", CheckStatus.warning, "warn"),
            ]
        )
        assert report.passed

    def test_summary_format(self):
        report = SetupReport(
            checks=[
                CheckResult("a", CheckStatus.passed, "ok"),
                CheckResult("b", CheckStatus.failed, "bad", remediation="fix it"),
            ]
        )
        summary = report.summary()
        assert "FAIL" in summary
        assert "fix it" in summary

    def test_to_dict(self):
        report = SetupReport(
            checks=[CheckResult("a", CheckStatus.passed, "ok")]
        )
        d = report.to_dict()
        assert d["passed"] is True
        assert len(d["checks"]) == 1


class TestRunSetupValidation:
    def test_full_run(self):
        repo = Path(__file__).resolve().parents[3]
        report = run_setup_validation(repo_root=repo)
        assert isinstance(report, SetupReport)
        assert len(report.checks) > 10  # Should have many checks
        assert report.passed_count > 0
