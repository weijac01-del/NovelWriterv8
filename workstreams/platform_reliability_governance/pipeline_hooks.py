"""Pipeline hooks — governance enforcement for NovelWriter pipeline operations.

Provides pre/post hooks that enforce governance rules at critical pipeline points:
- Pre-lock: validate spec meets lock prerequisites (GOV-005)
- Pre-draft: verify spec is locked (GOV-001), check rights (GOV-002)
- Pre-export: validate export traceability (GOV-007)
- Artifact lifecycle: validate transitions (GOV-004), provenance (GOV-003)

Each hook returns a result indicating whether the operation should proceed
and any violations found. The hooks also log events to the audit trail.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class HookResult:
    """Result of a pipeline governance hook."""

    allowed: bool
    violations: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[dict[str, Any]] = field(default_factory=list)
    audit_events_logged: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "allowed": self.allowed,
            "violations": self.violations,
            "warnings": self.warnings,
            "audit_events_logged": self.audit_events_logged,
        }


def _violation_to_dict(violation: Any) -> dict[str, Any]:
    return {
        "policy_id": violation.policy_id,
        "severity": violation.severity.value,
        "message": violation.message,
        "artifact_id": violation.artifact_id,
        "remediation": violation.remediation,
    }


def _get_audit_logger():
    """Get the shared audit logger instance."""
    from .audit_logger import AuditLogger

    return AuditLogger()


# ---------------------------------------------------------------------------
# Pre-operation hooks
# ---------------------------------------------------------------------------


def pre_lock_check(
    spec: dict[str, Any],
    spec_id: str = "",
    run_id: str = "",
) -> HookResult:
    """Run governance checks before locking a spec.

    Validates:
    - GOV-005: Spec meets lock prerequisites (characters, chapters, word count)
    - Provenance completeness if metadata is present

    Args:
        spec: The Novel Spec dict to validate
        spec_id: Artifact ID of the spec (for audit logging)
        run_id: Pipeline run ID (for audit logging)

    Returns:
        HookResult indicating whether the lock should proceed
    """
    from .governance_enforcer import PolicySeverity, check_spec_lock_prerequisites

    violations = check_spec_lock_prerequisites(spec)

    blocking = [v for v in violations if v.severity == PolicySeverity.blocking]
    warnings = [v for v in violations if v.severity != PolicySeverity.blocking]

    result = HookResult(
        allowed=len(blocking) == 0,
        violations=[_violation_to_dict(v) for v in blocking],
        warnings=[_violation_to_dict(v) for v in warnings],
    )

    # Audit log the validation
    logger = _get_audit_logger()
    issues = [v.message for v in violations]
    logger.log_spec_validated(
        spec_id=spec_id or "unknown",
        valid=result.allowed,
        issues=issues,
        run_id=run_id,
    )
    result.audit_events_logged += 1

    if result.allowed:
        logger.log_artifact_locked(artifact_id=spec_id or "unknown", run_id=run_id)
        result.audit_events_logged += 1

    return result


def pre_draft_check(
    spec_status: str,
    spec_id: str = "",
    run_id: str = "",
    input_artifacts: list[dict[str, Any]] | None = None,
) -> HookResult:
    """Run governance checks before starting a drafting operation.

    Validates:
    - GOV-001: Spec must be locked before drafting
    - GOV-002: No input artifacts with do_not_use_for_generation rights

    Args:
        spec_status: Current spec lock status
        spec_id: Artifact ID of the spec
        run_id: Pipeline run ID
        input_artifacts: List of artifact metadata dicts being used as input

    Returns:
        HookResult indicating whether drafting should proceed
    """
    from .governance_enforcer import PolicySeverity, check_lock_discipline, check_rights_enforcement

    all_violations = []

    # GOV-001: Lock discipline
    lock_violations = check_lock_discipline(spec_status, drafting_requested=True)
    all_violations.extend(lock_violations)

    # GOV-002: Rights enforcement on input artifacts
    if input_artifacts:
        for artifact in input_artifacts:
            rights_violations = check_rights_enforcement(artifact, "generation_input")
            all_violations.extend(rights_violations)

    blocking = [v for v in all_violations if v.severity == PolicySeverity.blocking]
    warnings = [v for v in all_violations if v.severity != PolicySeverity.blocking]

    result = HookResult(
        allowed=len(blocking) == 0,
        violations=[_violation_to_dict(v) for v in blocking],
        warnings=[_violation_to_dict(v) for v in warnings],
    )

    # Audit log
    logger = _get_audit_logger()
    if result.allowed:
        logger.log_pipeline_stage("drafting", "started", run_id=run_id)
        result.audit_events_logged += 1
    else:
        logger.log_governance_check(
            compliant=False,
            blocking_count=len(blocking),
            warning_count=len(warnings),
            run_id=run_id,
            details={"stage": "pre_draft", "spec_id": spec_id},
        )
        result.audit_events_logged += 1

    return result


def pre_export_check(
    export_manifest: dict[str, Any],
    run_id: str = "",
) -> HookResult:
    """Run governance checks before finalizing an export.

    Validates:
    - GOV-007: Export must contain traceability artifacts

    Args:
        export_manifest: The export manifest dict to validate
        run_id: Pipeline run ID

    Returns:
        HookResult indicating whether the export should proceed
    """
    from .governance_enforcer import PolicySeverity, check_export_traceability

    violations = check_export_traceability(export_manifest)

    blocking = [v for v in violations if v.severity == PolicySeverity.blocking]
    warnings = [v for v in violations if v.severity != PolicySeverity.blocking]

    result = HookResult(
        allowed=len(blocking) == 0,
        violations=[_violation_to_dict(v) for v in blocking],
        warnings=[_violation_to_dict(v) for v in warnings],
    )

    # Audit log
    logger = _get_audit_logger()
    if result.allowed:
        export_id = export_manifest.get("export_id", "unknown")
        artifact_count = len(export_manifest.get("artifacts_exported", []))
        logger.log_export_created(
            export_id=export_id,
            format_type=export_manifest.get("format", ""),
            artifact_count=artifact_count,
            run_id=run_id,
        )
    else:
        logger.log_governance_check(
            compliant=False,
            blocking_count=len(blocking),
            run_id=run_id,
            details={"stage": "pre_export"},
        )
    result.audit_events_logged += 1

    return result


def on_artifact_created(
    artifact_id: str,
    artifact_type: str = "",
    metadata: dict[str, Any] | None = None,
    run_id: str = "",
    actor: str = "system",
) -> HookResult:
    """Hook called when an artifact is created.

    Validates provenance completeness and logs the creation event.

    Args:
        artifact_id: ID of the new artifact
        artifact_type: Type of artifact
        metadata: Full artifact metadata dict
        run_id: Pipeline run ID
        actor: Who created the artifact

    Returns:
        HookResult with any provenance warnings
    """
    from .governance_enforcer import PolicySeverity, check_provenance_completeness

    warnings_list = []
    if metadata:
        violations = check_provenance_completeness(metadata)
        non_blocking = [v for v in violations if v.severity != PolicySeverity.blocking]
        blocking = [v for v in violations if v.severity == PolicySeverity.blocking]
        warnings_list = [_violation_to_dict(v) for v in non_blocking]
        violations_list = [_violation_to_dict(v) for v in blocking]
    else:
        violations_list = []

    result = HookResult(
        allowed=len(violations_list) == 0,
        violations=violations_list,
        warnings=warnings_list,
    )

    # Audit log
    logger = _get_audit_logger()
    logger.log_artifact_created(
        artifact_id=artifact_id,
        artifact_type=artifact_type,
        run_id=run_id,
        actor=actor,
    )
    result.audit_events_logged += 1

    return result


def on_status_transition(
    artifact_id: str,
    current_status: str,
    new_status: str,
    run_id: str = "",
    actor: str = "system",
) -> HookResult:
    """Hook called when an artifact status transition is requested.

    Validates the transition follows canonical lifecycle rules (GOV-004).

    Args:
        artifact_id: ID of the artifact
        current_status: Current status
        new_status: Requested new status
        run_id: Pipeline run ID
        actor: Who requested the transition

    Returns:
        HookResult indicating whether the transition is allowed
    """
    from .governance_enforcer import PolicySeverity, check_status_transition

    violations = check_status_transition(current_status, new_status, artifact_id)

    blocking = [v for v in violations if v.severity == PolicySeverity.blocking]

    result = HookResult(
        allowed=len(blocking) == 0,
        violations=[_violation_to_dict(v) for v in blocking],
    )

    # Audit log
    logger = _get_audit_logger()
    if result.allowed and new_status == "locked":
        logger.log_artifact_locked(artifact_id=artifact_id, run_id=run_id, actor=actor)
    elif result.allowed and new_status == "active" and current_status == "locked":
        logger.log_artifact_unlocked(
            artifact_id=artifact_id, reason="status transition", run_id=run_id, actor=actor
        )
    result.audit_events_logged += 1

    return result


def on_concept_greenlit(
    concept_id: str,
    rationale: str = "",
    run_id: str = "",
    actor: str = "user",
) -> HookResult:
    """Hook called when a concept is greenlit.

    Logs the greenlight decision to the audit trail.

    Args:
        concept_id: ID of the greenlit concept
        rationale: Reason for selection
        run_id: Pipeline run ID
        actor: Who made the decision

    Returns:
        HookResult (always allowed — greenlight is a human decision)
    """
    logger = _get_audit_logger()
    logger.log_concept_greenlit(
        concept_id=concept_id,
        rationale=rationale,
        run_id=run_id,
        actor=actor,
    )
    return HookResult(allowed=True, audit_events_logged=1)


def on_pipeline_stage(
    stage: str,
    status: str,
    run_id: str = "",
    duration_ms: int = 0,
    details: dict[str, Any] | None = None,
) -> HookResult:
    """Hook called on pipeline stage transitions.

    Logs stage start/complete/fail events to the audit trail.

    Args:
        stage: Pipeline stage name (e.g., "normalize", "concept", "draft")
        status: Transition type ("started", "completed", "failed")
        run_id: Pipeline run ID
        duration_ms: Stage duration in milliseconds
        details: Additional stage details

    Returns:
        HookResult (always allowed — informational logging)
    """
    logger = _get_audit_logger()
    logger.log_pipeline_stage(
        stage=stage,
        status=status,
        run_id=run_id,
        duration_ms=duration_ms,
        details=details,
    )
    return HookResult(allowed=True, audit_events_logged=1)


def on_qa_evaluated(
    run_id: str = "",
    passed: bool = False,
    score: float = 0.0,
    issue_count: int = 0,
) -> HookResult:
    """Hook called when QA evaluation completes.

    Logs the QA result to the audit trail.

    Args:
        run_id: Pipeline run ID
        passed: Whether QA passed
        score: Overall QA score
        issue_count: Number of issues found

    Returns:
        HookResult (always allowed — informational logging)
    """
    from .audit_logger import AuditEvent, AuditEventType

    logger = _get_audit_logger()
    event = AuditEvent(
        event_type=AuditEventType.qa_evaluated,
        run_id=run_id,
        details={
            "passed": passed,
            "score": score,
            "issue_count": issue_count,
        },
        outcome="passed" if passed else "failed",
    )
    logger.log(event)
    return HookResult(allowed=True, audit_events_logged=1)
