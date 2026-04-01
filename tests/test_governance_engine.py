"""Comprehensive tests for Phase 3 governance engine.

Covers: dependency graph, impact propagation, reconcile lifecycle,
blocking/warning enforcement, project isolation, edge cases,
and API integration.
"""

from __future__ import annotations

import pytest

from novelwriter.governance.dependency_graph import DependencyGraph
from novelwriter.governance.models import (
    DependencyEdge,
    GovernanceConsequence,
    GovernancePolicy,
    ImpactItem,
    ImpactReport,
    ReconcileRecord,
    create_consequence_id,
    create_edge_id,
    create_record_id,
    create_report_id,
    severity_from_consequence,
)
from novelwriter.governance.propagation_engine import ImpactPropagationEngine

# ---------------------------------------------------------------------------
# Helper factories
# ---------------------------------------------------------------------------


def _edge(
    source: str = "DOC-001",
    target: str = "DOC-002",
    relation: str = "governs",
    policy: str = "blocking",
    project: str = "PROJ-001",
    weight: int = 10,
) -> DependencyEdge:
    return DependencyEdge(
        edge_id=create_edge_id(),
        project_id=project,
        source_document_id=source,
        source_document_type="blueprint",
        target_document_id=target,
        target_document_type="chapter_draft",
        relation=relation,
        consequence_policy=policy,
        weight=weight,
        source_revision="v1.0",
        target_revision="v1.0",
    )


# ===================================================================
# 1. MODEL TESTS
# ===================================================================


class TestModels:
    """Verify data model construction and validation."""

    def test_dependency_edge_creation(self):
        edge = _edge()
        assert edge.source_document_id == "DOC-001"
        assert edge.target_document_id == "DOC-002"
        assert edge.relation == "governs"
        assert edge.consequence_policy == "blocking"
        assert edge.edge_id.startswith("EDGE-")

    def test_impact_report_creation(self):
        report = ImpactReport(
            report_id=create_report_id(),
            project_id="PROJ-001",
            triggering_document_id="DOC-001",
            triggering_document_type="blueprint",
            triggering_change_description="Updated character list",
            triggering_revision="v2.0",
            affected_items=[],
            summary="No downstream impact",
        )
        assert report.report_id.startswith("RPT-")
        assert report.status == "open"
        assert report.unresolved_count == 0
        assert report.resolved_count == 0

    def test_impact_item_creation(self):
        item = ImpactItem(
            document_id="DOC-002",
            document_type="chapter_draft",
            dependency_type="governs",
            impact_classification="blocked",
            severity="blocking",
            explanation="Blueprint changed, chapter draft is now blocked",
            reconcile_required=True,
        )
        assert item.reconcile_required is True
        assert item.resolved is False

    def test_reconcile_record_creation(self):
        rec = ReconcileRecord(
            record_id=create_record_id(),
            project_id="PROJ-001",
            source_document_id="DOC-002",
            source_document_type="chapter_draft",
            upstream_cause_id="DOC-001",
            upstream_cause_type="blueprint",
            dependency_type="governs",
            impact_report_id="RPT-001",
            reason="Blueprint character list changed",
            required_action="Review and update chapter draft",
            recommended_action="Regenerate draft from updated blueprint",
        )
        assert rec.status == "created"
        assert rec.resolved_at is None

    def test_governance_consequence_creation(self):
        cons = GovernanceConsequence(
            consequence_id=create_consequence_id(),
            document_id="DOC-002",
            consequence_type="hard_blocker",
            source_description="Blueprint change requires reconcile",
            blocks_drafting=True,
            blocks_export=True,
            blocks_lock=True,
            blocks_approval=True,
            requires_acknowledgment=True,
            requires_reconcile=True,
            can_be_deferred=False,
        )
        assert cons.consequence_type == "hard_blocker"
        assert cons.blocks_export is True

    def test_governance_policy_defaults(self):
        assert GovernancePolicy.DEFAULT_CONSEQUENCE_MAP["governs"] == "blocking"
        assert GovernancePolicy.DEFAULT_CONSEQUENCE_MAP["references"] == "advisory"
        assert GovernancePolicy.DEFAULT_CONSEQUENCE_MAP["derives_from"] == "material"
        assert GovernancePolicy.DEFAULT_CONSEQUENCE_MAP["conflicts_with"] == "export_critical"

    def test_severity_from_consequence(self):
        assert severity_from_consequence("advisory") == "informational"
        assert severity_from_consequence("material") == "warning"
        assert severity_from_consequence("blocking") == "blocking"
        assert severity_from_consequence("export_critical") == "blocking"

    def test_id_generators_unique(self):
        ids = {create_edge_id() for _ in range(100)}
        assert len(ids) == 100

    def test_id_generators_prefixes(self):
        assert create_edge_id().startswith("EDGE-")
        assert create_report_id().startswith("RPT-")
        assert create_record_id().startswith("REC-")
        assert create_consequence_id().startswith("CONS-")


# ===================================================================
# 2. DEPENDENCY GRAPH TESTS
# ===================================================================


class TestDependencyGraph:
    """Verify dependency graph construction, traversal, and querying."""

    def test_empty_graph(self):
        g = DependencyGraph("PROJ-001")
        assert g.get_all_nodes() == []
        assert g.get_all_edges() == []
        assert g.topological_order() == []

    def test_add_and_get_edge(self):
        g = DependencyGraph("PROJ-001")
        e = _edge()
        g.add_edge(e)
        assert g.get_edge(e.edge_id) == e
        assert g.has_node("DOC-001")
        assert g.has_node("DOC-002")

    def test_remove_edge(self):
        g = DependencyGraph("PROJ-001")
        e = _edge()
        g.add_edge(e)
        assert g.remove_edge(e.edge_id) is True
        assert g.get_edge(e.edge_id) is None
        assert g.remove_edge("nonexistent") is False

    def test_get_downstream_upstream(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B"))
        g.add_edge(_edge("A", "C"))
        g.add_edge(_edge("B", "D"))
        assert set(g.get_downstream("A")) == {"B", "C"}
        assert set(g.get_upstream("B")) == {"A"}
        assert g.get_upstream("A") == []

    def test_transitive_downstream(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B"))
        g.add_edge(_edge("B", "C"))
        g.add_edge(_edge("C", "D"))
        result = g.get_all_downstream("A")
        assert set(result) == {"B", "C", "D"}

    def test_transitive_upstream(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B"))
        g.add_edge(_edge("B", "C"))
        g.add_edge(_edge("C", "D"))
        result = g.get_all_upstream("D")
        assert set(result) == {"A", "B", "C"}

    def test_cycle_safe_traversal(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B"))
        g.add_edge(_edge("B", "C"))
        g.add_edge(_edge("C", "A"))  # cycle
        result = g.get_all_downstream("A")
        assert set(result) == {"B", "C"}

    def test_get_edges_from_to(self):
        g = DependencyGraph("PROJ-001")
        e1 = _edge("A", "B")
        e2 = _edge("A", "C")
        g.add_edge(e1)
        g.add_edge(e2)
        assert len(g.get_edges_from("A")) == 2
        assert len(g.get_edges_to("B")) == 1

    def test_get_edges_between(self):
        g = DependencyGraph("PROJ-001")
        e1 = _edge("A", "B", relation="governs")
        e2 = _edge("A", "B", relation="references")
        g.add_edge(e1)
        g.add_edge(e2)
        between = g.get_edges_between("A", "B")
        assert len(between) == 2

    def test_get_blocking_edges(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B", policy="blocking"))
        g.add_edge(_edge("C", "B", policy="advisory"))
        blocking = g.get_blocking_edges_to("B")
        assert len(blocking) == 1
        assert blocking[0].source_document_id == "A"

    def test_topological_order(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B"))
        g.add_edge(_edge("B", "C"))
        g.add_edge(_edge("A", "C"))
        order = g.topological_order()
        assert order.index("A") < order.index("B")
        assert order.index("B") < order.index("C")

    def test_build_from_edges(self):
        edges = [_edge("A", "B"), _edge("B", "C")]
        g = DependencyGraph.build_from_edges("PROJ-001", edges)
        assert len(g.get_all_nodes()) == 3
        assert len(g.get_all_edges()) == 2

    def test_build_project_graph(self):
        docs = [
            {
                "id": "DOC-B",
                "type": "chapter_draft",
                "dependencies": [
                    {
                        "document_id": "DOC-A",
                        "document_type": "blueprint",
                        "relation": "governs",
                        "impact_level": "blocking",
                    }
                ],
            },
            {
                "id": "DOC-C",
                "type": "chapter_outline",
                "dependencies": [
                    {
                        "document_id": "DOC-A",
                        "document_type": "blueprint",
                        "relation": "derives_from",
                        "impact_level": "material",
                    }
                ],
            },
        ]
        g = DependencyGraph.build_project_graph("PROJ-001", docs)
        assert g.has_node("DOC-A")
        assert g.has_node("DOC-B")
        assert g.has_node("DOC-C")
        assert set(g.get_downstream("DOC-A")) == {"DOC-B", "DOC-C"}

    def test_has_edge_between(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B"))
        assert g.has_edge_between("A", "B") is True
        assert g.has_edge_between("B", "A") is False

    def test_to_dict(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B"))
        d = g.to_dict()
        assert d["project_id"] == "PROJ-001"
        assert len(d["edges"]) == 1
        assert len(d["nodes"]) == 2

    def test_node_type_tracking(self):
        g = DependencyGraph("PROJ-001")
        e = _edge("A", "B")
        g.add_edge(e)
        assert g.get_node_type("A") == "blueprint"
        assert g.get_node_type("B") == "chapter_draft"
        assert g.get_node_type("X") is None


# ===================================================================
# 3. IMPACT PROPAGATION TESTS
# ===================================================================


class TestImpactPropagation:
    """Verify impact propagation engine behavior."""

    def _setup_simple(self) -> tuple[DependencyGraph, ImpactPropagationEngine]:
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("BLUEPRINT-001", "CHAPTER-001", relation="governs", policy="blocking"))
        g.add_edge(_edge("BLUEPRINT-001", "CHAPTER-002", relation="governs", policy="blocking"))
        g.add_edge(_edge("BLUEPRINT-001", "OUTLINE-001", relation="governs", policy="material"))
        engine = ImpactPropagationEngine(g)
        return g, engine

    def test_propagate_change_basic(self):
        _, engine = self._setup_simple()
        report = engine.propagate_change(
            source_document_id="BLUEPRINT-001",
            source_document_type="blueprint",
            change_description="Character list updated",
            revision="v2.0",
            project_id="PROJ-001",
        )
        assert report.project_id == "PROJ-001"
        assert report.triggering_document_id == "BLUEPRINT-001"
        assert len(report.affected_items) == 3
        assert report.status == "open"

    def test_impact_classification_blocking(self):
        _, engine = self._setup_simple()
        report = engine.propagate_change("BLUEPRINT-001", "blueprint", "change", "v2.0", "PROJ-001")
        chapter_items = [i for i in report.affected_items if i.document_id.startswith("CHAPTER")]
        for item in chapter_items:
            assert item.severity == "blocking"
            assert item.reconcile_required is True

    def test_impact_classification_material(self):
        _, engine = self._setup_simple()
        report = engine.propagate_change("BLUEPRINT-001", "blueprint", "change", "v2.0", "PROJ-001")
        outline_items = [i for i in report.affected_items if i.document_id == "OUTLINE-001"]
        assert len(outline_items) == 1
        assert outline_items[0].severity == "warning"

    def test_reconcile_records_created(self):
        _, engine = self._setup_simple()
        engine.propagate_change("BLUEPRINT-001", "blueprint", "change", "v2.0", "PROJ-001")
        records = engine.get_reconcile_records_by_project("PROJ-001")
        # blocking and material impacts create reconcile records
        assert len(records) >= 3

    def test_reconcile_records_by_document(self):
        _, engine = self._setup_simple()
        engine.propagate_change("BLUEPRINT-001", "blueprint", "change", "v2.0", "PROJ-001")
        records = engine.get_reconcile_records_by_document("CHAPTER-001")
        assert len(records) == 1
        assert records[0].upstream_cause_id == "BLUEPRINT-001"

    def test_get_impact_report(self):
        _, engine = self._setup_simple()
        report = engine.propagate_change("BLUEPRINT-001", "blueprint", "change", "v2.0", "PROJ-001")
        fetched = engine.get_impact_report(report.report_id)
        assert fetched is not None
        assert fetched.report_id == report.report_id

    def test_get_impact_reports_by_project(self):
        _, engine = self._setup_simple()
        engine.propagate_change("BLUEPRINT-001", "blueprint", "change1", "v2.0", "PROJ-001")
        reports = engine.get_impact_reports_by_project("PROJ-001")
        assert len(reports) == 1
        assert reports[0].project_id == "PROJ-001"

    def test_no_dependents_empty_report(self):
        """Edge case 1: upstream change with no dependents."""
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B"))
        engine = ImpactPropagationEngine(g)
        report = engine.propagate_change("B", "chapter_draft", "change", "v2.0", "PROJ-001")
        assert len(report.affected_items) == 0

    def test_many_dependents(self):
        """Edge case 2: upstream change with many dependents."""
        g = DependencyGraph("PROJ-001")
        for i in range(20):
            g.add_edge(_edge("SPEC-001", f"CH-{i:03d}", policy="blocking"))
        engine = ImpactPropagationEngine(g)
        report = engine.propagate_change("SPEC-001", "blueprint", "change", "v2.0", "PROJ-001")
        assert len(report.affected_items) == 20

    def test_multiple_upstream_causes(self):
        """Edge case 3: multiple upstream causes impacting one doc."""
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("SPEC-001", "CH-001", policy="blocking"))
        g.add_edge(_edge("OUTLINE-001", "CH-001", policy="material"))
        engine = ImpactPropagationEngine(g)
        engine.propagate_change("SPEC-001", "blueprint", "spec change", "v2.0", "PROJ-001")
        engine.propagate_change("OUTLINE-001", "outline", "outline change", "v2.0", "PROJ-001")
        records = engine.get_reconcile_records_by_document("CH-001")
        assert len(records) == 2
        causes = {r.upstream_cause_id for r in records}
        assert causes == {"SPEC-001", "OUTLINE-001"}

    def test_transitive_impact(self):
        """Transitive downstream impact through chain."""
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "B", policy="blocking"))
        g.add_edge(_edge("B", "C", policy="material"))
        engine = ImpactPropagationEngine(g)
        report = engine.propagate_change("A", "blueprint", "change", "v2.0", "PROJ-001")
        assert len(report.affected_items) == 2
        ids = {i.document_id for i in report.affected_items}
        assert ids == {"B", "C"}


# ===================================================================
# 4. RECONCILE LIFECYCLE TESTS
# ===================================================================


class TestReconcileLifecycle:
    """Verify reconcile record lifecycle management."""

    def _setup(self) -> ImpactPropagationEngine:
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("SPEC-001", "CH-001", policy="blocking"))
        g.add_edge(_edge("SPEC-001", "CH-002", policy="material"))
        engine = ImpactPropagationEngine(g)
        engine.propagate_change("SPEC-001", "blueprint", "change", "v2.0", "PROJ-001")
        return engine

    def test_resolve_reconcile(self):
        engine = self._setup()
        records = engine.get_reconcile_records_by_document("CH-001")
        assert len(records) == 1
        resolved = engine.resolve_reconcile(
            records[0].record_id, "Updated chapter to match new spec", "author"
        )
        assert resolved is not None
        assert resolved.status == "resolved"
        assert resolved.resolved_at is not None
        assert resolved.resolution_outcome == "Updated chapter to match new spec"
        assert resolved.actor == "author"

    def test_dismiss_reconcile(self):
        engine = self._setup()
        records = engine.get_reconcile_records_by_document("CH-002")
        assert len(records) == 1
        dismissed = engine.dismiss_reconcile(records[0].record_id, "editor")
        assert dismissed is not None
        assert dismissed.status == "dismissed"

    def test_reopen_reconcile(self):
        """Edge case 5: reconcile resolved, then invalidated."""
        engine = self._setup()
        records = engine.get_reconcile_records_by_document("CH-001")
        engine.resolve_reconcile(records[0].record_id, "Fixed", "author")
        reopened = engine.reopen_reconcile(records[0].record_id, "Upstream changed again")
        assert reopened is not None
        assert reopened.status == "re_opened"

    def test_repeated_upstream_changes(self):
        """Edge case 4: repeated upstream changes before reconcile resolved."""
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("SPEC-001", "CH-001", policy="blocking"))
        engine = ImpactPropagationEngine(g)
        engine.propagate_change("SPEC-001", "blueprint", "change 1", "v2.0", "PROJ-001")
        engine.propagate_change("SPEC-001", "blueprint", "change 2", "v3.0", "PROJ-001")
        records = engine.get_reconcile_records_by_document("CH-001")
        assert len(records) == 2  # two separate reconcile records

    def test_resolve_marks_report_resolved(self):
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("SPEC-001", "CH-001", policy="blocking"))
        engine = ImpactPropagationEngine(g)
        report = engine.propagate_change("SPEC-001", "blueprint", "change", "v2.0", "PROJ-001")
        records = engine.get_reconcile_records_by_project("PROJ-001")
        for rec in records:
            engine.resolve_reconcile(rec.record_id, "Fixed", "system")
        updated_report = engine.get_impact_report(report.report_id)
        assert updated_report is not None
        assert updated_report.status == "resolved"

    def test_get_reconcile_record_by_id(self):
        engine = self._setup()
        records = engine.get_reconcile_records_by_project("PROJ-001")
        assert len(records) >= 1
        fetched = engine.get_reconcile_record(records[0].record_id)
        assert fetched is not None
        assert fetched.record_id == records[0].record_id

    def test_nonexistent_record(self):
        engine = self._setup()
        assert engine.resolve_reconcile("NONEXISTENT", "fix", "user") is None
        assert engine.dismiss_reconcile("NONEXISTENT", "user") is None
        assert engine.reopen_reconcile("NONEXISTENT", "reason") is None

    def test_illegal_reopen_from_created_rejected(self):
        engine = self._setup()
        record = engine.get_reconcile_records_by_project("PROJ-001")[0]
        with pytest.raises(Exception):
            engine.reopen_reconcile(record.record_id, "invalid")


# ===================================================================
# 5. GOVERNANCE ENFORCEMENT TESTS
# ===================================================================


class TestGovernanceEnforcement:
    """Verify blocking/warning enforcement and readiness checks."""

    def _setup(self) -> ImpactPropagationEngine:
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("SPEC-001", "CH-001", policy="blocking"))
        g.add_edge(_edge("SPEC-001", "CH-002", policy="advisory"))
        g.add_edge(_edge("SPEC-001", "EXPORT-001", policy="export_critical"))
        engine = ImpactPropagationEngine(g)
        engine.propagate_change("SPEC-001", "blueprint", "change", "v2.0", "PROJ-001")
        return engine

    def test_export_readiness_blocked(self):
        engine = self._setup()
        ready, reasons = engine.check_export_readiness("PROJ-001")
        assert ready is False
        assert len(reasons) > 0

    def test_draft_readiness_blocked(self):
        engine = self._setup()
        ready, reasons = engine.check_draft_readiness("CH-001", "PROJ-001")
        assert ready is False
        assert len(reasons) > 0

    def test_draft_readiness_not_blocked_advisory(self):
        engine = self._setup()
        ready, reasons = engine.check_draft_readiness("CH-002", "PROJ-001")
        # Advisory impacts should not block drafting
        assert ready is True

    def test_export_unblocked_after_resolve(self):
        """Edge case 10: export readiness when unresolved reconcile items remain."""
        engine = self._setup()
        records = engine.get_reconcile_records_by_project("PROJ-001")
        for rec in records:
            engine.resolve_reconcile(rec.record_id, "Fixed", "user")
        ready, reasons = engine.check_export_readiness("PROJ-001")
        assert ready is True

    def test_governance_summary(self):
        engine = self._setup()
        summary = engine.compute_governance_summary("PROJ-001")
        assert summary.project_id == "PROJ-001"
        assert summary.blocking_count >= 1
        assert summary.unresolved_reconcile_count >= 1
        assert summary.export_blocked is True
        assert len(summary.next_actions) > 0

    def test_governance_summary_for_document(self):
        engine = self._setup()
        summary = engine.compute_governance_summary("PROJ-001", document_id="CH-001")
        assert summary.document_id == "CH-001"
        assert summary.blocking_count >= 1

    def test_compute_consequences(self):
        engine = self._setup()
        consequences = engine.compute_consequences("CH-001", "PROJ-001")
        assert len(consequences) >= 1
        assert any(c.blocks_drafting for c in consequences)

    def test_blocking_and_warning_on_same_doc(self):
        """Edge case 6: blocking and warning on same downstream doc."""
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("SPEC-001", "CH-001", policy="blocking"))
        g.add_edge(_edge("OUTLINE-001", "CH-001", policy="advisory"))
        engine = ImpactPropagationEngine(g)
        engine.propagate_change("SPEC-001", "blueprint", "spec change", "v2.0", "PROJ-001")
        engine.propagate_change("OUTLINE-001", "outline", "outline change", "v2.0", "PROJ-001")
        consequences = engine.compute_consequences("CH-001", "PROJ-001")
        types = {c.consequence_type for c in consequences}
        assert "hard_blocker" in types or len(consequences) >= 1
        ready, _ = engine.check_draft_readiness("CH-001", "PROJ-001")
        assert ready is False  # blocking takes precedence

    def test_lock_readiness(self):
        engine = self._setup()
        ready, reasons = engine.check_lock_readiness("CH-001", "PROJ-001")
        assert ready is False
        assert len(reasons) > 0


# ===================================================================
# 6. PROJECT ISOLATION TESTS
# ===================================================================


class TestProjectIsolation:
    """Edge case 7: cross-project isolation."""

    def test_separate_project_engines(self):
        g1 = DependencyGraph("PROJ-001")
        g1.add_edge(_edge("A", "B", project="PROJ-001"))
        e1 = ImpactPropagationEngine(g1)
        e1.propagate_change("A", "blueprint", "change", "v2.0", "PROJ-001")

        g2 = DependencyGraph("PROJ-002")
        g2.add_edge(_edge("X", "Y", project="PROJ-002"))
        e2 = ImpactPropagationEngine(g2)

        # PROJ-002 should have no impact from PROJ-001
        reports2 = e2.get_impact_reports_by_project("PROJ-002")
        assert len(reports2) == 0
        records2 = e2.get_reconcile_records_by_project("PROJ-002")
        assert len(records2) == 0

    def test_no_leakage_across_projects(self):
        g1 = DependencyGraph("PROJ-001")
        g1.add_edge(_edge("A", "B", project="PROJ-001"))
        e1 = ImpactPropagationEngine(g1)
        report = e1.propagate_change("A", "blueprint", "change", "v2.0", "PROJ-001")

        g2 = DependencyGraph("PROJ-002")
        e2 = ImpactPropagationEngine(g2)
        # Should not find PROJ-001 reports in PROJ-002 engine
        assert e2.get_impact_report(report.report_id) is None


# ===================================================================
# 7. EDGE CASE TESTS
# ===================================================================


class TestEdgeCases:
    """Required edge case handling from spec."""

    def test_deleted_dependent_document(self):
        """Edge case 8: deleted/missing dependent docs."""
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("A", "DELETED-DOC", policy="blocking"))
        engine = ImpactPropagationEngine(g)
        report = engine.propagate_change("A", "blueprint", "change", "v2.0", "PROJ-001")
        assert len(report.affected_items) == 1
        assert report.affected_items[0].document_id == "DELETED-DOC"

    def test_partial_project_state(self):
        """Edge case 9: partial project states during migration."""
        g = DependencyGraph("PROJ-001")
        # Only one edge in an incomplete graph
        g.add_edge(_edge("A", "B", policy="material"))
        engine = ImpactPropagationEngine(g)
        report = engine.propagate_change("A", "blueprint", "change", "v2.0", "PROJ-001")
        assert len(report.affected_items) == 1

    def test_chapter_breakage_after_blueprint_change(self):
        """Edge case 11: chapter-level downstream breakage after Blueprint changes."""
        g = DependencyGraph("PROJ-001")
        g.add_edge(_edge("BLUEPRINT-001", "OUTLINE-001", policy="blocking"))
        g.add_edge(_edge("OUTLINE-001", "CHAPTER-001", policy="material"))
        g.add_edge(_edge("OUTLINE-001", "CHAPTER-002", policy="material"))
        engine = ImpactPropagationEngine(g)
        report = engine.propagate_change(
            "BLUEPRINT-001", "blueprint", "Major restructure", "v2.0", "PROJ-001"
        )
        affected_ids = {i.document_id for i in report.affected_items}
        assert "OUTLINE-001" in affected_ids
        assert "CHAPTER-001" in affected_ids
        assert "CHAPTER-002" in affected_ids

    def test_governance_summary_empty_project(self):
        """Summary on project with no impacts."""
        g = DependencyGraph("PROJ-EMPTY")
        engine = ImpactPropagationEngine(g)
        summary = engine.compute_governance_summary("PROJ-EMPTY")
        assert summary.blocking_count == 0
        assert summary.unresolved_reconcile_count == 0
        assert summary.export_blocked is False


# ===================================================================
# 8. API INTEGRATION TESTS
# ===================================================================


class TestGovernanceAPI:
    """Test governance API router via FastAPI test client."""

    @pytest.fixture
    def client(self, tmp_path, monkeypatch):
        from fastapi import FastAPI
        from fastapi.testclient import TestClient

        from novelwriter.governance.api import _engines, _graphs, governance_router

        monkeypatch.setenv("NOVELWRITER_GOVERNANCE_DATA_DIR", str(tmp_path))
        # Clear module state
        _graphs.clear()
        _engines.clear()

        test_app = FastAPI()
        test_app.include_router(governance_router)
        return TestClient(test_app)

    def test_illegal_transition_returns_422(self, client):
        client.post(
            "/api/governance/PROJ-X/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        client.post(
            "/api/governance/PROJ-X/propagate",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "change_description": "Updated",
                "revision": "v2.0",
            },
        )
        record_id = client.get("/api/governance/PROJ-X/reconcile").json()[0]["record_id"]
        resp = client.post(
            f"/api/governance/PROJ-X/reconcile/{record_id}/reopen",
            json={"reason": "illegal"},
        )
        assert resp.status_code == 422

    def test_register_dependency(self, client):
        resp = client.post(
            "/api/governance/PROJ-001/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["source_document_id"] == "SPEC-001"
        assert data["target_document_id"] == "CH-001"

    def test_list_dependencies(self, client):
        client.post(
            "/api/governance/PROJ-001/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        resp = client.get("/api/governance/PROJ-001/dependencies")
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_propagate_and_get_report(self, client):
        # Setup dependency
        client.post(
            "/api/governance/PROJ-001/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        # Propagate change
        resp = client.post(
            "/api/governance/PROJ-001/propagate",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "change_description": "Character list updated",
                "revision": "v2.0",
            },
        )
        assert resp.status_code == 200
        report = resp.json()
        assert len(report["affected_items"]) == 1
        report_id = report["report_id"]

        # Get report by ID
        resp2 = client.get(f"/api/governance/PROJ-001/impact-reports/{report_id}")
        assert resp2.status_code == 200
        assert resp2.json()["report_id"] == report_id

    def test_reconcile_lifecycle_api(self, client):
        # Setup
        client.post(
            "/api/governance/PROJ-001/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        client.post(
            "/api/governance/PROJ-001/propagate",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "change_description": "Updated",
                "revision": "v2.0",
            },
        )

        # List reconcile records
        resp = client.get("/api/governance/PROJ-001/reconcile")
        assert resp.status_code == 200
        records = resp.json()
        assert len(records) >= 1
        record_id = records[0]["record_id"]

        # Resolve
        resp2 = client.post(
            f"/api/governance/PROJ-001/reconcile/{record_id}/resolve",
            json={
                "resolution_outcome": "Chapter updated to match spec",
            },
        )
        assert resp2.status_code == 200
        assert resp2.json()["status"] == "resolved"

    def test_governance_summary_api(self, client):
        client.post(
            "/api/governance/PROJ-001/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        client.post(
            "/api/governance/PROJ-001/propagate",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "change_description": "Updated",
                "revision": "v2.0",
            },
        )
        resp = client.get("/api/governance/PROJ-001/summary")
        assert resp.status_code == 200
        summary = resp.json()
        assert summary["project_id"] == "PROJ-001"
        assert summary["unresolved_reconcile_count"] >= 1

    def test_export_readiness_api(self, client):
        client.post(
            "/api/governance/PROJ-001/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        client.post(
            "/api/governance/PROJ-001/propagate",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "change_description": "Updated",
                "revision": "v2.0",
            },
        )
        resp = client.get("/api/governance/PROJ-001/readiness/export")
        assert resp.status_code == 200
        data = resp.json()
        assert data["ready"] is False
        assert len(data["blocking_reasons"]) > 0

    def test_graph_endpoint(self, client):
        client.post(
            "/api/governance/PROJ-001/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        resp = client.get("/api/governance/PROJ-001/graph")
        assert resp.status_code == 200
        graph = resp.json()
        assert graph["project_id"] == "PROJ-001"
        assert len(graph["nodes"]) == 2

    def test_persistence_survives_module_cache_reset(self, client):
        client.post(
            "/api/governance/PROJ-PERSIST/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        client.post(
            "/api/governance/PROJ-PERSIST/propagate",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "change_description": "change",
                "revision": "v2",
            },
        )
        from novelwriter.governance.api import _engines, _graphs

        _engines.clear()
        _graphs.clear()
        records = client.get("/api/governance/PROJ-PERSIST/reconcile").json()
        assert len(records) == 1

    def test_delete_dependency(self, client):
        resp = client.post(
            "/api/governance/PROJ-001/dependencies",
            json={
                "source_document_id": "SPEC-001",
                "source_document_type": "blueprint",
                "target_document_id": "CH-001",
                "target_document_type": "chapter_draft",
                "relation": "governs",
            },
        )
        edge_id = resp.json()["edge_id"]
        resp2 = client.delete(f"/api/governance/PROJ-001/dependencies/{edge_id}")
        assert resp2.status_code == 200

    def test_impact_report_not_found(self, client):
        resp = client.get("/api/governance/PROJ-001/impact-reports/NONEXISTENT")
        assert resp.status_code == 404

    def test_reconcile_not_found(self, client):
        resp = client.get("/api/governance/PROJ-001/reconcile/NONEXISTENT")
        assert resp.status_code == 404
