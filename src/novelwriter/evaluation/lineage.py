"""Evaluation lineage tracking for audit and traceability."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from novelwriter.evaluation.models import EvaluationLineageRecord


def _make_id() -> str:
    return uuid.uuid4().hex[:12]


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


class EvaluationLineageTracker:
    """In-memory tracker for evaluation lineage records."""

    def __init__(self) -> None:
        self._records: list[EvaluationLineageRecord] = []

    def record(
        self,
        evaluation_id: str,
        evaluator_id: str,
        target_artifact_id: str,
        target_artifact_version: str,
        parent_artifact_id: str | None = None,
        scorecard_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> EvaluationLineageRecord:
        """Create and store a lineage record."""
        rec = EvaluationLineageRecord(
            lineage_id=_make_id(),
            evaluation_id=evaluation_id,
            evaluator_id=evaluator_id,
            target_artifact_id=target_artifact_id,
            target_artifact_version=target_artifact_version,
            parent_artifact_id=parent_artifact_id,
            scorecard_id=scorecard_id,
            created_at=_now_iso(),
            metadata=metadata or {},
        )
        self._records.append(rec)
        return rec

    def get_history(
        self, artifact_id: str,
    ) -> list[EvaluationLineageRecord]:
        """Return all lineage records for a given artifact."""
        return [
            r for r in self._records
            if r.target_artifact_id == artifact_id
        ]

    def get_by_evaluation(
        self, evaluation_id: str,
    ) -> EvaluationLineageRecord | None:
        """Return the lineage record for a specific evaluation."""
        for r in self._records:
            if r.evaluation_id == evaluation_id:
                return r
        return None
