"""FastAPI router exposing the governance engine via REST APIs."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from .dependency_graph import DependencyGraph
from .models import DependencyEdge, GovernancePolicy, create_edge_id
from .persistence import GovernanceLoadStatus, GovernancePersistenceAdapter
from .propagation_engine import (
    IllegalReconcileTransition,
    ImpactPropagationEngine,
)

# ---------------------------------------------------------------------------
# Request body models
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Request body models
# ---------------------------------------------------------------------------


class AddDependencyRequest(BaseModel):
    source_document_id: str
    source_document_type: str
    target_document_id: str
    target_document_type: str
    relation: str
    consequence_policy: str | None = None
    weight: int | None = None
    source_revision: str | None = None
    target_revision: str | None = None


class PropagateRequest(BaseModel):
    source_document_id: str
    source_document_type: str
    change_description: str
    revision: str


class ResolveRequest(BaseModel):
    resolution_outcome: str
    actor: str = "user"


class DismissRequest(BaseModel):
    actor: str = "user"


class ReopenRequest(BaseModel):
    reason: str


# ---------------------------------------------------------------------------
# Module-level governance state.
# Engines and graphs are backed by file-based persistence so that state
# survives process restarts.  Multi-project isolation is preserved because
# each project gets its own GovernancePersistenceAdapter and state file.
# ---------------------------------------------------------------------------

_engines: dict[str, ImpactPropagationEngine] = {}
_graphs: dict[str, DependencyGraph] = {}
_adapters: dict[str, GovernancePersistenceAdapter] = {}
_load_statuses: dict[str, GovernanceLoadStatus] = {}


def _get_or_create_engine(
    project_id: str,
    data_dir: Path | None = None,
) -> ImpactPropagationEngine:
    if project_id not in _graphs:
        _graphs[project_id] = DependencyGraph(project_id)
    if project_id not in _engines:
        engine = ImpactPropagationEngine(_graphs[project_id])
        adapter = GovernancePersistenceAdapter(project_id, data_dir=data_dir)
        # load_into now restores both graph edges and engine state.
        load_status = adapter.load_into(engine)
        _engines[project_id] = engine
        _adapters[project_id] = adapter
        _load_statuses[project_id] = load_status
    return _engines[project_id]


def _get_load_status(project_id: str) -> GovernanceLoadStatus:
    _get_or_create_engine(project_id)
    return _load_statuses.get(project_id, GovernanceLoadStatus(state="missing"))


def _save_engine(project_id: str) -> None:
    """Persist current engine state (graph + records) for *project_id* to disk."""
    engine = _engines.get(project_id)
    adapter = _adapters.get(project_id)
    if engine is not None and adapter is not None:
        adapter.save_from(engine)


def _get_or_create_graph(
    project_id: str,
    data_dir: Path | None = None,
) -> DependencyGraph:
    """Return the dependency graph for *project_id*, initialising engine+adapter if needed.

    Always delegates to ``_get_or_create_engine`` so that the persistence
    adapter is registered and graph edges are loaded from disk on first access.
    The engine is a side-effect that ensures the adapter is bound.
    """
    _get_or_create_engine(project_id, data_dir=data_dir)
    return _graphs[project_id]


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

governance_router = APIRouter(prefix="/api/governance", tags=["governance"])

# --- Dependency edges ------------------------------------------------------


@governance_router.post("/{project_id}/dependencies", status_code=201)
async def add_dependency(project_id: str, body: AddDependencyRequest):
    """Register a dependency edge."""
    graph = _get_or_create_graph(project_id)
    consequence = body.consequence_policy or GovernancePolicy.consequence_for(body.relation)
    weight_map = {"blocking": 10, "material": 7, "advisory": 3, "export_critical": 10}
    weight = body.weight if body.weight is not None else weight_map.get(consequence, 5)
    edge = DependencyEdge(
        edge_id=create_edge_id(),
        project_id=project_id,
        source_document_id=body.source_document_id,
        source_document_type=body.source_document_type,
        target_document_id=body.target_document_id,
        target_document_type=body.target_document_type,
        relation=body.relation,
        consequence_policy=consequence,
        weight=weight,
        source_revision=body.source_revision or "0",
        target_revision=body.target_revision or "0",
    )
    graph.add_edge(edge)
    _save_engine(project_id)
    return edge.model_dump()


@governance_router.get("/{project_id}/dependencies")
async def list_dependencies(project_id: str):
    """List all dependency edges for a project."""
    graph = _get_or_create_graph(project_id)
    return [e.model_dump() for e in graph.get_all_edges()]


@governance_router.get("/{project_id}/load-status")
async def get_governance_load_status(project_id: str):
    """Return persistence load status for governance state hydration."""
    return _get_load_status(project_id).model_dump()


@governance_router.get("/{project_id}/dependencies/{document_id}")
async def get_document_dependencies(
    project_id: str,
    document_id: str,
    direction: str = Query("both", pattern="^(upstream|downstream|both)$"),
):
    """Get dependencies for a specific document."""
    graph = _get_or_create_graph(project_id)
    edges: list[DependencyEdge] = []
    if direction in ("upstream", "both"):
        edges.extend(graph.get_edges_to(document_id))
    if direction in ("downstream", "both"):
        edges.extend(graph.get_edges_from(document_id))
    # Deduplicate by edge_id while preserving order
    seen: set[str] = set()
    unique: list[dict] = []
    for e in edges:
        if e.edge_id not in seen:
            seen.add(e.edge_id)
            unique.append(e.model_dump())
    return unique


@governance_router.delete("/{project_id}/dependencies/{edge_id}")
async def remove_dependency(project_id: str, edge_id: str):
    """Remove a dependency edge."""
    graph = _get_or_create_graph(project_id)
    removed = graph.remove_edge(edge_id)
    if not removed:
        raise HTTPException(status_code=404, detail=f"Edge {edge_id} not found")
    _save_engine(project_id)
    return {"detail": "deleted"}


# --- Impact propagation ----------------------------------------------------


@governance_router.post("/{project_id}/propagate")
async def propagate_change(project_id: str, body: PropagateRequest):
    """Trigger impact propagation for an upstream change."""
    engine = _get_or_create_engine(project_id)
    report = engine.propagate_change(
        source_document_id=body.source_document_id,
        source_document_type=body.source_document_type,
        change_description=body.change_description,
        revision=body.revision,
        project_id=project_id,
    )
    _save_engine(project_id)
    return report.model_dump()


@governance_router.get("/{project_id}/impact-reports")
async def list_impact_reports(project_id: str):
    """List impact reports for a project."""
    engine = _get_or_create_engine(project_id)
    reports = engine.get_impact_reports_by_project(project_id)
    return [r.model_dump() for r in reports]


@governance_router.get("/{project_id}/impact-reports/{report_id}")
async def get_impact_report(project_id: str, report_id: str):
    """Get a specific impact report."""
    engine = _get_or_create_engine(project_id)
    report = engine.get_impact_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail=f"Report {report_id} not found")
    return report.model_dump()


# --- Reconcile records -----------------------------------------------------


@governance_router.get("/{project_id}/reconcile")
async def list_reconcile_records(
    project_id: str,
    document_id: str | None = Query(None),
    status: str | None = Query(None),
):
    """List reconcile records for a project."""
    engine = _get_or_create_engine(project_id)
    if document_id:
        records = engine.get_reconcile_records_by_document(document_id)
    else:
        records = engine.get_reconcile_records_by_project(project_id)
    if status:
        records = [r for r in records if r.status == status]
    return [r.model_dump() for r in records]


@governance_router.get("/{project_id}/reconcile/{record_id}")
async def get_reconcile_record(project_id: str, record_id: str):
    """Get a specific reconcile record."""
    engine = _get_or_create_engine(project_id)
    record = engine.get_reconcile_record(record_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"Record {record_id} not found")
    return record.model_dump()


@governance_router.post("/{project_id}/reconcile/{record_id}/resolve")
async def resolve_reconcile(project_id: str, record_id: str, body: ResolveRequest):
    """Resolve a reconcile record.

    Returns 404 when the record does not exist.
    Returns 422 when the transition from the current state to 'resolved' is illegal.
    """
    engine = _get_or_create_engine(project_id)
    # Check existence first so we can return the correct 404/422 status.
    existing = engine.get_reconcile_record(record_id)
    if existing is None:
        raise HTTPException(status_code=404, detail=f"Record {record_id} not found")
    try:
        record = engine.resolve_reconcile(record_id, body.resolution_outcome, actor=body.actor)
    except IllegalReconcileTransition as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    _save_engine(project_id)
    return record.model_dump()


@governance_router.post("/{project_id}/reconcile/{record_id}/dismiss")
async def dismiss_reconcile(project_id: str, record_id: str, body: DismissRequest):
    """Dismiss a reconcile record.

    Returns 404 when the record does not exist.
    Returns 422 when the transition is illegal or the severity is blocking.
    """
    engine = _get_or_create_engine(project_id)
    existing = engine.get_reconcile_record(record_id)
    if existing is None:
        raise HTTPException(status_code=404, detail=f"Record {record_id} not found")
    try:
        record = engine.dismiss_reconcile(record_id, actor=body.actor)
    except IllegalReconcileTransition as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if record is None:
        raise HTTPException(
            status_code=422,
            detail=f"Record {record_id} cannot be dismissed: blocking severity",
        )
    _save_engine(project_id)
    return record.model_dump()


@governance_router.post("/{project_id}/reconcile/{record_id}/reopen")
async def reopen_reconcile(project_id: str, record_id: str, body: ReopenRequest):
    """Reopen a reconcile record.

    Returns 404 when the record does not exist.
    Returns 422 when the transition from the current state to 're_opened' is illegal
    (e.g. trying to reopen a record that is still in 'created' state).
    """
    engine = _get_or_create_engine(project_id)
    existing = engine.get_reconcile_record(record_id)
    if existing is None:
        raise HTTPException(status_code=404, detail=f"Record {record_id} not found")
    try:
        record = engine.reopen_reconcile(record_id, reason=body.reason)
    except IllegalReconcileTransition as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    _save_engine(project_id)
    return record.model_dump()


# --- Governance summary & consequences -------------------------------------


@governance_router.get("/{project_id}/summary")
async def get_governance_summary(
    project_id: str,
    document_id: str | None = Query(None),
):
    """Get governance summary for a project."""
    engine = _get_or_create_engine(project_id)
    summary = engine.compute_governance_summary(project_id, document_id=document_id)
    return summary.model_dump()


@governance_router.get("/{project_id}/consequences/{document_id}")
async def get_consequences(project_id: str, document_id: str):
    """Get consequences for a specific document."""
    engine = _get_or_create_engine(project_id)
    consequences = engine.compute_consequences(document_id, project_id)
    return [c.model_dump() for c in consequences]


# --- Readiness checks ------------------------------------------------------


@governance_router.get("/{project_id}/readiness/export")
async def check_export_readiness(project_id: str):
    """Check export readiness."""
    engine = _get_or_create_engine(project_id)
    ready, reasons = engine.check_export_readiness(project_id)
    return {"ready": ready, "blocking_reasons": reasons}


@governance_router.get("/{project_id}/readiness/draft/{document_id}")
async def check_draft_readiness(project_id: str, document_id: str):
    """Check draft readiness for a document."""
    engine = _get_or_create_engine(project_id)
    ready, reasons = engine.check_draft_readiness(document_id, project_id)
    return {"ready": ready, "blocking_reasons": reasons}


@governance_router.get("/{project_id}/readiness/lock/{document_id}")
async def check_lock_readiness(project_id: str, document_id: str):
    """Check lock readiness for a document."""
    engine = _get_or_create_engine(project_id)
    ready, reasons = engine.check_lock_readiness(document_id, project_id)
    return {"ready": ready, "blocking_reasons": reasons}


# --- Authoritative per-document governance state (D3) ----------------------


@governance_router.get("/{project_id}/document-state/{document_id}")
async def get_document_governance_state(project_id: str, document_id: str):
    """Return the authoritative governance state projection for a document.

    This is the canonical per-document state used by readiness checks and
    export gates.  Unlike the summary endpoint, this reflects exactly what
    is blocking *this specific document*.
    """
    engine = _get_or_create_engine(project_id)
    return engine.get_document_governance_state(document_id, project_id)


# --- Graph introspection ---------------------------------------------------


@governance_router.get("/{project_id}/graph")
async def get_graph(project_id: str):
    """Get the full dependency graph structure."""
    graph = _get_or_create_graph(project_id)
    return graph.to_dict()
