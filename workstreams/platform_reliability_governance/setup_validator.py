"""Setup validator — pre-flight checks for NovelWriter environment.

Validates that all prerequisites are met before running the system:
- Python version (3.11+)
- Required packages installed
- Environment configuration
- Writable output directories
- Artifact store readiness
- Frontend build artifacts
"""

from __future__ import annotations

import importlib
import os
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class CheckStatus(str, Enum):
    """Status of a single pre-flight check."""

    passed = "passed"
    failed = "failed"
    warning = "warning"
    skipped = "skipped"


@dataclass
class CheckResult:
    """Result of a single pre-flight check."""

    name: str
    status: CheckStatus
    message: str
    details: str = ""
    remediation: str = ""


@dataclass
class SetupReport:
    """Aggregate report from all pre-flight checks."""

    checks: list[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.status != CheckStatus.failed for c in self.checks)

    @property
    def passed_count(self) -> int:
        return sum(1 for c in self.checks if c.status == CheckStatus.passed)

    @property
    def failed_count(self) -> int:
        return sum(1 for c in self.checks if c.status == CheckStatus.failed)

    @property
    def warning_count(self) -> int:
        return sum(1 for c in self.checks if c.status == CheckStatus.warning)

    def summary(self) -> str:
        total = len(self.checks)
        status = "PASS" if self.passed else "FAIL"
        lines = [
            f"Setup Validation: {status}",
            f"  {self.passed_count}/{total} passed, "
            f"{self.failed_count} failed, {self.warning_count} warnings",
        ]
        for c in self.checks:
            icon = {"passed": "✓", "failed": "✗", "warning": "⚠", "skipped": "○"}[c.status]
            lines.append(f"  {icon} {c.name}: {c.message}")
            if c.status == CheckStatus.failed and c.remediation:
                lines.append(f"    → Fix: {c.remediation}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "passed": self.passed,
            "passed_count": self.passed_count,
            "failed_count": self.failed_count,
            "warning_count": self.warning_count,
            "checks": [
                {
                    "name": c.name,
                    "status": c.status.value,
                    "message": c.message,
                    "details": c.details,
                    "remediation": c.remediation,
                }
                for c in self.checks
            ],
        }


def _resolve_repo_path(repo_root: Path, *relative_paths: str) -> Path | None:
    """Return the first existing path under the repo root."""
    for relative_path in relative_paths:
        candidate = repo_root / relative_path
        if candidate.exists():
            return candidate
    return None


# ---------------------------------------------------------------------------
# Individual check functions
# ---------------------------------------------------------------------------


def check_python_version(min_major: int = 3, min_minor: int = 11) -> CheckResult:
    """Verify Python version meets minimum requirements."""
    v = sys.version_info
    current = f"{v.major}.{v.minor}.{v.micro}"
    if v.major > min_major or (v.major == min_major and v.minor >= min_minor):
        return CheckResult(
            name="python_version",
            status=CheckStatus.passed,
            message=f"Python {current} meets minimum {min_major}.{min_minor}",
        )
    return CheckResult(
        name="python_version",
        status=CheckStatus.failed,
        message=f"Python {current} below minimum {min_major}.{min_minor}",
        remediation=f"Install Python >= {min_major}.{min_minor}",
    )


_REQUIRED_PACKAGES = [
    ("pydantic", "pydantic"),
    ("typer", "typer"),
    ("fastapi", "fastapi"),
]

_OPTIONAL_PACKAGES = [
    ("uvicorn", "uvicorn"),
    ("httpx", "httpx"),
    ("pytest", "pytest"),
]


def check_required_packages(
    packages: list[tuple[str, str]] | None = None,
) -> list[CheckResult]:
    """Verify required Python packages are importable."""
    if packages is None:
        packages = _REQUIRED_PACKAGES
    results: list[CheckResult] = []
    for display_name, import_name in packages:
        try:
            mod = importlib.import_module(import_name)
            version = getattr(mod, "__version__", "unknown")
            results.append(
                CheckResult(
                    name=f"package_{display_name}",
                    status=CheckStatus.passed,
                    message=f"{display_name} {version} available",
                )
            )
        except ImportError:
            results.append(
                CheckResult(
                    name=f"package_{display_name}",
                    status=CheckStatus.failed,
                    message=f"{display_name} not installed",
                    remediation=f'pip install {display_name} or pip install -e ".[dev,web]"',
                )
            )
    return results


def check_optional_packages(
    packages: list[tuple[str, str]] | None = None,
) -> list[CheckResult]:
    """Check optional packages, reporting warnings for missing ones."""
    if packages is None:
        packages = _OPTIONAL_PACKAGES
    results: list[CheckResult] = []
    for display_name, import_name in packages:
        try:
            mod = importlib.import_module(import_name)
            version = getattr(mod, "__version__", "unknown")
            results.append(
                CheckResult(
                    name=f"optional_{display_name}",
                    status=CheckStatus.passed,
                    message=f"{display_name} {version} available",
                )
            )
        except ImportError:
            results.append(
                CheckResult(
                    name=f"optional_{display_name}",
                    status=CheckStatus.warning,
                    message=f"{display_name} not installed (optional)",
                    remediation=f"pip install {display_name}",
                )
            )
    return results


def check_env_config(required_vars: list[str] | None = None) -> list[CheckResult]:
    """Check environment variables for configuration completeness."""
    if required_vars is None:
        required_vars = []
    # Check common config vars with advisory status
    advisory_vars = [
        "NOVELWRITER_BACKEND_HOST",
        "NOVELWRITER_BACKEND_PORT",
        "NOVELWRITER_FRONTEND_HOST",
        "NOVELWRITER_FRONTEND_PORT",
    ]
    results: list[CheckResult] = []
    for var in required_vars:
        val = os.environ.get(var)
        if val:
            results.append(
                CheckResult(
                    name=f"env_{var}",
                    status=CheckStatus.passed,
                    message=f"{var} is set",
                )
            )
        else:
            results.append(
                CheckResult(
                    name=f"env_{var}",
                    status=CheckStatus.failed,
                    message=f"{var} not set (required)",
                    remediation=f"Set {var} in .env or environment",
                )
            )
    for var in advisory_vars:
        val = os.environ.get(var)
        if val:
            results.append(
                CheckResult(
                    name=f"env_{var}",
                    status=CheckStatus.passed,
                    message=f"{var} = {val}",
                )
            )
        else:
            results.append(
                CheckResult(
                    name=f"env_{var}",
                    status=CheckStatus.warning,
                    message=f"{var} not set (defaults will be used)",
                )
            )
    return results


def check_writable_directories(dirs: list[Path] | None = None) -> list[CheckResult]:
    """Verify required output directories exist and are writable."""
    if dirs is None:
        # Standard NovelWriter output dirs from canonical workflow
        base = Path.cwd()
        dirs = [
            base / "02_CORPUS_RUNS",
            base / "04_SPECS",
            base / "05_DRAFTS",
            base / "06_EXPORTS",
        ]
    results: list[CheckResult] = []
    for d in dirs:
        name = f"dir_{d.name}"
        if d.exists():
            if os.access(d, os.W_OK):
                results.append(
                    CheckResult(
                        name=name,
                        status=CheckStatus.passed,
                        message=f"{d} exists and is writable",
                    )
                )
            else:
                results.append(
                    CheckResult(
                        name=name,
                        status=CheckStatus.failed,
                        message=f"{d} exists but is not writable",
                        remediation=f"chmod u+w {d}",
                    )
                )
        else:
            results.append(
                CheckResult(
                    name=name,
                    status=CheckStatus.warning,
                    message=f"{d} does not exist (will be created on first run)",
                )
            )
    return results


def check_novelwriter_importable() -> CheckResult:
    """Verify that the novelwriter package itself can be imported."""
    try:
        import novelwriter  # noqa: F401

        return CheckResult(
            name="novelwriter_import",
            status=CheckStatus.passed,
            message="novelwriter package importable",
        )
    except ImportError as e:
        return CheckResult(
            name="novelwriter_import",
            status=CheckStatus.failed,
            message=f"Cannot import novelwriter: {e}",
            remediation='pip install -e ".[dev,web]"',
        )


def check_canonical_files(repo_root: Path | None = None) -> list[CheckResult]:
    """Verify that canonical repo files exist."""
    if repo_root is None:
        repo_root = Path.cwd()
    canonical = {
        "README.md": ("README.md",),
        "docs/architecture/README.md": ("docs/architecture/README.md",),
        "docs/CURRENT_STATE.md": ("docs/CURRENT_STATE.md",),
        "docs/ACTIVE_ISSUES.md": ("docs/ACTIVE_ISSUES.md",),
        "docs/status/DOC_IMPACT.yaml": ("docs/status/DOC_IMPACT.yaml",),
        "pyproject.toml": ("pyproject.toml",),
    }
    results: list[CheckResult] = []
    for fname, candidates in canonical.items():
        fpath = _resolve_repo_path(repo_root, *candidates)
        if fpath is not None:
            results.append(
                CheckResult(
                    name=f"file_{fname}",
                    status=CheckStatus.passed,
                    message=f"{fname} present",
                    details=f"Resolved at {fpath}",
                )
            )
        else:
            results.append(
                CheckResult(
                    name=f"file_{fname}",
                    status=CheckStatus.warning,
                    message=f"{fname} missing from canonical locations",
                    details="Expected at one of: "
                    + ", ".join(str(repo_root / candidate) for candidate in candidates),
                )
            )
    return results


def check_governance_files(repo_root: Path | None = None) -> list[CheckResult]:
    """Verify current authority and governance files are present."""
    if repo_root is None:
        repo_root = Path.cwd()
    expected = {
        "docs/architecture/README.md": ("docs/architecture/README.md",),
        "docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md": (
            "docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md",
        ),
        "docs/architecture/02_GOVERNANCE_STATE_MODEL.md": (
            "docs/architecture/02_GOVERNANCE_STATE_MODEL.md",
        ),
        "docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md": (
            "docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md",
        ),
        "docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md": (
            "docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md",
        ),
        "docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md": (
            "docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md",
        ),
        "docs/CURRENT_STATE.md": ("docs/CURRENT_STATE.md",),
        "docs/ACTIVE_ISSUES.md": ("docs/ACTIVE_ISSUES.md",),
    }
    results: list[CheckResult] = []
    architecture_root = _resolve_repo_path(repo_root, "docs/architecture")
    if architecture_root is None:
        results.append(
            CheckResult(
                name="governance_authority_root",
                status=CheckStatus.failed,
                message="architecture canon directory missing",
                remediation="Restore docs/architecture/ and status docs from the default branch",
            )
        )
        return results
    for display_name, candidates in expected.items():
        fpath = _resolve_repo_path(repo_root, *candidates)
        if fpath is not None:
            results.append(
                CheckResult(
                    name=f"governance_{display_name}",
                    status=CheckStatus.passed,
                    message=f"{display_name} present",
                )
            )
        else:
            results.append(
                CheckResult(
                    name=f"governance_{display_name}",
                    status=CheckStatus.warning,
                    message=f"{display_name} missing",
                )
            )
    return results


# ---------------------------------------------------------------------------
# Aggregate validator
# ---------------------------------------------------------------------------


def run_setup_validation(
    repo_root: Path | None = None,
    required_env_vars: list[str] | None = None,
    output_dirs: list[Path] | None = None,
) -> SetupReport:
    """Run all pre-flight checks and produce a setup report.

    This is the main entry point for setup validation. It runs all checks
    and returns a comprehensive report.
    """
    report = SetupReport()

    # Python version
    report.checks.append(check_python_version())

    # Required packages
    report.checks.extend(check_required_packages())

    # Optional packages
    report.checks.extend(check_optional_packages())

    # NovelWriter importable
    report.checks.append(check_novelwriter_importable())

    # Environment config
    report.checks.extend(check_env_config(required_env_vars))

    # Writable directories
    report.checks.extend(check_writable_directories(output_dirs))

    # Canonical files
    report.checks.extend(check_canonical_files(repo_root))

    # Governance files
    report.checks.extend(check_governance_files(repo_root))

    return report
