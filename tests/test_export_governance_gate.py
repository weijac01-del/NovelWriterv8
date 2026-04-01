from __future__ import annotations

import pytest
from pydantic import BaseModel
from datetime import date

from novelwriter.export_engine import (
    ExportEngine,
    ExportFormat,
    GovernanceExportBlockedError,
    GovernanceExportGate,
)
from novelwriter.models import BaseMetadata, Provenance


class _Artifact(BaseModel):
    name: str = "spec"


class _ArtifactWithMeta(BaseModel):
    metadata: BaseMetadata


def test_export_gate_blocks(tmp_path, monkeypatch):
    monkeypatch.setenv("NOVELWRITER_GOVERNANCE_DATA_DIR", str(tmp_path / "gov"))
    from novelwriter.governance.api import _get_or_create_graph, _get_or_create_engine
    from novelwriter.governance.models import DependencyEdge

    graph = _get_or_create_graph("PROJ-BLOCK")
    graph.add_edge(
        DependencyEdge(
            edge_id="EDGE-1",
            project_id="PROJ-BLOCK",
            source_document_id="SPEC-1",
            source_document_type="novel_spec",
            target_document_id="CH-1",
            target_document_type="chapter_draft",
            relation="governs",
            consequence_policy="blocking",
            weight=10,
            source_revision="1",
            target_revision="1",
        )
    )
    engine = _get_or_create_engine("PROJ-BLOCK")
    engine.propagate_change("SPEC-1", "novel_spec", "change", "2", "PROJ-BLOCK")
    ex = ExportEngine(tmp_path / "out", governance_gate=GovernanceExportGate())
    with pytest.raises(GovernanceExportBlockedError):
        ex.export([_Artifact()], ExportFormat.json, project_id="PROJ-BLOCK")


def test_export_gate_off_allows(tmp_path):
    ex = ExportEngine(tmp_path / "out")
    manifest = ex.export([_Artifact()], ExportFormat.json, project_id="PROJ-OK")
    assert manifest.project_id == "PROJ-OK"


def test_export_gate_blocks_unknown_rights(tmp_path):
    ex = ExportEngine(tmp_path / "out")
    artifact = _ArtifactWithMeta(
        metadata=BaseMetadata(
            id="SPEC-UNKNOWN",
            type="novel_spec",
            status="active",
            version="v1.0",
            created=date.today(),
            updated=date.today(),
            provenance=Provenance(source="imported", rights="unknown"),
            summary="unknown rights",
        )
    )
    with pytest.raises(GovernanceExportBlockedError):
        ex.export([artifact], ExportFormat.json, project_id="PROJ-OK")
