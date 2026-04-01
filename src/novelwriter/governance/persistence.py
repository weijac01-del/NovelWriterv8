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

if TYPE_CHECKING:
    from .propagation_engine import ImpactPropagationEngine

from .models import DependencyEdge, ImpactReport, ReconcileRecord


def _default_data_dir() -> Path:
    env = os.environ.get("NOVELWRITER_GOVERNANCE_DATA_DIR", "")
    if env:
        return Path(env)
    # Resolve relative to this file: src/novelwriter/governance/ → repo root
    return Path(__file__).resolve().parent.parent.parent.parent / "pipeline" / "06_EXPORTS" / "governance_state"


class GovernancePersistenceAdapter:
    """File-backed persistence for a single project's governance engine state.

    State file location: ``{data_dir}/{project_id}/governance_state.json``
    """

    def __init__(self, project_id: str, data_dir: Path | None = None) -> None:
        self._project_id = project_id
        self._data_dir = data_dir or _default_data_dir()
        self._project_dir = self._data_dir / project_id
        self._state_file = self._project_dir / "governance_state.json"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def load_into(self, engine: "ImpactPropagationEngine") -> None:
        """Load persisted state into *engine*, if a state file exists.

        Restores both the dependency graph edges and the engine state
        (impact reports, reconcile records, record metadata) so that the
        full governance context survives process restarts.
        """
        if not self._state_file.exists():
            return
        try:
            raw = json.loads(self._state_file.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 — corrupt file; start fresh
            return

        # --- 1. Restore dependency graph edges ---
        for edata in raw.get("dependency_edges", []):
            try:
                engine._graph.add_edge(DependencyEdge.model_validate(edata))
            except Exception:  # noqa: BLE001
                pass

        # --- 2. Restore engine state ---
        reports = raw.get("impact_reports", {})
        records = raw.get("reconcile_records", {})
        record_meta = raw.get("record_meta", {})

        for report_id, rdata in reports.items():
            try:
                engine._impact_reports[report_id] = ImpactReport.model_validate(rdata)
            except Exception:  # noqa: BLE001
                pass

        for record_id, rdata in records.items():
            try:
                engine._reconcile_records[record_id] = ReconcileRecord.model_validate(rdata)
            except Exception:  # noqa: BLE001
                pass

        for record_id, meta in record_meta.items():
            if isinstance(meta, list) and len(meta) == 2:  # type: ignore[arg-type]
                engine._record_meta[record_id] = (meta[0], meta[1])

    def save_from(self, engine: "ImpactPropagationEngine") -> None:
        """Persist current *engine* state (graph edges + engine records) to disk."""
        self._project_dir.mkdir(parents=True, exist_ok=True)

        state: dict[str, Any] = {
            "project_id": self._project_id,
            # Dependency graph edges — must be persisted so graph survives restarts.
            "dependency_edges": [
                e.model_dump(mode="json") for e in engine._graph.get_all_edges()
            ],
            "impact_reports": {
                rid: r.model_dump(mode="json")
                for rid, r in engine._impact_reports.items()
            },
            "reconcile_records": {
                rid: r.model_dump(mode="json")
                for rid, r in engine._reconcile_records.items()
            },
            "record_meta": {
                rid: list(meta)
                for rid, meta in engine._record_meta.items()
            },
        }

        self._state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
