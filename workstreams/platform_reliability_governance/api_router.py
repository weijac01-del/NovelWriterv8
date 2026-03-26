"""FastAPI router for platform reliability and governance endpoints.

Provides API endpoints that can be mounted into the main NovelWriter web app:
- /api/platform/health — Extended health check with component diagnostics
- /api/platform/setup — Setup validation and pre-flight checks
- /api/platform/governance — Governance policy compliance checks
- /api/platform/manifest — Manifest validation
- /api/platform/integrity — Artifact integrity checks
- /api/platform/audit — Audit trail queries
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/platform", tags=["platform-reliability"])


def _get_repo_root() -> Path:
    """Find the repository root from the web app context."""
    current = Path(__file__).resolve()
    for parent in [current, *current.parents]:
        if (parent / "pyproject.toml").exists() and (parent / "README.md").exists():
            return parent
    return Path.cwd()


# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------


class GovernanceCheckRequest(BaseModel):
    """Request for governance compliance check."""

    artifacts: list[dict[str, Any]] | None = None
    spec: dict[str, Any] | None = None
    spec_status: str | None = None
    drafting_requested: bool = False
    export_manifest: dict[str, Any] | None = None


class IntegrityCheckRequest(BaseModel):
    """Request for artifact integrity check."""

    directory: str | None = None
    patterns: list[str] = Field(default_factory=lambda: ["*.json"])


class AuditQueryParams(BaseModel):
    """Parameters for audit trail query."""

    event_type: str | None = None
    artifact_id: str | None = None
    run_id: str | None = None
    limit: int = 50


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.get("/health")
def extended_health() -> dict[str, Any]:
    """Extended health check with component diagnostics.

    Returns detailed component health status beyond the basic /api/health endpoint.
    """
    from .runtime_diagnostics import run_diagnostics

    repo_root = _get_repo_root()
    report = run_diagnostics(repo_root=repo_root, include_resources=True)
    return {
        "timestamp": datetime.now(tz=UTC).isoformat(),
        **report.to_dict(),
    }


@router.get("/setup")
def setup_validation() -> dict[str, Any]:
    """Run pre-flight environment validation.

    Checks Python version, packages, directories, config, and canonical files.
    """
    from .setup_validator import run_setup_validation

    repo_root = _get_repo_root()
    report = run_setup_validation(repo_root=repo_root)
    return report.to_dict()


@router.post("/governance/check")
def governance_check(request: GovernanceCheckRequest) -> dict[str, Any]:
    """Run governance policy compliance checks.

    Validates artifacts, spec, and operations against the 7 governance rules:
    - GOV-001: Lock discipline (spec must be locked before drafting)
    - GOV-002: Rights enforcement (block restricted artifacts)
    - GOV-003: Provenance completeness (source + rights required)
    - GOV-004: Status transitions (canonical lifecycle)
    - GOV-005: Spec lock prerequisites (characters, chapters, word count)
    - GOV-006: Tag vocabulary (controlled prefixes)
    - GOV-007: Export traceability (audit artifacts in export)
    """
    from .governance_enforcer import run_governance_check

    report = run_governance_check(
        artifacts=request.artifacts,
        spec=request.spec,
        spec_status=request.spec_status,
        drafting_requested=request.drafting_requested,
        export_manifest=request.export_manifest,
    )
    return report.to_dict()


@router.post("/governance/validate-lock")
def validate_lock_request(spec: dict[str, Any]) -> dict[str, Any]:
    """Validate whether a spec meets lock prerequisites.

    Call this before attempting to lock a spec to ensure it meets
    GOV-005 requirements (characters, chapters ≥ 3, word count ≥ 10K).
    """
    from .governance_enforcer import check_spec_lock_prerequisites

    violations = check_spec_lock_prerequisites(spec)
    return {
        "lockable": len(violations) == 0,
        "violations": [
            {
                "policy_id": v.policy_id,
                "severity": v.severity.value,
                "message": v.message,
                "remediation": v.remediation,
            }
            for v in violations
        ],
    }


@router.post("/governance/validate-transition")
def validate_transition(
    current_status: str,
    new_status: str,
    artifact_id: str = "",
) -> dict[str, Any]:
    """Validate whether an artifact status transition is allowed.

    Enforces GOV-004 lifecycle rules:
    draft → active → locked → superseded → archived
    """
    from .governance_enforcer import check_status_transition

    violations = check_status_transition(current_status, new_status, artifact_id)
    return {
        "allowed": len(violations) == 0,
        "violations": [
            {
                "policy_id": v.policy_id,
                "severity": v.severity.value,
                "message": v.message,
                "remediation": v.remediation,
            }
            for v in violations
        ],
    }


@router.get("/manifest/validate")
def validate_manifest(path: str | None = None) -> dict[str, Any]:
    """Validate MASTER_MANIFEST.json or a specified manifest file.

    Checks JSON structure, artifact metadata, ID format, version strings,
    provenance, and dependency graph integrity.
    """
    from .manifest_validator import validate_master_manifest

    repo_root = _get_repo_root()
    manifest_path = Path(path) if path else repo_root / "MASTER_MANIFEST.json"
    if not manifest_path.exists():
        raise HTTPException(status_code=404, detail=f"Manifest not found: {manifest_path}")
    report = validate_master_manifest(manifest_path)
    return report.to_dict()


@router.post("/integrity/check")
def integrity_check(request: IntegrityCheckRequest) -> dict[str, Any]:
    """Verify artifact integrity by scanning for corruption.

    Checks JSON files for parse errors, empty IDs, and structural issues.
    """
    from .artifact_integrity import scan_and_verify_directory

    repo_root = _get_repo_root()
    directory = Path(request.directory) if request.directory else repo_root
    if not directory.exists():
        raise HTTPException(status_code=404, detail=f"Directory not found: {directory}")
    report = scan_and_verify_directory(directory, patterns=request.patterns)
    return report.to_dict()


@router.post("/integrity/generate-manifest")
def generate_integrity(request: IntegrityCheckRequest) -> dict[str, Any]:
    """Generate an integrity manifest with SHA-256 checksums for a directory.

    The manifest can later be used for verification.
    """
    from .artifact_integrity import generate_integrity_manifest

    repo_root = _get_repo_root()
    directory = Path(request.directory) if request.directory else repo_root
    if not directory.exists():
        raise HTTPException(status_code=404, detail=f"Directory not found: {directory}")
    manifest = generate_integrity_manifest(directory, patterns=request.patterns)
    return manifest.to_dict()


@router.get("/audit/events")
def query_audit_events(
    event_type: str | None = Query(default=None, description="Filter by event type"),
    artifact_id: str | None = Query(default=None, description="Filter by artifact ID"),
    run_id: str | None = Query(default=None, description="Filter by run ID"),
    limit: int = Query(default=50, ge=1, le=1000, description="Max events to return"),
) -> dict[str, Any]:
    """Query the audit trail with optional filtering.

    Returns structured audit events in reverse chronological order.
    """
    from .audit_logger import AuditEventType, AuditLogger

    logger = AuditLogger()

    et = None
    if event_type:
        try:
            et = AuditEventType(event_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown event type: {event_type}. "
                f"Valid: {[e.value for e in AuditEventType]}",
            )

    events = logger.read_events(
        event_type=et,
        artifact_id=artifact_id,
        run_id=run_id,
        limit=limit,
    )
    return {
        "event_count": len(events),
        "events": [e.to_dict() for e in events],
    }


@router.get("/audit/artifact/{artifact_id}")
def audit_artifact_history(artifact_id: str) -> dict[str, Any]:
    """Get the complete audit history for a specific artifact.

    Returns all events associated with the given artifact ID.
    """
    from .audit_logger import AuditLogger

    logger = AuditLogger()
    events = logger.get_artifact_history(artifact_id)
    return {
        "artifact_id": artifact_id,
        "event_count": len(events),
        "events": [e.to_dict() for e in events],
    }


@router.get("/audit/run/{run_id}")
def audit_run_timeline(run_id: str) -> dict[str, Any]:
    """Get the complete event timeline for a pipeline run.

    Returns all events associated with the given run ID in chronological order.
    """
    from .audit_logger import AuditLogger

    logger = AuditLogger()
    events = logger.get_run_timeline(run_id)
    return {
        "run_id": run_id,
        "event_count": len(events),
        "events": [e.to_dict() for e in events],
    }


@router.get("/audit/stats")
def audit_stats() -> dict[str, Any]:
    """Get audit trail statistics.

    Returns total event count and breakdown by event type.
    """
    from .audit_logger import AuditEventType, AuditLogger

    logger = AuditLogger()
    total = logger.event_count()

    # Get breakdown by type
    type_counts: dict[str, int] = {}
    if total > 0:
        all_events = logger.read_events()
        for event in all_events:
            key = event.event_type.value
            type_counts[key] = type_counts.get(key, 0) + 1

    return {
        "total_events": total,
        "by_type": type_counts,
    }
