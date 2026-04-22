from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PropagationPreflight:
    changed_upstream_drivers: list[dict[str, Any]]
    target_segment_ids: list[str]
    surgical_safe: bool
    migration_required: bool
    migration_conflict_risk: str
    fallback_recommendation: str
    reason: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "changed_upstream_drivers": self.changed_upstream_drivers,
            "affected_target_segments": [
                {"segment_id": segment_id} for segment_id in self.target_segment_ids
            ],
            "surgical_safe": self.surgical_safe,
            "migration_required": self.migration_required,
            "migration_conflict_risk": self.migration_conflict_risk,
            "fallback_recommendation": self.fallback_recommendation,
            "reason": self.reason,
        }


def split_html_segments(html: str) -> list[str]:
    parts: list[str] = []
    text = str(html or "")
    cursor = 0
    while True:
        start = text.find("<p", cursor)
        if start < 0:
            break
        gt = text.find(">", start)
        end = text.find("</p>", gt + 1)
        if gt < 0 or end < 0:
            break
        parts.append(text[start : end + 4])
        cursor = end + 4
    if parts:
        return parts
    cleaned = text.strip()
    return [cleaned] if cleaned else []


def join_html_segments(segments: list[str]) -> str:
    return "".join(segment for segment in segments if str(segment or "").strip())


def _segment_id_from_record(record: dict[str, Any]) -> str | None:
    target = str(record.get("target_segment_id") or "").strip()
    if target:
        return target
    segment = record.get("segment")
    if isinstance(segment, dict):
        segment_id = str(segment.get("segment_id") or "").strip()
        if segment_id:
            return segment_id
    return None


def derive_segment_change_evidence(
    *,
    segment_provenance_records: list[dict[str, Any]],
    source_snapshot_upstream_versions: dict[str, dict[str, str]],
    current_upstream_versions: dict[str, str],
) -> tuple[dict[str, set[str]], list[str]]:
    evidence: dict[str, set[str]] = {}
    unresolved: list[str] = []
    for record in segment_provenance_records:
        segment_id = _segment_id_from_record(record)
        if not segment_id:
            unresolved.append("segment provenance missing target segment identifier")
            continue
        candidate_versions: set[str] = set()
        source_version_id = str(record.get("source_version_id") or "").strip()
        if source_version_id:
            candidate_versions.add(source_version_id)
        for ancestry in list(record.get("ancestry") or []):
            if not isinstance(ancestry, dict):
                continue
            ancestry_source_version = str(ancestry.get("source_version_id") or "").strip()
            if ancestry_source_version:
                candidate_versions.add(ancestry_source_version)

        if not candidate_versions:
            unresolved.append(f"{segment_id}: no source version lineage evidence")
            continue

        changed_keys: set[str] = set()
        has_snapshot_evidence = False
        constrained_keys: set[str] | None = None
        segment_meta = record.get("segment")
        if isinstance(segment_meta, dict):
            declared = segment_meta.get("upstream_driver_keys")
            if isinstance(declared, list):
                constrained_keys = {str(item) for item in declared if str(item).strip()}
        for source_version in candidate_versions:
            source_versions = source_snapshot_upstream_versions.get(source_version)
            if not source_versions:
                continue
            has_snapshot_evidence = True
            for key, from_value in source_versions.items():
                current_value = current_upstream_versions.get(key)
                if current_value and str(current_value) != str(from_value):
                    changed_keys.add(str(key))
        if constrained_keys is not None:
            changed_keys = changed_keys.intersection(constrained_keys)

        if not has_snapshot_evidence:
            unresolved.append(
                f"{segment_id}: no composition snapshot upstream evidence for source lineage"
            )
            continue
        if changed_keys:
            evidence.setdefault(segment_id, set()).update(changed_keys)
    return evidence, unresolved


def build_propagation_preflight(
    *,
    stale_changes: list[dict[str, Any]],
    segment_change_evidence: dict[str, set[str]],
    unresolved_segment_evidence: list[str],
    active_version_source: str,
    has_ai_ancestor_for_manual: bool,
) -> PropagationPreflight:
    changed = [dict(item) for item in stale_changes]
    changed_keys = {str(item.get("key") or "") for item in changed if item.get("key")}
    migration_required = active_version_source == "manual_authoring" and has_ai_ancestor_for_manual
    unsupported_active_source = active_version_source not in {
        "ai_composition",
        "ai_refresh",
        "manual_authoring",
    }

    target_segment_ids = sorted(
        segment_id
        for segment_id, keys in segment_change_evidence.items()
        if keys.intersection(changed_keys)
    )
    uncovered_keys = sorted(
        key
        for key in changed_keys
        if key and all(key not in keys for keys in segment_change_evidence.values())
    )

    safe = not (
        unsupported_active_source
        or bool(unresolved_segment_evidence)
        or not changed_keys
        or bool(uncovered_keys)
        or not target_segment_ids
    )
    if safe and migration_required:
        risk = "high" if len(target_segment_ids) > 1 else "medium"
    elif safe:
        risk = "low"
    else:
        risk = "high"

    if safe:
        reason = "Surgical propagation targets are backed by durable segment provenance lineage."
    elif unsupported_active_source:
        reason = "Active version source is not eligible for surgical propagation."
    elif unresolved_segment_evidence:
        reason = "Segment-level provenance lineage is incomplete; cannot derive truthful surgical targets."
    elif uncovered_keys:
        reason = (
            "Changed upstream drivers are not covered by durable segment lineage evidence; "
            "surgical targeting is unsafe."
        )
    elif not changed_keys:
        reason = "No upstream driver changes detected for propagation."
    else:
        reason = "No surgically targetable segments were derived from durable lineage evidence."

    fallback = (
        "Use full refresh via POST /api/planning-studio/refresh-chapter."
        if not safe
        else "No fallback required."
    )
    return PropagationPreflight(
        changed_upstream_drivers=changed,
        target_segment_ids=target_segment_ids,
        surgical_safe=safe,
        migration_required=migration_required,
        migration_conflict_risk=risk,
        fallback_recommendation=fallback,
        reason=reason,
    )
