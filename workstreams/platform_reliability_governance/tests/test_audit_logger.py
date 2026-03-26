"""Tests for audit_logger module."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from workstreams.platform_reliability_governance.audit_logger import (
    AuditEvent,
    AuditEventType,
    AuditLogger,
)


@pytest.fixture
def audit_logger(tmp_path):
    """Create a fresh audit logger for each test."""
    log_path = tmp_path / "audit.jsonl"
    return AuditLogger(log_path=log_path)


class TestAuditEvent:
    def test_event_creation(self):
        event = AuditEvent(
            event_type=AuditEventType.artifact_created,
            artifact_id="SPEC-001",
        )
        assert event.timestamp  # Auto-populated
        assert event.actor == "system"

    def test_to_dict(self):
        event = AuditEvent(
            event_type=AuditEventType.spec_locked,
            artifact_id="SPEC-001",
            run_id="RUN-001",
            outcome="locked",
        )
        d = event.to_dict()
        assert d["event_type"] == "spec_locked"
        assert d["artifact_id"] == "SPEC-001"
        assert d["run_id"] == "RUN-001"

    def test_from_dict(self):
        data = {
            "event_type": "concept_greenlit",
            "timestamp": "2025-01-01T00:00:00Z",
            "actor": "user",
            "artifact_id": "CONCEPT-001",
            "run_id": "RUN-001",
            "details": {"rationale": "Best concept"},
            "outcome": "greenlit",
            "correlation_id": "",
        }
        event = AuditEvent.from_dict(data)
        assert event.event_type == AuditEventType.concept_greenlit
        assert event.artifact_id == "CONCEPT-001"
        assert event.details["rationale"] == "Best concept"


class TestAuditLogger:
    def test_log_and_read(self, audit_logger):
        event = AuditEvent(
            event_type=AuditEventType.artifact_created,
            artifact_id="SPEC-001",
        )
        audit_logger.log(event)

        events = audit_logger.read_events()
        assert len(events) == 1
        assert events[0].event_type == AuditEventType.artifact_created

    def test_log_multiple(self, audit_logger):
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="A"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_locked, artifact_id="A"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.export_created, artifact_id="B"))

        events = audit_logger.read_events()
        assert len(events) == 3

    def test_filter_by_type(self, audit_logger):
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="A"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_locked, artifact_id="A"))

        events = audit_logger.read_events(event_type=AuditEventType.artifact_locked)
        assert len(events) == 1

    def test_filter_by_artifact(self, audit_logger):
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="A"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="B"))

        events = audit_logger.read_events(artifact_id="A")
        assert len(events) == 1

    def test_filter_by_run(self, audit_logger):
        audit_logger.log(AuditEvent(event_type=AuditEventType.pipeline_stage_started, run_id="R1"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.pipeline_stage_started, run_id="R2"))

        events = audit_logger.read_events(run_id="R1")
        assert len(events) == 1

    def test_limit(self, audit_logger):
        for i in range(10):
            audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id=f"A{i}"))

        events = audit_logger.read_events(limit=3)
        assert len(events) == 3

    def test_event_count(self, audit_logger):
        assert audit_logger.event_count() == 0
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="A"))
        assert audit_logger.event_count() == 1

    def test_clear(self, audit_logger):
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="A"))
        audit_logger.clear()
        assert audit_logger.event_count() == 0

    def test_get_artifact_history(self, audit_logger):
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="SPEC-001"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.spec_validated, artifact_id="SPEC-001"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_locked, artifact_id="SPEC-001"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="OTHER"))

        history = audit_logger.get_artifact_history("SPEC-001")
        assert len(history) == 3

    def test_get_run_timeline(self, audit_logger):
        audit_logger.log(AuditEvent(event_type=AuditEventType.pipeline_stage_started, run_id="RUN-001", details={"stage": "normalize"}))
        audit_logger.log(AuditEvent(event_type=AuditEventType.pipeline_stage_completed, run_id="RUN-001", details={"stage": "normalize"}))
        audit_logger.log(AuditEvent(event_type=AuditEventType.pipeline_stage_started, run_id="RUN-002"))

        timeline = audit_logger.get_run_timeline("RUN-001")
        assert len(timeline) == 2


class TestAuditLoggerConvenience:
    def test_log_artifact_created(self, audit_logger):
        event = audit_logger.log_artifact_created("SPEC-001", "novel_spec", "RUN-001")
        assert event.event_type == AuditEventType.artifact_created
        assert event.artifact_id == "SPEC-001"
        events = audit_logger.read_events()
        assert len(events) == 1

    def test_log_artifact_locked(self, audit_logger):
        event = audit_logger.log_artifact_locked("SPEC-001")
        assert event.outcome == "locked"

    def test_log_artifact_unlocked(self, audit_logger):
        event = audit_logger.log_artifact_unlocked("SPEC-001", reason="editorial revision")
        assert event.outcome == "unlocked"
        assert event.details["reason"] == "editorial revision"

    def test_log_spec_validated(self, audit_logger):
        event = audit_logger.log_spec_validated("SPEC-001", valid=True, issues=[])
        assert event.outcome == "valid"

    def test_log_spec_validated_invalid(self, audit_logger):
        event = audit_logger.log_spec_validated(
            "SPEC-001", valid=False, issues=["missing characters"]
        )
        assert event.outcome == "invalid"
        assert event.details["issue_count"] == 1

    def test_log_concept_greenlit(self, audit_logger):
        event = audit_logger.log_concept_greenlit(
            "CONCEPT-001", rationale="Best market fit", actor="user"
        )
        assert event.actor == "user"
        assert event.details["rationale"] == "Best market fit"

    def test_log_governance_check_passed(self, audit_logger):
        event = audit_logger.log_governance_check(compliant=True)
        assert event.event_type == AuditEventType.governance_check_passed

    def test_log_governance_check_failed(self, audit_logger):
        event = audit_logger.log_governance_check(
            compliant=False, blocking_count=2
        )
        assert event.event_type == AuditEventType.governance_check_failed

    def test_log_export_created(self, audit_logger):
        event = audit_logger.log_export_created(
            "EXP-001", format_type="epub", artifact_count=5
        )
        assert event.details["format"] == "epub"

    def test_log_pipeline_stage(self, audit_logger):
        event = audit_logger.log_pipeline_stage(
            "normalize", "completed", run_id="RUN-001", duration_ms=150
        )
        assert event.event_type == AuditEventType.pipeline_stage_completed

    def test_log_integrity_check(self, audit_logger):
        event = audit_logger.log_integrity_check(
            "export_dir", all_verified=True, total_checked=10
        )
        assert event.outcome == "verified"


class TestAuditLogPersistence:
    def test_jsonl_format(self, audit_logger):
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="A"))
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_locked, artifact_id="A"))

        # Read raw file and verify JSONL format
        content = audit_logger.log_path.read_text()
        lines = content.strip().split("\n")
        assert len(lines) == 2
        for line in lines:
            data = json.loads(line)
            assert "event_type" in data
            assert "timestamp" in data

    def test_malformed_lines_skipped(self, audit_logger):
        # Write a valid event
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_created, artifact_id="A"))
        # Append a malformed line
        with open(audit_logger.log_path, "a") as f:
            f.write("this is not json\n")
        # Write another valid event
        audit_logger.log(AuditEvent(event_type=AuditEventType.artifact_locked, artifact_id="A"))

        events = audit_logger.read_events()
        assert len(events) == 2  # Malformed line skipped

    def test_empty_log_returns_empty(self, audit_logger):
        events = audit_logger.read_events()
        assert events == []
