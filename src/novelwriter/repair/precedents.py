"""Precedent loader for revision repair planning."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from novelwriter.library_content.models import RepairPrecedentRecord

_REPAIR_ROOT = Path(__file__).resolve().parents[3] / "libraries" / "repair_precedents"
_CATEGORY_ALIASES = {
    "continuity": "continuity_drift",
    "contradiction": "contradiction",
    "pacing": "pacing_distortion",
}


def _iter_precedent_files() -> list[Path]:
    return sorted(
        path for path in _REPAIR_ROOT.glob("**/*.json") if "promoted_runtime" not in path.parts
    )


def _precedent_view(record: RepairPrecedentRecord) -> dict[str, Any]:
    return {
        "precedent_id": record.record_id,
        "category": record.defect_category,
        "severity": record.severity.value,
        "repair_strategy": record.repair_strategy,
        "escalation": (
            "regeneration"
            if "regenerat" in record.when_regeneration_is_required.lower()
            and record.severity.value == "critical"
            else "manual_review" if record.human_review_trigger else "bounded_repair"
        ),
        "rationale": record.definition,
        "repair_steps": list(record.repair_steps),
        "validation_checks": list(record.validation_checks),
        "when_surgical_fix_is_enough": record.when_surgical_fix_is_enough,
        "when_regeneration_is_required": record.when_regeneration_is_required,
    }


def load_revision_precedents() -> list[dict[str, Any]]:
    precedents: list[dict[str, Any]] = []
    errors: list[str] = []
    for path in _iter_precedent_files():
        try:
            record = RepairPrecedentRecord.model_validate_json(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{path.name}: {exc}")
            continue
        precedents.append(_precedent_view(record))
    if errors:
        raise RuntimeError(
            "Repair precedent library contains invalid records: " + "; ".join(errors)
        )
    return precedents


def match_precedent(category: str, severity: str) -> dict[str, Any] | None:
    canonical_category = _CATEGORY_ALIASES.get(category, category)
    precedents = load_revision_precedents()
    for precedent in precedents:
        if (
            precedent.get("category") == canonical_category
            and precedent.get("severity") == severity
        ):
            return precedent
    severity_rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    category_matches = [p for p in precedents if p.get("category") == canonical_category]
    if not category_matches:
        return None
    return sorted(
        category_matches,
        key=lambda p: (
            severity_rank.get(str(p.get("severity")), 99),
            str(p.get("precedent_id")),
        ),
    )[0]
