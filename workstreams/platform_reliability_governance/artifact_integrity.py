"""Artifact integrity — checksums, corruption detection, and verification.

Provides:
- SHA-256 checksum computation for artifacts
- Integrity verification against stored checksums
- Corruption detection for JSON artifacts
- Artifact consistency checks (metadata matches content)
- Integrity manifest generation and validation
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path


class IntegrityStatus(str, Enum):
    """Status of an integrity check."""

    verified = "verified"
    corrupted = "corrupted"
    missing = "missing"
    checksum_mismatch = "checksum_mismatch"
    metadata_inconsistent = "metadata_inconsistent"


@dataclass
class IntegrityResult:
    """Result of a single artifact integrity check."""

    artifact_path: str
    status: IntegrityStatus
    message: str
    computed_checksum: str = ""
    expected_checksum: str = ""
    details: dict = field(default_factory=dict)


@dataclass
class IntegrityManifest:
    """Manifest of checksums for a set of artifacts."""

    created_at: str = ""
    entries: dict[str, str] = field(default_factory=dict)  # path → sha256

    def __post_init__(self) -> None:
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict:
        return {
            "schema": "integrity_manifest_v1",
            "created_at": self.created_at,
            "algorithm": "sha256",
            "entry_count": len(self.entries),
            "entries": self.entries,
        }

    @classmethod
    def from_dict(cls, data: dict) -> IntegrityManifest:
        return cls(
            created_at=data.get("created_at", ""),
            entries=data.get("entries", {}),
        )


@dataclass
class IntegrityReport:
    """Aggregate integrity report."""

    results: list[IntegrityResult] = field(default_factory=list)
    total_checked: int = 0

    @property
    def all_verified(self) -> bool:
        return all(r.status == IntegrityStatus.verified for r in self.results)

    @property
    def corrupted_count(self) -> int:
        return sum(
            1
            for r in self.results
            if r.status in (IntegrityStatus.corrupted, IntegrityStatus.checksum_mismatch)
        )

    @property
    def missing_count(self) -> int:
        return sum(1 for r in self.results if r.status == IntegrityStatus.missing)

    def summary(self) -> str:
        status = "ALL VERIFIED" if self.all_verified else "ISSUES FOUND"
        lines = [
            f"Integrity Check: {status}",
            f"  Files checked: {self.total_checked}",
            f"  Verified: {sum(1 for r in self.results if r.status == IntegrityStatus.verified)}",
            f"  Corrupted/mismatched: {self.corrupted_count}",
            f"  Missing: {self.missing_count}",
        ]
        for r in self.results:
            if r.status != IntegrityStatus.verified:
                icon = {
                    "corrupted": "✗",
                    "missing": "○",
                    "checksum_mismatch": "≠",
                    "metadata_inconsistent": "⚠",
                    "verified": "✓",
                }[r.status.value]
                lines.append(f"  {icon} {r.artifact_path}: {r.message}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "all_verified": self.all_verified,
            "total_checked": self.total_checked,
            "corrupted_count": self.corrupted_count,
            "missing_count": self.missing_count,
            "results": [
                {
                    "artifact_path": r.artifact_path,
                    "status": r.status.value,
                    "message": r.message,
                    "computed_checksum": r.computed_checksum,
                    "expected_checksum": r.expected_checksum,
                    "details": r.details,
                }
                for r in self.results
            ],
        }


# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------


def compute_checksum(content: bytes) -> str:
    """Compute SHA-256 checksum for content."""
    return hashlib.sha256(content).hexdigest()


def compute_file_checksum(file_path: Path) -> str:
    """Compute SHA-256 checksum for a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_json_integrity(file_path: Path) -> IntegrityResult:
    """Verify a JSON file is valid and not corrupted."""
    path_str = str(file_path)
    if not file_path.exists():
        return IntegrityResult(
            artifact_path=path_str,
            status=IntegrityStatus.missing,
            message="File not found",
        )
    try:
        content = file_path.read_bytes()
        checksum = compute_checksum(content)
        data = json.loads(content)

        # Check for common corruption signs
        issues: list[str] = []
        if isinstance(data, dict):
            if "id" in data and not data["id"]:
                issues.append("Empty artifact ID")
            if "version" in data and not data["version"]:
                issues.append("Empty version")

        if issues:
            return IntegrityResult(
                artifact_path=path_str,
                status=IntegrityStatus.metadata_inconsistent,
                message=f"JSON valid but metadata issues: {'; '.join(issues)}",
                computed_checksum=checksum,
                details={"issues": issues},
            )

        return IntegrityResult(
            artifact_path=path_str,
            status=IntegrityStatus.verified,
            message="JSON valid, checksum computed",
            computed_checksum=checksum,
        )
    except json.JSONDecodeError as e:
        return IntegrityResult(
            artifact_path=path_str,
            status=IntegrityStatus.corrupted,
            message=f"Invalid JSON: {e}",
        )
    except OSError as e:
        return IntegrityResult(
            artifact_path=path_str,
            status=IntegrityStatus.corrupted,
            message=f"Read error: {e}",
        )


def verify_file_against_checksum(
    file_path: Path,
    expected_checksum: str,
) -> IntegrityResult:
    """Verify a file against an expected checksum."""
    path_str = str(file_path)
    if not file_path.exists():
        return IntegrityResult(
            artifact_path=path_str,
            status=IntegrityStatus.missing,
            message="File not found",
            expected_checksum=expected_checksum,
        )
    try:
        actual = compute_file_checksum(file_path)
        if actual == expected_checksum:
            return IntegrityResult(
                artifact_path=path_str,
                status=IntegrityStatus.verified,
                message="Checksum matches",
                computed_checksum=actual,
                expected_checksum=expected_checksum,
            )
        return IntegrityResult(
            artifact_path=path_str,
            status=IntegrityStatus.checksum_mismatch,
            message="Checksum does not match expected value",
            computed_checksum=actual,
            expected_checksum=expected_checksum,
        )
    except OSError as e:
        return IntegrityResult(
            artifact_path=path_str,
            status=IntegrityStatus.corrupted,
            message=f"Read error: {e}",
            expected_checksum=expected_checksum,
        )


# ---------------------------------------------------------------------------
# Manifest generation and verification
# ---------------------------------------------------------------------------


def generate_integrity_manifest(
    directory: Path,
    patterns: list[str] | None = None,
) -> IntegrityManifest:
    """Generate an integrity manifest for all matching files in a directory.

    Args:
        directory: Root directory to scan
        patterns: File glob patterns (default: ["*.json"])
    """
    if patterns is None:
        patterns = ["*.json"]

    manifest = IntegrityManifest()
    for pattern in patterns:
        for file_path in sorted(directory.rglob(pattern)):
            if file_path.is_file():
                rel_path = str(file_path.relative_to(directory))
                manifest.entries[rel_path] = compute_file_checksum(file_path)
    return manifest


def verify_integrity_manifest(
    directory: Path,
    manifest: IntegrityManifest,
) -> IntegrityReport:
    """Verify files against an integrity manifest."""
    report = IntegrityReport()
    for rel_path, expected_checksum in manifest.entries.items():
        report.total_checked += 1
        file_path = directory / rel_path
        result = verify_file_against_checksum(file_path, expected_checksum)
        report.results.append(result)
    return report


def scan_and_verify_directory(
    directory: Path,
    patterns: list[str] | None = None,
) -> IntegrityReport:
    """Scan a directory and verify all matching files for integrity.

    Unlike verify_integrity_manifest, this doesn't check against stored
    checksums but verifies that each file is valid (parseable, not corrupt).
    """
    if patterns is None:
        patterns = ["*.json"]

    report = IntegrityReport()
    for pattern in patterns:
        for file_path in sorted(directory.rglob(pattern)):
            if file_path.is_file():
                report.total_checked += 1
                result = verify_json_integrity(file_path)
                report.results.append(result)
    return report
