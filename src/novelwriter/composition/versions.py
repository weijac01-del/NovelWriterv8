from __future__ import annotations

import re
from typing import Any


def append_chapter_draft_version(
    *,
    payload: dict[str, Any],
    packet_id: str,
    updated_at: str,
    source: str,
    note: str,
    manuscript_html: str,
    active_version_id: str | None,
    composition_metadata: dict[str, Any] | None,
    force_new_version: bool,
) -> dict[str, Any]:
    max_chapter_draft_versions = 50
    chapter_draft_versions = list(payload.get("chapter_draft_versions") or [])
    active_version = next(
        (
            version
            for version in chapter_draft_versions
            if version.get("version_id") == active_version_id
        ),
        None,
    )
    active_manuscript_html = ""
    if isinstance(active_version, dict):
        active_manuscript_html = active_version.get("manuscript_html", "")
    should_create_version = bool(manuscript_html) and (
        force_new_version or manuscript_html != active_manuscript_html
    )
    if not should_create_version:
        return payload

    version_sequence = 0
    version_id_pattern = re.compile(rf"CDV-{re.escape(packet_id)}-(\d+)")
    for version in chapter_draft_versions:
        match = version_id_pattern.fullmatch(str(version.get("version_id", "")))
        if match:
            version_sequence = max(version_sequence, int(match.group(1)))

    version_id = f"CDV-{packet_id}-{version_sequence + 1:03d}"
    chapter_draft_versions.append(
        {
            "version_id": version_id,
            "parent_version_id": active_version_id,
            "created_at": updated_at,
            "source": source,
            "freshness_state": payload.get("chapter_freshness_state", "fresh"),
            "note": note,
            "manuscript_html": manuscript_html,
            "composition_run_id": (composition_metadata or {}).get("composition_run_id"),
            "composition_snapshot_id": (composition_metadata or {}).get("composition_snapshot_id"),
            "operation_receipt_id": (composition_metadata or {}).get("operation_receipt_id"),
            "provenance_block_id": (composition_metadata or {}).get("provenance_block_id"),
            "reverted_to_version_id": (composition_metadata or {}).get("reverted_to_version_id"),
        }
    )
    if len(chapter_draft_versions) > max_chapter_draft_versions:
        chapter_draft_versions = chapter_draft_versions[-max_chapter_draft_versions:]

    payload["chapter_draft_versions"] = chapter_draft_versions
    payload["active_chapter_draft_version_id"] = version_id
    return payload
