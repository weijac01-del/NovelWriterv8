"""Tests for pipeline_hooks module."""

from __future__ import annotations

import pytest

from workstreams.platform_reliability_governance.pipeline_hooks import (
    HookResult,
    on_artifact_created,
    on_concept_greenlit,
    on_pipeline_stage,
    on_qa_evaluated,
    on_status_transition,
    pre_draft_check,
    pre_export_check,
    pre_lock_check,
)


@pytest.fixture(autouse=True)
def clean_audit_log(tmp_path, monkeypatch):
    """Use a temp directory for audit logs so tests don't pollute each other."""
    from workstreams.platform_reliability_governance import audit_logger

    log_path = tmp_path / "test_audit.jsonl"
    monkeypatch.setattr(
        "workstreams.platform_reliability_governance.pipeline_hooks._get_audit_logger",
        lambda: audit_logger.AuditLogger(log_path=log_path),
    )
    return log_path


class TestPreLockCheck:
    def test_valid_spec_allowed(self):
        spec = {
            "characters": [{"name": "Alice"}],
            "story_architecture": {"chapters": [{}, {}, {}]},
            "target_word_count": 60000,
        }
        result = pre_lock_check(spec, spec_id="SPEC-001", run_id="RUN-001")
        assert result.allowed is True
        assert len(result.violations) == 0
        assert result.audit_events_logged >= 1

    def test_invalid_spec_blocked(self):
        spec = {"characters": []}
        result = pre_lock_check(spec, spec_id="SPEC-001")
        assert result.allowed is False
        assert len(result.violations) > 0

    def test_warnings_dont_block(self):
        spec = {
            "characters": [{"name": "Alice"}],
            "story_architecture": {"chapters": [{}, {}, {}]},
            "target_word_count": 5000,  # Below 10k - warning
        }
        result = pre_lock_check(spec)
        assert result.allowed is True
        assert len(result.warnings) > 0

    def test_logs_audit_events(self, clean_audit_log):
        spec = {
            "characters": [{"name": "Alice"}],
            "story_architecture": {"chapters": [{}, {}, {}]},
            "target_word_count": 60000,
        }
        result = pre_lock_check(spec, spec_id="SPEC-001", run_id="RUN-001")
        assert result.audit_events_logged >= 1
        # Verify audit log file was written
        assert clean_audit_log.exists()


class TestPreDraftCheck:
    def test_locked_spec_allowed(self):
        result = pre_draft_check("locked", spec_id="SPEC-001", run_id="RUN-001")
        assert result.allowed is True
        assert len(result.violations) == 0

    def test_unlocked_spec_blocked(self):
        result = pre_draft_check("draft", spec_id="SPEC-001")
        assert result.allowed is False
        assert any("GOV-001" in v["policy_id"] for v in result.violations)

    def test_restricted_rights_blocked(self):
        artifacts = [
            {
                "id": "SOURCE-001",
                "provenance": {"source": "imported", "rights": "do_not_use_for_generation"},
            }
        ]
        result = pre_draft_check("locked", input_artifacts=artifacts)
        assert result.allowed is False
        assert any("GOV-002" in v["policy_id"] for v in result.violations)

    def test_clean_artifacts_allowed(self):
        artifacts = [
            {
                "id": "SOURCE-001",
                "provenance": {"source": "generated", "rights": "owned"},
            }
        ]
        result = pre_draft_check("locked", input_artifacts=artifacts)
        assert result.allowed is True


class TestPreExportCheck:
    def test_traceable_export_allowed(self):
        manifest = {
            "export_id": "EXP-001",
            "artifacts_exported": [
                {"type": "novel_spec"},
                {"type": "draft_bundle"},
                {"type": "qa_report"},
            ],
        }
        result = pre_export_check(manifest, run_id="RUN-001")
        assert result.allowed is True

    def test_empty_export_warned(self):
        manifest = {"artifacts_exported": [{"type": "unknown"}]}
        result = pre_export_check(manifest)
        # Warnings don't block, so allowed should be True
        assert result.allowed is True
        assert len(result.warnings) > 0


class TestOnArtifactCreated:
    def test_with_good_metadata(self):
        metadata = {
            "id": "SPEC-001",
            "provenance": {"source": "generated", "rights": "owned"},
        }
        result = on_artifact_created(
            "SPEC-001", "novel_spec", metadata=metadata, run_id="RUN-001"
        )
        assert result.allowed is True
        assert result.audit_events_logged >= 1

    def test_without_metadata(self):
        result = on_artifact_created("SPEC-001", "novel_spec")
        assert result.allowed is True

    def test_missing_provenance_warns(self):
        metadata = {"id": "SPEC-001"}  # No provenance
        result = on_artifact_created("SPEC-001", "novel_spec", metadata=metadata)
        # Missing provenance is blocking in the enforcer
        assert result.allowed is False or len(result.warnings) > 0 or len(result.violations) > 0


class TestOnStatusTransition:
    def test_valid_transition(self):
        result = on_status_transition("SPEC-001", "draft", "active")
        assert result.allowed is True

    def test_invalid_transition(self):
        result = on_status_transition("SPEC-001", "draft", "locked")
        assert result.allowed is False

    def test_lock_transition(self):
        result = on_status_transition("SPEC-001", "active", "locked", run_id="RUN-001")
        assert result.allowed is True

    def test_unlock_transition(self):
        result = on_status_transition("SPEC-001", "locked", "active")
        assert result.allowed is True


class TestOnConceptGreenlit:
    def test_logs_greenlight(self):
        result = on_concept_greenlit(
            "CONCEPT-001",
            rationale="Best market fit",
            run_id="RUN-001",
            actor="user",
        )
        assert result.allowed is True
        assert result.audit_events_logged == 1


class TestOnPipelineStage:
    def test_started(self):
        result = on_pipeline_stage("normalize", "started", run_id="RUN-001")
        assert result.allowed is True
        assert result.audit_events_logged == 1

    def test_completed(self):
        result = on_pipeline_stage(
            "drafting", "completed", run_id="RUN-001", duration_ms=5000
        )
        assert result.allowed is True

    def test_failed(self):
        result = on_pipeline_stage(
            "qa", "failed", run_id="RUN-001",
            details={"error": "QA score below threshold"},
        )
        assert result.allowed is True


class TestOnQaEvaluated:
    def test_passed(self):
        result = on_qa_evaluated(
            run_id="RUN-001", passed=True, score=0.85, issue_count=2
        )
        assert result.allowed is True
        assert result.audit_events_logged == 1

    def test_failed(self):
        result = on_qa_evaluated(
            run_id="RUN-001", passed=False, score=0.3, issue_count=15
        )
        assert result.allowed is True


class TestHookResult:
    def test_to_dict(self):
        result = HookResult(
            allowed=True,
            violations=[{"policy_id": "GOV-001", "message": "test"}],
            audit_events_logged=2,
        )
        d = result.to_dict()
        assert d["allowed"] is True
        assert len(d["violations"]) == 1
        assert d["audit_events_logged"] == 2
