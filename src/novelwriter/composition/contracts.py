from __future__ import annotations

from typing import Literal

COMPOSITION_RUN_DOCUMENT_TYPE = "composition_run"
COMPOSITION_SNAPSHOT_DOCUMENT_TYPE = "composition_snapshot"
AI_OPERATION_RECEIPT_DOCUMENT_TYPE = "ai_operation_receipt"
MANUSCRIPT_PROVENANCE_BLOCK_DOCUMENT_TYPE = "manuscript_provenance_block"
BATCH_REFRESH_RUN_DOCUMENT_TYPE = "batch_refresh_run"
BATCH_REFRESH_TARGET_DOCUMENT_TYPE = "batch_refresh_target"

COMPOSITION_OPERATION_FAMILY = "chapter_composition"
REFRESH_OPERATION_FAMILY = "chapter_refresh"
BATCH_REFRESH_OPERATION_FAMILY = "batch_chapter_refresh"
COMPOSITION_INITIATOR = "planning-studio"

CompositionRunStatus = Literal["queued", "running", "succeeded", "failed", "cancelled"]
ProvenanceGranularity = Literal["chapter", "block", "span"]
MigrationState = Literal[
    "not_applicable",
    "migrated",
    "blocked",
    "conflicted",
    "manual_resolution_required",
]
ConflictState = Literal["none", "detected", "unresolved", "resolved"]
BatchRefreshRunStatus = Literal[
    "queued",
    "running",
    "succeeded",
    "failed",
    "cancelled",
    "partially_succeeded",
    "committed_pending_finalization",
]


def composition_snapshot_id(project_id: str, chapter_id: str, seq: int) -> str:
    return f"CSNAP-{project_id}-{chapter_id}-{seq:03d}"


def batch_composition_snapshot_id(project_id: str, seq: int) -> str:
    return f"CSNAP-{project_id}-BATCH-{seq:03d}"


def composition_run_id(project_id: str, chapter_id: str, seq: int) -> str:
    return f"CRUN-{project_id}-{chapter_id}-{seq:03d}"


def refresh_run_id(project_id: str, chapter_id: str, seq: int) -> str:
    return f"RRUN-{project_id}-{chapter_id}-{seq:03d}"


def batch_refresh_run_id(project_id: str, seq: int) -> str:
    return f"BRRUN-{project_id}-{seq:03d}"


def batch_refresh_target_id(run_id: str, seq: int) -> str:
    return f"BRTGT-{run_id}-{seq:03d}"


def operation_receipt_id(run_id: str) -> str:
    return f"OREC-{run_id}"


def provenance_block_id(run_id: str) -> str:
    return f"PBLK-{run_id}-001"


def batch_operation_receipt_id(target_id: str) -> str:
    return f"OREC-{target_id}"


def batch_provenance_block_id(target_id: str) -> str:
    return f"PBLK-{target_id}-001"
