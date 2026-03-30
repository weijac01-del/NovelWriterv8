"""Evidence promotion pipeline for the Source Intelligence and Retrieval layer.

Governs the lifecycle of evidence records from candidate status through human
review to promotion-ready / production-canonical status.  Enforces the gating
rules from ``docs/build-packet/extraction_supplement/06_GATING_AND_SAFE_USE_RULES.md``
and integrates with :class:`~novelwriter.source_registry.SourceRegistry` for
provenance enforcement.

Promotion tiers:

1. **candidate** — raw extraction output, not yet reviewed
2. **reviewed** — human has reviewed and approved or flagged
3. **promoted** — cleared for downstream pack population
4. **canonical** — promoted + integrated into production pack
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from novelwriter.source_registry import (
    GatingViolation,
    SourceRegistry,
)
from novelwriter.source_retrieval import EvidenceRecord

# ---------------------------------------------------------------------------
# Promotion tiers
# ---------------------------------------------------------------------------

PROMOTION_TIERS = ("candidate", "reviewed", "promoted", "canonical")

# Allowed tier transitions (current → target)
_ALLOWED_TIER_TRANSITIONS: set[tuple[str, str]] = {
    ("candidate", "reviewed"),
    ("reviewed", "promoted"),
    ("reviewed", "candidate"),  # rejection / re-review
    ("promoted", "canonical"),
    ("promoted", "reviewed"),  # demotion on later finding
    ("canonical", "promoted"),  # revocation
}

# ---------------------------------------------------------------------------
# Promotion criteria
# ---------------------------------------------------------------------------

# Minimum extraction confidence for auto-promotion eligibility
MIN_CONFIDENCE_FOR_PROMOTION = 0.6

# Downstream-use classes that BLOCK promotion (records stay candidate)
BLOCKED_USE_CLASSES = frozenset(
    {
        "quarantined",
        "do_not_use_for_generation",
    }
)

# Downstream-use classes that require human review before promotion
REVIEW_REQUIRED_USE_CLASSES = frozenset(
    {
        "abstraction_only",
        "qa_only",
    }
)

# Extraction-safe transformation types (from gating rules)
SAFE_TRANSFORMATIONS = frozenset(
    {
        "clustering",
        "tagging",
        "summarizing",
        "role_labeling",
        "edge_extraction",
        "register_labeling",
        "cadence_labeling",
        "abstract_pattern_extraction",
        "forbidden_form_extraction",
    }
)

# Forbidden transformations (DO NOT ALLOW)
FORBIDDEN_TRANSFORMATIONS = frozenset(
    {
        "quote_bank_generation",
        "memorized_line_harvesting",
        "signature_phrase_preservation",
        "author_like_templates",
        "direct_passage_retrieval_for_generation",
    }
)

# ---------------------------------------------------------------------------
# Promotion record
# ---------------------------------------------------------------------------


def _now_iso() -> str:
    return datetime.now(tz=UTC).isoformat()


class PromotionRecord:
    """Tracks the promotion lifecycle of a single evidence record."""

    __slots__ = (
        "record_id",
        "record_type",
        "source_id",
        "tier",
        "review_status",
        "review_notes",
        "promoted_at",
        "reviewed_at",
        "reviewer",
        "confidence",
        "downstream_use",
        "transformation_applied",
        "history",
    )

    def __init__(
        self,
        record: EvidenceRecord,
        *,
        tier: str = "candidate",
    ) -> None:
        self.record_id = record.record_id
        self.record_type = record.record_type
        self.source_id = record.source_id
        self.tier = tier
        self.review_status: str = "pending"
        self.review_notes: str = ""
        self.promoted_at: str | None = None
        self.reviewed_at: str | None = None
        self.reviewer: str | None = None
        self.confidence = record.extraction_confidence
        self.downstream_use = record.allowed_downstream_use
        self.transformation_applied: str | None = None
        self.history: list[dict[str, Any]] = [
            {"action": "created", "tier": tier, "timestamp": _now_iso()}
        ]

    def to_dict(self) -> dict[str, Any]:
        return {
            "record_id": self.record_id,
            "record_type": self.record_type,
            "source_id": self.source_id,
            "tier": self.tier,
            "review_status": self.review_status,
            "review_notes": self.review_notes,
            "promoted_at": self.promoted_at,
            "reviewed_at": self.reviewed_at,
            "reviewer": self.reviewer,
            "confidence": self.confidence,
            "downstream_use": self.downstream_use,
            "transformation_applied": self.transformation_applied,
            "history": self.history,
        }


# ---------------------------------------------------------------------------
# Promotion decision
# ---------------------------------------------------------------------------


class PromotionDecision:
    """Result of a promotion eligibility check."""

    __slots__ = ("eligible", "reason", "violations", "required_actions")

    def __init__(
        self,
        eligible: bool,
        reason: str,
        violations: list[GatingViolation] | None = None,
        required_actions: list[str] | None = None,
    ) -> None:
        self.eligible = eligible
        self.reason = reason
        self.violations = violations or []
        self.required_actions = required_actions or []

    def to_dict(self) -> dict[str, Any]:
        return {
            "eligible": self.eligible,
            "reason": self.reason,
            "violations": [v.to_dict() for v in self.violations],
            "required_actions": self.required_actions,
        }


# ---------------------------------------------------------------------------
# Promotion Pipeline
# ---------------------------------------------------------------------------


class PromotionPipeline:
    """Governs evidence promotion from candidate → canonical.

    Enforces gating rules, human review requirements, and downstream-use
    constraints at every tier transition.

    Typical usage::

        pipeline = PromotionPipeline(registry)
        pipeline.intake(store.all_records())

        # Check what needs review
        pending = pipeline.pending_review()

        # After human review
        pipeline.approve(record_id, reviewer="editor@example.com")

        # Promote approved records
        promoted = pipeline.promote_eligible()
    """

    def __init__(self, registry: SourceRegistry) -> None:
        self.registry = registry
        self._records: dict[str, PromotionRecord] = {}
        self._audit_log: list[dict[str, Any]] = []

    @property
    def record_count(self) -> int:
        return len(self._records)

    # --- intake ---

    def intake(self, records: list[EvidenceRecord]) -> int:
        """Register evidence records as promotion candidates.

        Returns the number of records accepted.
        """
        count = 0
        for rec in records:
            if rec.record_id in self._records:
                continue
            promo = PromotionRecord(rec)

            # Auto-block records from quarantined/blocked sources
            if rec.allowed_downstream_use in BLOCKED_USE_CLASSES:
                promo.tier = "candidate"
                promo.review_status = "blocked"
                promo.review_notes = f"Blocked: downstream_use={rec.allowed_downstream_use}"
            elif rec.requires_human_review:
                promo.review_status = "review_required"

            self._records[rec.record_id] = promo
            count += 1
        self._audit_log.append(
            {
                "action": "intake",
                "count": count,
                "timestamp": _now_iso(),
            }
        )
        return count

    # --- review ---

    def pending_review(self) -> list[PromotionRecord]:
        """Return all records pending human review."""
        return [
            r
            for r in self._records.values()
            if r.review_status in ("pending", "review_required") and r.tier == "candidate"
        ]

    def approve(
        self,
        record_id: str,
        *,
        reviewer: str = "system",
        notes: str = "",
        transformation: str | None = None,
    ) -> PromotionRecord:
        """Approve a record after human review.

        Optionally record the safe transformation applied.
        """
        rec = self._records.get(record_id)
        if rec is None:
            raise KeyError(f"Record {record_id!r} not found in pipeline")

        if transformation and transformation in FORBIDDEN_TRANSFORMATIONS:
            raise ValueError(f"Transformation {transformation!r} is forbidden by gating rules.")

        rec.review_status = "approved"
        rec.reviewed_at = _now_iso()
        rec.reviewer = reviewer
        rec.review_notes = notes
        if transformation:
            rec.transformation_applied = transformation
        rec.tier = "reviewed"
        rec.history.append(
            {
                "action": "approved",
                "tier": "reviewed",
                "reviewer": reviewer,
                "timestamp": _now_iso(),
            }
        )
        self._audit_log.append(
            {
                "action": "approve",
                "record_id": record_id,
                "reviewer": reviewer,
                "timestamp": _now_iso(),
            }
        )
        return rec

    def reject(
        self,
        record_id: str,
        *,
        reviewer: str = "system",
        reason: str = "",
    ) -> PromotionRecord:
        """Reject a record, keeping it at candidate tier."""
        rec = self._records.get(record_id)
        if rec is None:
            raise KeyError(f"Record {record_id!r} not found in pipeline")

        rec.review_status = "rejected"
        rec.reviewed_at = _now_iso()
        rec.reviewer = reviewer
        rec.review_notes = reason
        rec.history.append(
            {
                "action": "rejected",
                "tier": "candidate",
                "reviewer": reviewer,
                "reason": reason,
                "timestamp": _now_iso(),
            }
        )
        self._audit_log.append(
            {
                "action": "reject",
                "record_id": record_id,
                "reviewer": reviewer,
                "timestamp": _now_iso(),
            }
        )
        return rec

    # --- promotion ---

    def check_promotion_eligibility(self, record_id: str) -> PromotionDecision:
        """Check if a reviewed record is eligible for promotion."""
        rec = self._records.get(record_id)
        if rec is None:
            return PromotionDecision(False, f"Record {record_id!r} not found")

        if rec.tier != "reviewed":
            return PromotionDecision(
                False,
                f"Record must be at 'reviewed' tier, currently at '{rec.tier}'",
            )

        if rec.review_status != "approved":
            return PromotionDecision(
                False,
                f"Record must be approved, currently '{rec.review_status}'",
            )

        if rec.downstream_use in BLOCKED_USE_CLASSES:
            return PromotionDecision(
                False,
                f"Downstream use '{rec.downstream_use}' blocks promotion",
                violations=[
                    GatingViolation(
                        rec.record_id,
                        "blocked_downstream_use",
                        f"Cannot promote with downstream_use={rec.downstream_use!r}",
                    )
                ],
            )

        if rec.confidence < MIN_CONFIDENCE_FOR_PROMOTION:
            return PromotionDecision(
                False,
                f"Confidence {rec.confidence:.2f} below minimum " f"{MIN_CONFIDENCE_FOR_PROMOTION}",
                required_actions=["Increase confidence or obtain manual override"],
            )

        return PromotionDecision(True, "Eligible for promotion")

    def promote(self, record_id: str) -> PromotionRecord:
        """Promote a reviewed record to 'promoted' tier."""
        decision = self.check_promotion_eligibility(record_id)
        if not decision.eligible:
            raise ValueError(f"Cannot promote {record_id!r}: {decision.reason}")

        rec = self._records[record_id]
        rec.tier = "promoted"
        rec.promoted_at = _now_iso()
        rec.history.append(
            {
                "action": "promoted",
                "tier": "promoted",
                "timestamp": _now_iso(),
            }
        )
        self._audit_log.append(
            {
                "action": "promote",
                "record_id": record_id,
                "timestamp": _now_iso(),
            }
        )
        return rec

    def promote_eligible(self) -> list[PromotionRecord]:
        """Promote all reviewed records that pass eligibility checks."""
        promoted: list[PromotionRecord] = []
        for rec in list(self._records.values()):
            if rec.tier == "reviewed" and rec.review_status == "approved":
                decision = self.check_promotion_eligibility(rec.record_id)
                if decision.eligible:
                    self.promote(rec.record_id)
                    promoted.append(rec)
        return promoted

    def canonicalize(self, record_id: str) -> PromotionRecord:
        """Mark a promoted record as canonical (integrated into production pack)."""
        rec = self._records.get(record_id)
        if rec is None:
            raise KeyError(f"Record {record_id!r} not found")
        if rec.tier != "promoted":
            raise ValueError(f"Record must be at 'promoted' tier, currently at '{rec.tier}'")
        rec.tier = "canonical"
        rec.history.append(
            {
                "action": "canonicalized",
                "tier": "canonical",
                "timestamp": _now_iso(),
            }
        )
        self._audit_log.append(
            {
                "action": "canonicalize",
                "record_id": record_id,
                "timestamp": _now_iso(),
            }
        )
        return rec

    # --- query ---

    def by_tier(self, tier: str) -> list[PromotionRecord]:
        """Return all records at a given tier."""
        return [r for r in self._records.values() if r.tier == tier]

    def get(self, record_id: str) -> PromotionRecord | None:
        return self._records.get(record_id)

    def summary(self) -> dict[str, Any]:
        """Return a summary of the promotion pipeline state."""
        tier_counts: dict[str, int] = {}
        review_counts: dict[str, int] = {}
        for rec in self._records.values():
            tier_counts[rec.tier] = tier_counts.get(rec.tier, 0) + 1
            review_counts[rec.review_status] = review_counts.get(rec.review_status, 0) + 1
        return {
            "total_records": len(self._records),
            "tier_counts": tier_counts,
            "review_status_counts": review_counts,
            "audit_log_entries": len(self._audit_log),
        }

    @property
    def audit_log(self) -> list[dict[str, Any]]:
        return list(self._audit_log)

    # --- export ---

    def export_state(self) -> dict[str, Any]:
        """Export the full pipeline state for persistence."""
        return {
            "pipeline_id": "source-promotion-pipeline",
            "version": "v1.0",
            "exported_at": _now_iso(),
            "summary": self.summary(),
            "records": [r.to_dict() for r in self._records.values()],
            "audit_log": self._audit_log,
        }

    def save(self, path: Path) -> Path:
        """Persist the pipeline state to a JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.export_state(), indent=2, sort_keys=False),
            encoding="utf-8",
        )
        return path
