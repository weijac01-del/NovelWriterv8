"""FastAPI router for child-document CRUD, migration, and governance integration.

Provides endpoints for:
- Listing child documents for a project/Blueprint
- Retrieving individual child documents
- Migrating a legacy Blueprint to aggregate-shell + child documents
- Querying field ownership and migration status
- Registering child-document dependency edges in the governance graph
- Export/readiness checks that respect child-document boundaries
"""

from __future__ import annotations

import json
import uuid
from datetime import date
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from novelwriter.child_documents import (
    CHILD_DOCUMENT_TYPES,
    FIELD_OWNERSHIP_MAP,
    GOVERNED_NON_CHILD_DOCUMENT_TYPES,
    get_field_ownership,
    is_legacy_blueprint,
    upgrade_legacy_blueprint,
)
from novelwriter.models import (
    SCHEMA_MODEL_REGISTRY,
    NovelSpec,
)

# Prefix map for generating stable IDs per child document type
_CHILD_DOC_ID_PREFIXES: dict[str, str] = {
    "market_positioning": "MKT",
    "story_structure": "STRUC",
    "character_document": "CHARDOC",
    "world_setting": "WORLD",
    "chapter_outline_document": "CHOUT",
    "revision_plan": "REVPL",
    "revision_pass_brief": "REVPB",
}


def _generate_default_metadata(document_type: str) -> dict[str, Any]:
    """Generate a default BaseMetadata dict for a child document."""
    prefix = _CHILD_DOC_ID_PREFIXES.get(document_type, "DOC")
    today = date.today().isoformat()
    return {
        "id": f"{prefix}-{uuid.uuid4().hex[:6].upper()}",
        "type": document_type,
        "status": "draft",
        "version": "v1.0",
        "created": today,
        "updated": today,
        "depends_on": [],
        "tags": [document_type.replace("_", "-")],
        "provenance": {"source": "user", "rights": "owned"},
        "summary": f"Auto-created {document_type.replace('_', ' ')}.",
    }

# ---------------------------------------------------------------------------
# Durable local storage (project-state aligned file persistence)
# ---------------------------------------------------------------------------

_STATE_ROOT = Path(__file__).resolve().parents[2] / "pipeline" / "06_EXPORTS" / "child_document_state"
_STATE_ROOT.mkdir(parents=True, exist_ok=True)


def _project_state_dir(project_id: str, *, create: bool = False) -> Path:
    path = _STATE_ROOT / project_id
    if create:
        path.mkdir(parents=True, exist_ok=True)
    return path


def _child_store_path(project_id: str) -> Path:
    return _project_state_dir(project_id) / "child_documents.json"


def _upgraded_spec_path(project_id: str) -> Path:
    return _project_state_dir(project_id) / "upgraded_spec.json"


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _get_child_store(project_id: str) -> dict[str, dict[str, Any]]:
    """Return the durable child-document store for a project."""
    payload = _read_json(_child_store_path(project_id))
    return payload if isinstance(payload, dict) else {}


def _save_child_store(project_id: str, store: dict[str, dict[str, Any]]) -> None:
    _project_state_dir(project_id, create=True)
    _write_json(_child_store_path(project_id), store)


def _get_upgraded_spec(project_id: str) -> dict[str, Any] | None:
    payload = _read_json(_upgraded_spec_path(project_id))
    return payload or None


def _save_upgraded_spec(project_id: str, spec_data: dict[str, Any]) -> None:
    _project_state_dir(project_id, create=True)
    _write_json(_upgraded_spec_path(project_id), spec_data)


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------


class MigrateRequest(BaseModel):
    """Request body for the Blueprint migration endpoint."""

    blueprint: dict[str, Any]


class MigrateResponse(BaseModel):
    """Response from the Blueprint migration endpoint."""

    project_id: str
    migrated: bool
    child_document_types: list[str]
    field_ownership: dict[str, str]


class ChildDocumentResponse(BaseModel):
    """Envelope for a single child document."""

    project_id: str
    document_type: str
    document: dict[str, Any]


class ChildDocumentListResponse(BaseModel):
    """Envelope for listing child documents."""

    project_id: str
    documents: list[dict[str, Any]]
    total: int


class FieldOwnershipResponse(BaseModel):
    """Map of domain → authority."""

    project_id: str
    ownership: dict[str, str]
    is_legacy: bool


class ChildDocumentTypesResponse(BaseModel):
    """Available child document types and their owned fields."""

    types: list[str]
    field_ownership_map: dict[str, list[str]]
    governed_non_child_types: list[str]


class RegisterGovernanceRequest(BaseModel):
    """Request to register child-doc governance edges."""

    blueprint_id: str


class RegisterGovernanceResponse(BaseModel):
    """Response from governance registration."""

    project_id: str
    edges_registered: int
    child_types: list[str]


class ExportReadinessResponse(BaseModel):
    """Export readiness check considering child document boundaries."""

    project_id: str
    ready: bool
    blocking_reasons: list[str]
    child_status: dict[str, str]


# ---------------------------------------------------------------------------
# Display labels for UI
# ---------------------------------------------------------------------------

CHILD_DOCUMENT_LABELS: dict[str, str] = {
    "market_positioning": "Market Positioning",
    "story_structure": "Story Structure",
    "character_document": "Characters",
    "world_setting": "World & Setting",
    "chapter_outline_document": "Chapter Outline",
    "revision_plan": "Revision Plan",
}

CHILD_DOCUMENT_DESCRIPTIONS: dict[str, str] = {
    "market_positioning": "Genre, audience, tropes, comp titles, and series strategy.",
    "story_structure": "Beat model, act structure, theme, and plot design.",
    "character_document": "Character profiles and inter-character relationships.",
    "world_setting": "Setting overview, locations, world rules, and constraints.",
    "chapter_outline_document": "Chapter count, targets, POV plan, and pacing.",
    "revision_plan": "Revision priorities, goals, guardrails, and constraints.",
}


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

child_documents_router = APIRouter(
    prefix="/api/child-documents",
    tags=["child-documents"],
)


@child_documents_router.get("/types")
async def list_child_document_types() -> ChildDocumentTypesResponse:
    """List all available child document types and their field ownership."""
    return ChildDocumentTypesResponse(
        types=list(CHILD_DOCUMENT_TYPES),
        field_ownership_map=FIELD_OWNERSHIP_MAP,
        governed_non_child_types=list(GOVERNED_NON_CHILD_DOCUMENT_TYPES),
    )


@child_documents_router.get("/labels")
async def get_display_labels() -> dict[str, Any]:
    """Return display labels and descriptions for child document types."""
    return {
        "labels": CHILD_DOCUMENT_LABELS,
        "descriptions": CHILD_DOCUMENT_DESCRIPTIONS,
    }


@child_documents_router.post("/{project_id}/migrate")
async def migrate_blueprint(
    project_id: str,
    body: MigrateRequest,
) -> MigrateResponse:
    """Migrate a legacy monolithic Blueprint to aggregate-shell + child documents.

    Extracts inline substantive content into first-class child documents,
    stores them, and returns the migration result.
    """
    try:
        spec = NovelSpec.model_validate(body.blueprint)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Invalid Blueprint: {exc}") from exc

    if not is_legacy_blueprint(spec):
        return MigrateResponse(
            project_id=project_id,
            migrated=False,
            child_document_types=[],
            field_ownership=get_field_ownership(spec),
        )

    upgraded_spec, children = upgrade_legacy_blueprint(spec)

    # Store the extracted child documents
    store = _get_child_store(project_id)
    child_types = []
    for doc_type, child_doc in children.items():
        store[doc_type] = child_doc.model_dump(mode="json")
        child_types.append(doc_type)
    _save_child_store(project_id, store)

    # Store the upgraded spec
    _save_upgraded_spec(project_id, upgraded_spec.model_dump(mode="json"))

    return MigrateResponse(
        project_id=project_id,
        migrated=True,
        child_document_types=child_types,
        field_ownership=get_field_ownership(upgraded_spec),
    )


@child_documents_router.get("/{project_id}/field-ownership")
async def get_project_field_ownership(
    project_id: str,
) -> FieldOwnershipResponse:
    """Query field ownership for a project's Blueprint."""
    spec_data = _get_upgraded_spec(project_id)
    if spec_data is None:
        return FieldOwnershipResponse(
            project_id=project_id,
            ownership={t: "not_present" for t in CHILD_DOCUMENT_TYPES},
            is_legacy=False,
        )
    spec = NovelSpec.model_validate(spec_data)
    return FieldOwnershipResponse(
        project_id=project_id,
        ownership=get_field_ownership(spec),
        is_legacy=is_legacy_blueprint(spec),
    )


@child_documents_router.get("/{project_id}/export-readiness")
async def check_export_readiness(
    project_id: str,
) -> ExportReadinessResponse:
    """Check export readiness considering child document boundaries and governance blockers.

    Verifies that all expected child documents exist and are in a valid
    state for export. Also consults the governance engine for unresolved
    blocking or export-critical reconcile items.
    """
    store = _get_child_store(project_id)
    blocking_reasons: list[str] = []
    child_status: dict[str, str] = {}

    for doc_type in CHILD_DOCUMENT_TYPES:
        doc = store.get(doc_type)
        if doc is None:
            child_status[doc_type] = "missing"
            # Missing child docs are not blocking — they may not have been
            # extracted yet if the project predates the migration.
            continue
        gov = doc.get("governance")
        if gov:
            freshness = gov.get("freshness_state", "fresh")
            export_state = gov.get("export_state", "ready")
            if freshness in ("stale", "conflicting"):
                blocking_reasons.append(
                    f"{CHILD_DOCUMENT_LABELS.get(doc_type, doc_type)} is {freshness}"
                )
                child_status[doc_type] = freshness
            elif export_state not in ("ready", "ready_with_warnings"):
                blocking_reasons.append(
                    f"{CHILD_DOCUMENT_LABELS.get(doc_type, doc_type)} export state: {export_state}"
                )
                child_status[doc_type] = export_state
            else:
                child_status[doc_type] = "ready"
        else:
            child_status[doc_type] = "ready"

    # Consult governance engine for unresolved blocking/material reconcile items.
    try:
        from novelwriter.governance.api import _get_or_create_engine

        engine = _get_or_create_engine(project_id)
        gov_ready, gov_reasons = engine.check_export_readiness(project_id)
        if not gov_ready:
            blocking_reasons.extend(gov_reasons)
    except Exception as exc:  # noqa: BLE001
        blocking_reasons.append(f"Governance readiness unavailable: {exc}")

    return ExportReadinessResponse(
        project_id=project_id,
        ready=len(blocking_reasons) == 0,
        blocking_reasons=blocking_reasons,
        child_status=child_status,
    )


@child_documents_router.post("/{project_id}/register-governance")
async def register_child_governance(
    project_id: str,
    body: RegisterGovernanceRequest,
) -> RegisterGovernanceResponse:
    """Register dependency edges for child documents in the governance graph.

    Creates Blueprint → child-doc 'governs' edges for all extracted child
    documents in the project, enabling impact propagation and reconcile
    across document boundaries.

    The route ``project_id`` path parameter is authoritative.  The request
    body no longer carries a redundant ``project_id`` field.
    """
    blueprint_id = body.blueprint_id
    store = _get_child_store(project_id)

    if not store:
        return RegisterGovernanceResponse(project_id=project_id, edges_registered=0, child_types=[])

    # Try to use the governance engine to register edges
    edges_registered = 0
    child_types = []
    try:
        from novelwriter.governance.api import _get_or_create_graph
        from novelwriter.governance.models import DependencyEdge, GovernancePolicy, create_edge_id

        graph = _get_or_create_graph(project_id)

        for doc_type, doc_data in store.items():
            doc_id = doc_data.get("metadata", {}).get("id", f"{doc_type.upper()}-UNKNOWN")
            consequence = GovernancePolicy.consequence_for("governs")
            edge = DependencyEdge(
                edge_id=create_edge_id(),
                project_id=project_id,
                source_document_id=blueprint_id,
                source_document_type="novel_spec",
                target_document_id=doc_id,
                target_document_type=doc_type,
                relation="governs",
                consequence_policy=consequence,
                weight=10,
                source_revision="0",
                target_revision="0",
            )
            graph.add_edge(edge)
            edges_registered += 1
            child_types.append(doc_type)
    except ImportError:
        raise HTTPException(
            status_code=503,
            detail="Governance engine not available",
        ) from None

    return RegisterGovernanceResponse(
        project_id=project_id,
        edges_registered=edges_registered,
        child_types=child_types,
    )


# ---------------------------------------------------------------------------
# Wildcard routes — MUST come after all specific /{project_id}/xxx paths
# ---------------------------------------------------------------------------


@child_documents_router.get("/{project_id}")
async def list_child_documents(
    project_id: str,
    document_type: str | None = Query(None),
) -> ChildDocumentListResponse:
    """List child documents for a project, optionally filtered by type."""
    store = _get_child_store(project_id)
    if document_type:
        if document_type not in CHILD_DOCUMENT_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown child document type: {document_type}",
            )
        docs = [v for k, v in store.items() if k == document_type]
    else:
        docs = list(store.values())
    return ChildDocumentListResponse(project_id=project_id, documents=docs, total=len(docs))


@child_documents_router.get("/{project_id}/{document_type}")
async def get_child_document(
    project_id: str,
    document_type: str,
) -> ChildDocumentResponse:
    """Retrieve a specific child document by type."""
    if document_type not in CHILD_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown child document type: {document_type}",
        )
    store = _get_child_store(project_id)
    doc = store.get(document_type)
    if doc is None:
        raise HTTPException(
            status_code=404,
            detail=f"No {document_type} document found for project {project_id}",
        )
    return ChildDocumentResponse(project_id=project_id, document_type=document_type, document=doc)


@child_documents_router.put("/{project_id}/{document_type}")
async def save_child_document(
    project_id: str,
    document_type: str,
    body: dict[str, Any],
) -> ChildDocumentResponse:
    """Create or update a child document.

    Accepts partial payloads — ``metadata`` and ``parent_blueprint_id`` are
    auto-populated when missing so that frontend callers can send only
    content fields.  If the document already exists in the store, incoming
    content fields are merged onto the existing document preserving its
    metadata and parent_blueprint_id.
    """
    if document_type not in CHILD_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown child document type: {document_type}",
        )
    model = SCHEMA_MODEL_REGISTRY.get(document_type)
    if model is None:
        raise HTTPException(status_code=500, detail=f"No model for {document_type}")

    store = _get_child_store(project_id)
    existing = store.get(document_type)

    # Merge with existing document when present — this preserves metadata and
    # parent_blueprint_id from the stored version while applying content edits.
    if existing and isinstance(existing, dict):
        merged: dict[str, Any] = {**existing, **body}
    else:
        merged = dict(body)

    # Auto-populate metadata when the caller did not supply it.
    if "metadata" not in merged or merged["metadata"] is None:
        merged["metadata"] = _generate_default_metadata(document_type)

    # Auto-populate parent_blueprint_id with a placeholder when missing.
    if "parent_blueprint_id" not in merged or merged["parent_blueprint_id"] is None:
        safe_id = (project_id or "UNKNOWN").replace("-", "")[:6].upper() or "000000"
        merged["parent_blueprint_id"] = f"SPEC-{safe_id}"

    try:
        validated = model.model_validate(merged)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    store[document_type] = validated.model_dump(mode="json")
    _save_child_store(project_id, store)
    return ChildDocumentResponse(
        project_id=project_id,
        document_type=document_type,
        document=store[document_type],
    )
