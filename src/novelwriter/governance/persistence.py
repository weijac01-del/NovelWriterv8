"""Durable file-backed persistence adapter for governance engine state.

Saves and loads the full engine state (impact reports, reconcile records,
record metadata, **and dependency graph edges**) to a per-project JSON file
so that governance state survives process restarts.

Environment variable:
    NOVELWRITER_GOVERNANCE_DATA_DIR — override for the data directory root.
    Defaults to ``{repo_root}/pipeline/06_EXPORTS/governance_state``.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ConfigDict, Field

if TYPE_CHECKING:
    from .propagation_engine import ImpactPropagationEngine

from .models import DependencyEdge, ImpactReport, ReconcileRecord


def _default_data_dir() -> Path:
    env = os.environ.get("NOVELWRITER_GOVERNANCE_DATA_DIR", "")
    if env:
        return Path(env)
    # Resolve relative to this file: src/novelwriter/governance/ → repo root
    return (
        Path(__file__).resolve().parent.parent.parent.parent
        / "pipeline"
        / "06_EXPORTS"
        / "governance_state"
    )


class GovernancePersistenceAdapter:
    """File-backed persistence for a single project's governance engine state.

    State file location: ``{data_dir}/{project_id}/governance_state.json``
    """

    def __init__(self, project_id: str, data_dir: Path | None = None) -> None:
        self._project_id = project_id
        self._data_dir = data_dir or _default_data_dir()
        self._project_dir = self._data_dir / project_id
        self._state_file = self._project_dir / "governance_state.json"
        self._last_load_status = GovernanceLoadStatus(state="uninitialized")

    @property
    def last_load_status(self) -> GovernanceLoadStatus:
        return self._last_load_status

    def _set_last_load_status(self, status: "GovernanceLoadStatus") -> "GovernanceLoadStatus":
        self._last_load_status = status
        return status

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def inspect_persisted_status(self, *, update_last_status: bool = False) -> "GovernanceLoadStatus":
        """Inspect current on-disk governance state without mutating engine state."""
        if not self._state_file.exists():
            status = GovernanceLoadStatus(state="missing")
            return self._set_last_load_status(status) if update_last_status else status

        try:
            raw = json.loads(self._state_file.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            status = GovernanceLoadStatus(
                state="corrupt",
                warnings=[
                    "Governance state file exists but is unreadable; persisted state was not loaded."
                ],
                error_message=str(exc),
            )
            return self._set_last_load_status(status) if update_last_status else status

        if not isinstance(raw, dict):
            status = GovernanceLoadStatus(
                state="corrupt",
                warnings=[
                    "Governance state file exists but has an invalid root JSON type; expected an object."
                ],
                error_message=f"Invalid governance state root type: {type(raw).__name__}",
            )
            return self._set_last_load_status(status) if update_last_status else status

        warning_count = 0

        for edata in raw.get("dependency_edges", []):
            try:
                DependencyEdge.model_validate(edata)
            except Exception:  # noqa: BLE001
                warning_count += 1

        for rdata in raw.get("impact_reports", {}).values():
            try:
                ImpactReport.model_validate(rdata)
            except Exception:  # noqa: BLE001
                warning_count += 1

        for rdata in raw.get("reconcile_records", {}).values():
            try:
                ReconcileRecord.model_validate(rdata)
            except Exception:  # noqa: BLE001
                warning_count += 1

        for meta in raw.get("record_meta", {}).values():
            if not (isinstance(meta, list) and len(meta) == 2):  # type: ignore[arg-type]
                warning_count += 1

        if warning_count > 0:
            status = GovernanceLoadStatus(
                state="loaded_with_warnings",
                warnings=[f"Governance state loaded with {warning_count} skipped/corrupt records."],
            )
            return self._set_last_load_status(status) if update_last_status else status

        status = GovernanceLoadStatus(state="loaded")
        return self._set_last_load_status(status) if update_last_status else status

    def load_into(self, engine: ImpactPropagationEngine) -> "GovernanceLoadStatus":
        """Load persisted state into *engine*, if a state file exists.

        Restores both the dependency graph edges and the engine state
        (impact reports, reconcile records, record metadata) so that the
        full governance context survives process restarts.
        """
        status = self.inspect_persisted_status(update_last_status=True)
        if status.state in {"missing", "corrupt"}:
            return status

        raw = json.loads(self._state_file.read_text(encoding="utf-8"))

        # --- 1. Restore dependency graph edges ---
        warning_count = 0
        for edata in raw.get("dependency_edges", []):
            try:
                engine._graph.add_edge(DependencyEdge.model_validate(edata))
            except Exception:  # noqa: BLE001
                warning_count += 1

        # --- 2. Restore engine state ---
        reports = raw.get("impact_reports", {})
        records = raw.get("reconcile_records", {})
        record_meta = raw.get("record_meta", {})

        for report_id, rdata in reports.items():
            try:
                engine._impact_reports[report_id] = ImpactReport.model_validate(rdata)
            except Exception:  # noqa: BLE001
                warning_count += 1

        for record_id, rdata in records.items():
            try:
                engine._reconcile_records[record_id] = ReconcileRecord.model_validate(rdata)
            except Exception:  # noqa: BLE001
                warning_count += 1

        for record_id, meta in record_meta.items():
            if isinstance(meta, list) and len(meta) == 2:  # type: ignore[arg-type]
                engine._record_meta[record_id] = (meta[0], meta[1])
            else:
                warning_count += 1

        if warning_count > 0:
            return self._set_last_load_status(
                GovernanceLoadStatus(
                    state="loaded_with_warnings",
                    warnings=[
                        f"Governance state loaded with {warning_count} skipped/corrupt records."
                    ],
                )
            )
        return self._set_last_load_status(GovernanceLoadStatus(state="loaded"))

    def save_from(self, engine: ImpactPropagationEngine) -> None:
        """Persist current *engine* state (graph edges + engine records) to disk."""
        self._project_dir.mkdir(parents=True, exist_ok=True)

        state: dict[str, Any] = {
            "project_id": self._project_id,
            # Dependency graph edges — must be persisted so graph survives restarts.
            "dependency_edges": [e.model_dump(mode="json") for e in engine._graph.get_all_edges()],
            "impact_reports": {
                rid: r.model_dump(mode="json") for rid, r in engine._impact_reports.items()
            },
            "reconcile_records": {
                rid: r.model_dump(mode="json") for rid, r in engine._reconcile_records.items()
            },
            "record_meta": {rid: list(meta) for rid, meta in engine._record_meta.items()},
        }

        self._state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
        self._set_last_load_status(GovernanceLoadStatus(state="loaded"))


class GovernanceLoadStatus(BaseModel):
    """Result of loading persisted governance state for a project."""

    model_config = ConfigDict(extra="forbid")

    state: str = Field(description="missing | loaded | loaded_with_warnings | corrupt")
    warnings: list[str] = Field(default_factory=list)
    error_message: str | None = None

    @property
    def is_degraded(self) -> bool:
        return self.state in {"loaded_with_warnings", "corrupt"}
