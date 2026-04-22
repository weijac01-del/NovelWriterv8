from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import Any

from novelwriter.composition.propagation import join_html_segments, split_html_segments

MIGRATION_STATES = {
    "migrated_cleanly",
    "migrated_with_transformation",
    "conflicted",
    "not_migrated",
}


def _tokenize_html(html: str) -> list[str]:
    plain = re.sub(r"<[^>]+>", " ", str(html or ""))
    return [token for token in plain.split() if token.strip()]


def _safe_similarity(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


def _manual_delta_suffix(base: str, manual: str) -> str:
    base_tokens = _tokenize_html(base)
    manual_tokens = _tokenize_html(manual)
    sm = SequenceMatcher(None, base_tokens, manual_tokens, autojunk=False)
    delta: list[str] = []
    for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
        if tag in {"insert", "replace"}:
            delta.extend(manual_tokens[j1:j2])
    return " ".join(delta[:30]).strip()


def resolve_segments_by_reference(
    *,
    html: str,
    segment_references: list[dict[str, Any]],
) -> tuple[dict[str, str], list[str], str | None]:
    html_segments = split_html_segments(html)
    refs = list(segment_references or [])
    if not refs:
        return {}, [], "No durable segment references are available for migration mapping."

    seen_ids: set[str] = set()
    seen_indexes: set[int] = set()
    for ref in refs:
        segment_id = str(ref.get("segment_id") or "").strip()
        block_index = ref.get("block_index")
        if not segment_id:
            return {}, [], "Segment reference is missing segment_id."
        if segment_id in seen_ids:
            return {}, [], f"Duplicate segment_id in durable references: {segment_id}."
        if not isinstance(block_index, int):
            return {}, [], f"Segment {segment_id} is missing an integer block_index."
        if block_index in seen_indexes:
            return {}, [], f"Duplicate block_index in durable references: {block_index}."
        seen_ids.add(segment_id)
        seen_indexes.add(block_index)

    if len(html_segments) != len(refs):
        return (
            {},
            [],
            "Segment/text shape mismatch; paragraph count does not match durable segment references.",
        )

    ordered_refs = sorted(refs, key=lambda item: int(item.get("block_index") or 0))
    mapped: dict[str, str] = {}
    ordered_ids: list[str] = []
    for ref in ordered_refs:
        segment_id = str(ref["segment_id"])
        block_index = int(ref["block_index"])
        if block_index < 0 or block_index >= len(html_segments):
            return {}, [], f"Segment {segment_id} block_index is out of bounds."
        mapped[segment_id] = html_segments[block_index]
        ordered_ids.append(segment_id)

    return mapped, ordered_ids, None


def align_segments_to_known_ids(
    *,
    html: str,
    ordered_segment_ids: list[str],
) -> tuple[dict[str, str], str | None]:
    html_segments = split_html_segments(html)
    if len(html_segments) != len(ordered_segment_ids):
        return (
            {},
            "Regenerated text shape does not match durable segment map; mapping is ambiguous.",
        )
    return {
        segment_id: html_segments[index] for index, segment_id in enumerate(ordered_segment_ids)
    }, None


def migrate_manual_edits(
    *,
    ordered_segment_ids: list[str],
    active_segments: dict[str, str],
    regenerated_segments: dict[str, str],
    ai_base_segments: dict[str, str] | None,
    targeted_segment_ids: set[str],
) -> dict[str, Any]:
    resolved_segments: dict[str, str] = {}
    migration_records: list[dict[str, Any]] = []
    counts = {
        "migrated_cleanly": 0,
        "migrated_with_transformation": 0,
        "conflicted": 0,
        "not_migrated": 0,
    }

    for segment_id in ordered_segment_ids:
        active_seg = active_segments.get(segment_id, "")
        regen_seg = regenerated_segments.get(segment_id, "")
        base_seg = (ai_base_segments or {}).get(segment_id, "")

        if segment_id not in targeted_segment_ids:
            resolved_segments[segment_id] = active_seg or regen_seg
            state = "not_migrated"
            notes = "Untouched segment preserved from active version."
        elif not ai_base_segments:
            resolved_segments[segment_id] = regen_seg
            state = "not_migrated"
            notes = "No AI base available for manual migration."
        elif active_seg == base_seg:
            resolved_segments[segment_id] = regen_seg
            state = "not_migrated"
            notes = "No manual layer detected for targeted segment."
        elif regen_seg == base_seg:
            resolved_segments[segment_id] = active_seg
            state = "migrated_cleanly"
            notes = "Manual layer reapplied cleanly because regenerated segment matched AI base."
        else:
            delta = _manual_delta_suffix(base_seg, active_seg)
            overlap = _safe_similarity(active_seg, regen_seg)
            if delta and overlap >= 0.5 and len(delta.split()) <= 18:
                transformed = regen_seg
                if delta and delta.lower() not in re.sub(r"<[^>]+>", " ", regen_seg).lower():
                    transformed = (
                        regen_seg.replace("</p>", f" {delta}</p>")
                        if "</p>" in regen_seg
                        else f"{regen_seg} {delta}".strip()
                    )
                resolved_segments[segment_id] = transformed
                state = "migrated_with_transformation"
                notes = "Manual delta was transformed into regenerated segment."
            else:
                resolved_segments[segment_id] = active_seg or regen_seg
                state = "conflicted"
                notes = (
                    "Manual and regenerated changes conflict; preserved manual segment for review."
                )

        counts[state] += 1
        migration_records.append(
            {
                "segment_id": segment_id,
                "migration_state": state,
                "notes": notes,
                "source_segment": active_seg,
                "regenerated_segment": regen_seg,
                "resolved_segment": resolved_segments[segment_id],
            }
        )

    return {
        "manuscript_html": join_html_segments(
            [resolved_segments[segment_id] for segment_id in ordered_segment_ids]
        ),
        "migration_records": migration_records,
        "migration_counts": counts,
    }
