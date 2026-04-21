"""Durable stale-state classification for chapter draft versions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal


StaleState = Literal["fresh", "impacted", "stale", "conflicting"]
ImpactLevel = Literal["advisory", "material", "blocking", "export_critical"]

_IMPACT_TO_STALE_STATE: dict[ImpactLevel, StaleState] = {
    "advisory": "impacted",
    "material": "stale",
    "blocking": "conflicting",
    "export_critical": "conflicting",
}
_IMPACT_RANK: dict[ImpactLevel, int] = {
    "advisory": 1,
    "material": 2,
    "blocking": 3,
    "export_critical": 4,
}
_STATE_RANK: dict[StaleState, int] = {"fresh": 0, "impacted": 1, "stale": 2, "conflicting": 3}


@dataclass(frozen=True)
class ChangeDelta:
    key: str
    from_version: str | None
    to_version: str | None
    impact_level: ImpactLevel
    reason: str

    def as_dict(self) -> dict[str, str | None]:
        return {
            "key": self.key,
            "from_version": self.from_version,
            "to_version": self.to_version,
            "impact_level": self.impact_level,
            "reason": self.reason,
        }


def _impact_for_key(key: str) -> tuple[ImpactLevel, str]:
    if key in {"blueprint_revision_id", "governing_spec_revision_id"}:
        return ("blocking", "Blueprint governance revision changed.")
    if key.startswith("predraft:"):
        return ("material", "Pre-draft governing reference revision changed.")
    if key.startswith("pack:"):
        return ("advisory", "Runtime pack selection changed.")
    if key == "planning_packet_revision_id":
        return ("advisory", "Planning packet compatibility revision changed.")
    return ("material", "Downstream-driving upstream reference changed.")


class StaleStateClassifier:
    """Classify staleness between a composition snapshot and current upstream truth."""

    def classify(
        self,
        *,
        draft_source: str | None,
        snapshot: dict[str, Any] | None,
        current_upstream_versions: dict[str, str] | None,
    ) -> dict[str, Any]:
        source = str(draft_source or "")
        if source not in {"ai_composition", "ai_refresh"} or not isinstance(snapshot, dict):
            return {"state": "fresh", "changes": []}

        snapshot_versions = self._snapshot_upstream_versions(snapshot)
        current_versions = dict(current_upstream_versions or {})

        if not snapshot_versions:
            return {"state": "fresh", "changes": []}

        changes: list[ChangeDelta] = []
        for key, from_version in snapshot_versions.items():
            to_version = current_versions.get(key)
            if not to_version or str(from_version) == str(to_version):
                continue
            impact_level, reason = _impact_for_key(key)
            changes.append(
                ChangeDelta(
                    key=key,
                    from_version=str(from_version),
                    to_version=str(to_version),
                    impact_level=impact_level,
                    reason=reason,
                )
            )

        if not changes:
            return {"state": "fresh", "changes": []}

        most_severe = max(changes, key=lambda item: _IMPACT_RANK[item.impact_level]).impact_level
        state = _IMPACT_TO_STALE_STATE.get(most_severe, "stale")
        return {"state": state, "changes": [item.as_dict() for item in changes]}

    def _snapshot_upstream_versions(self, snapshot: dict[str, Any]) -> dict[str, str]:
        explicit = snapshot.get("upstream_versions")
        if isinstance(explicit, dict) and explicit:
            return {str(key): str(value) for key, value in explicit.items() if value}
        inferred: dict[str, str] = {}
        if snapshot.get("blueprint_revision_id"):
            inferred["blueprint_revision_id"] = str(snapshot["blueprint_revision_id"])
        if snapshot.get("planning_packet_revision_id"):
            inferred["planning_packet_revision_id"] = str(snapshot["planning_packet_revision_id"])
        for pack_key, pack_id in (snapshot.get("pack_references") or {}).items():
            if pack_id:
                inferred[f"pack:{pack_key}"] = str(pack_id)
        return inferred

    def state_rank(self, state: str) -> int:
        return _STATE_RANK.get(str(state), 0)
