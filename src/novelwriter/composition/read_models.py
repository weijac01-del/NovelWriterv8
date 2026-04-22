from __future__ import annotations

from typing import Any


def authorship_mix_for_version(version: dict[str, Any]) -> dict[str, int]:
    """Build a truthful authorship mix from stored chapter-version source metadata.

    For ``revert`` source, returns ``unknown`` because revert lineage cannot be
    resolved without access to all versions.  Use :func:`derive_authorship_mix`
    when the full version list is available.
    """
    source = str(version.get("source") or "manual_authoring")
    if source in {"ai_composition", "ai_refresh"}:
        return {"ai_generated": 1, "human_authored": 0, "unknown": 0}
    if source == "manual_authoring":
        return {"ai_generated": 0, "human_authored": 1, "unknown": 0}
    # revert and any unrecognised source: fail open with unknown
    return {"ai_generated": 0, "human_authored": 0, "unknown": 1}


def _resolve_source_for_version(
    version: dict[str, Any],
    all_versions: list[dict[str, Any]],
    *,
    _depth: int = 0,
) -> str:
    """Resolve the canonical authorship source for a version, following revert lineage.

    Recursion is limited to a single level so that a revert-of-a-revert does not
    walk an arbitrarily long chain.  Any unresolvable revert returns ``"unknown"``.
    """
    source = str(version.get("source") or "manual_authoring")
    if source != "revert" or _depth > 1:
        return source
    reverted_to_id = version.get("reverted_to_version_id")
    if reverted_to_id:
        reverted_to = next(
            (v for v in all_versions if v.get("version_id") == reverted_to_id), None
        )
        if reverted_to is not None:
            return _resolve_source_for_version(reverted_to, all_versions, _depth=_depth + 1)
    # reverted-to version unknown or unresolvable — fail open
    return "unknown"


def _source_to_authorship_mix(resolved_source: str) -> dict[str, int]:
    if resolved_source in {"ai_composition", "ai_refresh"}:
        return {"ai_generated": 1, "human_authored": 0, "unknown": 0}
    if resolved_source == "manual_authoring":
        return {"ai_generated": 0, "human_authored": 1, "unknown": 0}
    return {"ai_generated": 0, "human_authored": 0, "unknown": 1}


def _source_to_authorship_type(resolved_source: str) -> str:
    if resolved_source in {"ai_composition", "ai_refresh"}:
        return "ai_generated"
    if resolved_source == "manual_authoring":
        return "human_authored"
    return "unknown"


def derive_authorship_mix(
    version: dict[str, Any],
    *,
    all_versions: list[dict[str, Any]],
) -> dict[str, int]:
    """Resolve authorship mix for a version, following revert lineage when possible.

    This is the single authoritative derivation path used by both the
    ``provenance-summary`` and ``provenance-records`` endpoints when no stored
    provenance blocks are available for the selected version.
    """
    resolved_source = _resolve_source_for_version(version, all_versions)
    return _source_to_authorship_mix(resolved_source)


def derive_provenance_record_for_version(
    version: dict[str, Any],
    *,
    all_versions: list[dict[str, Any]],
    chapter_id: str,
    project_id: str,
) -> dict[str, Any]:
    """Derive a chapter-level provenance record view from version lineage.

    Used as a truthful fallback when no stored provenance blocks exist for the
    selected version.  The returned record is *derived* (``derived: True``),
    granularity is ``chapter``-level only, and the authorship type reflects the
    actual version source lineage — including revert-lineage resolution.

    Rules:
    - ``manual_authoring``  → ``human_authored``
    - ``ai_composition``    → ``ai_generated``
    - ``ai_refresh``        → ``ai_generated``
    - ``revert`` (resolved) → inherits authorship from the reverted-to version
    - ``revert`` (unresolvable) → ``unknown`` (fail open; no false certainty)
    - any other source      → ``unknown``

    No stored provenance blocks are fabricated.  No span/block overlays are created.
    """
    resolved_source = _resolve_source_for_version(version, all_versions)
    authorship_type = _source_to_authorship_type(resolved_source)
    return {
        "document_type": "manuscript_provenance_record_view",
        "derived": True,
        "version_id": version.get("version_id"),
        "chapter_id": chapter_id,
        "project_id": project_id,
        "authorship_type": authorship_type,
        "granularity": "chapter",
        "operation_receipt_id": version.get("operation_receipt_id"),
        "composition_run_id": version.get("composition_run_id"),
        "composition_snapshot_id": version.get("composition_snapshot_id"),
        "created_at": version.get("created_at"),
        "source": version.get("source"),
        "note": "Derived from chapter draft version lineage; no stored provenance block.",
    }


def authorship_mix_for_provenance_records(
    records: list[dict[str, Any]],
) -> dict[str, int]:
    """Build authorship mix directly from stored provenance records."""
    human_count = 0
    ai_count = 0
    unknown_count = 0
    for record in records:
        authorship_type = str(record.get("authorship_type") or "")
        if authorship_type == "human_authored":
            human_count += 1
        elif authorship_type:
            ai_count += 1
        else:
            unknown_count += 1
    return {"ai_generated": ai_count, "human_authored": human_count, "unknown": unknown_count}


def summarized_granularity(records: list[dict[str, Any]]) -> str:
    """Summarize the observed stored provenance granularity for a version."""
    granularities = {str(record.get("granularity") or "") for record in records if record}
    granularities.discard("")
    if not granularities:
        return "chapter"
    if len(granularities) == 1:
        return next(iter(granularities))
    return "mixed"


def provenance_summary_response(
    *,
    project_id: str,
    chapter_id: str,
    packet_id: str,
    active_version_id: str | None,
    selected_version_id: str,
    version_source: str,
    provenance_granularity: str,
    authorship_mix: dict[str, int],
    operation_family: str | None,
    composition_run_id: str | None,
    composition_snapshot_id: str | None,
    operation_receipt_id: str | None,
    provenance_block_id: str | None,
) -> dict[str, Any]:
    return {
        "project_id": project_id,
        "chapter_id": chapter_id,
        "packet_id": packet_id,
        "active_version_id": active_version_id,
        "selected_version_id": selected_version_id,
        "version_source": version_source,
        "provenance_granularity": provenance_granularity,
        "authorship_mix": authorship_mix,
        "operation_family": operation_family,
        "composition_run_id": composition_run_id,
        "composition_snapshot_id": composition_snapshot_id,
        "operation_receipt_id": operation_receipt_id,
        "provenance_block_id": provenance_block_id,
    }


def provenance_records_response(
    *,
    project_id: str,
    chapter_id: str,
    selected_version_id: str,
    provenance_records: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "project_id": project_id,
        "chapter_id": chapter_id,
        "selected_version_id": selected_version_id,
        "provenance_records": provenance_records,
    }


def operation_receipt_detail_response(
    *,
    project_id: str,
    chapter_id: str,
    selected_version_id: str,
    operation_receipt: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "project_id": project_id,
        "chapter_id": chapter_id,
        "selected_version_id": selected_version_id,
        "operation_receipt": operation_receipt,
    }


def compose_run_lookup_response(
    *,
    run: dict[str, Any],
    snapshot: dict[str, Any] | None,
    lookup_mode: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {**run, "snapshot": snapshot}
    if lookup_mode is not None:
        payload["lookup_mode"] = lookup_mode
    return payload


def compose_chapter_response(
    *,
    run_id: str,
    snapshot_id: str,
    project_id: str,
    chapter_id: str,
    packet_id: str,
    status: str,
    version_id: str | None,
    operation_receipt_id: str,
    initiated_at: str,
    completed_at: str,
    error: str | None,
    writing_studio_path: str | None,
) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "snapshot_id": snapshot_id,
        "project_id": project_id,
        "chapter_id": chapter_id,
        "packet_id": packet_id,
        "status": status,
        "version_id": version_id,
        "operation_receipt_id": operation_receipt_id,
        "initiated_at": initiated_at,
        "completed_at": completed_at,
        "error": error,
        "writing_studio_path": writing_studio_path,
    }


def batch_refresh_run_response(
    *,
    batch_run: dict[str, Any],
    targets: list[dict[str, Any]],
    snapshot: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        **batch_run,
        "snapshot": snapshot,
        "targets": targets,
    }


def batch_refresh_run_lookup_response(
    *,
    batch_run: dict[str, Any],
    targets: list[dict[str, Any]],
    snapshot: dict[str, Any] | None = None,
    lookup_mode: str | None = None,
) -> dict[str, Any]:
    """Build a project-scoped batch refresh run lookup response.

    Follows the same flat payload pattern as chapter-scoped recovery,
    including lookup_mode to indicate whether this is a currently
    running batch or the latest terminal batch.
    """
    payload: dict[str, Any] = {
        **batch_run,
        "snapshot": snapshot,
        "targets": targets,
    }
    if lookup_mode is not None:
        payload["lookup_mode"] = lookup_mode
    return payload


def batch_refresh_preflight_response(
    *,
    project_id: str,
    requested_chapter_ids: list[str],
    requested_count: int,
    eligible_count: int,
    ineligible_count: int,
    eligible_chapter_ids: list[str],
    ineligible: list[dict[str, Any]],
    chapter_preflights: list[dict[str, Any]],
    requires_confirmation: bool,
) -> dict[str, Any]:
    """Build a batch refresh preflight response with per-target truth.

    Reuses single-chapter preflight logic for each selected chapter and
    aggregates eligibility, warnings, and confirmation requirements.
    """
    return {
        "project_id": project_id,
        "requested_chapter_ids": requested_chapter_ids,
        "requested_count": requested_count,
        "eligible_count": eligible_count,
        "ineligible_count": ineligible_count,
        "eligible_chapter_ids": eligible_chapter_ids,
        "ineligible": ineligible,
        "chapter_preflights": chapter_preflights,
        "requires_confirmation": requires_confirmation,
    }


def batch_refresh_preflight_item(
    *,
    chapter_id: str,
    packet_id: str,
    eligible: bool,
    reason: str | None,
    requires_manual_edit_loss_warning: bool,
    manual_word_count: int,
    manual_added_words: int,
    active_version_source: str | None,
    active_version_id: str | None,
    ai_base_version_id: str | None,
) -> dict[str, Any]:
    """Build a single chapter's preflight item within a batch preflight response."""
    return {
        "chapter_id": chapter_id,
        "packet_id": packet_id,
        "eligible": eligible,
        "reason": reason,
        "requires_manual_edit_loss_warning": requires_manual_edit_loss_warning,
        "manual_word_count": manual_word_count,
        "manual_added_words": manual_added_words,
        "active_version_source": active_version_source,
        "active_version_id": active_version_id,
        "ai_base_version_id": ai_base_version_id,
    }


def batch_refresh_launch_response(
    *,
    run_id: str,
    project_id: str,
    status: str,
    initiated_at: str,
    requested_chapter_ids: list[str],
    requested_count: int,
    first_success_chapter_id: str | None,
    writing_studio_path: str | None,
    error: str | None,
) -> dict[str, Any]:
    """Build a batch refresh launch response.

    On success, includes the first successful chapter's ID and the
    writing_studio_path for batch review entry. On failure, includes
    error detail and null writing_studio_path.
    """
    return {
        "run_id": run_id,
        "project_id": project_id,
        "status": status,
        "initiated_at": initiated_at,
        "requested_chapter_ids": requested_chapter_ids,
        "requested_count": requested_count,
        "first_success_chapter_id": first_success_chapter_id,
        "writing_studio_path": writing_studio_path,
        "error": error,
    }
