"""Manifest validator — artifact manifest validation and integrity checking.

Validates:
- MASTER_MANIFEST.json structure and referenced artifacts
- Export manifest completeness and file presence
- Artifact metadata schema compliance
- Cross-reference integrity between artifacts and their dependents
- ID format and version string conformance
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


# Canonical patterns aligned to the active schema inventory and architecture canon.
STABLE_ID_PATTERN = re.compile(r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$")
VERSION_PATTERN = re.compile(r"^v\d+\.\d+$")

# Required metadata fields aligned to the active artifact envelopes and schema contracts.
REQUIRED_METADATA_FIELDS = {
    "id",
    "type",
    "status",
    "version",
    "created",
    "updated",
    "depends_on",
    "tags",
    "provenance",
    "summary",
}

VALID_STATUSES = {"draft", "active", "locked", "superseded", "archived"}
VALID_PROVENANCE_SOURCES = {"user", "generated", "imported", "web", "vendor", "other"}
VALID_PROVENANCE_RIGHTS = {
    "public_domain",
    "owned",
    "licensed",
    "unknown",
    "do_not_use_for_generation",
}


class ValidationSeverity(str, Enum):
    """Severity of a manifest validation finding."""

    error = "error"
    warning = "warning"
    info = "info"


@dataclass
class ValidationFinding:
    """A single finding from manifest validation."""

    severity: ValidationSeverity
    category: str
    message: str
    artifact_id: str = ""
    field: str = ""


@dataclass
class ManifestValidationReport:
    """Report from manifest validation."""

    findings: list[ValidationFinding] = field(default_factory=list)
    artifacts_checked: int = 0
    files_checked: int = 0

    @property
    def valid(self) -> bool:
        return not any(f.severity == ValidationSeverity.error for f in self.findings)

    @property
    def error_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == ValidationSeverity.error)

    @property
    def warning_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == ValidationSeverity.warning)

    def summary(self) -> str:
        status = "VALID" if self.valid else "INVALID"
        lines = [
            f"Manifest Validation: {status}",
            f"  Artifacts checked: {self.artifacts_checked}",
            f"  Files checked: {self.files_checked}",
            f"  Errors: {self.error_count}, Warnings: {self.warning_count}",
        ]
        for f in self.findings:
            icon = {"error": "✗", "warning": "⚠", "info": "ℹ"}[f.severity.value]
            ctx = f" [{f.artifact_id}]" if f.artifact_id else ""
            lines.append(f"  {icon} {f.category}{ctx}: {f.message}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "valid": self.valid,
            "artifacts_checked": self.artifacts_checked,
            "files_checked": self.files_checked,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "findings": [
                {
                    "severity": f.severity.value,
                    "category": f.category,
                    "message": f.message,
                    "artifact_id": f.artifact_id,
                    "field": f.field,
                }
                for f in self.findings
            ],
        }


# ---------------------------------------------------------------------------
# Validation functions
# ---------------------------------------------------------------------------


def validate_stable_id(artifact_id: str) -> list[ValidationFinding]:
    """Validate an artifact ID against the canonical stable ID pattern."""
    findings: list[ValidationFinding] = []
    if not artifact_id:
        findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="id_format",
                message="Empty artifact ID",
            )
        )
    elif not STABLE_ID_PATTERN.match(artifact_id):
        findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="id_format",
                message=f"ID '{artifact_id}' does not match pattern "
                f"{STABLE_ID_PATTERN.pattern}",
                artifact_id=artifact_id,
            )
        )
    return findings


def validate_version_string(version: str, artifact_id: str = "") -> list[ValidationFinding]:
    """Validate a version string against the canonical pattern."""
    findings: list[ValidationFinding] = []
    if not version:
        findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="version_format",
                message="Empty version string",
                artifact_id=artifact_id,
            )
        )
    elif not VERSION_PATTERN.match(version):
        findings.append(
            ValidationFinding(
                severity=ValidationSeverity.warning,
                category="version_format",
                message=f"Version '{version}' does not match pattern "
                f"{VERSION_PATTERN.pattern}",
                artifact_id=artifact_id,
            )
        )
    return findings


def validate_artifact_metadata(metadata: dict, artifact_id: str = "") -> list[ValidationFinding]:
    """Validate an artifact metadata dict against canonical requirements."""
    findings: list[ValidationFinding] = []

    if not artifact_id and "id" in metadata:
        artifact_id = metadata["id"]

    # Check required fields
    missing = REQUIRED_METADATA_FIELDS - set(metadata.keys())
    for field_name in missing:
        findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="missing_field",
                message=f"Required field '{field_name}' missing",
                artifact_id=artifact_id,
                field=field_name,
            )
        )

    # Validate ID format
    if "id" in metadata:
        findings.extend(validate_stable_id(metadata["id"]))

    # Validate version
    if "version" in metadata:
        findings.extend(validate_version_string(metadata["version"], artifact_id))

    # Validate status
    if "status" in metadata and metadata["status"] not in VALID_STATUSES:
        findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="invalid_status",
                message=f"Invalid status '{metadata['status']}', "
                f"expected one of {VALID_STATUSES}",
                artifact_id=artifact_id,
                field="status",
            )
        )

    # Validate provenance
    if "provenance" in metadata:
        prov = metadata["provenance"]
        if isinstance(prov, dict):
            if "source" in prov and prov["source"] not in VALID_PROVENANCE_SOURCES:
                findings.append(
                    ValidationFinding(
                        severity=ValidationSeverity.warning,
                        category="invalid_provenance",
                        message=f"Unknown provenance source '{prov['source']}'",
                        artifact_id=artifact_id,
                        field="provenance.source",
                    )
                )
            if "rights" in prov and prov["rights"] not in VALID_PROVENANCE_RIGHTS:
                findings.append(
                    ValidationFinding(
                        severity=ValidationSeverity.warning,
                        category="invalid_provenance",
                        message=f"Unknown provenance rights '{prov['rights']}'",
                        artifact_id=artifact_id,
                        field="provenance.rights",
                    )
                )

    # Validate depends_on is a list
    if "depends_on" in metadata:
        deps = metadata["depends_on"]
        if not isinstance(deps, list):
            findings.append(
                ValidationFinding(
                    severity=ValidationSeverity.error,
                    category="invalid_type",
                    message="depends_on must be a list",
                    artifact_id=artifact_id,
                    field="depends_on",
                )
            )

    # Validate tags is a list
    if "tags" in metadata:
        if not isinstance(metadata["tags"], list):
            findings.append(
                ValidationFinding(
                    severity=ValidationSeverity.error,
                    category="invalid_type",
                    message="tags must be a list",
                    artifact_id=artifact_id,
                    field="tags",
                )
            )

    return findings


def validate_master_manifest(manifest_path: Path) -> ManifestValidationReport:
    """Validate the MASTER_MANIFEST.json file structure and references."""
    report = ManifestValidationReport()

    if not manifest_path.exists():
        report.findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="file_missing",
                message=f"Manifest file not found: {manifest_path}",
            )
        )
        return report

    report.files_checked += 1

    try:
        data = json.loads(manifest_path.read_text())
    except json.JSONDecodeError as e:
        report.findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="parse_error",
                message=f"Invalid JSON: {e}",
            )
        )
        return report

    if not isinstance(data, dict):
        report.findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="structure",
                message="Manifest root must be a JSON object",
            )
        )
        return report

    # Validate entries if present
    entries = data.get("entries", data.get("artifacts", []))
    if isinstance(entries, list):
        for entry in entries:
            if isinstance(entry, dict):
                report.artifacts_checked += 1
                report.findings.extend(
                    validate_artifact_metadata(entry, entry.get("id", "unknown"))
                )
    elif isinstance(entries, dict):
        for key, entry in entries.items():
            if isinstance(entry, dict):
                report.artifacts_checked += 1
                entry_id = entry.get("id", key)
                report.findings.extend(validate_artifact_metadata(entry, entry_id))

    # Check for expected top-level keys
    expected_keys = {"entries", "artifacts", "version", "schema_version", "project_id"}
    present_keys = set(data.keys())
    if not present_keys & expected_keys:
        report.findings.append(
            ValidationFinding(
                severity=ValidationSeverity.warning,
                category="structure",
                message=f"No standard keys found. Present: {sorted(present_keys)}",
            )
        )

    return report


def validate_export_manifest(
    manifest: dict,
    output_dir: Path | None = None,
) -> ManifestValidationReport:
    """Validate an export manifest for completeness and file presence."""
    report = ManifestValidationReport()
    report.artifacts_checked = 1

    # Check required export manifest fields
    required_fields = {
        "export_id",
        "project_id",
        "format",
        "artifacts_exported",
        "exported_at",
    }
    missing = required_fields - set(manifest.keys())
    for field_name in missing:
        report.findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="missing_field",
                message=f"Required export field '{field_name}' missing",
                field=field_name,
            )
        )

    # Check exported artifacts list
    artifacts = manifest.get("artifacts_exported", [])
    if not isinstance(artifacts, list):
        report.findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="invalid_type",
                message="artifacts_exported must be a list",
                field="artifacts_exported",
            )
        )
    elif len(artifacts) == 0:
        report.findings.append(
            ValidationFinding(
                severity=ValidationSeverity.warning,
                category="empty_export",
                message="No artifacts in export manifest",
            )
        )

    # Validate files exist if output_dir is provided
    files_created = manifest.get("files_created", [])
    if output_dir and isinstance(files_created, list):
        for fname in files_created:
            report.files_checked += 1
            fpath = output_dir / fname if not Path(fname).is_absolute() else Path(fname)
            if not fpath.exists():
                report.findings.append(
                    ValidationFinding(
                        severity=ValidationSeverity.error,
                        category="missing_file",
                        message=f"Referenced file not found: {fname}",
                    )
                )

    return report


def validate_dependency_graph(artifacts: list[dict]) -> ManifestValidationReport:
    """Validate artifact dependency graph for integrity.

    Checks:
    - All depends_on references point to known artifact IDs
    - No circular dependencies
    - Dependency chain completeness
    """
    report = ManifestValidationReport()
    report.artifacts_checked = len(artifacts)

    known_ids = {a.get("id", "") for a in artifacts if "id" in a}

    # Check dangling references
    for artifact in artifacts:
        aid = artifact.get("id", "unknown")
        deps = artifact.get("depends_on", [])
        if isinstance(deps, list):
            for dep_id in deps:
                if dep_id and dep_id not in known_ids:
                    report.findings.append(
                        ValidationFinding(
                            severity=ValidationSeverity.warning,
                            category="dangling_reference",
                            message=f"Depends on unknown artifact '{dep_id}'",
                            artifact_id=aid,
                            field="depends_on",
                        )
                    )

    # Check for circular dependencies
    adjacency: dict[str, list[str]] = {}
    for artifact in artifacts:
        aid = artifact.get("id", "")
        if aid:
            deps = artifact.get("depends_on", [])
            adjacency[aid] = [d for d in deps if isinstance(d, str)] if isinstance(deps, list) else []

    cycles = _detect_cycles(adjacency)
    for cycle in cycles:
        report.findings.append(
            ValidationFinding(
                severity=ValidationSeverity.error,
                category="circular_dependency",
                message=f"Circular dependency detected: {' → '.join(cycle)}",
            )
        )

    return report


def _detect_cycles(adjacency: dict[str, list[str]]) -> list[list[str]]:
    """Detect cycles in a dependency graph using DFS."""
    cycles: list[list[str]] = []
    visited: set[str] = set()
    in_stack: set[str] = set()
    path: list[str] = []

    def dfs(node: str) -> None:
        if node in in_stack:
            # Found cycle - extract it
            cycle_start = path.index(node)
            cycles.append(path[cycle_start:] + [node])
            return
        if node in visited:
            return
        visited.add(node)
        in_stack.add(node)
        path.append(node)
        for neighbor in adjacency.get(node, []):
            dfs(neighbor)
        path.pop()
        in_stack.discard(node)

    for node in adjacency:
        if node not in visited:
            dfs(node)

    return cycles
