"""Structured audit logger — governance event logging for NovelWriter.

Provides a structured, append-only audit trail for:
- Artifact lifecycle events (create, lock, unlock, archive)
- Governance decisions (rights review, policy checks)
- Pipeline stage transitions
- Export operations
- Spec validation and lock events
- Greenlight decisions

All events are structured, timestamped, and machine-parseable.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path


class AuditEventType(str, Enum):
    """Types of audit events."""

    artifact_created = "artifact_created"
    artifact_updated = "artifact_updated"
    artifact_locked = "artifact_locked"
    artifact_unlocked = "artifact_unlocked"
    artifact_archived = "artifact_archived"
    artifact_status_change = "artifact_status_change"
    spec_validated = "spec_validated"
    spec_locked = "spec_locked"
    spec_unlocked = "spec_unlocked"
    concept_greenlit = "concept_greenlit"
    drafting_started = "drafting_started"
    drafting_completed = "drafting_completed"
    qa_evaluated = "qa_evaluated"
    revision_applied = "revision_applied"
    export_created = "export_created"
    governance_check_passed = "governance_check_passed"
    governance_check_failed = "governance_check_failed"
    rights_review = "rights_review"
    policy_violation = "policy_violation"
    pipeline_stage_started = "pipeline_stage_started"
    pipeline_stage_completed = "pipeline_stage_completed"
    pipeline_stage_failed = "pipeline_stage_failed"
    integrity_check = "integrity_check"
    setup_validation = "setup_validation"
    diagnostics_run = "diagnostics_run"


@dataclass
class AuditEvent:
    """A single structured audit event."""

    event_type: AuditEventType
    timestamp: str = ""
    actor: str = "system"
    artifact_id: str = ""
    run_id: str = ""
    details: dict = field(default_factory=dict)
    outcome: str = ""
    correlation_id: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict:
        return {
            "event_type": self.event_type.value,
            "timestamp": self.timestamp,
            "actor": self.actor,
            "artifact_id": self.artifact_id,
            "run_id": self.run_id,
            "details": self.details,
            "outcome": self.outcome,
            "correlation_id": self.correlation_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> AuditEvent:
        return cls(
            event_type=AuditEventType(data["event_type"]),
            timestamp=data.get("timestamp", ""),
            actor=data.get("actor", "system"),
            artifact_id=data.get("artifact_id", ""),
            run_id=data.get("run_id", ""),
            details=data.get("details", {}),
            outcome=data.get("outcome", ""),
            correlation_id=data.get("correlation_id", ""),
        )


class AuditLogger:
    """Append-only structured audit logger.

    Writes JSON-lines (one JSON object per line) to the audit log file.
    Thread-safe via file-level append operations.
    """

    def __init__(self, log_path: Path | None = None) -> None:
        if log_path is None:
            log_path = Path.cwd() / "workstreams" / "platform_reliability_governance" / "audit.jsonl"
        self._log_path = log_path
        self._ensure_log_dir()

    def _ensure_log_dir(self) -> None:
        self._log_path.parent.mkdir(parents=True, exist_ok=True)

    @property
    def log_path(self) -> Path:
        return self._log_path

    def log(self, event: AuditEvent) -> None:
        """Append an audit event to the log."""
        line = json.dumps(event.to_dict(), separators=(",", ":")) + "\n"
        with open(self._log_path, "a", encoding="utf-8") as f:
            f.write(line)

    def log_artifact_created(
        self,
        artifact_id: str,
        artifact_type: str = "",
        run_id: str = "",
        actor: str = "system",
    ) -> AuditEvent:
        """Log an artifact creation event."""
        event = AuditEvent(
            event_type=AuditEventType.artifact_created,
            actor=actor,
            artifact_id=artifact_id,
            run_id=run_id,
            details={"artifact_type": artifact_type},
            outcome="created",
        )
        self.log(event)
        return event

    def log_artifact_locked(
        self,
        artifact_id: str,
        run_id: str = "",
        actor: str = "system",
    ) -> AuditEvent:
        """Log an artifact lock event."""
        event = AuditEvent(
            event_type=AuditEventType.artifact_locked,
            actor=actor,
            artifact_id=artifact_id,
            run_id=run_id,
            outcome="locked",
        )
        self.log(event)
        return event

    def log_artifact_unlocked(
        self,
        artifact_id: str,
        reason: str = "",
        run_id: str = "",
        actor: str = "system",
    ) -> AuditEvent:
        """Log an artifact unlock event."""
        event = AuditEvent(
            event_type=AuditEventType.artifact_unlocked,
            actor=actor,
            artifact_id=artifact_id,
            run_id=run_id,
            details={"reason": reason},
            outcome="unlocked",
        )
        self.log(event)
        return event

    def log_spec_validated(
        self,
        spec_id: str,
        valid: bool,
        issues: list[str] | None = None,
        run_id: str = "",
    ) -> AuditEvent:
        """Log a spec validation event."""
        event = AuditEvent(
            event_type=AuditEventType.spec_validated,
            artifact_id=spec_id,
            run_id=run_id,
            details={
                "valid": valid,
                "issue_count": len(issues) if issues else 0,
                "issues": issues or [],
            },
            outcome="valid" if valid else "invalid",
        )
        self.log(event)
        return event

    def log_concept_greenlit(
        self,
        concept_id: str,
        rationale: str = "",
        run_id: str = "",
        actor: str = "user",
    ) -> AuditEvent:
        """Log a concept greenlight decision."""
        event = AuditEvent(
            event_type=AuditEventType.concept_greenlit,
            actor=actor,
            artifact_id=concept_id,
            run_id=run_id,
            details={"rationale": rationale},
            outcome="greenlit",
        )
        self.log(event)
        return event

    def log_governance_check(
        self,
        compliant: bool,
        blocking_count: int = 0,
        warning_count: int = 0,
        run_id: str = "",
        details: dict | None = None,
    ) -> AuditEvent:
        """Log a governance check result."""
        event_type = (
            AuditEventType.governance_check_passed
            if compliant
            else AuditEventType.governance_check_failed
        )
        event = AuditEvent(
            event_type=event_type,
            run_id=run_id,
            details={
                "compliant": compliant,
                "blocking_count": blocking_count,
                "warning_count": warning_count,
                **(details or {}),
            },
            outcome="compliant" if compliant else "non-compliant",
        )
        self.log(event)
        return event

    def log_export_created(
        self,
        export_id: str,
        format_type: str = "",
        artifact_count: int = 0,
        run_id: str = "",
    ) -> AuditEvent:
        """Log an export creation event."""
        event = AuditEvent(
            event_type=AuditEventType.export_created,
            artifact_id=export_id,
            run_id=run_id,
            details={
                "format": format_type,
                "artifact_count": artifact_count,
            },
            outcome="exported",
        )
        self.log(event)
        return event

    def log_pipeline_stage(
        self,
        stage: str,
        status: str,
        run_id: str = "",
        duration_ms: int = 0,
        details: dict | None = None,
    ) -> AuditEvent:
        """Log a pipeline stage transition."""
        type_map = {
            "started": AuditEventType.pipeline_stage_started,
            "completed": AuditEventType.pipeline_stage_completed,
            "failed": AuditEventType.pipeline_stage_failed,
        }
        event_type = type_map.get(status, AuditEventType.pipeline_stage_started)
        event = AuditEvent(
            event_type=event_type,
            run_id=run_id,
            details={
                "stage": stage,
                "duration_ms": duration_ms,
                **(details or {}),
            },
            outcome=status,
        )
        self.log(event)
        return event

    def log_integrity_check(
        self,
        scope: str,
        all_verified: bool,
        total_checked: int = 0,
        corrupted_count: int = 0,
    ) -> AuditEvent:
        """Log an integrity check result."""
        event = AuditEvent(
            event_type=AuditEventType.integrity_check,
            details={
                "scope": scope,
                "all_verified": all_verified,
                "total_checked": total_checked,
                "corrupted_count": corrupted_count,
            },
            outcome="verified" if all_verified else "issues_found",
        )
        self.log(event)
        return event

    def read_events(
        self,
        event_type: AuditEventType | None = None,
        artifact_id: str | None = None,
        run_id: str | None = None,
        limit: int = 0,
    ) -> list[AuditEvent]:
        """Read events from the audit log with optional filtering.

        Args:
            event_type: Filter by event type
            artifact_id: Filter by artifact ID
            run_id: Filter by run ID
            limit: Maximum number of events to return (0 = no limit)
        """
        if not self._log_path.exists():
            return []

        events: list[AuditEvent] = []
        with open(self._log_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    event = AuditEvent.from_dict(data)
                    if event_type and event.event_type != event_type:
                        continue
                    if artifact_id and event.artifact_id != artifact_id:
                        continue
                    if run_id and event.run_id != run_id:
                        continue
                    events.append(event)
                    if limit and len(events) >= limit:
                        break
                except (json.JSONDecodeError, ValueError, KeyError):
                    continue  # Skip malformed entries

        return events

    def get_artifact_history(self, artifact_id: str) -> list[AuditEvent]:
        """Get the complete audit history for an artifact."""
        return self.read_events(artifact_id=artifact_id)

    def get_run_timeline(self, run_id: str) -> list[AuditEvent]:
        """Get all events for a specific run, in order."""
        return self.read_events(run_id=run_id)

    def event_count(self) -> int:
        """Count total events in the log."""
        if not self._log_path.exists():
            return 0
        count = 0
        with open(self._log_path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    count += 1
        return count

    def clear(self) -> None:
        """Clear the audit log. USE WITH CAUTION — for testing only."""
        if self._log_path.exists():
            os.remove(self._log_path)
