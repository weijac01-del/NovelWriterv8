"""Precedent loader for revision repair planning."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_PRECEDENTS_PATH = (
    Path(__file__).resolve().parents[3]
    / "libraries"
    / "repair_precedents"
    / "revision_precedents.json"
)


def load_revision_precedents() -> list[dict[str, Any]]:
    try:
        payload = json.loads(_PRECEDENTS_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    precedents = payload.get("precedents")
    return precedents if isinstance(precedents, list) else []


def match_precedent(category: str, severity: str) -> dict[str, Any] | None:
    for precedent in load_revision_precedents():
        if precedent.get("category") == category and precedent.get("severity") == severity:
            return precedent
    for precedent in load_revision_precedents():
        if precedent.get("category") == category:
            return precedent
    return None
