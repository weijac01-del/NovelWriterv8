"""Tests for the centralized mode policy layer.

Covers:
  - default mode correctness
  - supported vs deferred modes
  - mode policy lookup and fallback
  - transition evaluation (Hybrid ↔ Quick Draft, deferred targets)
  - drafting readiness checks per mode
  - lock/review posture per mode
  - mode-specific warnings
  - ModeMetadata model enhanced fields
  - cross-layer consistency with display labels and API types
"""

from __future__ import annotations

import pytest

from novelwriter.mode_policy import (
    ALL_MODES,
    DEFAULT_MODE,
    DEFERRED_MODES,
    HYBRID_POLICY,
    MODE_POLICY_REGISTRY,
    QUICK_DRAFT_POLICY,
    SUPPORTED_MODES,
    all_policies_with_availability,
    all_supported_policies,
    check_drafting_readiness,
    evaluate_mode_transition,
    get_lock_posture,
    get_mode_policy,
    get_mode_warnings,
    get_review_posture,
    is_mode_deferred,
    is_mode_supported,
    mode_policy_to_dict,
    require_supported_mode,
    resolve_effective_mode,
)
from novelwriter.models import ModeMetadata


# ---------------------------------------------------------------------------
# 1. Default mode correctness
# ---------------------------------------------------------------------------


class TestDefaultMode:
    def test_default_mode_is_hybrid(self):
        assert DEFAULT_MODE == "hybrid"

    def test_default_policy_is_hybrid(self):
        assert get_mode_policy(None).mode == "hybrid"
        assert get_mode_policy("").mode == "hybrid"
        assert get_mode_policy("nonsense").mode == "hybrid"

    def test_hybrid_is_default_flag(self):
        assert HYBRID_POLICY.is_default is True
        assert QUICK_DRAFT_POLICY.is_default is False

    def test_resolve_effective_mode_none_returns_default(self):
        assert resolve_effective_mode(None) == "hybrid"
        assert resolve_effective_mode("") == "hybrid"

    def test_resolve_effective_mode_deferred_returns_default(self):
        for mode in DEFERRED_MODES:
            assert resolve_effective_mode(mode) == "hybrid"

    def test_require_supported_mode_rejects_deferred(self):
        with pytest.raises(ValueError):
            require_supported_mode("heavy_outliner")

    def test_require_supported_mode_repair_fallback(self):
        assert require_supported_mode("heavy_outliner", allow_repair_fallback=True) == "hybrid"


# ---------------------------------------------------------------------------
# 2. Supported vs deferred modes
# ---------------------------------------------------------------------------


class TestModeSupport:
    def test_supported_modes(self):
        assert SUPPORTED_MODES == ("hybrid", "quick_draft")

    def test_deferred_modes(self):
        assert set(DEFERRED_MODES) == {"heavy_outliner", "discovery", "series"}

    def test_all_modes_covers_both(self):
        assert set(ALL_MODES) == set(SUPPORTED_MODES) | set(DEFERRED_MODES)

    def test_is_mode_supported(self):
        assert is_mode_supported("hybrid") is True
        assert is_mode_supported("quick_draft") is True
        assert is_mode_supported("heavy_outliner") is False
        assert is_mode_supported("discovery") is False
        assert is_mode_supported(None) is False

    def test_is_mode_deferred(self):
        assert is_mode_deferred("heavy_outliner") is True
        assert is_mode_deferred("hybrid") is False

    def test_deferred_policies_marked_unsupported(self):
        for mode in DEFERRED_MODES:
            policy = MODE_POLICY_REGISTRY[mode]
            assert policy.supported is False

    def test_supported_policies_marked_supported(self):
        for mode in SUPPORTED_MODES:
            policy = MODE_POLICY_REGISTRY[mode]
            assert policy.supported is True


# ---------------------------------------------------------------------------
# 3. Mode policy lookup
# ---------------------------------------------------------------------------


class TestModePolicyLookup:
    def test_get_mode_policy_hybrid(self):
        policy = get_mode_policy("hybrid")
        assert policy.mode == "hybrid"
        assert policy.label == "Hybrid"

    def test_get_mode_policy_quick_draft(self):
        policy = get_mode_policy("quick_draft")
        assert policy.mode == "quick_draft"
        assert policy.label == "Quick Draft"

    def test_get_mode_policy_fallback(self):
        policy = get_mode_policy("nonexistent_mode")
        assert policy.mode == "hybrid"

    def test_all_supported_policies_returns_only_supported(self):
        policies = all_supported_policies()
        assert len(policies) == 2
        modes = {p["mode"] for p in policies}
        assert modes == {"hybrid", "quick_draft"}

    def test_all_policies_with_availability(self):
        policies = all_policies_with_availability()
        assert len(policies) == 5
        available = [p for p in policies if p["available"]]
        deferred = [p for p in policies if not p["available"]]
        assert len(available) == 2
        assert len(deferred) == 3
        for d in deferred:
            assert d["deferred_reason"] is not None


# ---------------------------------------------------------------------------
# 4. Hybrid vs Quick Draft operational differences (≥3 material differences)
# ---------------------------------------------------------------------------


class TestModeOperationalDifferences:
    """At least 3 materially testable behavioral differences."""

    def test_lock_posture_differs(self):
        """Difference 1: Lock posture."""
        assert HYBRID_POLICY.stronger_lock_posture is False
        assert QUICK_DRAFT_POLICY.stronger_lock_posture is True
        assert HYBRID_POLICY.lock_before_draft_required is False
        assert QUICK_DRAFT_POLICY.lock_before_draft_required is True

    def test_stale_handling_differs(self):
        """Difference 2: Stale document handling."""
        assert HYBRID_POLICY.stale_handling == "warning"
        assert QUICK_DRAFT_POLICY.stale_handling == "blocking"

    def test_readiness_threshold_differs(self):
        """Difference 3: Readiness threshold."""
        assert HYBRID_POLICY.readiness_threshold == "standard"
        assert QUICK_DRAFT_POLICY.readiness_threshold == "strict"

    def test_review_tolerance_differs(self):
        """Difference 4: Review tolerance."""
        assert HYBRID_POLICY.review_tolerance == "standard"
        assert QUICK_DRAFT_POLICY.review_tolerance == "strict"

    def test_planning_rigor_differs(self):
        """Difference 5: Planning rigor."""
        assert HYBRID_POLICY.planning_rigor == "moderate"
        assert QUICK_DRAFT_POLICY.planning_rigor == "minimal"

    def test_unlock_warning_severity_differs(self):
        """Difference 6: Unlock warning severity."""
        assert HYBRID_POLICY.unlock_warning_severity == "warning"
        assert QUICK_DRAFT_POLICY.unlock_warning_severity == "critical"

    def test_document_stacks_differ(self):
        """Document stacks are meaningfully different."""
        assert len(HYBRID_POLICY.active_document_stack) > len(QUICK_DRAFT_POLICY.active_document_stack)
        assert len(HYBRID_POLICY.required_before_drafting) > len(QUICK_DRAFT_POLICY.required_before_drafting)
        assert QUICK_DRAFT_POLICY.hidden_document_types  # Quick Draft hides some docs
        assert not HYBRID_POLICY.hidden_document_types  # Hybrid hides none


# ---------------------------------------------------------------------------
# 5. Transition evaluation
# ---------------------------------------------------------------------------


class TestModeTransition:
    def test_hybrid_to_quick_draft_allowed(self):
        result = evaluate_mode_transition("hybrid", "quick_draft")
        assert result.allowed is True
        assert len(result.warnings) > 0

    def test_quick_draft_to_hybrid_allowed(self):
        result = evaluate_mode_transition("quick_draft", "hybrid")
        assert result.allowed is True
        assert len(result.warnings) > 0

    def test_same_mode_transition_noop(self):
        result = evaluate_mode_transition("hybrid", "hybrid")
        assert result.allowed is True
        assert len(result.warnings) == 0

    def test_transition_to_deferred_blocked(self):
        result = evaluate_mode_transition("hybrid", "heavy_outliner")
        assert result.allowed is False
        assert any("not yet available" in w for w in result.warnings)

    def test_transition_to_unknown_blocked(self):
        result = evaluate_mode_transition("hybrid", "nonexistent")
        assert result.allowed is False

    def test_transition_with_draft_work_warns(self):
        result = evaluate_mode_transition("hybrid", "quick_draft", has_draft_work=True)
        assert result.allowed is True
        assert result.reconcile_required is True
        assert any("draft" in w.lower() for w in result.warnings)

    def test_transition_with_locked_documents_warns(self):
        result = evaluate_mode_transition("hybrid", "quick_draft", has_locked_documents=True)
        assert result.allowed is True
        assert any("locked" in w.lower() for w in result.warnings)

    def test_transition_governance_impact_populated(self):
        result = evaluate_mode_transition("hybrid", "quick_draft")
        assert result.governance_impact != ""

    def test_transition_from_none_uses_default(self):
        result = evaluate_mode_transition(None, "quick_draft")
        assert result.allowed is True
        assert result.source_mode == "hybrid"


# ---------------------------------------------------------------------------
# 6. Drafting readiness
# ---------------------------------------------------------------------------


class TestDraftingReadiness:
    def test_hybrid_ready_with_all_docs_and_approval(self):
        ready, blockers = check_drafting_readiness(
            "hybrid",
            existing_documents=["premise", "market_positioning", "beat_sheet", "character_documents"],
            blueprint_locked=True,
            blueprint_approved=True,
        )
        assert ready is True
        assert len(blockers) == 0

    def test_quick_draft_requires_locked_blueprint(self):
        ready, blockers = check_drafting_readiness(
            "quick_draft",
            existing_documents=["premise", "market_positioning"],
            blueprint_locked=False,
            blueprint_approved=True,
        )
        assert ready is False
        assert any("locked Blueprint" in b for b in blockers)

    def test_hybrid_missing_docs_still_ready_standard(self):
        """In Hybrid (standard threshold), missing recommended docs don't block."""
        ready, blockers = check_drafting_readiness(
            "hybrid",
            existing_documents=["premise"],
            blueprint_locked=True,
            blueprint_approved=True,
        )
        # Some blockers exist but ready=True because threshold is standard
        assert len(blockers) > 0
        assert ready is True

    def test_quick_draft_strict_threshold(self):
        """Quick Draft strict threshold blocks on missing required docs."""
        ready, blockers = check_drafting_readiness(
            "quick_draft",
            existing_documents=[],
            blueprint_locked=True,
            blueprint_approved=True,
        )
        assert ready is False
        assert len(blockers) > 0


# ---------------------------------------------------------------------------
# 7. Lock and review posture
# ---------------------------------------------------------------------------


class TestPostures:
    def test_lock_posture_hybrid(self):
        posture = get_lock_posture("hybrid")
        assert posture["stronger_lock_posture"] is False
        assert posture["lock_before_draft_required"] is False

    def test_lock_posture_quick_draft(self):
        posture = get_lock_posture("quick_draft")
        assert posture["stronger_lock_posture"] is True
        assert posture["lock_before_draft_required"] is True

    def test_review_posture_hybrid(self):
        posture = get_review_posture("hybrid")
        assert posture["review_tolerance"] == "standard"

    def test_review_posture_quick_draft(self):
        posture = get_review_posture("quick_draft")
        assert posture["review_tolerance"] == "strict"


# ---------------------------------------------------------------------------
# 8. Mode-specific warnings
# ---------------------------------------------------------------------------


class TestModeWarnings:
    def test_stale_docs_blocking_in_quick_draft(self):
        warnings = get_mode_warnings("quick_draft", has_stale_documents=True)
        assert any(w["severity"] == "blocking" for w in warnings)

    def test_stale_docs_warning_in_hybrid(self):
        warnings = get_mode_warnings("hybrid", has_stale_documents=True)
        assert any(w["severity"] == "warning" for w in warnings)

    def test_unlocked_blueprint_blocks_quick_draft(self):
        warnings = get_mode_warnings("quick_draft", has_unlocked_blueprint=True)
        assert any(w["severity"] == "blocking" for w in warnings)

    def test_unlocked_blueprint_info_in_hybrid(self):
        warnings = get_mode_warnings("hybrid", has_unlocked_blueprint=True)
        assert any(w["severity"] == "info" for w in warnings)

    def test_no_warnings_when_clean(self):
        warnings = get_mode_warnings("hybrid")
        assert len(warnings) == 0


# ---------------------------------------------------------------------------
# 9. ModeMetadata model enhanced fields
# ---------------------------------------------------------------------------


class TestModeMetadataModel:
    def test_accepts_all_canonical_modes(self):
        for mode in ALL_MODES:
            m = ModeMetadata(workflow_mode=mode)
            assert m.workflow_mode == mode

    def test_enhanced_fields_present(self):
        m = ModeMetadata(
            workflow_mode="hybrid",
            active_document_stack=["premise"],
            hidden_document_types=[],
            required_before_drafting=["premise"],
            mode_set_at="2026-01-01T00:00:00Z",
            mode_origin="project_creation",
        )
        assert m.active_document_stack == ["premise"]
        assert m.mode_set_at == "2026-01-01T00:00:00Z"
        assert m.mode_origin == "project_creation"

    def test_enhanced_fields_default_to_empty(self):
        m = ModeMetadata(workflow_mode="hybrid")
        assert m.active_document_stack == []
        assert m.hidden_document_types == []
        assert m.required_before_drafting == []
        assert m.mode_set_at == ""
        assert m.mode_origin == ""


# ---------------------------------------------------------------------------
# 10. Serialisation
# ---------------------------------------------------------------------------


class TestSerialisation:
    def test_mode_policy_to_dict_round_trip(self):
        d = mode_policy_to_dict(HYBRID_POLICY)
        assert d["mode"] == "hybrid"
        assert d["is_default"] is True
        assert isinstance(d["active_document_stack"], list)
        assert "stronger_lock_posture" in d

    def test_all_policies_serialise(self):
        for mode, policy in MODE_POLICY_REGISTRY.items():
            d = mode_policy_to_dict(policy)
            assert d["mode"] == mode


# ---------------------------------------------------------------------------
# 11. Registry completeness
# ---------------------------------------------------------------------------


class TestRegistryCompleteness:
    def test_all_modes_in_registry(self):
        for mode in ALL_MODES:
            assert mode in MODE_POLICY_REGISTRY

    def test_exactly_one_default(self):
        defaults = [p for p in MODE_POLICY_REGISTRY.values() if p.is_default]
        assert len(defaults) == 1
        assert defaults[0].mode == DEFAULT_MODE
