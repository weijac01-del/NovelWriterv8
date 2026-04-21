from __future__ import annotations

from typing import Any

from novelwriter.composition.contracts import (
    AI_OPERATION_RECEIPT_DOCUMENT_TYPE,
    COMPOSITION_OPERATION_FAMILY,
    MANUSCRIPT_PROVENANCE_BLOCK_DOCUMENT_TYPE,
)


def build_operation_receipt_record(
    *,
    receipt_id: str,
    run_id: str,
    project_id: str,
    chapter_id: str,
    version_id: str | None,
    initiated_at: str,
    completed_at: str,
    status: str,
    pack_references: dict[str, str],
    error: str | None,
) -> dict[str, Any]:
    return {
        "document_type": AI_OPERATION_RECEIPT_DOCUMENT_TYPE,
        "receipt_id": receipt_id,
        "operation_family": COMPOSITION_OPERATION_FAMILY,
        "run_id": run_id,
        "project_id": project_id,
        "chapter_id": chapter_id,
        "version_id": version_id,
        "initiating_writer": "planning-studio",
        "initiated_at": initiated_at,
        "completed_at": completed_at,
        "status": status,
        "model_provider": "local",
        "model_name": "chapter-factory-draft",
        "prompt_version_id": "v1.0",
        "pack_references": pack_references,
        "error": error,
    }


def build_provenance_block_record(
    *,
    block_id: str,
    version_id: str,
    chapter_id: str,
    project_id: str,
    receipt_id: str,
    run_id: str,
    snapshot_id: str,
    pack_references: dict[str, str],
    created_at: str,
) -> dict[str, Any]:
    return {
        "document_type": MANUSCRIPT_PROVENANCE_BLOCK_DOCUMENT_TYPE,
        "block_id": block_id,
        "version_id": version_id,
        "chapter_id": chapter_id,
        "project_id": project_id,
        "authorship_type": "ai_generated",
        "granularity": "chapter",
        "operation_receipt_id": receipt_id,
        "composition_run_id": run_id,
        "composition_snapshot_id": snapshot_id,
        "pack_references": pack_references,
        "created_at": created_at,
    }
