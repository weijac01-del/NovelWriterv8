"""ImpactPropagationEngine — computes downstream effects when upstream documents change.

Implements the governed lifecycle impact propagation defined in the architecture
canon: when an upstream document changes, this engine traverses the dependency
graph to classify, record, and enforce downstream consequences.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from .dependency_graph import DependencyGraph
from .models import (
    DependencyEdge,
    GovernanceConsequence,
    GovernanceSummary,
    ImpactItem,
    ImpactReport,
    ReconcileRecord,
    create_consequence_id,
    create_record_id,
    create_report_id,
    severity_from_consequence,
)

# ---------------------------------------------------------------------------
# Internal constants
# ---------------------------------------------------------------------------

_SEVERITY_RANK: dict[str, int] = {
    "informational": 0,
    "warning": 1,
    "blocking": 2,
}

_CLASSIFICATION_FROM_SEVERITY: dict[str, str] = {
    "blocking": "blocked",
    "warning": "stale",
    "informational": "impacted",
}

_UNRESOLVED_STATUSES: frozenset[str] = frozenset(
    {"created", "visible", "pending", "in_progress", "re_opened"}
)

RECONCILE_ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "created": {"resolved", "dismissed"},
    "visible": {"resolved", "dismissed"},
    "pending": {"resolved", "dismissed"},
    "in_progress": {"resolved", "dismissed"},
    "resolved": {"re_opened"},
    "dismissed": {"re_opened"},
    "re_opened": {"resolved", "dismissed"},
}


class IllegalReconcileTransition(ValueError):
    """Raised when a reconcile state transition is not allowed."""


def _utcnow_iso() -> str:
    return datetime.now(UTC).isoformat()


def _reduce_severity(severity: str) -> str:
    """Reduce severity by one level for multi-hop impacts."""
    if severity == "blocking":
        return "warning"
    return "informational"


def _strongest_policy(edges: list[DependencyEdge]) -> str:
    """Return the consequence_policy with the highest severity rank."""
    best_policy = "advisory"
    best_rank = -1
    for edge in edges:
        sev = severity_from_consequence(edge.consequence_policy)
        rank = _SEVERITY_RANK.get(sev, 0)
        if rank > best_rank:
            best_rank = rank
            best_policy = edge.consequence_policy
    return best_policy


class ImpactPropagationEngine:
    """Computes downstream impact when upstream documents change.

    Given a dependency graph and an upstream change event, this engine:
    1. Traverses all downstream documents via the dependency graph
    2. Classifies impact state by dependency type and consequence policy
    3. Generates an ImpactReport with detailed ImpactItems
    4. Creates ReconcileRecord entries for items that need reconciliation
    5. Produces GovernanceConsequence entries for enforcement
    """

    def __init__(self, graph: DependencyGraph) -> None:
        self._graph = graph
        self._impact_reports: dict[str, ImpactReport] = {}  # by report_id
        self._reconcile_records: dict[str, ReconcileRecord] = {}  # by record_id
        self._consequences: dict[str, GovernanceConsequence] = {}  # by consequence_id
        # Internal bookkeeping: record_id → (severity, consequence_policy)
        self._record_meta: dict[str, tuple[str, str]] = {}
        self._document_governance_state: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------------
    # Core propagation
    # ------------------------------------------------------------------

    def propagate_change(
        self,
        source_document_id: str,
        source_document_type: str,
        change_description: str,
        revision: str,
        project_id: str,
    ) -> ImpactReport:
        """Compute impact for a single upstream change event.

        Traverses all downstream documents from *source_document_id*,
        classifies each by the strongest applicable consequence policy,
        creates ImpactItems (and ReconcileRecords where needed), and
        returns a fully populated ImpactReport.

        Multi-hop impacts (documents not directly connected to the source
        but reachable transitively) have their severity reduced by one
        level: blocking → warning, warning → informational.
        """
        all_downstream = self._graph.get_all_downstream(source_document_id)
        direct_downstream = set(self._graph.get_downstream(source_document_id))

        report = ImpactReport(
            report_id=create_report_id(),
            project_id=project_id,
            triggering_document_id=source_document_id,
            triggering_document_type=source_document_type,
            triggering_change_description=change_description,
            triggering_revision=revision,
        )

        items: list[ImpactItem] = []
        unresolved = 0
        impacted_set = set(all_downstream) | {source_document_id}

        for doc_id in all_downstream:
            doc_type = self._graph.get_node_type(doc_id) or "unknown"
            is_direct = doc_id in direct_downstream

            if is_direct:
                edges = self._graph.get_edges_between(source_document_id, doc_id)
            else:
                # Multi-hop: consider edges from upstream nodes in the impact set
                edges = [
                    e
                    for e in self._graph.get_edges_to(doc_id)
                    if e.source_document_id in impacted_set
                ]

            if not edges:
                continue

            policy = _strongest_policy(edges)
            severity = severity_from_consequence(policy)

            strongest_edge = max(
                edges,
                key=lambda e: _SEVERITY_RANK.get(
                    severity_from_consequence(e.consequence_policy), 0
                ),
            )
            relation = strongest_edge.relation

            # Special classification for conflict edges
            if relation == "conflicts_with":
                classification: str = "conflicting"
            else:
                classification = _CLASSIFICATION_FROM_SEVERITY.get(severity, "impacted")

            # Multi-hop: reduce severity by one level
            if not is_direct:
                severity = _reduce_severity(severity)
                if relation != "conflicts_with":
                    classification = _CLASSIFICATION_FROM_SEVERITY.get(severity, "impacted")

            reconcile_required = severity in ("blocking", "warning")

            explanation = (
                f"{'Direct' if is_direct else 'Transitive'} impact from "
                f"{source_document_id} ({change_description}): "
                f"{relation} \u2192 {policy}"
            )

            reconcile_record_id: str | None = None
            if reconcile_required:
                rec = ReconcileRecord(
                    record_id=create_record_id(),
                    project_id=project_id,
                    source_document_id=doc_id,
                    source_document_type=doc_type,
                    upstream_cause_id=source_document_id,
                    upstream_cause_type=source_document_type,
                    dependency_type=relation,
                    impact_report_id=report.report_id,
                    reason=explanation,
                    required_action=(
                        f"Review and reconcile {doc_type} '{doc_id}' after upstream change"
                    ),
                    recommended_action=(
                        f"Re-evaluate {doc_id} against updated {source_document_id}"
                    ),
                    status="created",
                )
                self._reconcile_records[rec.record_id] = rec
                self._record_meta[rec.record_id] = (severity, policy)
                reconcile_record_id = rec.record_id
                unresolved += 1

            item = ImpactItem(
                document_id=doc_id,
                document_type=doc_type,
                dependency_type=relation,
                impact_classification=classification,
                severity=severity,
                explanation=explanation,
                reconcile_required=reconcile_required,
                reconcile_record_id=reconcile_record_id,
            )
            items.append(item)
            self._document_governance_state[doc_id] = {
                "document_id": doc_id,
                "document_type": doc_type,
                "impact_classification": classification,
                "severity": severity,
                "status": "unresolved" if reconcile_required else "clear",
                "report_id": report.report_id,
                "record_id": reconcile_record_id,
                "updated_at": _utcnow_iso(),
            }

        report.affected_items = items
        report.unresolved_count = unresolved
        report.resolved_count = 0
        report.status = "open" if unresolved > 0 else "resolved"
        report.summary = (
            f"{len(items)} downstream document(s) affected by change to "
            f"{source_document_id}; {unresolved} requiring reconciliation"
        )

        self._impact_reports[report.report_id] = report
        return report

    # ------------------------------------------------------------------
    # Report queries
    # ------------------------------------------------------------------

    def get_impact_report(self, report_id: str) -> ImpactReport | None:
        """Retrieve a stored impact report by its ID."""
        return self._impact_reports.get(report_id)

    def get_impact_reports_by_project(self, project_id: str) -> list[ImpactReport]:
        """Return all impact reports for the given project."""
        return [r for r in self._impact_reports.values() if r.project_id == project_id]

    # ------------------------------------------------------------------
    # Reconcile queries
    # ------------------------------------------------------------------

    def get_reconcile_record(self, record_id: str) -> ReconcileRecord | None:
        """Retrieve a stored reconcile record by its ID."""
        return self._reconcile_records.get(record_id)

    def get_reconcile_records_by_project(self, project_id: str) -> list[ReconcileRecord]:
        """Return all reconcile records for the given project."""
        return [r for r in self._reconcile_records.values() if r.project_id == project_id]

    def get_reconcile_records_by_document(self, document_id: str) -> list[ReconcileRecord]:
        """Return all reconcile records targeting a specific document."""
        return [r for r in self._reconcile_records.values() if r.source_document_id == document_id]

    # ------------------------------------------------------------------
    # Reconcile lifecycle
    # ------------------------------------------------------------------

    def resolve_reconcile(
        self,
        record_id: str,
        resolution_outcome: str,
        actor: str = "system",
    ) -> ReconcileRecord | None:
        """Resolve a reconcile record and update the parent impact report.

        Transitions the record to ``"resolved"`` status, records the outcome
        and actor, and checks whether the parent ImpactReport can be marked
        as fully resolved.
        """
        rec = self._reconcile_records.get(record_id)
        if rec is None:
            return None
        self._validate_transition(rec.status, "resolved")

        rec.status = "resolved"
        rec.resolved_at = _utcnow_iso()
        rec.resolution_outcome = resolution_outcome
        rec.actor = actor

        self._update_report_status(rec.impact_report_id)
        self._refresh_document_governance_state(rec.source_document_id)
        return rec

    def dismiss_reconcile(
        self,
        record_id: str,
        actor: str = "system",
    ) -> ReconcileRecord | None:
        """Dismiss a reconcile record (advisory/informational impacts only).

        Returns ``None`` if the record is not found or the severity is too
        high for dismissal — blocking records cannot be dismissed.
        """
        rec = self._reconcile_records.get(record_id)
        if rec is None:
            return None

        severity, _policy = self._record_meta.get(rec.record_id, ("informational", "advisory"))
        if severity == "blocking":
            raise IllegalReconcileTransition(
                f"Cannot dismiss blocking reconcile record {record_id}"
            )
        self._validate_transition(rec.status, "dismissed")

        rec.status = "dismissed"
        rec.resolved_at = _utcnow_iso()
        rec.actor = actor

        self._update_report_status(rec.impact_report_id)
        self._refresh_document_governance_state(rec.source_document_id)
        return rec

    def reopen_reconcile(
        self,
        record_id: str,
        reason: str,
    ) -> ReconcileRecord | None:
        """Re-open a resolved or dismissed reconcile record.

        Used when upstream conditions change again after a prior reconcile.
        Clears the previous resolution and sets a new reason.
        """
        rec = self._reconcile_records.get(record_id)
        if rec is None:
            return None
        self._validate_transition(rec.status, "re_opened")

        rec.status = "re_opened"
        rec.resolved_at = None
        rec.resolution_outcome = None
        rec.reason = reason

        self._update_report_status(rec.impact_report_id)
        self._refresh_document_governance_state(rec.source_document_id)
        return rec

    def _validate_transition(self, from_status: str, to_status: str) -> None:
        allowed = RECONCILE_ALLOWED_TRANSITIONS.get(from_status, set())
        if to_status not in allowed:
            raise IllegalReconcileTransition(
                f"Illegal reconcile transition: {from_status} -> {to_status}"
            )

    # ------------------------------------------------------------------
    # Governance summary
    # ------------------------------------------------------------------

    def compute_governance_summary(
        self,
        project_id: str,
        document_id: str | None = None,
    ) -> GovernanceSummary:
        """Aggregate governance state for a project or specific document.

        Counts impact classifications (stale, impacted, conflicting) and
        severities (blocking, warning, informational), determines gate
        blockages (export, draft, lock), and generates actionable
        next-step descriptions.
        """
        reports = self.get_impact_reports_by_project(project_id)

        stale = impacted = conflicting = 0
        sev_blocking = sev_warning = sev_informational = 0
        open_reports = 0
        total_deps = len(self._graph.get_all_edges())

        for report in reports:
            if report.status != "resolved":
                open_reports += 1
            for item in report.affected_items:
                if document_id and item.document_id != document_id:
                    continue
                # Classification counts
                if item.impact_classification == "stale":
                    stale += 1
                elif item.impact_classification == "impacted":
                    impacted += 1
                elif item.impact_classification == "conflicting":
                    conflicting += 1
                # Severity counts (blocked classification → blocking severity)
                if item.severity == "blocking":
                    sev_blocking += 1
                elif item.severity == "warning":
                    sev_warning += 1
                elif item.severity == "informational":
                    sev_informational += 1

        # Unresolved reconcile records
        records = self._get_relevant_records(project_id, document_id)
        unresolved_reconcile = sum(1 for r in records if r.status in _UNRESOLVED_STATUSES)

        # Determine gate blockages from unresolved records
        export_blocked = False
        draft_blocked = False
        lock_blocked = False

        for rec in records:
            if rec.status not in _UNRESOLVED_STATUSES:
                continue
            severity, policy = self._record_meta.get(rec.record_id, ("informational", "advisory"))
            if severity == "blocking" or policy == "export_critical":
                export_blocked = True
            if severity == "blocking":
                draft_blocked = True
                lock_blocked = True

        # Actionable next steps
        next_actions: list[str] = []
        if stale > 0:
            next_actions.append(f"Reconcile {stale} stale document(s)")
        if sev_blocking > 0:
            next_actions.append(f"Resolve {sev_blocking} blocking impact(s) before export")
        if conflicting > 0:
            next_actions.append(f"Resolve {conflicting} conflicting document(s)")
        if unresolved_reconcile > 0:
            next_actions.append(f"{unresolved_reconcile} reconcile record(s) outstanding")

        return GovernanceSummary(
            project_id=project_id,
            document_id=document_id,
            total_dependencies=total_deps,
            stale_count=stale,
            impacted_count=impacted,
            conflicting_count=conflicting,
            blocking_count=sev_blocking,
            warning_count=sev_warning,
            informational_count=sev_informational,
            unresolved_reconcile_count=unresolved_reconcile,
            open_impact_reports=open_reports,
            export_blocked=export_blocked,
            draft_blocked=draft_blocked,
            lock_blocked=lock_blocked,
            next_actions=next_actions,
        )

    # ------------------------------------------------------------------
    # Consequence computation
    # ------------------------------------------------------------------

    def compute_consequences(
        self,
        document_id: str,
        project_id: str,
    ) -> list[GovernanceConsequence]:
        """Compute all governance consequences currently affecting a document.

        Translates each unresolved reconcile record targeting *document_id*
        into a GovernanceConsequence with appropriate blocking flags.
        Already-resolved or dismissed records are excluded.
        """
        records = [
            r
            for r in self._reconcile_records.values()
            if r.source_document_id == document_id
            and r.project_id == project_id
            and r.status in _UNRESOLVED_STATUSES
        ]

        consequences: list[GovernanceConsequence] = []
        for rec in records:
            severity, policy = self._record_meta.get(rec.record_id, ("informational", "advisory"))
            cons = self._build_consequence(document_id, rec, severity, policy)
            self._consequences[cons.consequence_id] = cons
            consequences.append(cons)

        return consequences

    # ------------------------------------------------------------------
    # Readiness checks
    # ------------------------------------------------------------------

    def check_export_readiness(
        self,
        project_id: str,
    ) -> tuple[bool, list[str]]:
        """Check whether the project is ready for export.

        Returns ``(is_ready, blocking_reasons)``.  Export is blocked when
        any unresolved reconcile record has blocking or export_critical
        consequence policy.
        """
        reasons: list[str] = []
        records = self.get_reconcile_records_by_project(project_id)
        for rec in records:
            if rec.status not in _UNRESOLVED_STATUSES:
                continue
            severity, policy = self._record_meta.get(rec.record_id, ("informational", "advisory"))
            if severity == "blocking" or policy == "export_critical":
                reasons.append(
                    f"Unresolved {policy} impact on "
                    f"'{rec.source_document_id}' "
                    f"(record {rec.record_id})"
                )
        return (len(reasons) == 0, reasons)

    def check_draft_readiness(
        self,
        document_id: str,
        project_id: str,
    ) -> tuple[bool, list[str]]:
        """Check whether a document is ready for drafting.

        Returns ``(is_ready, blocking_reasons)``.  Drafting is blocked when
        any blocking consequence affects this document.
        """
        reasons: list[str] = []
        consequences = self.compute_consequences(document_id, project_id)
        for cons in consequences:
            if cons.blocks_drafting:
                reasons.append(f"Blocked by {cons.consequence_type}: {cons.source_description}")
        return (len(reasons) == 0, reasons)

    def check_lock_readiness(
        self,
        document_id: str,
        project_id: str,
    ) -> tuple[bool, list[str]]:
        """Check whether a document is ready for locking.

        Returns ``(is_ready, blocking_reasons)``.  Locking is blocked when
        upstream documents have stale or impacted state with blocking
        consequences targeting this document.
        """
        reasons: list[str] = []
        consequences = self.compute_consequences(document_id, project_id)
        for cons in consequences:
            if cons.blocks_lock:
                reasons.append(f"Blocked by {cons.consequence_type}: {cons.source_description}")
        return (len(reasons) == 0, reasons)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _update_report_status(self, report_id: str) -> None:
        """Recalculate status and counts for an impact report."""
        report = self._impact_reports.get(report_id)
        if report is None:
            return

        unresolved = 0
        resolved = 0
        for item in report.affected_items:
            if not item.reconcile_record_id:
                continue
            rec = self._reconcile_records.get(item.reconcile_record_id)
            if rec and rec.status in _UNRESOLVED_STATUSES:
                unresolved += 1
                item.resolved = False
            else:
                resolved += 1
                item.resolved = True

        report.unresolved_count = unresolved
        report.resolved_count = resolved
        if unresolved == 0:
            report.status = "resolved"
        elif resolved > 0:
            report.status = "partially_resolved"
        else:
            report.status = "open"

    def _refresh_document_governance_state(self, document_id: str) -> None:
        records = [
            r for r in self._reconcile_records.values() if r.source_document_id == document_id
        ]
        unresolved = [r for r in records if r.status in _UNRESOLVED_STATUSES]
        latest = max(records, key=lambda r: r.created_at) if records else None
        if latest is None:
            return
        severity, _policy = self._record_meta.get(latest.record_id, ("informational", "advisory"))
        classification = _CLASSIFICATION_FROM_SEVERITY.get(severity, "impacted")
        self._document_governance_state[document_id] = {
            "document_id": document_id,
            "document_type": latest.source_document_type,
            "impact_classification": classification,
            "severity": severity,
            "status": "unresolved" if unresolved else "resolved",
            "report_id": latest.impact_report_id,
            "record_id": latest.record_id,
            "updated_at": _utcnow_iso(),
        }

    def get_document_governance_state(self, document_id: str) -> dict[str, Any]:
        """Return authoritative governance state projection for one document."""
        if document_id not in self._document_governance_state:
            return {
                "document_id": document_id,
                "status": "clear",
                "impact_classification": "none",
                "severity": "informational",
            }
        return self._document_governance_state[document_id]

    def export_state(self) -> dict[str, Any]:
        """Serialize engine state for durable persistence."""
        return {
            "impact_reports": [r.model_dump(mode="json") for r in self._impact_reports.values()],
            "reconcile_records": [r.model_dump(mode="json") for r in self._reconcile_records.values()],
            "consequences": [c.model_dump(mode="json") for c in self._consequences.values()],
            "record_meta": self._record_meta,
            "document_governance_state": self._document_governance_state,
        }

    def load_state(self, payload: dict[str, Any]) -> None:
        """Load serialized state into this engine."""
        self._impact_reports = {
            r["report_id"]: ImpactReport.model_validate(r)
            for r in payload.get("impact_reports", [])
        }
        self._reconcile_records = {
            r["record_id"]: ReconcileRecord.model_validate(r)
            for r in payload.get("reconcile_records", [])
        }
        self._consequences = {
            c["consequence_id"]: GovernanceConsequence.model_validate(c)
            for c in payload.get("consequences", [])
        }
        self._record_meta = {
            k: tuple(v) for k, v in payload.get("record_meta", {}).items()
        }
        self._document_governance_state = payload.get("document_governance_state", {})

    def _get_relevant_records(
        self,
        project_id: str,
        document_id: str | None,
    ) -> list[ReconcileRecord]:
        """Filter reconcile records by project and optionally by document."""
        records = self.get_reconcile_records_by_project(project_id)
        if document_id:
            records = [r for r in records if r.source_document_id == document_id]
        return records

    @staticmethod
    def _build_consequence(
        document_id: str,
        rec: ReconcileRecord,
        severity: str,
        policy: str,
    ) -> GovernanceConsequence:
        """Translate a reconcile record into a GovernanceConsequence."""
        source_desc = f"Impact from {rec.upstream_cause_id}: {rec.reason}"

        if severity == "blocking" and policy != "export_critical":
            return GovernanceConsequence(
                consequence_id=create_consequence_id(),
                document_id=document_id,
                consequence_type="hard_blocker",
                source_description=source_desc,
                blocks_drafting=True,
                blocks_export=True,
                blocks_lock=True,
                blocks_approval=True,
                requires_reconcile=True,
            )

        if policy == "export_critical":
            return GovernanceConsequence(
                consequence_id=create_consequence_id(),
                document_id=document_id,
                consequence_type="hard_blocker",
                source_description=source_desc,
                blocks_export=True,
                blocks_lock=True,
                requires_reconcile=True,
            )

        if severity == "warning":
            return GovernanceConsequence(
                consequence_id=create_consequence_id(),
                document_id=document_id,
                consequence_type="warning",
                source_description=source_desc,
                requires_reconcile=True,
                can_be_deferred=True,
            )

        # informational fallback
        return GovernanceConsequence(
            consequence_id=create_consequence_id(),
            document_id=document_id,
            consequence_type="informational",
            source_description=source_desc,
            requires_acknowledgment=True,
            can_be_deferred=True,
        )
