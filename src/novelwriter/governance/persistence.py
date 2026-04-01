from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


def _default_data_dir() -> Path:
    env = os.getenv("NOVELWRITER_GOVERNANCE_DATA_DIR")
    if env:
        return Path(env)
    return Path.cwd() / ".novelwriter" / "governance"


class GovernancePersistenceAdapter:
    def __init__(self, data_dir: Path | None = None) -> None:
        self._data_dir = data_dir or _default_data_dir()
        self._data_dir.mkdir(parents=True, exist_ok=True)

    def _project_path(self, project_id: str) -> Path:
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in project_id)
        return self._data_dir / f"governance-{safe}.json"

    def load(self, project_id: str) -> dict[str, Any] | None:
        path = self._project_path(project_id)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def save(self, project_id: str, payload: dict[str, Any]) -> None:
        path = self._project_path(project_id)
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
