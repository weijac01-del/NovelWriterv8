"""Core governance data models for dependency tracking, impact analysis, and reconciliation.

These models support the governed lifecycle defined in the architecture canon:
research → concept → greenlight → Blueprint → readiness check → governing baseline →
plan → draft → continuity → Editorial Review → revision → export
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

# ---------------------------------------------------------------------------
# ID / timestamp helpers
# ---------------------------------------------------------------------------


def _utcnow_iso() -> str:
    return datetime.now(UTC).isoformat()


def create_edge_id() -> str:
    """Generate a prefixed UUID for a dependency edge."""
    return f"EDGE-{uuid4()}"


def create_report_id() -> str:
    """Generate a prefixed UUID for an impact report."""
    return f"RPT-{uuid4()}"


def create_record_id() -> str:
    """Generate a prefixed UUID for a reconcile record."""
    return f"REC-{uuid4()}"


def create_consequence_id() -> str:
    """Generate a prefixed UUID for a governance consequence."""
    return f"CONS-{uuid4()}"


# ---------------------------------------------------------------------------
# Policy helpers
# ---------------------------------------------------------------------------

_SEVERITY_MAP: dict[str, str] = {
    "advisory": "informational",
    "material": "warning",
    "blocking": "blocking",
    "export_critical": "blocking",
}


def severity_from_consequence(consequence_policy: str) -> str:
    """Map a consequence policy level to a severity classification.

    Returns ``"informational"`` for unknown policies.
    """
    return _SEVERITY_MAP.get(consequence_policy, "informational")


class GovernancePolicy:
    """Default mapping from dependency relation to consequence policy."""

    DEFAULT_CONSEQUENCE_MAP: dict[str, str] = {
        "governs": "blocking",
        "derives_from": "material",
        "depends_on": "material",
        "snapshots": "blocking",
        "supersedes": "material",
        "references": "advisory",
        "informs": "advisory",
        "conflicts_with": "export_critical",
    }

    @classmethod
    def consequence_for(cls, relation: str) -> str:
        """Return the default consequence policy for *relation*.

        Falls back to ``"advisory"`` for unrecognised relations.
        """
        return cls.DEFAULT_CONSEQUENCE_MAP.get(relation, "advisory")


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


class DependencyEdge(BaseModel):
    """A typed, queryable dependency edge between two project documents."""

    model_config = ConfigDict(extra="forbid")

    edge_id: str = Field(default_factory=create_edge_id)
    project_id: str
    source_document_id: str
    source_document_type: str
    target_document_id: str
    target_document_type: str
    relation: Literal[
        "governs",
        "derives_from",
        "references",
        "informs",
        "depends_on",
        "snapshots",
        "supersedes",
        "conflicts_with",
    ]
    consequence_policy: Literal[
        "advisory",
        "material",
        "blocking",
        "export_critical",
    ] = "advisory"
    weight: int = Field(default=5, ge=1, le=10, description="Governance weight / severity (1–10)")
    source_revision: str = "0"
    target_revision: str = "0"
    last_evaluated: str = Field(default_factory=_utcnow_iso)
    created_at: str = Field(default_factory=_utcnow_iso)


class ImpactItem(BaseModel):
    """A single downstream impact within an :class:`ImpactReport`."""

    model_config = ConfigDict(extra="forbid")

    document_id: str
    document_type: str
    dependency_type: str
    impact_classification: Literal["stale", "impacted", "conflicting", "blocked"]
    severity: Literal["blocking", "warning", "informational"]
    explanation: str
    reconcile_required: bool
    reconcile_record_id: str | None = None
    resolved: bool = False


class ImpactReport(BaseModel):
    """A durable, inspectable impact-analysis output."""

    model_config = ConfigDict(extra="forbid")

    report_id: str = Field(default_factory=create_report_id)
    project_id: str
    triggering_document_id: str
    triggering_document_type: str
    triggering_change_description: str
    triggering_revision: str
    timestamp: str = Field(default_factory=_utcnow_iso)
    affected_items: list[ImpactItem] = Field(default_factory=list)
    unresolved_count: int = 0
    resolved_count: int = 0
    status: Literal["open", "partially_resolved", "resolved"] = "open"
    summary: str = ""


class ReconcileRecord(BaseModel):
    """A durable reconcile lifecycle record."""

    model_config = ConfigDict(extra="forbid")

    record_id: str = Field(default_factory=create_record_id)
    project_id: str
    source_document_id: str
    source_document_type: str
    upstream_cause_id: str
    upstream_cause_type: str
    dependency_type: str
    impact_report_id: str
    reason: str
    required_action: str
    recommended_action: str = ""
    status: Literal[
        "created",
        "visible",
        "pending",
        "in_progress",
        "resolved",
        "dismissed",
        "re_opened",
    ] = "created"
    created_at: str = Field(default_factory=_utcnow_iso)
    resolved_at: str | None = None
    resolution_outcome: str | None = None
    actor: str = "system"


class GovernanceConsequence(BaseModel):
    """Classification of a governance consequence."""

    model_config = ConfigDict(extra="forbid")

    consequence_id: str = Field(default_factory=create_consequence_id)
    document_id: str
    consequence_type: Literal[
        "hard_blocker",
        "soft_blocker",
        "warning",
        "informational",
    ]
    source_description: str
    blocks_drafting: bool = False
    blocks_export: bool = False
    blocks_lock: bool = False
    blocks_approval: bool = False
    requires_acknowledgment: bool = False
    requires_reconcile: bool = False
    can_be_deferred: bool = False


class GovernanceSummary(BaseModel):
    """Aggregate governance state for a project or document."""

    model_config = ConfigDict(extra="forbid")

    project_id: str
    document_id: str | None = None
    total_dependencies: int = 0
    stale_count: int = 0
    impacted_count: int = 0
    conflicting_count: int = 0
    blocking_count: int = 0
    warning_count: int = 0
    informational_count: int = 0
    unresolved_reconcile_count: int = 0
    open_impact_reports: int = 0
    export_blocked: bool = False
    draft_blocked: bool = False
    lock_blocked: bool = False
    next_actions: list[str] = Field(default_factory=list)
    last_evaluated: str = Field(default_factory=_utcnow_iso)
