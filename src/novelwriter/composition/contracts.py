from __future__ import annotations

from typing import Literal

COMPOSITION_RUN_DOCUMENT_TYPE = "composition_run"
COMPOSITION_SNAPSHOT_DOCUMENT_TYPE = "composition_snapshot"
AI_OPERATION_RECEIPT_DOCUMENT_TYPE = "ai_operation_receipt"
MANUSCRIPT_PROVENANCE_BLOCK_DOCUMENT_TYPE = "manuscript_provenance_block"

COMPOSITION_OPERATION_FAMILY = "chapter_composition"
REFRESH_OPERATION_FAMILY = "chapter_refresh"
COMPOSITION_INITIATOR = "planning-studio"

CompositionRunStatus = Literal["queued", "running", "succeeded", "failed", "cancelled"]


def composition_snapshot_id(project_id: str, chapter_id: str, seq: int) -> str:
    return f"CSNAP-{project_id}-{chapter_id}-{seq:03d}"


def composition_run_id(project_id: str, chapter_id: str, seq: int) -> str:
    return f"CRUN-{project_id}-{chapter_id}-{seq:03d}"


def refresh_run_id(project_id: str, chapter_id: str, seq: int) -> str:
    return f"RRUN-{project_id}-{chapter_id}-{seq:03d}"


def operation_receipt_id(run_id: str) -> str:
    return f"OREC-{run_id}"


def provenance_block_id(run_id: str) -> str:
    return f"PBLK-{run_id}-001"
