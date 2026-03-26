"""Tests for governance_enforcer module."""

from __future__ import annotations

import pytest

from workstreams.platform_reliability_governance.governance_enforcer import (
    GovernanceReport,
    PolicySeverity,
    PolicyViolation,
    check_export_traceability,
    check_lock_discipline,
    check_provenance_completeness,
    check_rights_enforcement,
    check_spec_lock_prerequisites,
    check_status_transition,
    check_tag_vocabulary,
    run_governance_check,
)


class TestCheckLockDiscipline:
    def test_locked_allows_drafting(self):
        violations = check_lock_discipline("locked", drafting_requested=True)
        assert len(violations) == 0

    def test_unlocked_blocks_drafting(self):
        violations = check_lock_discipline("unlocked", drafting_requested=True)
        assert len(violations) == 1
        assert violations[0].severity == PolicySeverity.blocking
        assert violations[0].policy_id == "GOV-001"

    def test_draft_status_blocks_drafting(self):
        violations = check_lock_discipline("draft", drafting_requested=True)
        assert len(violations) == 1

    def test_no_drafting_request_ok(self):
        violations = check_lock_discipline("draft", drafting_requested=False)
        assert len(violations) == 0


class TestCheckRightsEnforcement:
    def test_owned_allows_generation(self):
        meta = {
            "id": "SPEC-001",
            "provenance": {"source": "generated", "rights": "owned"},
        }
        violations = check_rights_enforcement(meta, "generation_input")
        assert len(violations) == 0

    def test_dnu_blocks_generation(self):
        meta = {
            "id": "SOURCE-001",
            "provenance": {"source": "imported", "rights": "do_not_use_for_generation"},
        }
        violations = check_rights_enforcement(meta, "generation_input")
        assert len(violations) == 1
        assert violations[0].severity == PolicySeverity.blocking
        assert violations[0].policy_id == "GOV-002"

    def test_dnu_allows_non_generation(self):
        meta = {
            "id": "SOURCE-001",
            "provenance": {"source": "imported", "rights": "do_not_use_for_generation"},
        }
        violations = check_rights_enforcement(meta, "review")
        assert len(violations) == 0


class TestCheckProvenanceCompleteness:
    def test_complete_provenance(self):
        meta = {
            "id": "SPEC-001",
            "provenance": {"source": "generated", "rights": "owned"},
        }
        violations = check_provenance_completeness(meta)
        assert len(violations) == 0

    def test_missing_provenance(self):
        meta = {"id": "SPEC-001"}
        violations = check_provenance_completeness(meta)
        assert any(v.severity == PolicySeverity.blocking for v in violations)

    def test_missing_source(self):
        meta = {
            "id": "SPEC-001",
            "provenance": {"rights": "owned"},
        }
        violations = check_provenance_completeness(meta)
        assert any(v.message and "source" in v.message for v in violations)

    def test_missing_rights(self):
        meta = {
            "id": "SPEC-001",
            "provenance": {"source": "generated"},
        }
        violations = check_provenance_completeness(meta)
        assert any(v.message and "rights" in v.message for v in violations)


class TestCheckStatusTransition:
    def test_valid_transitions(self):
        valid = [
            ("draft", "active"),
            ("active", "locked"),
            ("locked", "superseded"),
            ("locked", "active"),  # unlock
            ("active", "archived"),
            ("superseded", "archived"),
        ]
        for current, new in valid:
            violations = check_status_transition(current, new)
            assert len(violations) == 0, f"'{current}' → '{new}' should be valid"

    def test_invalid_transitions(self):
        invalid = [
            ("draft", "locked"),  # Must go through active
            ("archived", "active"),  # Terminal state
            ("locked", "draft"),  # Cannot go back to draft
        ]
        for current, new in invalid:
            violations = check_status_transition(current, new)
            assert len(violations) == 1, f"'{current}' → '{new}' should be invalid"
            assert violations[0].severity == PolicySeverity.blocking


class TestCheckSpecLockPrerequisites:
    def test_valid_spec(self):
        spec = {
            "characters": [{"name": "Alice"}],
            "story_architecture": {
                "chapters": [{"title": "Ch1"}, {"title": "Ch2"}, {"title": "Ch3"}]
            },
            "target_word_count": 60000,
        }
        violations = check_spec_lock_prerequisites(spec)
        blocking = [v for v in violations if v.severity == PolicySeverity.blocking]
        assert len(blocking) == 0

    def test_no_characters(self):
        spec = {
            "characters": [],
            "story_architecture": {"chapters": [{}, {}, {}]},
            "target_word_count": 60000,
        }
        violations = check_spec_lock_prerequisites(spec)
        blocking = [v for v in violations if v.severity == PolicySeverity.blocking]
        assert len(blocking) == 1

    def test_too_few_chapters(self):
        spec = {
            "characters": [{"name": "Alice"}],
            "story_architecture": {"chapters": [{}]},
            "target_word_count": 60000,
        }
        violations = check_spec_lock_prerequisites(spec)
        blocking = [v for v in violations if v.severity == PolicySeverity.blocking]
        assert len(blocking) == 1

    def test_low_word_count(self):
        spec = {
            "characters": [{"name": "Alice"}],
            "story_architecture": {"chapters": [{}, {}, {}]},
            "target_word_count": 5000,
        }
        violations = check_spec_lock_prerequisites(spec)
        warnings = [v for v in violations if v.severity == PolicySeverity.warning]
        assert len(warnings) == 1


class TestCheckTagVocabulary:
    def test_valid_tags(self):
        violations = check_tag_vocabulary(["genre:fantasy", "craft:pacing"])
        assert len(violations) == 0

    def test_unknown_prefix(self):
        violations = check_tag_vocabulary(["custom:something"])
        assert len(violations) == 1
        assert violations[0].severity == PolicySeverity.advisory

    def test_tags_without_colon(self):
        violations = check_tag_vocabulary(["fantasy", "pacing"])
        assert len(violations) == 0  # No colon, no prefix check


class TestCheckExportTraceability:
    def test_traceable_export(self):
        manifest = {
            "artifacts_exported": [
                {"type": "novel_spec"},
                {"type": "draft_bundle"},
                {"type": "qa_report"},
            ]
        }
        violations = check_export_traceability(manifest)
        assert len(violations) == 0

    def test_minimal_export_warns(self):
        manifest = {"artifacts_exported": [{"type": "unknown"}]}
        violations = check_export_traceability(manifest)
        warnings = [v for v in violations if v.severity == PolicySeverity.warning]
        assert len(warnings) >= 1


class TestGovernanceReport:
    def test_compliant_report(self):
        report = GovernanceReport(
            violations=[
                PolicyViolation("GOV-006", PolicySeverity.advisory, "tag hint"),
            ]
        )
        assert report.compliant

    def test_non_compliant_report(self):
        report = GovernanceReport(
            violations=[
                PolicyViolation("GOV-001", PolicySeverity.blocking, "no lock"),
            ]
        )
        assert not report.compliant

    def test_summary(self):
        report = GovernanceReport(
            violations=[
                PolicyViolation("GOV-001", PolicySeverity.blocking, "no lock", remediation="lock it"),
            ]
        )
        s = report.summary()
        assert "NON-COMPLIANT" in s
        assert "lock it" in s

    def test_to_dict(self):
        report = GovernanceReport(policies_checked=5, artifacts_checked=3)
        d = report.to_dict()
        assert d["compliant"] is True
        assert d["policies_checked"] == 5


class TestRunGovernanceCheck:
    def test_full_check_compliant(self):
        artifacts = [
            {
                "id": "SPEC-001",
                "provenance": {"source": "generated", "rights": "owned"},
                "tags": ["genre:fantasy"],
            }
        ]
        spec = {
            "characters": [{"name": "Alice"}],
            "story_architecture": {"chapters": [{}, {}, {}]},
            "target_word_count": 60000,
        }
        report = run_governance_check(
            artifacts=artifacts,
            spec=spec,
            spec_status="locked",
            drafting_requested=True,
        )
        assert report.compliant

    def test_drafting_without_lock(self):
        report = run_governance_check(
            spec_status="draft",
            drafting_requested=True,
        )
        assert not report.compliant

    def test_empty_check(self):
        report = run_governance_check()
        assert report.compliant
