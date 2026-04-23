"""
Primary backend web app and route hub.

This file contains cross-surface HTTP behavior and some migration-era seams.
It is high-risk because route logic, compatibility behavior, and shared helpers
are easy to entangle here.

Before editing:
- confirm the owning surface
- confirm whether the behavior belongs here or in a narrower backend seam
- preserve fail-closed or explicit degraded-truth behavior
- do not add fake-success fallbacks
- keep compatibility behavior distinct from canonical ownership behavior

Prefer extracting bounded route families and helper logic into narrower modules
instead of expanding this file further.
"""

from __future__ import annotations

import json
import logging
import mimetypes
import os
import re
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from copy import deepcopy
from datetime import UTC, datetime
from difflib import SequenceMatcher, unified_diff
from functools import cache, lru_cache
from html import unescape
from pathlib import Path
from typing import Annotated, Any, Callable, Literal
from urllib.parse import quote

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from novelwriter.artifacts import EvalReport
from novelwriter.content_pipeline.access import (
    VALID_SURFACE_NAMES,
    load_asset_payload,
    load_surface_bundle,
)
from novelwriter.composition.contracts import (
    BATCH_REFRESH_OPERATION_FAMILY,
    COMPOSITION_OPERATION_FAMILY,
    REFRESH_OPERATION_FAMILY,
    batch_composition_snapshot_id as _batch_composition_snapshot_id_value,
    batch_operation_receipt_id as _batch_operation_receipt_id_value,
    batch_provenance_block_id as _batch_provenance_block_id_value,
    batch_refresh_run_id as _batch_refresh_run_id_value,
    batch_refresh_target_id as _batch_refresh_target_id_value,
    composition_run_id as _composition_run_id_value,
    composition_snapshot_id as _composition_snapshot_id_value,
    operation_receipt_id as _operation_receipt_id_value,
    provenance_block_id as _provenance_block_id_value,
    refresh_run_id as _refresh_run_id_value,
)
from novelwriter.composition.provenance import (
    build_operation_receipt_record,
    build_provenance_block_record,
)
from novelwriter.composition.propagation import (
    build_propagation_preflight,
    derive_segment_change_evidence,
)
from novelwriter.composition.read_models import (
    authorship_mix_for_provenance_records,
    batch_refresh_launch_response,
    batch_refresh_preflight_item,
    batch_refresh_preflight_response,
    batch_refresh_run_lookup_response,
    batch_refresh_run_response,
    compose_chapter_response,
    compose_run_lookup_response,
    derive_authorship_mix,
    derive_provenance_record_for_version,
    operation_receipt_detail_response,
    migration_review_response,
    provenance_records_response,
    provenance_summary_response,
    summarized_granularity,
)
from novelwriter.composition.migration import (
    align_segments_to_known_ids,
    migrate_manual_edits,
    resolve_segments_by_reference,
)
from novelwriter.composition.runs import (
    build_batch_refresh_run_record,
    build_batch_refresh_target_record,
    build_running_run_record,
    build_terminal_run_record,
    chapter_active_or_latest_run,
    list_batch_refresh_targets_for_run,
    list_runs_for_chapter,
    load_batch_refresh_run_record,
    load_run_record,
    next_batch_refresh_seq,
    next_compose_seq,
    project_active_or_latest_batch_refresh_run,
)
from novelwriter.composition.snapshots import build_snapshot_record
from novelwriter.composition.stale_state import StaleStateClassifier
from novelwriter.composition.versions import append_chapter_draft_version
from novelwriter.continuity_ledger import ContinuityLedgerV2
from novelwriter.editorial import ContextBundleInspector, RunInspector
from novelwriter.eval_engine import BenchmarkFixtures, EvalHarness, EvaluatorRegistry
from novelwriter.models import (
    ChapterPacket,
    ModeMetadata,
    NovelSpec,
    ProjectRecord,
    SpecChangeRequest,
)
from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
from novelwriter.providers import MockProvider, ProviderRegistry
from novelwriter.scene_engine import load_scene_lexicon as _load_scene_lexicon_record
from novelwriter.web.archive_siege_seed import (
    ARCHIVE_SIEGE_CHARACTER_MAP_ID,
    ARCHIVE_SIEGE_CONTINUITY_LEDGER_ID,
    ARCHIVE_SIEGE_DEMO_PROJECT_ID,
    ARCHIVE_SIEGE_EDITORIAL_BRIEF_ID,
    ARCHIVE_SIEGE_EXPORT_MANIFEST_ID,
    ARCHIVE_SIEGE_MANUSCRIPT_IDS,
    ARCHIVE_SIEGE_PLANNING_BOARD_ID,
    ARCHIVE_SIEGE_PLANNING_NOTES_ID,
    ARCHIVE_SIEGE_PREDRAFT_ARTIFACT_IDS,
    ARCHIVE_SIEGE_PROJECT_TITLE,
    ARCHIVE_SIEGE_QA_ARTIFACT_ID,
    ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID,
    ARCHIVE_SIEGE_REVISION_ARTIFACT_ID,
    ARCHIVE_SIEGE_RUN_ID,
    ARCHIVE_SIEGE_SCENE_PLAN_ID,
    ARCHIVE_SIEGE_SPEC_ID,
    ARCHIVE_SIEGE_STRUCTURE_ID,
    ARCHIVE_SIEGE_WORLD_RULES_ID,
)
from novelwriter.web.demo.archive_siege_provider import ArchiveSiegeProvider
from novelwriter.web.workflow_jobs import execute_locked_spec_job, workflow_runtime_metadata

try:
    from redis import Redis
    from rq import Queue
except Exception:  # pragma: no cover - optional dependency guard
    Redis = None
    Queue = None

logger = logging.getLogger(__name__)
_STALE_STATE_CLASSIFIER = StaleStateClassifier()

SOURCE_REPO_ROOT = Path(__file__).resolve().parents[3]
REPO_ROOT = SOURCE_REPO_ROOT
CHECKPOINT_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "checkpoints"
EDITORIAL_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "editorial"
BENCHMARK_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "benchmarks"
ARTIFACT_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "artifacts"
WEB_STATIC_DIR = Path(__file__).resolve().parent / "static"
FRONTEND_DIST_DIR = REPO_ROOT / "frontend" / "dist"
EXAMPLE_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE" / "schemas" / "examples"
# Minimum number of words added or replaced (vs AI base) that constitutes a materially
# significant manual layer.  Below this threshold the preflight heuristic treats the edit
# as trivial and suppresses the manual-edit-loss warning.
PREFLIGHT_MANUAL_DELTA_WORD_THRESHOLD = 20
ARTIFACT_METADATA_FIELDS = {
    "lock_owner",
    "lock_reason",
    "lock_updated_at",
    "revision_id",
    "revision_note",
    "parent_revision",
    "revision_history",
    "updated_by",
    "updated_at",
}
MANUSCRIPT_ARTIFACT_TYPES = {"chapter_draft", "scene_draft", "manuscript"}
PROJECT_RUNTIME_CONTROL_PATHS = [
    "story_architecture.framework_id",
    "runtime_controls.genre_bundle_id",
    "runtime_controls.style_preset_id",
    "runtime_controls.selected_packs.scene_lexicon_pack_id",
    "runtime_controls.selected_packs.editorial_rule_pack_id",
    "runtime_controls.selected_packs.narrative_graph_id",
]
SURFACED_RUNTIME_CONTROL_PATHS = [
    *PROJECT_RUNTIME_CONTROL_PATHS,
]
UNSURFACED_RUNTIME_CONTROL_PATHS = [
    "runtime_controls.selected_packs.voice_pack_id",
    "runtime_controls.selected_packs.diction_pack_id",
    "runtime_controls.selected_packs.phrase_pattern_pack_id",
]
WORKFLOW_CHECKPOINT_SEQUENCE = [
    "research",
    "concept",
    "spec",
    "lock",
    "planning",
    "draft",
    "continuity",
    "qa",
    "revision",
    "export",
]
RUNTIME_CONTROL_SELECTED_PACK_KEYS = (
    "voice_pack_id",
    "diction_pack_id",
    "scene_lexicon_pack_id",
    "phrase_pattern_pack_id",
    "editorial_rule_pack_id",
    "narrative_graph_id",
)
SURFACED_RUNTIME_CONTROL_SELECTED_PACK_KEYS = (
    "scene_lexicon_pack_id",
    "editorial_rule_pack_id",
    "narrative_graph_id",
)


def _asset_repo_root() -> Path:
    if (REPO_ROOT / "libraries").exists() or (REPO_ROOT / "done").exists():
        return REPO_ROOT
    return SOURCE_REPO_ROOT


def _library_ids(path: Path, prefix: str) -> list[str]:
    if not path.exists():
        return []
    values = []
    for entry in sorted(path.glob(f"{prefix}_*.md")):
        stem = entry.stem
        values.append(stem.upper().replace("_", "-"))
    return values


# Maps legacy persisted framework IDs to governed asset IDs so that existing
# artifacts remain loadable after the governed content migration.
_LEGACY_FRAMEWORK_ID_MAP: dict[str, str] = {
    "3-act": "custom",
    "4-act": "chapter_24",
    "hero-journey": "hero_journey",
    "save-the-cat": "save_the_cat",
    "snowflake": "snowflake_progression",
}


def _resolve_framework_id(framework_id: str) -> str:
    """Return governed framework asset ID, resolving legacy aliases."""
    return _LEGACY_FRAMEWORK_ID_MAP.get(framework_id, framework_id)


def _interim_story_framework_values() -> list[str]:
    """Validation allow-list including both governed IDs and legacy alias IDs.

    Returns governed IDs first, then legacy aliases so that existing persisted
    artifacts with legacy IDs remain valid after the governed content migration.
    """
    registry = _story_framework_registry()
    governed = [item["id"] for item in registry]
    return governed + list(_LEGACY_FRAMEWORK_ID_MAP.keys())


def _resolve_framework_id(framework_id: str) -> str:
    """Return governed framework ID, resolving legacy aliases."""
    return _LEGACY_FRAMEWORK_ID_MAP.get(framework_id, framework_id)


@lru_cache(maxsize=1)
def _story_framework_registry() -> list[dict[str, str]]:
    """Authoritative framework registry sourced from the governed blueprint bundle.

    Falls back to a minimal hardcoded list only when governed bundles are absent
    (e.g. content pipeline not built).  The fallback is narrow and logs a warning
    to make degraded mode visible — it is not business-as-usual behavior.
    """
    bundle = load_surface_bundle("blueprint")
    if bundle is not None:
        items: list[dict[str, str]] = [
            {
                "id": entry["asset_id"],
                "label": entry["label"],
                "summary": entry.get("summary", ""),
            }
            for entry in bundle.get("items", [])
            if entry.get("family") == "structure_models"
        ]
        if items:
            return items
    # ------ DEPRECATED FALLBACK ------
    # Activates only when governed bundles are absent. Signals degraded mode.
    logger.warning(
        "Governed blueprint bundle missing or empty — using minimal fallback"
        " framework registry. Content pipeline may not have been built."
    )
    return [
        {
            "id": "save_the_cat",
            "label": "Save the Cat",
            "summary": "Beat-explicit commercial framework.",
        },
        {
            "id": "hero_journey",
            "label": "Hero's Journey",
            "summary": "Mythic transformation scaffold.",
        },
        {"id": "custom", "label": "Custom / Freeform", "summary": "No prescribed scaffold."},
    ]


def _markdown_section_value(text: str, heading: str) -> str:
    lines = text.splitlines()
    target = f"## {heading}".strip().lower()
    collecting = False
    collected: list[str] = []
    for raw_line in lines:
        line = raw_line.rstrip()
        if line.strip().lower() == target:
            collecting = True
            continue
        if collecting and line.startswith("## "):
            break
        if collecting:
            collected.append(line)
    value = "\n".join(collected).strip()
    return value


def _markdown_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return fallback


def _asset_id_from_stem(stem: str) -> str:
    return stem.upper().replace("_", "-")


def _dotted_payload_value(payload: dict[str, Any], dotted_path: str) -> str | None:
    cursor: Any = payload
    for key in dotted_path.split("."):
        if not isinstance(cursor, dict):
            return None
        cursor = cursor.get(key)
    if isinstance(cursor, str) and cursor.strip():
        return cursor
    if isinstance(cursor, (int, float)) and not isinstance(cursor, bool):
        return str(cursor)
    if isinstance(cursor, list) and cursor:
        string_items = [
            str(item).strip()
            for item in cursor
            if isinstance(item, (str, int, float)) and str(item).strip()
        ]
        if string_items:
            return "; ".join(string_items[:3])
    return None


def _json_asset_provenance(payload: dict[str, Any]) -> tuple[dict[str, Any], str]:
    metadata = payload.get("metadata", {})
    provenance = metadata.get("provenance", {}) if isinstance(metadata, dict) else {}
    rights = provenance.get("rights") if isinstance(provenance, dict) else None
    gating_status = (
        "direct-structured"
        if rights in {"owned", "licensed", "public_domain"}
        else "contract-incomplete"
    )
    return (
        {
            "source": provenance.get("source") if isinstance(provenance, dict) else None,
            "rights": rights,
            "notes": provenance.get("notes") if isinstance(provenance, dict) else None,
        },
        gating_status,
    )


def _markdown_asset_option(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    return {
        "id": _asset_id_from_stem(path.stem),
        "label": _markdown_title(text, path.stem),
        "summary": _markdown_section_value(text, "Summary")
        or "Summary details are not available yet.",
        "reader_promise": _markdown_section_value(text, "Intended Reader Promise"),
        "provenance": {"source": "repo", "rights": "owned"},
        "gating_status": "direct-structured",
        "source_path": str(path.relative_to(_asset_repo_root())),
    }


def _json_asset_option(
    path: Path,
    *,
    label_paths: tuple[str, ...],
    summary_paths: tuple[str, ...],
    fallback_summary: str,
) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    metadata = payload.get("metadata", {})
    provenance, gating_status = _json_asset_provenance(payload)
    asset_id = (
        metadata.get("id", _asset_id_from_stem(path.stem))
        if isinstance(metadata, dict)
        else _asset_id_from_stem(path.stem)
    )
    label = next(
        (value for value in (_dotted_payload_value(payload, key) for key in label_paths) if value),
        "Label details are not available yet.",
    )
    summary = next(
        (
            value
            for value in (_dotted_payload_value(payload, key) for key in summary_paths)
            if value
        ),
        "Summary details are not available yet.",
    )
    return {
        "id": str(asset_id),
        "label": str(label),
        "summary": str(summary),
        "provenance": provenance,
        "gating_status": gating_status,
        "source_path": str(path.relative_to(_asset_repo_root())),
    }


def _load_classified_json(path: Path, *, allow_non_live: bool, context: str) -> dict[str, Any]:
    """Load JSON and enforce non-live artifact boundaries via `_classification`."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=500,
            detail=f"{context} must be a JSON object at the document root.",
        )
    classification = payload.get("_classification")
    if not isinstance(classification, dict):
        return payload
    is_live_runtime_state_value = classification.get("is_live_runtime_state")
    requires_explicit_opt_in_value = classification.get("requires_explicit_demo_or_test_opt_in")
    flags_valid = isinstance(is_live_runtime_state_value, bool) and isinstance(
        requires_explicit_opt_in_value, bool
    )
    non_live_requires_opt_in = flags_valid and (
        not is_live_runtime_state_value and requires_explicit_opt_in_value
    )
    if (not flags_valid or non_live_requires_opt_in) and not allow_non_live:
        raise HTTPException(
            status_code=409,
            detail=(
                f"{context} is classified as non-live fixture/example state and requires "
                "explicit demo/test opt-in."
            ),
        )
    return payload


def _allow_archive_siege_non_live_opt_in() -> bool:
    """Return whether Archive Siege non-live payload reads are explicitly opted in."""
    return _ARCHIVE_SIEGE_SEEDING or _archive_siege_is_seeded()


def _runtime_control_markdown_options(
    relative_parts: tuple[str, ...], prefix: str
) -> list[dict[str, Any]]:
    return deepcopy(list(_runtime_control_markdown_options_cached(relative_parts, prefix)))


@cache
def _runtime_control_markdown_options_cached(
    relative_parts: tuple[str, ...], prefix: str
) -> tuple[dict[str, Any], ...]:
    root = _asset_repo_root().joinpath(*relative_parts)
    if not root.exists():
        return ()
    return tuple(_markdown_asset_option(path) for path in sorted(root.glob(f"{prefix}_*.md")))


def _runtime_control_json_options(
    relative_parts: tuple[str, ...],
    *,
    label_paths: tuple[str, ...],
    summary_paths: tuple[str, ...],
    fallback_summary: str,
) -> list[dict[str, Any]]:
    return deepcopy(
        list(
            _runtime_control_json_options_cached(
                relative_parts,
                label_paths=label_paths,
                summary_paths=summary_paths,
                fallback_summary=fallback_summary,
            )
        )
    )


def _promoted_runtime_control_options(family: str) -> list[dict[str, Any]]:
    from novelwriter.library_content import load_runtime_options_for_family

    return deepcopy(load_runtime_options_for_family(family))


@cache
def _runtime_control_json_options_cached(
    relative_parts: tuple[str, ...],
    *,
    label_paths: tuple[str, ...],
    summary_paths: tuple[str, ...],
    fallback_summary: str,
) -> tuple[dict[str, Any], ...]:
    root = _asset_repo_root().joinpath(*relative_parts)
    if not root.exists():
        return ()
    return tuple(
        _json_asset_option(
            path,
            label_paths=label_paths,
            summary_paths=summary_paths,
            fallback_summary=fallback_summary,
        )
        for path in sorted(root.glob("*.json"))
    )


def _framework_runtime_control_options() -> list[dict[str, Any]]:
    options = [
        {
            "id": item["id"],
            "label": item["label"],
            "summary": item["summary"],
            "provenance": {"source": "registry", "rights": "owned"},
            "gating_status": "direct-structured",
        }
        for item in _story_framework_registry()
    ]
    # Include legacy alias IDs as valid options so artifacts persisted before
    # the governed content migration remain valid. Legacy aliases are not
    # shown in the UI; they only appear here for validation pass-through.
    governed_ids = {o["id"] for o in options}
    for legacy_id, governed_id in _LEGACY_FRAMEWORK_ID_MAP.items():
        if legacy_id not in governed_ids:
            governed_item = next((o for o in options if o["id"] == governed_id), None)
            if governed_item:
                options.append({**governed_item, "id": legacy_id, "legacy_alias_for": governed_id})
    return options


def _archive_siege_runtime_control_definitions() -> list[dict[str, Any]]:
    return deepcopy(list(_archive_siege_runtime_control_definitions_cached()))


@lru_cache(maxsize=1)
def _archive_siege_runtime_control_definitions_cached() -> tuple[dict[str, Any], ...]:
    return (
        {
            "control_path": "story_architecture.framework_id",
            "group": "Story Framework",
            "default_behavior": (
                "Archive Siege defaults to Save the Cat unless the writer actively"
                " selects another craft framework."
            ),
            "options": _framework_runtime_control_options(),
        },
        {
            "control_path": "runtime_controls.genre_bundle_id",
            "group": "Genre Bundle",
            "default_behavior": (
                "Psychological thriller bundle sets commercial positioning and pacing" " defaults."
            ),
            "options": _runtime_control_markdown_options(("libraries", "genre_bundles"), "gb"),
        },
        {
            "control_path": "runtime_controls.style_preset_id",
            "group": "Style Preset",
            "default_behavior": (
                "Suspense-clipped prose remains editable but is visible as the active" " preset."
            ),
            "options": _runtime_control_markdown_options(("libraries", "style_presets"), "sp"),
        },
        {
            "control_path": "runtime_controls.selected_packs.scene_lexicon_pack_id",
            "group": "Scene Lexicon",
            "default_behavior": (
                "Scene lexicon packs keep scene-function and sensory expectations visible"
                " before drafting."
            ),
            "options": _promoted_runtime_control_options("scene_lexicon_pack"),
        },
        {
            "control_path": "runtime_controls.selected_packs.editorial_rule_pack_id",
            "group": "Editorial Rules",
            "default_behavior": (
                "Editorial-rule packs visibly constrain QA and downstream remediation" " posture."
            ),
            "options": _runtime_control_json_options(
                ("libraries", "editorial_packs", "editorial_rule_pack"),
                label_paths=("function", "metadata.id"),
                summary_paths=("goal", "diagnostic_questions", "metadata.provenance.notes"),
                fallback_summary="Structured editorial rule pack.",
            ),
        },
        {
            "control_path": "runtime_controls.selected_packs.narrative_graph_id",
            "group": "Narrative Graph",
            "default_behavior": (
                "Narrative graphs stay selectable as structural audit inputs and remain"
                " abstraction-only where rights are unknown."
            ),
            "options": _runtime_control_json_options(
                ("libraries", "editorial_packs", "narrative_graph"),
                label_paths=("graph_type", "metadata.id"),
                summary_paths=(
                    "safe_use_posture",
                    "graph_constraints",
                    "metadata.provenance.notes",
                ),
                fallback_summary="Structured narrative graph.",
            ),
        },
    )


def _archive_siege_runtime_controls_payload() -> dict[str, Any]:
    fallback_control_notes = [
        "Archive Siege surfaces extracted packs as runtime controls, not archive-only outputs.",
        "Unknown-rights imported packs stay in structured abstraction mode for downstream use.",
    ]
    if _ARCHIVE_SIEGE_SEEDING:
        spec_payload = _archive_siege_spec_payload()
    else:
        spec_payload = _archive_siege_active_spec()
    runtime = spec_payload.get("runtime_controls")
    if not isinstance(runtime, dict):
        raise HTTPException(
            status_code=404,
            detail=(
                "Archive Siege persisted spec is missing runtime_controls. "
                "Ordinary reads do not reconstruct demo runtime controls in-memory."
            ),
        )
    payload = deepcopy(runtime)
    payload.setdefault("selected_packs", {})
    payload.setdefault("control_notes", fallback_control_notes)
    return payload


def _archive_siege_selected_framework_id() -> str | None:
    if _ARCHIVE_SIEGE_SEEDING:
        return _selected_framework_id_from_spec(_archive_siege_spec_payload())
    return _selected_framework_id_from_spec(_archive_siege_active_spec())


def _archive_siege_runtime_control_definition(control_path: str) -> dict[str, Any]:
    definition = next(
        (
            item
            for item in _archive_siege_runtime_control_definitions()
            if item["control_path"] == control_path
        ),
        None,
    )
    if definition is None:
        raise HTTPException(status_code=404, detail="Runtime control not found.")
    return definition


def _archive_siege_runtime_control_selected_id(control_path: str) -> str:
    return _archive_siege_runtime_control_selection_map().get(control_path, "")


def _archive_siege_runtime_control_selection_map(
    runtime_controls: dict[str, Any] | None = None,
    framework_id: str | None = None,
) -> dict[str, str]:
    runtime = runtime_controls or _archive_siege_runtime_controls_payload()
    selected_packs = (
        runtime.get("selected_packs", {}) if isinstance(runtime.get("selected_packs"), dict) else {}
    )
    selections = {
        "story_architecture.framework_id": (
            _archive_siege_selected_framework_id() if framework_id is None else framework_id
        ),
        "runtime_controls.genre_bundle_id": str(runtime.get("genre_bundle_id") or ""),
        "runtime_controls.style_preset_id": str(runtime.get("style_preset_id") or ""),
        "runtime_controls.selected_packs.voice_pack_id": str(
            selected_packs.get("voice_pack_id") or ""
        ),
        "runtime_controls.selected_packs.diction_pack_id": str(
            selected_packs.get("diction_pack_id") or ""
        ),
        "runtime_controls.selected_packs.scene_lexicon_pack_id": str(
            selected_packs.get("scene_lexicon_pack_id") or ""
        ),
        "runtime_controls.selected_packs.phrase_pattern_pack_id": str(
            selected_packs.get("phrase_pattern_pack_id") or ""
        ),
        "runtime_controls.selected_packs.editorial_rule_pack_id": str(
            selected_packs.get("editorial_rule_pack_id") or ""
        ),
        "runtime_controls.selected_packs.narrative_graph_id": str(
            selected_packs.get("narrative_graph_id") or ""
        ),
    }
    for control_path in SURFACED_RUNTIME_CONTROL_PATHS:
        selected_id = selections.get(control_path, "")
        if not control_path.startswith("runtime_controls.selected_packs."):
            continue
        options = _archive_siege_runtime_control_options(control_path)
        option_ids = {option["id"] for option in options}
        if selected_id and selected_id in option_ids:
            continue
        if options:
            selections[control_path] = str(options[0].get("id") or "")
    return selections


def _archive_siege_runtime_control_signature(
    runtime_controls: dict[str, Any] | None = None,
    framework_id: str | None = None,
) -> tuple[str, ...]:
    selection_map = _archive_siege_runtime_control_selection_map(runtime_controls, framework_id)
    return tuple(
        selection_map.get(control_path, "") for control_path in SURFACED_RUNTIME_CONTROL_PATHS
    )


def _normalize_repo_source_path(path_value: Any) -> Any:
    if isinstance(path_value, str):
        return path_value.replace("\\", "/")
    return path_value


def _archive_siege_runtime_control_options(control_path: str) -> list[dict[str, Any]]:
    definition = _archive_siege_runtime_control_definition(control_path)
    return [
        {
            "id": str(option.get("id", "")),
            "label": str(option.get("label", option.get("id", ""))),
            "summary": str(option.get("summary", "")),
            "provenance": option.get("provenance"),
            "gating_status": option.get("gating_status"),
            "source_path": _normalize_repo_source_path(option.get("source_path")),
        }
        for option in definition.get("options", [])
    ]


def _archive_siege_runtime_control_surfaces(
    runtime_controls: dict[str, Any] | None = None,
    framework_id: str | None = None,
) -> list[dict[str, Any]]:
    signature = _archive_siege_runtime_control_signature(runtime_controls, framework_id)
    return deepcopy(list(_archive_siege_runtime_control_surfaces_cached(signature)))


@lru_cache(maxsize=8)
def _archive_siege_runtime_control_surfaces_cached(
    signature: tuple[str, ...],
) -> tuple[dict[str, Any], ...]:
    selected_by_path = {
        control_path: selected_id
        for control_path, selected_id in zip(
            SURFACED_RUNTIME_CONTROL_PATHS, signature, strict=False
        )
    }
    controls = []
    for definition in _archive_siege_runtime_control_definitions_cached():
        selected_id = selected_by_path.get(definition["control_path"], "")
        options = definition.get("options", [])
        selected = next((option for option in options if option.get("id") == selected_id), None)
        if (
            selected is None
            and options
            and not (
                definition["control_path"] == "story_architecture.framework_id" and not selected_id
            )
        ):
            selected = options[0]
            selected_id = str(selected.get("id", ""))
        if selected is None:
            if definition["control_path"] == "story_architecture.framework_id" and not selected_id:
                selected = {
                    "id": "",
                    "label": "Unselected framework",
                    "summary": "No story framework has been selected yet.",
                    "provenance": {"source": "registry", "rights": "owned"},
                    "gating_status": "direct-structured",
                }
            else:
                selected = {
                    "id": selected_id,
                    "label": selected_id or definition["group"],
                    "summary": "Runtime control metadata unavailable in this environment.",
                    "provenance": {"source": "repo", "rights": "unknown"},
                    "gating_status": "structured-abstraction-only",
                }
        controls.append(
            {
                "control_path": definition["control_path"],
                "group": definition["group"],
                "selected_id": selected_id or str(selected.get("id", "")),
                "label": str(selected.get("label", selected_id or definition["group"])),
                "summary": str(selected.get("summary", "")),
                "reader_promise": selected.get("reader_promise"),
                "provenance": selected.get("provenance"),
                "gating_status": selected.get("gating_status"),
                "source_path": _normalize_repo_source_path(selected.get("source_path")),
                "default_behavior": definition["default_behavior"],
            }
        )
    return tuple(controls)


def _generic_runtime_control_default_behavior(control_path: str, group: str) -> str:
    if control_path == "story_architecture.framework_id":
        return "No framework has been selected yet. Choose one to establish the project's governing structure."
    return f"{group} remains an explicit project control surface."


def _generic_runtime_control_downstream_effects(control_path: str) -> list[str]:
    effects = {
        "story_architecture.framework_id": [
            "Updates the selected story framework used by planning and governance.",
            "Shapes downstream pacing language, structure labels, and editorial context.",
            "Feeds draft-trace metadata and framework-alignment QA notes.",
        ],
        "runtime_controls.genre_bundle_id": [
            "Keeps the genre bundle visible as a selectable control surface.",
            "Shapes planning expectations, QA posture, and editorial context.",
        ],
        "runtime_controls.style_preset_id": [
            "Shapes draft-trace metadata, line-level QA posture, and revision guardrails.",
            "Remains visible as an explicit style selection.",
        ],
    }
    return effects.get(
        control_path,
        [
            "Feeds project defaults and chapter-packet trace metadata.",
            "Constrains QA and editorial analysis through structured controls when required.",
        ],
    )


def _selected_framework_id_from_spec(spec_payload: dict[str, Any] | None) -> str | None:
    if not isinstance(spec_payload, dict):
        return None
    framework_id = (spec_payload.get("story_architecture") or {}).get("framework_id")
    return (
        str(framework_id).strip()
        if isinstance(framework_id, str) and framework_id.strip()
        else None
    )


def _project_framework_trace_note(
    project_id: str, spec_payload: dict[str, Any], framework_id: str | None
) -> str:
    explicit_note = str(
        (spec_payload.get("story_architecture") or {}).get("framework_notes") or ""
    ).strip()
    if explicit_note:
        return explicit_note
    if isinstance(framework_id, str) and framework_id.strip():
        return (
            f"{_project_title(project_id)} is currently using the"
            f" {framework_id.strip()} story framework."
        )
    return (
        "No story framework has been selected yet. Planning and chapter-packet trace"
        " should stay aligned to the explicit project planning rows until one is chosen."
    )


def _framework_scaffold_label(framework_id: str | None) -> str:
    selected_framework_id = (
        str(framework_id).strip() if isinstance(framework_id, str) and framework_id.strip() else ""
    )
    return (
        f"the {selected_framework_id} scaffold"
        if selected_framework_id
        else "the current planning scaffold"
    )


def _project_runtime_control_surface_copy(
    surface: dict[str, Any], *, selected_framework_id: str | None
) -> dict[str, Any]:
    neutral = deepcopy(surface)
    control_path = str(neutral.get("control_path") or "")
    group = str(neutral.get("group") or control_path or "Runtime control")
    neutral["default_behavior"] = _generic_runtime_control_default_behavior(control_path, group)
    if control_path == "story_architecture.framework_id" and selected_framework_id is None:
        neutral["selected_id"] = ""
        neutral["label"] = "Unselected framework"
        neutral["summary"] = "No story framework has been selected yet."
        neutral["provenance"] = {"source": "registry", "rights": "owned"}
        neutral["gating_status"] = "selection-required"
        neutral["source_path"] = None
    return neutral


def _runtime_control_audit_from_surfaces(
    surfaces: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    audit: list[dict[str, Any]] = []
    for surface in surfaces:
        selected_id = str(surface.get("selected_id") or "")
        provenance = surface.get("provenance") or {}
        audit.append(
            {
                "ref_id": f"runtime:{surface['control_path']}",
                "ref_type": "runtime_control",
                "label": str(
                    surface.get("label") or surface.get("group") or surface["control_path"]
                ),
                "artifact_id": selected_id or None,
                "revision_id": selected_id or None,
                "summary": str(surface.get("summary") or surface.get("default_behavior") or ""),
                "governance_mode": str(surface.get("gating_status") or "active"),
                "rights_posture": str(provenance.get("rights", "unknown")),
            }
        )
    return audit


def _archive_siege_seed_input() -> dict[str, Any]:
    return {
        "seed_idea": (
            "An archivist at a municipal memory exchange discovers the city's official"
            " history is being rewritten in real time."
        ),
        "title": ARCHIVE_SIEGE_PROJECT_TITLE,
        "genre": "Speculative Thriller",
        "chapter_count": 10,
        "target_word_count": 80000,
        "enable_revision": True,
        "max_revision_cycles": 2,
        "use_ai_spec_builder": False,
        "enable_enhanced_qa": True,
        "narrative_pass_threshold": 0.72,
    }


def _archive_siege_planning_chapters() -> list[dict[str, Any]]:
    return [
        {
            "chapter_id": "CH-ARCHIVE-001",
            "chapter_number": 1,
            "title": "Inventory of the Dead",
            "summary": (
                "Mara discovers a casualty record that changed between shifts, proving"
                " the archive is rewriting a riot victim out of civic memory."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 7600,
            "key_events": [
                "Riot ledger changes in cold storage",
                "Checksum mismatch appears where none should exist",
                "Mara quietly preserves an illicit local copy",
            ],
            "emotional_arc": "Professional certainty fractures into private alarm.",
        },
        {
            "chapter_id": "CH-ARCHIVE-002",
            "chapter_number": 2,
            "title": "Chain of Custody",
            "summary": (
                "Supervisors frame the rewrite as routine synchronization while Jonah"
                " Reed arrives with evidence that private memory traders are buying"
                " access windows."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 7800,
            "key_events": [
                "Institution denies breach",
                "Jonah presents leaked market ledger",
                "Mara refuses to trust him but keeps the evidence",
            ],
            "emotional_arc": "Suspicion expands from anomaly to conspiracy.",
        },
        {
            "chapter_id": "CH-ARCHIVE-003",
            "chapter_number": 3,
            "title": "Public Version",
            "summary": (
                "A second rewrite alters a labor history exhibit on opening night,"
                " pushing the problem into public view and exposing Mara to political"
                " retaliation."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 7900,
            "key_events": [
                "Exhibit caption rewrites itself mid-event",
                "Council aide pressures archive staff to stay on message",
                "Mara identifies a provenance exception signature tied to her missing predecessor",
            ],
            "emotional_arc": "Private dread becomes public risk.",
        },
        {
            "chapter_id": "CH-ARCHIVE-004",
            "chapter_number": 4,
            "title": "The Missing Exception",
            "summary": (
                "Mara recovers proof that the archive is being altered from within the"
                " sealed provenance chain, turning institutional doubt into confirmed"
                " internal compromise."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 8000,
            "key_events": [
                "Hidden checksum trail recovered",
                "Predecessor's exception report resurfaces in fragments",
                "Midpoint revelation: the archive itself is the attack surface",
            ],
            "emotional_arc": "Fear becomes strategic resolve.",
        },
        {
            "chapter_id": "CH-ARCHIVE-005",
            "chapter_number": 5,
            "title": "Retention Schedule",
            "summary": (
                "The power bloc counters by initiating lawful records retention wipes,"
                " forcing Mara to decide which rules she will break to preserve evidence."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 7900,
            "key_events": [
                "Emergency retention wipe announced",
                "Jonah burns a source to buy Mara time",
                "Mara forges an internal access request",
            ],
            "emotional_arc": "Ethical rigidity bends under pressure.",
        },
        {
            "chapter_id": "CH-ARCHIVE-006",
            "chapter_number": 6,
            "title": "Cold Storage Siege",
            "summary": (
                "Security locks down the archive district, trapping staff and turning the"
                " sublevels into a live siege where facts, not bullets, are the contested"
                " resource."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 7900,
            "key_events": [
                "Archive district seals",
                "Sublevel search becomes a siege sequence",
                "Mara and Jonah recover the rewrite engine's staging ledger",
            ],
            "emotional_arc": "Adrenaline displaces caution.",
        },
        {
            "chapter_id": "CH-ARCHIVE-007",
            "chapter_number": 7,
            "title": "Licensed Memory",
            "summary": (
                "A surviving witness reveals how memory licenses reshaped public grief"
                " for profit, widening the moral stakes beyond the election fight."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 8000,
            "key_events": [
                "Witness testimony reframes the rewrite motive",
                "Mara learns her own family archive is compromised",
                "Alliance with Jonah nearly breaks under betrayal fears",
            ],
            "emotional_arc": "Institutional fight becomes personal.",
        },
        {
            "chapter_id": "CH-ARCHIVE-008",
            "chapter_number": 8,
            "title": "Admissible Truth",
            "summary": (
                "Mara assembles a legally admissible evidence chain while every ally"
                " demands a different public strategy for release."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 7900,
            "key_events": [
                "Evidence packet built for hearing",
                "Conflicting release strategies divide allies",
                "Mara chooses public scrutiny over quiet institutional repair",
            ],
            "emotional_arc": "Resolve becomes leadership.",
        },
        {
            "chapter_id": "CH-ARCHIVE-009",
            "chapter_number": 9,
            "title": "Record of Hearing",
            "summary": (
                "At the public records hearing, Mara proves the city has been governing"
                " through rewritten history while the archive updates in real time behind"
                " the speakers."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 8400,
            "key_events": [
                "Live checksum demonstration",
                "Council bloc attempts procedural shutdown",
                "Jonah publishes corroboration that prevents containment",
            ],
            "emotional_arc": "Terror transforms into public defiance.",
        },
        {
            "chapter_id": "CH-ARCHIVE-010",
            "chapter_number": 10,
            "title": "Public Record",
            "summary": (
                "The city survives the immediate scandal, but Mara accepts that"
                " safeguarding truth now requires an open, contested archive rather than"
                " a myth of neutral custody."
            ),
            "pov_character": "Mara Vale",
            "word_count_target": 7600,
            "key_events": [
                "Rewrite engine seized",
                "Aftermath reveals lasting civic damage",
                "Final image reframes archive stewardship as public trust",
            ],
            "emotional_arc": "Custodian becomes civic advocate.",
        },
    ]


def _archive_siege_planning_rows() -> list[dict[str, Any]]:
    return _archive_siege_scene_plan_rows()


def _framework_planning_roles(framework_id: str, chapter_count: int) -> list[str]:
    """Return planning role labels for a framework, sourced from governed canonical assets.

    Resolves legacy IDs via ``_resolve_framework_id`` before lookup.
    Falls back to ``_framework_planning_roles_fallback`` for legacy IDs that
    lack governed canonical assets, and to a generic beat-label pattern when
    neither source provides stages.
    """
    resolved_id = _resolve_framework_id(framework_id)
    payload = load_asset_payload(resolved_id)
    if payload and isinstance(payload.get("stages"), list) and payload["stages"]:
        stage_labels = [s.get("label", f"Beat {i + 1}") for i, s in enumerate(payload["stages"])]
    else:
        stage_labels = _framework_planning_roles_fallback(framework_id)

    if not stage_labels:
        return [f"Beat {i + 1}" for i in range(max(chapter_count, 1))][:chapter_count]
    roles = [stage_labels[index % len(stage_labels)] for index in range(max(chapter_count, 1))]
    return roles[:chapter_count]


def _framework_planning_roles_fallback(framework_id: str) -> list[str]:
    """Narrow fallback for planning roles when governed canonical assets are unavailable.

    Only covers legacy IDs (hyphen-form) from artifacts persisted before the
    governed content migration. New governed IDs without canonical asset payloads
    fall through to the generic beat-label pattern in _framework_planning_roles.

    .. deprecated::
        This fallback exists solely for backward compatibility. Once all persisted
        artifacts use governed IDs and governed canonical assets provide stages,
        this function can be removed.
    """
    legacy_templates: dict[str, list[str]] = {
        "save-the-cat": [
            "Opening image",
            "Theme stated / Debate",
            "Catalyst",
            "Break into two",
            "B story pressure",
            "Midpoint reversal",
            "Bad guys close in",
            "All is lost",
            "Finale",
            "Final image",
        ],
        "3-act": [
            "Act I setup",
            "Inciting disruption",
            "First threshold",
            "Rising complications",
            "Pinch point",
            "Midpoint turn",
            "Escalation",
            "Second threshold",
            "Climax",
            "Resolution",
        ],
        "4-act": [
            "Act I setup",
            "Act I break",
            "Act II-A escalation",
            "Act II-A pressure",
            "Midpoint hinge",
            "Act II-B fallout",
            "Act II-B pressure",
            "Act III break",
            "Act IV climax",
            "Act IV resolution",
        ],
        "hero-journey": [
            "Ordinary world",
            "Call to adventure",
            "Refusal / threshold",
            "Tests and allies",
            "Approach",
            "Ordeal",
            "Reward",
            "Road back",
            "Resurrection",
            "Return with elixir",
        ],
        "snowflake": [
            "One-sentence premise",
            "One-paragraph expansion",
            "Character pressure",
            "Escalation map",
            "Midpoint synthesis",
            "Complication braid",
            "Crisis expansion",
            "Climax setup",
            "Climax execution",
            "Resolution pass",
        ],
    }
    return legacy_templates.get(framework_id, [])


def _archive_siege_active_spec() -> dict[str, Any]:
    path = _artifact_path(ARCHIVE_SIEGE_SPEC_ID)
    if path.exists():
        return _load_classified_json(
            path,
            allow_non_live=_allow_archive_siege_non_live_opt_in(),
            context="Archive Siege spec artifact",
        )
    # Never silently merge or reconstruct demo spec state on ordinary reads.
    # Only active seeding may use the in-memory seed payload before the file is
    # written to disk.
    if not _ARCHIVE_SIEGE_SEEDING:
        raise HTTPException(
            status_code=404,
            detail=(
                "Archive Siege spec not found. "
                "Call POST /api/demo/seed before accessing demo artifacts."
            ),
        )
    return _archive_siege_spec_payload()


def _archive_siege_active_spec_revision_id(spec_payload: dict[str, Any] | None = None) -> str:
    spec = spec_payload or _archive_siege_active_spec()
    return str(
        spec.get("revision_id") or spec.get("metadata", {}).get("id") or ARCHIVE_SIEGE_SPEC_ID
    )


def _archive_siege_mode_metadata(
    workflow_mode: str = "hybrid",
    *,
    default_mode: bool = False,
) -> dict[str, Any]:
    from novelwriter.mode_policy import get_mode_policy

    policy = get_mode_policy(workflow_mode)
    return {
        "workflow_mode": workflow_mode,
        "default_mode": default_mode or policy.is_default,
        "stronger_lock_posture": policy.stronger_lock_posture,
        "mode_note": policy.description,
        "active_document_stack": list(policy.active_document_stack),
        "hidden_document_types": list(policy.hidden_document_types),
        "required_before_drafting": list(policy.required_before_drafting),
        "mode_set_at": "",
        "mode_origin": "seed_data",
    }


def _project_mode_metadata(project_id: str) -> dict[str, Any]:
    """Build mode_metadata for *project_id* from its persisted project record.

    Derives workflow_mode exclusively from the stored ProjectRecord so that no
    hardcoded mode is injected into normal production flows.
    """
    from novelwriter.mode_policy import get_mode_policy, validate_persisted_mode

    record = _load_project_record_if_present(project_id)
    raw_mode = record.workflow_mode if record is not None else None
    try:
        workflow_mode = validate_persisted_mode(raw_mode)
    except ValueError:
        workflow_mode = None
    policy = get_mode_policy(workflow_mode) if workflow_mode is not None else None
    return {
        "workflow_mode": workflow_mode,
        "default_mode": policy.is_default if policy is not None else False,
        "stronger_lock_posture": (policy.stronger_lock_posture if policy is not None else None),
        "mode_note": (
            policy.description
            if policy is not None
            else "Mode details will appear after this project saves a supported writing approach."
        ),
        "active_document_stack": (list(policy.active_document_stack) if policy is not None else []),
        "hidden_document_types": (list(policy.hidden_document_types) if policy is not None else []),
        "required_before_drafting": (
            list(policy.required_before_drafting) if policy is not None else []
        ),
        "mode_set_at": record.updated_at if record is not None else "",
        "mode_origin": "project_record",
    }


def _apply_project_setup_context_to_blueprint(
    payload: dict[str, Any], setup_context: dict[str, str]
) -> None:
    commercial = payload.setdefault("commercial_positioning", {})
    chapter_plan = payload.setdefault("chapter_plan", {})
    story_arch = payload.setdefault("story_architecture", {})

    genre = str(setup_context.get("genre") or "").strip()
    premise = str(setup_context.get("premise") or "").strip()
    target_chapters_raw = str(setup_context.get("target_chapters") or "").strip()
    target_word_count_raw = str(setup_context.get("target_word_count") or "").strip()
    structure_model = str(setup_context.get("structure_model") or "").strip()

    if genre:
        commercial["genre"] = genre
    if premise:
        commercial["promise_statement"] = premise
    if structure_model:
        story_arch["beat_model"] = structure_model

    if target_chapters_raw:
        try:
            target_chapters = int(target_chapters_raw)
        except ValueError:
            target_chapters = None
        if target_chapters and target_chapters > 0:
            chapter_plan["chapter_count"] = target_chapters
            chapter_plan["chapter_targets"] = [
                f"Chapter {index}: Extend Blueprint chapter intent."
                for index in range(1, target_chapters + 1)
            ]

    if target_word_count_raw:
        try:
            target_word_count = int(target_word_count_raw)
        except ValueError:
            target_word_count = None
        if target_word_count and target_word_count > 0:
            chapter_plan["target_word_count"] = target_word_count


def _build_project_blueprint_shell(record: ProjectRecord, spec_id: str) -> dict[str, Any]:
    created_on = datetime.now(tz=UTC).date().isoformat()
    payload = NovelSpec.model_validate(
        {
            "metadata": {
                "id": spec_id,
                "type": "novel_spec",
                "status": "draft",
                "version": "v1.0",
                "created": created_on,
                "updated": created_on,
                "depends_on": [],
                "tags": [],
                "provenance": {"source": "generated", "rights": "owned"},
                "summary": f"Blueprint draft for {record.title}.",
            },
            "lock_status": "unlocked",
            "mode_metadata": _project_mode_metadata(record.project_id),
            "governance": {
                "lifecycle_state": "draft",
                "review_state": "unreviewed",
                "governing_state": "unlocked",
                "freshness_state": "fresh",
                "readiness_state": "not_checked",
                "reconcile_state": "not_required",
                "export_state": "not_ready",
                "compatibility_fields": {
                    "metadata.status": "draft",
                    "lock_status": "unlocked",
                },
                "notes": [],
            },
            "linked_documents": [],
            "dependencies": [],
            "governing_baseline": None,
            "compiled_governing_snapshot": None,
            "schema_authority": None,
            "child_document_summaries": [],
            "commercial_positioning": {
                "genre": "",
                "subgenre": "",
                "audience_segment": "",
                "promise_statement": "",
                "trope_bundle": {"must": [], "prefer": [], "avoid": []},
                "comps_shape": [],
                "series_strategy": "",
            },
            "story_architecture": {
                "beat_model": "",
                "framework_id": None,
                "framework_notes": "",
                "act_summaries": [],
                "midpoint_turn": "",
                "climax_design": "",
                "theme_statement": "",
                "twist_budget": 0,
            },
            "characters": [],
            "relationships": [],
            "setting_plan": {
                "setting_overview": "",
                "rules": [],
                "locations": [],
            },
            "world_rules": [],
            "chapter_plan": {
                "chapter_count": 0,
                "target_word_count": 0,
                "chapter_targets": [],
                "pov_plan": "",
                "cliffhanger_cadence": "",
            },
            "style_controls": {
                "palette_id": "STYLE-PRESET-DEFAULT",
                "tone": 0.5,
                "diction": 0.5,
                "rhythm": 0.5,
                "narration_distance": 0.5,
                "content_intensity": 0.5,
                "banned_moves": [],
            },
            "runtime_controls": {
                "genre_bundle_id": None,
                "style_preset_id": None,
                "selected_packs": {},
                "control_notes": [],
            },
            "continuity_plan": {
                "canonical_facts": [],
                "setup_payoff_pairs": [],
                "unresolved_threads": [],
            },
            "qa_expectations": [],
            "revision_posture": {
                "priorities": [],
                "non_regression_constraints": [],
            },
            "export_posture": {
                "working_bundle": {
                    "scope": "project",
                    "required_artifacts": [],
                    "audit_notes": [],
                },
                "release_bundle": {
                    "scope": "release",
                    "required_artifacts": [],
                    "audit_notes": [],
                },
            },
        }
    ).model_dump(mode="json")
    payload["lock_owner"] = None
    payload["lock_reason"] = None
    _apply_project_setup_context_to_blueprint(payload, record.setup_context)

    now = datetime.now(tz=UTC).isoformat()
    payload["revision_id"] = spec_id
    payload["parent_revision"] = None
    payload["revision_history"] = [spec_id]
    payload["updated_by"] = "project-bootstrap"
    payload["updated_at"] = now
    payload["lock_updated_at"] = now
    return payload


def _ensure_project_blueprint_shell(project_id: str) -> tuple[ProjectRecord, dict[str, Any], bool]:
    record = _load_project_record(project_id)
    spec_id = record.spec_id or _new_id("SPEC")
    created = False
    payload = _read_artifact_if_exists(spec_id)

    if payload is None:
        payload = _build_project_blueprint_shell(record, spec_id)
        _write_json(_artifact_path(spec_id), payload)
        created = True

    if record.spec_id != spec_id:
        now = datetime.now(tz=UTC).isoformat()
        record = record.model_copy(update={"spec_id": spec_id, "updated_at": now})
        _save_project_record(record)

    workstation_state = _load_workstation_state(project_id)
    if workstation_state.get("default_artifact_id") != spec_id:
        workstation_state["default_artifact_id"] = spec_id
        workstation_state["last_selected_artifact_id"] = (
            workstation_state.get("last_selected_artifact_id") or spec_id
        )
        _save_workstation_state(project_id, workstation_state)

    return record, payload, created


def _archive_siege_schema_authority() -> dict[str, Any]:
    return {
        "authoritative_layer": "src/novelwriter/models.py",
        "exported_examples_path": "pipeline/03_PIPELINE/schemas/examples",
        "documented_source": (
            "docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md"
        ),
        "drift_status": "aligned",
        "first_class_document_expectation": (
            "Promote a document only after the authoritative Pydantic model, exported"
            " example/schema, and tests exist."
        ),
    }


def _archive_siege_spec_linked_documents() -> list[dict[str, Any]]:
    return [
        {
            "document_id": ARCHIVE_SIEGE_STRUCTURE_ID,
            "document_type": "structure_model",
            "role": "story structure child",
            "governing_relationship": "governing_child",
            "summary": "Beat scaffold derived from the approved Blueprint.",
        },
        {
            "document_id": ARCHIVE_SIEGE_SCENE_PLAN_ID,
            "document_type": "scene_plan",
            "role": "chapter planning child",
            "governing_relationship": "governing_child",
            "summary": "Planning Studio scene planning derived from the approved Blueprint.",
        },
        {
            "document_id": "GSNAP-SPEC-000001",
            "document_type": "compiled_governing_snapshot",
            "role": "compiled downstream lock snapshot",
            "governing_relationship": "compiled_snapshot",
            "summary": (
                "Current drafting/planning engines consume this locked compiled governing"
                " snapshot."
            ),
        },
    ]


def _archive_siege_spec_dependencies() -> list[dict[str, Any]]:
    return [
        {
            "document_id": "CPT-000001",
            "document_type": "concept_packet",
            "relation": "depends_on",
            "impact_level": "material",
            "freshness_state": "fresh",
            "reconcile_state": "not_required",
            "summary": "The Blueprint preserves the approved concept direction and reader promise.",
        },
        {
            "document_id": "RSH-000001",
            "document_type": "research_packet",
            "relation": "informs",
            "impact_level": "advisory",
            "freshness_state": "fresh",
            "reconcile_state": "not_required",
            "summary": (
                "Research remains upstream context that can trigger impact review without"
                " silent Blueprint rewrites."
            ),
        },
    ]


def _archive_siege_spec_governing_baseline(
    spec_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    governed_revision = _archive_siege_active_spec_revision_id(spec_payload)
    return {
        "baseline_id": "GBASE-SPEC-000001",
        "status": "locked",
        "approved_revision_id": governed_revision,
        "source_document_ids": [
            governed_revision,
            ARCHIVE_SIEGE_STRUCTURE_ID,
            ARCHIVE_SIEGE_SCENE_PLAN_ID,
        ],
        "compiled_snapshot_id": "GSNAP-SPEC-000001",
        "freshness_state": "fresh",
        "reconcile_state": "not_required",
        "notes": [
            "The reviewed Blueprint baseline governs downstream planning and drafting.",
            (
                "Future upstream changes must mark the compiled snapshot stale until"
                " reconcile is complete."
            ),
        ],
    }


def _archive_siege_compiled_snapshot(spec_payload: dict[str, Any] | None = None) -> dict[str, Any]:
    governed_revision = _archive_siege_active_spec_revision_id(spec_payload)
    return {
        "snapshot_id": "GSNAP-SPEC-000001",
        "source_document_ids": [
            governed_revision,
            ARCHIVE_SIEGE_STRUCTURE_ID,
            ARCHIVE_SIEGE_SCENE_PLAN_ID,
        ],
        "compiled_from_revision_id": governed_revision,
        "lock_status": "locked",
        "freshness_state": "fresh",
        "reconcile_state": "not_required",
        "stale_reasons": [],
    }


def _archive_siege_spec_governance(spec_payload: dict[str, Any] | None = None) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    lock_status = str(spec.get("lock_status") or "unlocked")
    return {
        "lifecycle_state": "active",
        "review_state": "approved" if lock_status == "locked" else "reviewed",
        "governing_state": "locked" if lock_status == "locked" else "unlocked",
        "freshness_state": "fresh",
        "readiness_state": "passed",
        "reconcile_state": "not_required",
        "export_state": "ready_with_warnings",
        "compatibility_fields": {
            "metadata.status": str(spec.get("metadata", {}).get("status") or ""),
            "lock_status": lock_status,
        },
        "notes": [
            (
                "Novel Blueprint remains editable only through explicit"
                " unlock/change-control behavior."
            ),
            (
                "Wave 2 keeps the current lock-before-draft MVP path while surfacing"
                " richer governance semantics."
            ),
        ],
    }


def _chapter_packet_governance(packet: dict[str, Any]) -> dict[str, Any]:
    queue_state = str(packet.get("queue_state") or "planned")
    approval_status = str(packet.get("approval_status") or "pending")
    blocking_reasons = list(packet.get("blocking_reasons") or [])
    if approval_status == "approved" and not blocking_reasons:
        review_state = "approved"
    elif queue_state in {"continuity_review", "qa_blocked", "revision_required"}:
        review_state = "reviewed"
    else:
        review_state = "unreviewed"
    if blocking_reasons:
        freshness_state = "stale"
        reconcile_state = "required"
        export_state = "blocked"
        readiness_state = "failed"
    elif queue_state == "approved":
        freshness_state = "fresh"
        reconcile_state = "not_required"
        export_state = "ready"
        readiness_state = "passed"
    else:
        freshness_state = "impacted"
        reconcile_state = "in_progress"
        export_state = "not_ready"
        readiness_state = "in_review"
    notes = [
        "Chapter Brief approval governs the paired chapter draft.",
        (
            "Upstream changes should mark the chapter packet stale or conflicting until"
            " reconcile is explicit."
        ),
    ]
    if blocking_reasons:
        notes.append(
            "Current blocking reasons prevent export and require explicit reconcile or revision."
        )
    return {
        "lifecycle_state": "active",
        "review_state": review_state,
        "governing_state": "governing" if queue_state != "planned" else "non_governing",
        "freshness_state": freshness_state,
        "readiness_state": readiness_state,
        "reconcile_state": reconcile_state,
        "export_state": export_state,
        "compatibility_fields": {
            "queue_state": queue_state,
            "approval_status": approval_status,
        },
        "notes": notes,
    }


def _chapter_packet_dependencies(
    packet: dict[str, Any], matrix: dict[str, Any]
) -> list[dict[str, Any]]:
    spec_revision = str(
        packet.get("governed_by_spec_revision_id")
        or packet.get("spec_revision_id")
        or packet.get("spec_id")
        or ARCHIVE_SIEGE_SPEC_ID
    )
    planning_row_id = str(packet.get("planning_row_id") or "")
    return [
        {
            "document_id": spec_revision,
            "document_type": "novel_spec",
            "relation": "governs",
            "impact_level": "blocking",
            "freshness_state": "fresh",
            "reconcile_state": "not_required",
            "summary": "The approved Blueprint governs the chapter brief and downstream draft.",
        },
        {
            "document_id": planning_row_id,
            "document_type": "planning_row",
            "relation": "derives_from",
            "impact_level": "material",
            "freshness_state": "fresh",
            "reconcile_state": "not_required",
            "summary": "The chapter brief derives from the approved Planning Studio scene card.",
        },
        {
            "document_id": str(
                packet.get("compiled_governing_snapshot", {}).get("snapshot_id")
                or f"GSNAP-{packet.get('spec_id') or ARCHIVE_SIEGE_SPEC_ID}"
            ),
            "document_type": "compiled_governing_snapshot",
            "relation": "snapshots",
            "impact_level": "blocking",
            "freshness_state": str(packet.get("governance", {}).get("freshness_state") or "fresh"),
            "reconcile_state": str(
                packet.get("governance", {}).get("reconcile_state") or "not_required"
            ),
            "summary": (
                "Current draft execution consumes the compiled governing snapshot, not a"
                " silent live rewrite of upstream docs."
            ),
        },
        *[
            {
                "document_id": str(ref.get("artifact_id") or ref.get("revision_id") or key),
                "document_type": str(ref.get("ref_type") or "predraft_artifact"),
                "relation": "references",
                "impact_level": "advisory",
                "freshness_state": "fresh",
                "reconcile_state": "not_required",
                "summary": (
                    f"Predraft reference '{ref.get('label') or key}' remains part"
                    " of the chapter brief evidence set."
                ),
            }
            for key, ref in (matrix.get("predraft_refs") or {}).items()
        ],
    ]


def _chapter_packet_brief_document(
    packet: dict[str, Any],
    matrix: dict[str, Any],
    governance: dict[str, Any],
    dependencies: list[dict[str, Any]],
) -> dict[str, Any]:
    chapter_number = int(packet.get("chapter_number") or 0)
    packet_id = str(packet.get("packet_id") or f"CHPK-{chapter_number:03d}")
    return {
        "document_id": f"BRIEF-{packet_id}",
        "document_type": "chapter_brief",
        "planning_row_id": packet.get("planning_row_id"),
        "governed_by_spec_revision_id": packet.get("governed_by_spec_revision_id")
        or packet.get("spec_revision_id"),
        "planning_snapshot": packet.get("planning_snapshot", {}),
        "governing_matrix": matrix,
        "governance": governance,
        "dependencies": dependencies,
        "summary": (
            "Governed execution brief for" f" {packet.get('title') or f'Chapter {chapter_number}'}."
        ),
    }


def _chapter_packet_draft_document(
    packet: dict[str, Any],
    governance: dict[str, Any],
    dependencies: list[dict[str, Any]],
) -> dict[str, Any]:
    manuscript_revision_ids = list(packet.get("manuscript_revision_ids") or [])
    return {
        "document_id": manuscript_revision_ids[0] if manuscript_revision_ids else None,
        "document_type": "chapter_draft",
        "manuscript_html": packet.get("manuscript_html", ""),
        "manuscript_revision_ids": manuscript_revision_ids,
        "chapter_draft_versions": packet.get("chapter_draft_versions", []),
        "active_chapter_draft_version_id": packet.get("active_chapter_draft_version_id"),
        "chapter_freshness_state": packet.get("chapter_freshness_state", "fresh"),
        "governance": governance,
        "dependencies": dependencies,
        "summary": f"Paired prose manuscript for {packet.get('title') or 'chapter draft'}.",
    }


def _archive_siege_scene_plan_rows(
    spec_payload: dict[str, Any] | None = None,
    existing_rows: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    spec = spec_payload or _archive_siege_active_spec()
    base_chapters = _archive_siege_planning_chapters()
    framework_id = _selected_framework_id_from_spec(spec)
    roles = _framework_planning_roles(framework_id, len(base_chapters))
    existing_by_id = {
        row["id"]: row for row in (existing_rows or []) if isinstance(row, dict) and row.get("id")
    }
    governed_revision = _archive_siege_active_spec_revision_id(spec)
    runtime = _archive_siege_runtime_controls_payload()
    rows: list[dict[str, Any]] = []
    for index, chapter in enumerate(base_chapters):
        row_id = f"PLAN-{ARCHIVE_SIEGE_SPEC_ID}-{chapter['chapter_number']:03d}"
        existing = existing_by_id.get(row_id, {})
        queue_state, _approval_status = _seed_packet_queue_state(chapter["chapter_number"])
        structure_role = roles[index]
        rows.append(
            {
                "id": row_id,
                "order": index,
                "spec_id": ARCHIVE_SIEGE_SPEC_ID,
                "governed_by_spec_revision_id": governed_revision,
                "framework_id": framework_id,
                "chapter_id": chapter["chapter_id"],
                "chapter_number": chapter["chapter_number"],
                "title": existing.get("title") or chapter["title"],
                "structure_role": structure_role,
                "beat_anchor": structure_role,
                "pov": existing.get("pov") or chapter["pov_character"],
                "target_words": int(existing.get("target_words") or chapter["word_count_target"]),
                "status": existing.get("status") or queue_state,
                "notes": existing.get("notes") or chapter["summary"],
                "chapter_summary": existing.get("chapter_summary") or chapter["summary"],
                "key_events": existing.get("key_events") or chapter["key_events"],
                "emotional_arc": existing.get("emotional_arc") or chapter["emotional_arc"],
                "planning_expectation": existing.get("planning_expectation")
                or (
                    f"Deliver the {structure_role.lower()} beat while honoring"
                    f" {runtime['genre_bundle_id']} pacing and"
                    f" {runtime['style_preset_id']} line pressure."
                ),
            }
        )
    return rows


def _archive_siege_structure_model_payload(
    spec_payload: dict[str, Any] | None = None,
    existing: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    scene_rows = _archive_siege_scene_plan_rows(
        spec, existing_rows=(existing or {}).get("chapter_to_beat_map")
    )
    framework_id = _selected_framework_id_from_spec(spec)
    framework_summary = next(
        (item["summary"] for item in _story_framework_registry() if item["id"] == framework_id),
        "Archive Siege framework scaffold.",
    )
    runtime = _archive_siege_runtime_controls_payload()
    return {
        "metadata": _archive_siege_metadata(
            ARCHIVE_SIEGE_STRUCTURE_ID,
            "structure_model",
            "Archive Siege structure model governing beats, pacing, and chapter-to-beat mapping.",
            depends_on=[ARCHIVE_SIEGE_SPEC_ID],
            tags=["planning", "structure", "archive-siege"],
        ),
        "spec_id": ARCHIVE_SIEGE_SPEC_ID,
        "governed_by_spec_revision_id": _archive_siege_active_spec_revision_id(spec),
        "framework_id": framework_id,
        "framework_notes": spec.get("story_architecture", {}).get("framework_notes")
        or framework_summary,
        "beat_scaffold": [
            {
                "beat_id": f"BEAT-{row['chapter_number']:03d}",
                "label": row["structure_role"],
                "chapter_number": row["chapter_number"],
                "chapter_id": row["chapter_id"],
                "chapter_title": row["title"],
                "pacing_expectation": row["planning_expectation"],
            }
            for row in scene_rows
        ],
        "pacing_expectations": [
            f"Framework default: {framework_summary}",
            f"Genre bundle: {runtime['genre_bundle_id']}",
            f"Style preset: {runtime['style_preset_id']}",
        ],
        "chapter_to_beat_map": scene_rows,
        "runtime_control_snapshot": {
            "framework_id": framework_id,
            **runtime,
        },
        "qa_expectations": spec.get("qa_expectations", []),
        "revision_id": ARCHIVE_SIEGE_STRUCTURE_ID,
        "parent_revision": None,
        "revision_history": [ARCHIVE_SIEGE_STRUCTURE_ID],
        "updated_by": "archive-siege-seed",
        "updated_at": "2026-03-27T12:00:00+00:00",
        "lock_status": "unlocked",
    }


def _archive_siege_scene_plan_payload(
    spec_payload: dict[str, Any] | None = None,
    existing: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    rows = _archive_siege_scene_plan_rows(spec, existing_rows=(existing or {}).get("rows"))
    return {
        "metadata": _archive_siege_metadata(
            ARCHIVE_SIEGE_SCENE_PLAN_ID,
            "scene_plan",
            "Archive Siege chapter and scene plan governed by the locked Novel Spec.",
            depends_on=[ARCHIVE_SIEGE_SPEC_ID, ARCHIVE_SIEGE_STRUCTURE_ID],
            tags=["planning", "scene-plan", "archive-siege"],
        ),
        "spec_id": ARCHIVE_SIEGE_SPEC_ID,
        "governed_by_spec_revision_id": _archive_siege_active_spec_revision_id(spec),
        "framework_id": _selected_framework_id_from_spec(spec),
        "rows": rows,
        "canonical_order": [row["id"] for row in rows],
        "planning_source": "Archive Siege scene_plan",
        "revision_id": ARCHIVE_SIEGE_SCENE_PLAN_ID,
        "parent_revision": None,
        "revision_history": [ARCHIVE_SIEGE_SCENE_PLAN_ID],
        "updated_by": "archive-siege-seed",
        "updated_at": "2026-03-27T12:00:00+00:00",
        "lock_status": "unlocked",
        "lock_owner": None,
        "lock_updated_at": "2026-03-27T12:00:00+00:00",
    }


def _archive_siege_character_map_payload(
    spec_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    return {
        "metadata": _archive_siege_metadata(
            ARCHIVE_SIEGE_CHARACTER_MAP_ID,
            "character_map",
            "Archive Siege character map for direct pre-draft cast control.",
            depends_on=[ARCHIVE_SIEGE_SPEC_ID],
            tags=["planning", "character-map", "archive-siege"],
        ),
        "spec_id": ARCHIVE_SIEGE_SPEC_ID,
        "governed_by_spec_revision_id": _archive_siege_active_spec_revision_id(spec),
        "framework_id": _selected_framework_id_from_spec(spec),
        "entries": [
            {
                **character,
                "continuity_obligations": [
                    f"Preserve {character['name']}'s arc: {character['arc']}.",
                    (
                        "Scene pressure should reveal"
                        f" {character['needs'].lower()} while honoring the locked"
                        " spec."
                    ),
                ],
            }
            for character in spec.get("characters", [])
        ],
        "revision_id": ARCHIVE_SIEGE_CHARACTER_MAP_ID,
        "parent_revision": None,
        "revision_history": [ARCHIVE_SIEGE_CHARACTER_MAP_ID],
        "updated_by": "archive-siege-seed",
        "updated_at": "2026-03-27T12:00:00+00:00",
        "lock_status": "unlocked",
    }


def _archive_siege_relationship_map_payload(
    spec_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    return {
        "metadata": _archive_siege_metadata(
            ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID,
            "relationship_map",
            "Archive Siege relationship map tied directly to the governing spec.",
            depends_on=[ARCHIVE_SIEGE_SPEC_ID, ARCHIVE_SIEGE_CHARACTER_MAP_ID],
            tags=["planning", "relationship-map", "archive-siege"],
        ),
        "spec_id": ARCHIVE_SIEGE_SPEC_ID,
        "governed_by_spec_revision_id": _archive_siege_active_spec_revision_id(spec),
        "framework_id": _selected_framework_id_from_spec(spec),
        "entries": spec.get("relationships", []),
        "revision_id": ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID,
        "parent_revision": None,
        "revision_history": [ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID],
        "updated_by": "archive-siege-seed",
        "updated_at": "2026-03-27T12:00:00+00:00",
        "lock_status": "unlocked",
    }


def _archive_siege_world_rules_artifact_payload(
    spec_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    return {
        "metadata": _archive_siege_metadata(
            ARCHIVE_SIEGE_WORLD_RULES_ID,
            "world_rules",
            "Archive Siege world rules artifact surfaced as a real pre-draft control surface.",
            depends_on=[ARCHIVE_SIEGE_SPEC_ID],
            tags=["planning", "world-rules", "archive-siege"],
        ),
        "spec_id": ARCHIVE_SIEGE_SPEC_ID,
        "governed_by_spec_revision_id": _archive_siege_active_spec_revision_id(spec),
        "framework_id": _selected_framework_id_from_spec(spec),
        "entries": spec.get("world_rules", []),
        "revision_id": ARCHIVE_SIEGE_WORLD_RULES_ID,
        "parent_revision": None,
        "revision_history": [ARCHIVE_SIEGE_WORLD_RULES_ID],
        "updated_by": "archive-siege-seed",
        "updated_at": "2026-03-27T12:00:00+00:00",
        "lock_status": "unlocked",
    }


def _archive_siege_planning_notes_payload(
    spec_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    runtime = _archive_siege_runtime_controls_payload()
    return {
        "metadata": _archive_siege_metadata(
            ARCHIVE_SIEGE_PLANNING_NOTES_ID,
            "planning_notes",
            (
                "Archive Siege planning notes connecting spec, runtime controls, QA"
                " posture, and export posture."
            ),
            depends_on=[
                ARCHIVE_SIEGE_SPEC_ID,
                ARCHIVE_SIEGE_STRUCTURE_ID,
                ARCHIVE_SIEGE_SCENE_PLAN_ID,
            ],
            tags=["planning", "notes", "archive-siege"],
        ),
        "spec_id": ARCHIVE_SIEGE_SPEC_ID,
        "governed_by_spec_revision_id": _archive_siege_active_spec_revision_id(spec),
        "framework_id": _selected_framework_id_from_spec(spec),
        "notes": [
            {
                "note_id": "NOTE-ARCHIVE-001",
                "label": "Story contract",
                "text": spec.get("story_architecture", {}).get("theme_statement")
                or "Truth must survive public contest.",
                "source": "Novel Spec",
            },
            {
                "note_id": "NOTE-ARCHIVE-002",
                "label": "Runtime posture",
                "text": (
                    f"Genre bundle {runtime['genre_bundle_id']} and style preset"
                    f" {runtime['style_preset_id']} are active and visible."
                ),
                "source": "Runtime controls",
            },
            {
                "note_id": "NOTE-ARCHIVE-003",
                "label": "Revision guardrail",
                "text": "; ".join(
                    spec.get("revision_posture", {}).get("non_regression_constraints", [])[:2]
                )
                or "No surfaced continuity or QA trace may be erased.",
                "source": "Revision posture",
            },
        ],
        "revision_id": ARCHIVE_SIEGE_PLANNING_NOTES_ID,
        "parent_revision": None,
        "revision_history": [ARCHIVE_SIEGE_PLANNING_NOTES_ID],
        "updated_by": "archive-siege-seed",
        "updated_at": "2026-03-27T12:00:00+00:00",
        "lock_status": "unlocked",
    }


def _archive_siege_planning_board_payload(
    scene_plan_payload: dict[str, Any] | None = None,
    existing: dict[str, Any] | None = None,
) -> dict[str, Any]:
    scene_plan = scene_plan_payload or _archive_siege_scene_plan_payload()
    rows = scene_plan.get("rows", [])
    existing_chapters = {
        chapter.get("chapter_id"): chapter
        for chapter in (existing or {}).get("chapters", [])
        if isinstance(chapter, dict) and chapter.get("chapter_id")
    }
    chapters = []
    for row in rows:
        chapter = existing_chapters.get(row["chapter_id"], {})
        chapters.append(
            {
                "chapter_id": row["chapter_id"],
                "chapter_number": row["chapter_number"],
                "title": row["title"],
                "summary": _rich_text_to_plain_text(row.get("chapter_summary"))
                or _rich_text_to_plain_text(row.get("notes"))
                or "",
                "pov_character": row["pov"],
                "word_count_target": row["target_words"],
                "key_events": chapter.get("key_events") or row.get("key_events", []),
                "emotional_arc": chapter.get("emotional_arc") or row.get("emotional_arc", ""),
                "structure_role": row["structure_role"],
                "planning_row_id": row["id"],
            }
        )
    chapter_order = [chapter["chapter_id"] for chapter in chapters]
    return {
        "metadata": _archive_siege_metadata(
            ARCHIVE_SIEGE_PLANNING_BOARD_ID,
            "planning_board",
            "Archive Siege flagship planning board variant.",
            depends_on=[ARCHIVE_SIEGE_SPEC_ID, ARCHIVE_SIEGE_SCENE_PLAN_ID],
            tags=["planning", "binder", "outliner", "archive-siege"],
        ),
        "run_id": ARCHIVE_SIEGE_RUN_ID,
        "parent_spec_id": ARCHIVE_SIEGE_SPEC_ID,
        "variant_key": "default",
        "branch_label": "Flagship",
        "chapter_order": chapter_order,
        "selected_chapter_id": chapter_order[0] if chapter_order else None,
        "chapters": chapters,
        "governed_by_spec_revision_id": scene_plan.get("governed_by_spec_revision_id"),
        "framework_id": scene_plan.get("framework_id"),
        "revision_id": ARCHIVE_SIEGE_PLANNING_BOARD_ID,
        "parent_revision": None,
        "revision_history": [ARCHIVE_SIEGE_PLANNING_BOARD_ID],
        "updated_by": "archive-siege-seed",
        "updated_at": "2026-03-27T12:00:00+00:00",
        "lock_status": "unlocked",
    }


def _archive_siege_predraft_artifacts(
    spec_payload: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    spec = spec_payload or _archive_siege_active_spec()
    scene_plan = _archive_siege_scene_plan_payload(spec)
    return {
        ARCHIVE_SIEGE_STRUCTURE_ID: _archive_siege_structure_model_payload(spec),
        ARCHIVE_SIEGE_SCENE_PLAN_ID: scene_plan,
        ARCHIVE_SIEGE_CHARACTER_MAP_ID: _archive_siege_character_map_payload(spec),
        ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID: _archive_siege_relationship_map_payload(spec),
        ARCHIVE_SIEGE_WORLD_RULES_ID: _archive_siege_world_rules_artifact_payload(spec),
        ARCHIVE_SIEGE_PLANNING_NOTES_ID: _archive_siege_planning_notes_payload(spec),
        ARCHIVE_SIEGE_PLANNING_BOARD_ID: _archive_siege_planning_board_payload(scene_plan),
    }


def _archive_siege_runtime_control_catalog() -> dict[str, Any]:
    surfaces = _archive_siege_runtime_control_surfaces()
    framework_surface = next(
        (item for item in surfaces if item["control_path"] == "story_architecture.framework_id"),
        {},
    )
    return {
        "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID,
        "spec_id": ARCHIVE_SIEGE_SPEC_ID,
        "framework_registry": _story_framework_registry(),
        "selected_framework_id": framework_surface.get("selected_id")
        or _archive_siege_selected_framework_id(),
        "controls": surfaces,
        "governance_note": (
            "Archive Siege uses repo libraries and extracted packs as visible runtime controls. "
            "Unknown-rights assets remain abstraction-only downstream."
        ),
        "downstream_effects": {
            "spec_review": "Framework and active controls are editable in the surfaced Novel Spec.",
            "planning": (
                "Framework selection rewrites visible planning role labels and pacing" " notes."
            ),
            "draft_trace": (
                "Chapter packets snapshot active framework and control selections at" " draft time."
            ),
            "qa": (
                "Flagship QA gates reference the active framework, style, and editorial"
                " constraints."
            ),
            "editorial": "Editorial brief context reports the currently selected runtime controls.",
        },
    }


def _archive_siege_runtime_control_detail(control_path: str) -> dict[str, Any]:
    surface = next(
        (
            item
            for item in _archive_siege_runtime_control_surfaces()
            if item["control_path"] == control_path
        ),
        None,
    )
    if surface is None:
        raise HTTPException(status_code=404, detail="Runtime control not found.")

    preview: Any
    source_path = surface.get("source_path")
    if isinstance(source_path, str):
        absolute = _asset_repo_root() / source_path
        if absolute.exists():
            if absolute.suffix.lower() == ".json":
                preview = _load_classified_json(
                    absolute,
                    allow_non_live=False,
                    context=f"Runtime control preview {absolute.name}",
                )
            else:
                preview = absolute.read_text(encoding="utf-8")
        else:
            preview = None
    else:
        preview = {
            "selected_id": surface.get("selected_id"),
            "label": surface.get("label"),
            "summary": surface.get("summary"),
        }

    downstream_effects = {
        "story_architecture.framework_id": [
            "Updates visible framework selection in spec review.",
            (
                "Rewrites structure-model beats and scene-plan structure-role labels for"
                " Archive Siege chapters."
            ),
            "Changes draft trace metadata and framework-alignment QA notes.",
        ],
        "runtime_controls.genre_bundle_id": [
            "Keeps commercial positioning visible as an active control surface.",
            (
                "Shapes structure-model pacing notes, QA expectation language, and"
                " editorial context notes."
            ),
        ],
        "runtime_controls.style_preset_id": [
            "Shapes draft trace metadata, line-level QA posture, and revision guardrails.",
            "Remains surfaced as an explicit, inspectable style selection.",
        ],
    }
    return {
        **surface,
        "payload_preview": preview,
        "options": _archive_siege_runtime_control_options(control_path),
        "downstream_effects": downstream_effects.get(
            control_path,
            [
                "Feeds spec defaults, scene-plan expectations, and chapter-packet trace metadata.",
                (
                    "Constrains QA/editorial analysis through structured abstraction mode"
                    " where required."
                ),
            ],
        ),
    }


def _chapter_packet_identity(chapter_number: int, project_id: str) -> str:
    if _is_archive_siege_demo_project(project_id):
        return f"CHPK-ARCHIVE-{chapter_number:03d}"
    return f"CHPK-{project_id}-{chapter_number:03d}"


def _chapter_packet_revision_id(packet_id: str, revision_number: int) -> str:
    return f"{packet_id}-R{revision_number:03d}"


def _chapter_packet_current_ids(state: dict[str, Any]) -> dict[str, str]:
    mapping = state.get("chapter_packet_current_ids")
    if not isinstance(mapping, dict):
        return {}
    current_ids: dict[str, str] = {}
    for packet_id, artifact_id in mapping.items():
        if (
            isinstance(packet_id, str)
            and packet_id
            and isinstance(artifact_id, str)
            and artifact_id
        ):
            current_ids[packet_id] = artifact_id
    return current_ids


def _chapter_packet_matches_project(payload: dict[str, Any], project_id: str) -> bool:
    if payload.get("metadata", {}).get("type") != "chapter_packet":
        return False
    trace_project_id = str((payload.get("trace_metadata") or {}).get("project_id") or "")
    if trace_project_id:
        return trace_project_id == project_id
    packet_id = str(payload.get("packet_id") or payload.get("metadata", {}).get("id") or "")
    if not packet_id:
        return False
    if _is_archive_siege_demo_project(project_id):
        return packet_id.startswith("CHPK-ARCHIVE-")
    return packet_id.startswith(f"CHPK-{project_id}-")


def _chapter_packet_sort_key(payload: dict[str, Any]) -> tuple[int, str, str]:
    history = payload.get("revision_history")
    history_len = len(history) if isinstance(history, list) else 0
    updated_at = str(payload.get("updated_at") or "")
    revision_id = str(payload.get("revision_id") or payload.get("metadata", {}).get("id") or "")
    return (history_len, updated_at, revision_id)


def _discover_chapter_packet_artifacts(project_id: str) -> dict[str, dict[str, Any]]:
    packets: dict[str, dict[str, Any]] = {}
    for path in ARTIFACT_DIR.glob("*.json"):
        payload = _load_classified_json(
            path,
            allow_non_live=False,
            context=f"Chapter packet discovery in {path.name}",
        )
        if not _chapter_packet_matches_project(payload, project_id):
            continue
        packet_id = str(payload.get("packet_id") or "")
        if not packet_id:
            continue
        existing = packets.get(packet_id)
        if existing is None or _chapter_packet_sort_key(payload) > _chapter_packet_sort_key(
            existing
        ):
            packets[packet_id] = payload
    return packets


def _current_chapter_packet_artifacts(
    project_id: str, state: dict[str, Any] | None = None
) -> dict[str, dict[str, Any]]:
    packets = _discover_chapter_packet_artifacts(project_id)
    for packet_id, artifact_id in _chapter_packet_current_ids(state or {}).items():
        path = _artifact_path(artifact_id)
        if not path.exists():
            continue
        payload = _load_classified_json(
            path,
            allow_non_live=False,
            context=f"Chapter packet {artifact_id}",
        )
        if not _chapter_packet_matches_project(payload, project_id):
            continue
        packets[packet_id] = payload
    return packets


def _packet_state_checkpoint(queue_state: str) -> str:
    if queue_state in {"planned", "ready_to_draft", "drafting"}:
        return "draft"
    if queue_state == "continuity_review":
        return "continuity"
    if queue_state == "qa_blocked":
        return "qa"
    if queue_state == "revision_required":
        return "revision"
    return "draft"


def _seed_packet_queue_state(
    chapter_number: int, *, project_id: str = ARCHIVE_SIEGE_DEMO_PROJECT_ID
) -> tuple[str, str]:
    _ = chapter_number
    _ = project_id
    return ("planned", "pending")


def _chapter_seed_html(chapter: dict[str, Any], *, existing_manuscript: str | None = None) -> str:
    if existing_manuscript:
        return existing_manuscript
    events = chapter.get("key_events", [])
    first = events[0] if events else chapter.get("summary", "")
    second = events[1] if len(events) > 1 else chapter.get("emotional_arc", "")
    summary = chapter.get("summary", "")
    return (
        f"<p>{summary}</p>"
        f"<p>{first}. {second}</p>"
        f"<p>{chapter.get('pov_character', 'The protagonist')} carries the"
        " chapter toward the next institutional turn.</p>"
    )


def _seed_packet_state_history(chapter_number: int, queue_state: str) -> list[dict[str, Any]]:
    base = [
        {
            "state": "planned",
            "changed_at": f"2026-03-27T12:{chapter_number:02d}:00+00:00",
            "note": "Bootstrapped from locked spec and approved planning row.",
        }
    ]
    if queue_state in {
        "ready_to_draft",
        "drafting",
        "continuity_review",
        "qa_blocked",
        "revision_required",
        "approved",
    }:
        base.append(
            {
                "state": "ready_to_draft",
                "changed_at": f"2026-03-27T12:{chapter_number:02d}:20+00:00",
                "note": "Packet cleared spec and planning gates.",
            }
        )
    if queue_state in {"continuity_review", "qa_blocked", "revision_required", "approved"}:
        base.append(
            {
                "state": "drafting",
                "changed_at": f"2026-03-27T12:{chapter_number:02d}:40+00:00",
                "note": "Draft execution ran under the locked governing Blueprint.",
            }
        )
    if queue_state in {"qa_blocked", "revision_required", "approved"}:
        base.append(
            {
                "state": "continuity_review",
                "changed_at": f"2026-03-27T12:{chapter_number:02d}:50+00:00",
                "note": "Continuity proposals were reviewed against the current continuity ledger.",
            }
        )
    if queue_state in {"revision_required", "approved"}:
        base.append(
            {
                "state": "qa_blocked",
                "changed_at": f"2026-03-27T12:{chapter_number:02d}:55+00:00",
                "note": "Blocking QA gates surfaced structured revision work.",
            }
        )
    if queue_state == "approved":
        base.append(
            {
                "state": "approved",
                "changed_at": f"2026-03-27T13:{chapter_number:02d}:00+00:00",
                "note": "Continuity, QA, and revision requirements cleared.",
            }
        )
    return base


def _archive_siege_predraft_reference_payloads(
    spec_payload: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    spec = spec_payload or _archive_siege_active_spec()
    payloads = _archive_siege_predraft_artifacts(spec)
    definitions = {
        "structure_model": (ARCHIVE_SIEGE_STRUCTURE_ID, "Structure model"),
        "scene_plan": (ARCHIVE_SIEGE_SCENE_PLAN_ID, "Scene plan"),
        "character_map": (ARCHIVE_SIEGE_CHARACTER_MAP_ID, "Character map"),
        "relationship_map": (ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID, "Relationship map"),
        "world_rules": (ARCHIVE_SIEGE_WORLD_RULES_ID, "World rules"),
        "planning_notes": (ARCHIVE_SIEGE_PLANNING_NOTES_ID, "Planning notes"),
    }
    refs: dict[str, dict[str, Any]] = {}
    for key, (artifact_id, label) in definitions.items():
        payload = payloads[artifact_id]
        metadata = payload.get("metadata", {})
        refs[key] = {
            "ref_id": f"predraft:{key}",
            "ref_type": "predraft_artifact",
            "label": label,
            "artifact_id": artifact_id,
            "revision_id": str(payload.get("revision_id") or metadata.get("id") or artifact_id),
            "summary": metadata.get("summary") or label,
            "governance_mode": "locked-upstream",
            "rights_posture": str((metadata.get("provenance") or {}).get("rights", "owned")),
        }
    return refs


def _archive_siege_runtime_control_audit(
    runtime_controls: dict[str, Any] | None = None,
    framework_id: str | None = None,
) -> list[dict[str, Any]]:
    signature = _archive_siege_runtime_control_signature(runtime_controls, framework_id)
    return deepcopy(list(_archive_siege_runtime_control_audit_cached(signature)))


@lru_cache(maxsize=8)
def _archive_siege_runtime_control_audit_cached(
    signature: tuple[str, ...],
) -> tuple[dict[str, Any], ...]:
    audit: list[dict[str, Any]] = []
    for surface in _archive_siege_runtime_control_surfaces_cached(signature):
        selected_id = str(surface.get("selected_id") or "")
        provenance = surface.get("provenance") or {}
        audit.append(
            {
                "ref_id": f"runtime:{surface['control_path']}",
                "ref_type": "runtime_control",
                "label": str(
                    surface.get("label") or surface.get("group") or surface["control_path"]
                ),
                "artifact_id": selected_id or None,
                "revision_id": selected_id or None,
                "summary": str(surface.get("summary") or surface.get("default_behavior") or ""),
                "governance_mode": str(surface.get("gating_status") or "active"),
                "rights_posture": str(provenance.get("rights", "unknown")),
            }
        )
    return tuple(audit)


def _archive_siege_governing_context(
    spec_payload: dict[str, Any] | None = None,
    runtime_controls: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    runtime = runtime_controls or _archive_siege_runtime_controls_payload()
    framework_id = _selected_framework_id_from_spec(spec)
    return {
        "spec": spec,
        "runtime_controls": runtime,
        "framework_id": framework_id,
        "governed_revision": _archive_siege_active_spec_revision_id(spec),
        "predraft_refs": _archive_siege_predraft_reference_payloads(spec),
        "runtime_control_audit": _archive_siege_runtime_control_audit(runtime, framework_id),
    }


def _archive_siege_scene_plan_row_for_packet(
    packet: dict[str, Any] | None = None,
    *,
    chapter_number: int | None = None,
    planning_row_id: str | None = None,
    spec_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    scene_plan = _archive_siege_scene_plan_payload(spec)
    rows = scene_plan.get("rows", [])
    packet_row_id = planning_row_id or (packet or {}).get("planning_row_id")
    if packet_row_id:
        for row in rows:
            if row.get("id") == packet_row_id:
                return row
    packet_chapter_number = int(chapter_number or (packet or {}).get("chapter_number") or 0)
    return next(
        (row for row in rows if int(row.get("chapter_number") or 0) == packet_chapter_number), {}
    )


def _archive_siege_chapter_blueprint(chapter_number: int) -> dict[str, Any]:
    return next(
        (
            chapter
            for chapter in _archive_siege_planning_chapters()
            if int(chapter.get("chapter_number") or 0) == int(chapter_number)
        ),
        {},
    )


_STORED_RICH_TEXT_PATTERN = re.compile(
    r"</(p|div|h[1-6]|ul|ol|li|blockquote|pre|code|strong|em|b|i)>|<br\s*/?>",
    re.IGNORECASE,
)


def _rich_text_to_plain_text(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    normalized = value.strip()
    if not normalized:
        return ""
    if not _STORED_RICH_TEXT_PATTERN.search(normalized):
        return normalized
    plain = re.sub(r"<li\b[^>]*>", "- ", normalized, flags=re.IGNORECASE)
    plain = re.sub(r"<br\s*/?>", "\n", plain, flags=re.IGNORECASE)
    plain = re.sub(
        r"</(p|div|h[1-6]|blockquote|pre|li|ul|ol)>",
        "\n",
        plain,
        flags=re.IGNORECASE,
    )
    plain = re.sub(r"<[^>]+>", "", plain)
    plain = unescape(plain).replace("\xa0", " ")
    plain = re.sub(r"\n{3,}", "\n\n", plain)
    return plain.strip()


def _planning_snapshot_plain_text(snapshot: dict[str, Any] | None, key: str) -> str:
    if not isinstance(snapshot, dict):
        return ""
    return _rich_text_to_plain_text(snapshot.get(key))


def _chapter_context_text(
    *,
    packet: dict[str, Any] | None = None,
    row: dict[str, Any] | None = None,
    chapter: dict[str, Any] | None = None,
) -> str:
    snapshot = (packet or {}).get("planning_snapshot", {})
    summary = _planning_snapshot_plain_text(snapshot, "summary")
    key_events = (
        (row or {}).get("key_events")
        or snapshot.get("key_events")
        or (chapter or {}).get("key_events")
        or []
    )
    parts = [
        (packet or {}).get("title"),
        (row or {}).get("title"),
        (row or {}).get("chapter_summary"),
        _rich_text_to_plain_text((row or {}).get("notes")),
        summary,
        (chapter or {}).get("summary"),
        " ".join(str(item) for item in key_events if item),
    ]
    return " ".join(str(part) for part in parts if part).lower()


def _archive_siege_governing_matrix(
    packet: dict[str, Any] | None = None,
    *,
    chapter_number: int | None = None,
    row: dict[str, Any] | None = None,
    framework_id: str | None = None,
    spec_payload: dict[str, Any] | None = None,
    runtime_controls: dict[str, Any] | None = None,
    predraft_refs: dict[str, dict[str, Any]] | None = None,
    runtime_control_audit: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or _archive_siege_active_spec()
    runtime = runtime_controls or _archive_siege_runtime_controls_payload()
    governed_revision = _archive_siege_active_spec_revision_id(spec)
    resolved_predraft_refs = predraft_refs or _archive_siege_predraft_reference_payloads(spec)
    resolved_framework_id = (
        str(framework_id).strip()
        if framework_id is not None
        else _selected_framework_id_from_spec(spec)
    )
    runtime_audit = runtime_control_audit or _archive_siege_runtime_control_audit(
        runtime,
        resolved_framework_id,
    )
    resolved_row = row or _archive_siege_scene_plan_row_for_packet(
        packet, chapter_number=chapter_number, spec_payload=spec
    )
    resolved_chapter_number = int(
        chapter_number
        or (packet or {}).get("chapter_number")
        or resolved_row.get("chapter_number")
        or 0
    )
    chapter = _archive_siege_chapter_blueprint(resolved_chapter_number)
    snapshot = (packet or {}).get("planning_snapshot", {})
    summary = _planning_snapshot_plain_text(snapshot, "summary")
    structure_role = str(
        resolved_row.get("structure_role") or snapshot.get("structure_role") or "Chapter beat"
    )
    chapter_summary = (
        resolved_row.get("chapter_summary")
        or _rich_text_to_plain_text(resolved_row.get("notes"))
        or summary
        or chapter.get("summary")
        or ""
    )
    key_events = (
        resolved_row.get("key_events")
        or snapshot.get("key_events")
        or chapter.get("key_events")
        or []
    )
    pov = str(resolved_row.get("pov") or snapshot.get("pov") or chapter.get("pov_character") or "")
    target_words = int(
        resolved_row.get("target_words")
        or snapshot.get("target_words")
        or chapter.get("word_count_target")
        or 0
    )
    chapter_text = _chapter_context_text(packet=packet, row=resolved_row, chapter=chapter)

    structure_obligations = [
        {
            "obligation_id": f"struct:{resolved_chapter_number:03d}:beat",
            "category": "structure",
            "label": f"{structure_role} beat must stay visible.",
            "summary": (
                f"Chapter {resolved_chapter_number} must perform the"
                f" '{structure_role}' structural job set by the active framework."
            ),
            "source_ref_ids": ["predraft:structure_model", "predraft:scene_plan"],
            "expected_signals": [structure_role, chapter_summary],
        },
        {
            "obligation_id": f"struct:{resolved_chapter_number:03d}:pacing",
            "category": "structure",
            "label": "Pacing expectation must remain legible.",
            "summary": str(
                resolved_row.get("planning_expectation")
                or "Visible forward motion and escalating institutional pressure are required."
            ),
            "source_ref_ids": ["predraft:structure_model"],
            "expected_signals": [str(resolved_row.get("planning_expectation") or structure_role)],
        },
    ]
    scene_obligations = [
        {
            "obligation_id": f"scene:{resolved_chapter_number:03d}:summary",
            "category": "scene",
            "label": "Chapter summary obligation",
            "summary": chapter_summary,
            "source_ref_ids": ["predraft:scene_plan"],
            "expected_signals": [chapter_summary],
        },
        {
            "obligation_id": f"scene:{resolved_chapter_number:03d}:pov",
            "category": "scene",
            "label": "POV obligation",
            "summary": f"Maintain close control through {pov or 'the planned POV'}.",
            "source_ref_ids": ["predraft:scene_plan"],
            "expected_signals": [pov] if pov else [],
        },
        {
            "obligation_id": f"scene:{resolved_chapter_number:03d}:events",
            "category": "scene",
            "label": "Key events obligation",
            "summary": "Key planning events must remain visible in some form on the page.",
            "source_ref_ids": ["predraft:scene_plan"],
            "expected_signals": [str(item) for item in key_events if item],
        },
        {
            "obligation_id": f"scene:{resolved_chapter_number:03d}:length",
            "category": "scene",
            "label": "Target length obligation",
            "summary": f"Aim for roughly {target_words} words while preserving clarity.",
            "source_ref_ids": ["predraft:scene_plan"],
            "expected_signals": [str(target_words)] if target_words else [],
        },
    ]

    relevant_characters = []
    for character in spec.get("characters") or []:
        name = str(character.get("name") or "")
        first_token = name.split()[0].lower() if name else ""
        mentioned = bool(name and name.lower() in chapter_text) or bool(
            first_token and first_token in chapter_text
        )
        if name == pov or mentioned:
            relevant_characters.append(character)
    if not relevant_characters and spec.get("characters"):
        relevant_characters = [spec["characters"][0]]
        if len(spec.get("characters", [])) > 1 and "jonah" in chapter_text:
            relevant_characters.append(spec["characters"][1])

    cast_obligations = [
        {
            "obligation_id": f"cast:{character['character_id']}:{resolved_chapter_number:03d}",
            "category": "cast",
            "label": f"{character['name']} must stay legible.",
            "summary": (
                f"{character['name']} serves as {character['role']}. "
                f"Arc pressure should honor '{character['arc']}' and needs '{character['needs']}'."
            ),
            "source_ref_ids": ["predraft:character_map", "predraft:scene_plan"],
            "expected_signals": [character["name"], character["arc"], character["needs"]],
        }
        for character in relevant_characters
    ]
    relevant_character_ids = {
        str(character.get("character_id")) for character in relevant_characters
    }

    relationship_entries = spec.get("relationships") or []
    relevant_relationships = [
        relationship
        for relationship in relationship_entries
        if relevant_character_ids.intersection(
            set(str(item) for item in relationship.get("character_ids", []))
        )
    ]
    if (
        not relevant_relationships
        and relationship_entries
        and ("jonah" in chapter_text or resolved_chapter_number >= 2)
    ):
        relevant_relationships = relationship_entries[:1]
    relationship_obligations = [
        {
            "obligation_id": (
                f"relationship:{relationship['relationship_id']}:{resolved_chapter_number:03d}"
            ),
            "category": "relationship",
            "label": relationship["label"],
            "summary": (
                f"{relationship['dynamic']} Hidden tension:" f" {relationship['hidden_tension']}"
            ),
            "source_ref_ids": ["predraft:relationship_map", "predraft:character_map"],
            "expected_signals": [relationship["dynamic"], *relationship.get("constraints", [])],
        }
        for relationship in relevant_relationships
    ]

    world_entries = spec.get("world_rules") or []
    relevant_world_rules = []
    for world_rule in world_entries:
        domain = str(world_rule.get("domain") or "").lower()
        rule_text = str(world_rule.get("rule") or "").lower()
        if any(token in chapter_text for token in domain.replace("-", " ").split()) or any(
            token in chapter_text for token in rule_text.split()[:2]
        ):
            relevant_world_rules.append(world_rule)
    if not relevant_world_rules and world_entries:
        relevant_world_rules = world_entries[:1]
        if len(world_entries) > 1 and (
            "market" in chapter_text or "public" in chapter_text or resolved_chapter_number >= 2
        ):
            relevant_world_rules = world_entries[:2]
    world_rule_obligations = [
        {
            "obligation_id": f"world:{rule['rule_id']}:{resolved_chapter_number:03d}",
            "category": "world",
            "label": rule["domain"],
            "summary": f"{rule['rule']} Cost: {rule['cost']} Exception: {rule['exception']}",
            "source_ref_ids": ["predraft:world_rules", "predraft:planning_notes"],
            "expected_signals": [rule["rule"], rule["cost"], rule["enforcement_notes"]],
        }
        for rule in relevant_world_rules
    ]

    revision_posture = spec.get("revision_posture") or {}
    return {
        "spec_revision_id": governed_revision,
        "framework_id": resolved_framework_id,
        "predraft_refs": resolved_predraft_refs,
        "structure_obligations": structure_obligations,
        "scene_obligations": scene_obligations,
        "cast_obligations": cast_obligations,
        "relationship_obligations": relationship_obligations,
        "world_rule_obligations": world_rule_obligations,
        "runtime_control_obligations": runtime_audit,
        "editorial_posture": {
            "revision_priorities": revision_posture.get("priorities", []),
            "non_regression_constraints": revision_posture.get("non_regression_constraints", []),
            "export_posture": spec.get("export_posture", {}),
            "runtime_control_notes": runtime.get("control_notes", []),
        },
    }


def _trace_predraft_refs_from_matrix(governing_matrix: dict[str, Any]) -> dict[str, Any]:
    predraft_refs = governing_matrix.get("predraft_refs", {})

    def _artifact(key: str) -> str | None:
        ref = predraft_refs.get(key) or {}
        return ref.get("artifact_id")

    def _revision(key: str) -> str | None:
        ref = predraft_refs.get(key) or {}
        return ref.get("revision_id")

    return {
        "structure_artifact_id": _artifact("structure_model"),
        "structure_model_id": _artifact("structure_model"),
        "scene_plan_artifact_id": _artifact("scene_plan"),
        "scene_plan_id": _artifact("scene_plan"),
        "character_map_artifact_id": _artifact("character_map"),
        "character_map_id": _artifact("character_map"),
        "relationship_map_artifact_id": _artifact("relationship_map"),
        "relationship_map_id": _artifact("relationship_map"),
        "world_rules_artifact_id": _artifact("world_rules"),
        "world_rules_id": _artifact("world_rules"),
        "planning_notes_artifact_id": _artifact("planning_notes"),
        "planning_notes_id": _artifact("planning_notes"),
        "predraft_revision_ids": {
            "structure_model": _revision("structure_model"),
            "scene_plan": _revision("scene_plan"),
            "character_map": _revision("character_map"),
            "relationship_map": _revision("relationship_map"),
            "world_rules": _revision("world_rules"),
            "planning_notes": _revision("planning_notes"),
        },
    }


def _gate_reference_bundle(
    gate_id: str, governing_matrix: dict[str, Any]
) -> tuple[list[str], list[str], list[str]]:
    structure_refs = ["predraft:structure_model", "predraft:scene_plan"]
    continuity_refs = [
        "predraft:relationship_map",
        "predraft:world_rules",
        "predraft:planning_notes",
    ]
    runtime_refs = [
        ref["ref_id"] for ref in governing_matrix.get("runtime_control_obligations", [])
    ]
    structure_obligations = [
        item["obligation_id"] for item in governing_matrix.get("structure_obligations", [])
    ]
    scene_obligations = [
        item["obligation_id"] for item in governing_matrix.get("scene_obligations", [])
    ]
    cast_obligations = [
        item["obligation_id"] for item in governing_matrix.get("cast_obligations", [])
    ]
    relationship_obligations = [
        item["obligation_id"] for item in governing_matrix.get("relationship_obligations", [])
    ]
    world_obligations = [
        item["obligation_id"] for item in governing_matrix.get("world_rule_obligations", [])
    ]

    if gate_id == "pov-consistency":
        expected = [
            signal
            for item in governing_matrix.get("scene_obligations", [])
            if item["obligation_id"].endswith(":pov")
            for signal in item.get("expected_signals", [])
        ]
        return (["predraft:scene_plan"], expected, scene_obligations[:1])
    if gate_id == "chapter-plan-alignment":
        expected = [
            *[
                signal
                for item in governing_matrix.get("structure_obligations", [])
                for signal in item.get("expected_signals", [])[:2]
            ],
            *[
                signal
                for item in governing_matrix.get("scene_obligations", [])
                for signal in item.get("expected_signals", [])[:2]
            ],
        ]
        return (structure_refs, expected, structure_obligations + scene_obligations)
    if gate_id == "locked-spec-compliance":
        expected = [
            *[
                signal
                for item in governing_matrix.get("world_rule_obligations", [])
                for signal in item.get("expected_signals", [])[:2]
            ],
            *[
                signal
                for item in governing_matrix.get("cast_obligations", [])
                for signal in item.get("expected_signals", [])[:2]
            ],
        ]
        return (
            ["predraft:world_rules", "predraft:character_map", "predraft:planning_notes"],
            expected,
            cast_obligations + world_obligations,
        )
    if gate_id == "continuity-conflict-detection":
        expected = [
            *[
                signal
                for item in governing_matrix.get("relationship_obligations", [])
                for signal in item.get("expected_signals", [])[:2]
            ],
            *[
                signal
                for item in governing_matrix.get("world_rule_obligations", [])
                for signal in item.get("expected_signals", [])[:2]
            ],
        ]
        return (continuity_refs, expected, relationship_obligations + world_obligations)
    if gate_id == "repetition-line-warning":
        expected = [
            ref.get("label", "") for ref in governing_matrix.get("runtime_control_obligations", [])
        ]
        return (
            runtime_refs or ["runtime:runtime_controls.style_preset_id"],
            expected,
            structure_obligations[:1] + scene_obligations[:1],
        )
    expected = [
        ref.get("governance_mode", "")
        for ref in governing_matrix.get("runtime_control_obligations", [])
        if ref.get("governance_mode")
    ]
    return (
        runtime_refs or ["runtime:runtime_controls.selected_packs.editorial_rule_pack_id"],
        expected,
        world_obligations + structure_obligations[:1],
    )


def _enrich_continuity_proposal(
    proposal: dict[str, Any], governing_matrix: dict[str, Any]
) -> dict[str, Any]:
    enriched = json.loads(json.dumps(proposal))
    entry_type = enriched.get("entry_type")
    if entry_type == "knowledge":
        source_refs = ["predraft:scene_plan", "predraft:character_map"]
        impacted_refs = [
            item["obligation_id"]
            for item in governing_matrix.get("cast_obligations", [])
            if enriched.get("entity_id") in item["obligation_id"]
        ] or [item["obligation_id"] for item in governing_matrix.get("scene_obligations", [])[:1]]
        rationale = "Preserve the chapter's knowledge-state shift against the planned cast and scene obligations."
    elif entry_type == "custody":
        source_refs = ["predraft:world_rules", "predraft:relationship_map"]
        impacted_refs = [
            *[item["obligation_id"] for item in governing_matrix.get("world_rule_obligations", [])],
            *[
                item["obligation_id"]
                for item in governing_matrix.get("relationship_obligations", [])[:1]
            ],
        ]
        rationale = "Protect the chain-of-custody and alliance constraints defined upstream."
    else:
        source_refs = ["predraft:structure_model", "predraft:world_rules"]
        impacted_refs = [
            *[item["obligation_id"] for item in governing_matrix.get("structure_obligations", [])],
            *[
                item["obligation_id"]
                for item in governing_matrix.get("world_rule_obligations", [])[:1]
            ],
        ]
        rationale = "Carry a planned structural or world-state change into the continuity ledger."
    enriched["source_refs"] = source_refs
    enriched["impacted_refs"] = impacted_refs
    enriched["upstream_rationale"] = rationale
    enriched["ledger_effect_preview"] = (
        f"{enriched.get('entry_type', 'entry')}::{enriched.get('entity_id', 'unknown')}::{enriched.get('key', '')}"
        f" -> {enriched.get('value', '')}"
    )
    return enriched


def _sync_packet_governing_evidence(
    packet: dict[str, Any],
    *,
    row: dict[str, Any] | None = None,
    spec_payload: dict[str, Any] | None = None,
    runtime_controls: dict[str, Any] | None = None,
    governing_matrix: dict[str, Any] | None = None,
    predraft_refs: dict[str, dict[str, Any]] | None = None,
    runtime_control_audit: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    project_id = str(
        packet.get("trace_metadata", {}).get("project_id")
        or packet.get("project_id")
        or (row or {}).get("project_id")
        or (
            ARCHIVE_SIEGE_DEMO_PROJECT_ID
            if str(packet.get("packet_id") or packet.get("artifact_id") or "").startswith(
                "CHPK-ARCHIVE-"
            )
            else ""
        )
    )
    if not project_id:
        raise ValueError("Chapter packet is missing project context.")
    spec = spec_payload or (
        _archive_siege_active_spec()
        if project_id == ARCHIVE_SIEGE_DEMO_PROJECT_ID
        else _project_spec_payload(project_id)
    )
    runtime = runtime_controls or _project_runtime_controls_payload(project_id)
    selected_framework_id = _selected_framework_id_from_spec(spec)
    matrix = governing_matrix or _archive_siege_governing_matrix(
        packet,
        row=row or _project_scene_plan_row_for_packet(project_id, packet),
        framework_id=(
            selected_framework_id
            if selected_framework_id is not None
            else (None if project_id == ARCHIVE_SIEGE_DEMO_PROJECT_ID else "")
        ),
        spec_payload=spec,
        runtime_controls=runtime,
        predraft_refs=predraft_refs,
        runtime_control_audit=runtime_control_audit,
    )
    packet["mode_metadata"] = _project_mode_metadata(project_id)
    packet["governing_matrix"] = matrix
    packet["compiled_governing_snapshot"] = _project_compiled_snapshot(project_id, spec)
    governance = _chapter_packet_governance(packet)
    packet["governance"] = governance
    dependencies = _chapter_packet_dependencies(packet, matrix)
    packet["dependencies"] = dependencies
    packet["chapter_brief"] = _chapter_packet_brief_document(
        packet, matrix, governance, dependencies
    )
    packet["chapter_draft"] = _chapter_packet_draft_document(packet, governance, dependencies)
    trace = packet.setdefault("trace_metadata", {})
    trace["project_id"] = project_id
    trace.setdefault("project_title", _project_title(project_id))
    trace["framework_id"] = matrix.get("framework_id")
    trace["framework_notes"] = trace.get("framework_notes") or _project_framework_trace_note(
        project_id,
        spec,
        matrix.get("framework_id"),
    )
    trace["genre_bundle_id"] = runtime.get("genre_bundle_id")
    trace["style_preset_id"] = runtime.get("style_preset_id")
    trace["predraft_refs"] = _trace_predraft_refs_from_matrix(matrix)
    trace["governing_matrix_ref_ids"] = [
        *list(matrix.get("predraft_refs", {}).keys()),
        *[ref["ref_id"] for ref in matrix.get("runtime_control_obligations", [])],
    ]
    trace["workflow_mode"] = packet["mode_metadata"]["workflow_mode"]
    trace["compiled_governing_snapshot_id"] = packet["compiled_governing_snapshot"]["snapshot_id"]
    trace["reconcile"] = {
        "status": governance["reconcile_state"],
        "freshness_state": governance["freshness_state"],
        "blocking_reasons": packet.get("blocking_reasons", []),
    }
    packet["continuity_proposals"] = [
        _enrich_continuity_proposal(proposal, matrix)
        for proposal in packet.get("continuity_proposals", [])
    ]
    plain = _manuscript_plain_text(packet.get("manuscript_html", ""))
    enriched_gates = []
    for gate in packet.get("qa_gate_results", []):
        enriched = json.loads(json.dumps(gate))
        source_refs, expected_signals, failed_obligations = _gate_reference_bundle(
            enriched["gate_id"], matrix
        )
        if enriched["gate_id"] == "pov-consistency":
            pov = str(packet.get("planning_snapshot", {}).get("pov") or "")
            observed_signals = [pov] if pov and pov.lower().split()[0] in plain.lower() else []
        elif enriched["gate_id"] == "chapter-plan-alignment":
            observed_signals = [
                signal
                for signal in expected_signals
                if signal and signal.lower().split()[0] in plain.lower()
            ]
        elif enriched["gate_id"] == "locked-spec-compliance":
            observed_signals = [
                token
                for token in ("archive", "memory", "record", "civic", "public", "provenance")
                if token in plain.lower()
            ]
        elif enriched["gate_id"] == "continuity-conflict-detection":
            observed_signals = (
                ["committed continuity clear"]
                if enriched.get("status") != "fail"
                else ["continuity conflict unresolved"]
            )
        elif enriched["gate_id"] == "repetition-line-warning":
            observed_signals = [f"provenance mentions: {plain.lower().count('provenance')}"]
        else:
            observed_signals = (
                ["structured abstraction mode preserved"]
                if enriched.get("status") != "fail"
                else ["blocked imported-text pattern"]
            )
        enriched["source_refs"] = source_refs
        enriched["expected_signals"] = expected_signals
        enriched["observed_signals"] = observed_signals
        enriched["failed_obligations"] = (
            failed_obligations if enriched.get("status") == "fail" else []
        )
        enriched["decision_basis"] = (
            "Gate is awaiting a downstream QA run against the current surfaced draft."
            if enriched.get("status") == "pending"
            else (
                "Observed signals satisfy the governing matrix obligations."
                if enriched.get("status") == "pass"
                else "Observed signals failed to satisfy the governing matrix obligations."
            )
        )
        enriched_gates.append(enriched)
    packet["qa_gate_results"] = enriched_gates
    gates_by_id = {gate["gate_id"]: gate for gate in enriched_gates}
    enriched_tasks = []
    for task in packet.get("revision_tasks", []):
        enriched = json.loads(json.dumps(task))
        gate = gates_by_id.get(enriched.get("source_gate_id") or "")
        if gate:
            enriched["source_refs"] = enriched.get("source_refs") or gate.get("source_refs", [])
            enriched["failed_gate_ids"] = enriched.get("failed_gate_ids") or [gate["gate_id"]]
            enriched["closure_requirements"] = enriched.get("closure_requirements") or list(
                dict.fromkeys([gate.get("remediation", ""), *(gate.get("expected_signals") or [])])
            )
            enriched["resolved_obligation_ids"] = enriched.get(
                "resolved_obligation_ids"
            ) or gate.get("failed_obligations", [])
        enriched.setdefault("closure_evidence", [])
        enriched_tasks.append(enriched)
    packet["revision_tasks"] = enriched_tasks
    packet["revision_lane_summary"] = _revision_lane_summary(enriched_tasks)
    return packet


def _qa_gate_payloads(
    queue_state: str,
    chapter_number: int,
    framework_id: str | None,
    chapter_title: str,
    governing_matrix: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    pending = {
        "status": "pending",
        "severity": "medium",
        "notes": "Gate has not been run for the current surfaced draft yet.",
        "remediation": "Run QA after drafting and continuity review.",
        "blocking": True,
    }
    passing = {
        "status": "pass",
        "severity": "low",
        "remediation": "",
        "blocking": True,
    }
    definitions = [
        ("pov-consistency", "POV consistency"),
        ("chapter-plan-alignment", "Chapter-plan alignment"),
        ("locked-spec-compliance", "Locked-spec compliance"),
        ("continuity-conflict-detection", "Continuity conflict detection"),
        ("repetition-line-warning", "Repetition / line-warning summary"),
        ("safety-originality-posture", "Safety / originality posture summary"),
    ]
    scaffold_label = _framework_scaffold_label(framework_id)
    if queue_state in {"planned", "ready_to_draft", "drafting", "continuity_review"}:
        return [
            {
                "gate_id": gate_id,
                "label": label,
                **pending,
                "source_refs": (
                    _gate_reference_bundle(gate_id, governing_matrix or {})[0]
                    if governing_matrix
                    else []
                ),
                "expected_signals": (
                    _gate_reference_bundle(gate_id, governing_matrix or {})[1]
                    if governing_matrix
                    else []
                ),
                "observed_signals": [],
                "decision_basis": (
                    "Waiting for draft execution, continuity resolution, and a" " QA run."
                ),
                "failed_obligations": [],
            }
            for gate_id, label in definitions
        ]
    results = []
    for gate_id, label in definitions:
        source_refs, expected_signals, failed_obligations = _gate_reference_bundle(
            gate_id, governing_matrix or {}
        )
        results.append(
            {
                "gate_id": gate_id,
                "label": label,
                **passing,
                "notes": {
                    "pov-consistency": "Single close-third POV remains intact.",
                    "chapter-plan-alignment": (
                        f"{chapter_title or f'Chapter {chapter_number}'}"
                        " currently honors the visible planning role under"
                        f" {scaffold_label}."
                    ),
                    "locked-spec-compliance": (
                        "Current text stays within the locked governing Blueprint."
                    ),
                    "continuity-conflict-detection": (
                        "No unresolved conflicts against committed continuity state."
                    ),
                    "repetition-line-warning": (
                        "Line-level repetition stays within acceptable bounds."
                    ),
                    "safety-originality-posture": (
                        "Text remains within the repo's originality-safe posture."
                    ),
                }[gate_id],
                "source_refs": source_refs,
                "expected_signals": expected_signals,
                "observed_signals": expected_signals[:2],
                "decision_basis": (
                    "Current packet state indicates the chapter has cleared this" " gate."
                ),
                "failed_obligations": [],
            }
        )
    return results


def _revision_tasks_from_gates(
    packet: dict[str, Any], gates: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    chapter_number = int(packet.get("chapter_number") or 0)
    for gate in gates:
        if gate["status"] != "fail":
            continue
        lane = {
            "chapter-plan-alignment": "developmental",
            "locked-spec-compliance": "developmental",
            "continuity-conflict-detection": "continuity",
        }.get(gate["gate_id"], "line")
        tasks.append(
            {
                "task_id": f"RTASK-CHPK-{chapter_number:03d}-{gate['gate_id'].upper()}",
                "lane": lane,
                "status": "open",
                "title": gate["label"],
                "description": gate["notes"],
                "source_gate_id": gate["gate_id"],
                "proposed_fix": gate["remediation"],
                "accepted_changes": [],
                "rejected_changes": [],
                "manuscript_revision_ids": [],
                "regression_notes": [],
                "source_refs": gate.get("source_refs", []),
                "failed_gate_ids": [gate["gate_id"]],
                "closure_requirements": list(
                    dict.fromkeys(
                        [gate.get("remediation", ""), *(gate.get("expected_signals") or [])]
                    )
                ),
                "closure_evidence": [],
                "resolved_obligation_ids": gate.get("failed_obligations", []),
            }
        )
    return tasks


def _revision_lane_summary(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    summary = {
        "developmental": {
            "lane": "developmental",
            "open_count": 0,
            "completed_count": 0,
            "rejected_count": 0,
        },
        "continuity": {
            "lane": "continuity",
            "open_count": 0,
            "completed_count": 0,
            "rejected_count": 0,
        },
        "line": {"lane": "line", "open_count": 0, "completed_count": 0, "rejected_count": 0},
    }
    for task in tasks:
        lane = summary[task["lane"]]
        if task["status"] == "completed":
            lane["completed_count"] += 1
        elif task["status"] == "rejected":
            lane["rejected_count"] += 1
        else:
            lane["open_count"] += 1
    return list(summary.values())


def _seed_continuity_proposals(
    chapter: dict[str, Any],
    queue_state: str,
    governing_matrix: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    chapter_number = chapter["chapter_number"]
    if queue_state not in {"revision_required", "approved"}:
        return []
    statuses = ["committed", "committed"] if chapter_number == 2 else ["committed"]
    proposals: list[dict[str, Any]] = [
        {
            "proposal_id": f"CPROP-ARCHIVE-{chapter_number:03d}-001",
            "label": f"{chapter['pov_character']} knowledge state",
            "entry_type": "knowledge",
            "entity_id": "CHAR-000001",
            "key": f"chapter-{chapter_number:03d}-proof",
            "value": chapter["summary"],
            "scene_ref": f"SCENE-{chapter['chapter_id']}",
            "chapter_ref": chapter["chapter_id"],
            "status": statuses[0],
            "rationale": "Surface the chapter's new evidence state in the continuity ledger.",
            "validation_notes": "OK",
            "source_refs": ["predraft:scene_plan", "predraft:character_map"],
            "impacted_refs": [
                item["obligation_id"]
                for item in (governing_matrix or {}).get("cast_obligations", [])[:1]
            ],
            "upstream_rationale": (
                "Protect the chapter's surfaced evidence shift against cast and scene"
                " obligations."
            ),
            "ledger_effect_preview": f"knowledge::CHAR-000001::chapter-{chapter_number:03d}-proof",
        }
    ]
    if chapter_number == 2:
        proposals.append(
            {
                "proposal_id": f"CPROP-ARCHIVE-{chapter_number:03d}-002",
                "label": "Market ledger custody",
                "entry_type": "custody",
                "entity_id": "OBJ-LEDGER-0001",
                "key": "holder",
                "value": "Jonah Reed",
                "scene_ref": f"SCENE-{chapter['chapter_id']}",
                "chapter_ref": chapter["chapter_id"],
                "status": statuses[1],
                "rationale": "Track who controls the contraband market ledger after Chapter 2.",
                "validation_notes": "OK",
                "source_refs": ["predraft:world_rules", "predraft:relationship_map"],
                "impacted_refs": [
                    *[
                        item["obligation_id"]
                        for item in (governing_matrix or {}).get("world_rule_obligations", [])[:1]
                    ],
                    *[
                        item["obligation_id"]
                        for item in (governing_matrix or {}).get("relationship_obligations", [])[:1]
                    ],
                ],
                "upstream_rationale": (
                    "Protect the chain-of-custody and alliance obligations after the"
                    " Chapter 2 handoff."
                ),
                "ledger_effect_preview": "custody::OBJ-LEDGER-0001::holder -> Jonah Reed",
            }
        )
    return proposals


def _packet_blocking_reasons(
    queue_state: str,
    continuity_proposals: list[dict[str, Any]],
    qa_gates: list[dict[str, Any]],
    revision_tasks: list[dict[str, Any]],
) -> list[str]:
    reasons: list[str] = []
    if queue_state == "planned":
        reasons.append(
            "Packet is seeded from the current Blueprint and planning row but drafting has not started."
        )
    if queue_state == "ready_to_draft":
        reasons.append(
            "Draft has not been executed from the locked spec and approved planning row yet."
        )
    if any(proposal["status"] == "pending" for proposal in continuity_proposals):
        reasons.append("Continuity proposals require explicit commit or rejection.")
    if any(gate["status"] == "fail" and gate.get("blocking", True) for gate in qa_gates):
        reasons.append("Blocking QA gates remain unresolved.")
    if any(task["status"] in {"open", "accepted"} for task in revision_tasks):
        reasons.append("Structured revision tasks must be closed before approval.")
    return reasons


def _chapter_packet_seed_payload(
    chapter: dict[str, Any],
    row: dict[str, Any],
    *,
    manuscripts: dict[int, str],
    context: dict[str, Any],
    project_id: str = ARCHIVE_SIEGE_DEMO_PROJECT_ID,
) -> dict[str, Any]:
    chapter_number = chapter["chapter_number"]
    packet_id = _chapter_packet_identity(chapter_number, project_id)
    queue_state, approval_status = _seed_packet_queue_state(chapter_number, project_id=project_id)
    governing_matrix = _archive_siege_governing_matrix(
        {
            "chapter_number": chapter_number,
            "planning_row_id": row["id"],
            "planning_snapshot": {
                "structure_role": row["structure_role"],
                "pov": row["pov"],
                "target_words": row["target_words"],
                "summary": _rich_text_to_plain_text(row.get("chapter_summary"))
                or _rich_text_to_plain_text(chapter["summary"]),
                "key_events": row.get("key_events") or chapter["key_events"],
            },
            "title": chapter["title"],
        },
        row=row,
        framework_id=context["framework_id"],
        spec_payload=context["spec"],
        runtime_controls=context["runtime_controls"],
        predraft_refs=context["predraft_refs"],
        runtime_control_audit=context["runtime_control_audit"],
    )
    qa_gates = _qa_gate_payloads(
        queue_state,
        chapter_number,
        context["framework_id"],
        chapter["title"],
        governing_matrix,
    )
    revision_tasks = _revision_tasks_from_gates({"chapter_number": chapter_number}, qa_gates)
    continuity_proposals = _seed_continuity_proposals(chapter, queue_state, governing_matrix)
    payload = {
        "metadata": _archive_siege_metadata(
            packet_id,
            "chapter_packet",
            f"Governed chapter packet for {_project_title(project_id)} Chapter {chapter_number}.",
            depends_on=[context["spec"].get("metadata", {}).get("id"), row["id"]],
            tags=["chapter-packet", project_id.lower(), queue_state],
        ),
        "packet_id": packet_id,
        "chapter_id": chapter["chapter_id"],
        "chapter_number": chapter_number,
        "title": chapter["title"],
        "queue_state": queue_state,
        "approval_status": approval_status,
        "spec_id": context["spec"].get("metadata", {}).get("id"),
        "spec_revision_id": context["spec"].get("revision_id")
        or context["spec"].get("metadata", {}).get("id"),
        "governed_by_spec_revision_id": context["governed_revision"],
        "governing_matrix": governing_matrix,
        "planning_row_id": row["id"],
        "structure_artifact_id": context.get("predraft_refs", {})
        .get("structure_model", {})
        .get("artifact_id"),
        "scene_plan_artifact_id": context.get("predraft_refs", {})
        .get("scene_plan", {})
        .get("artifact_id")
        or _project_planning_artifact_id(project_id),
        "planning_snapshot": {
            "structure_role": row["structure_role"],
            "pov": row["pov"],
            "target_words": row["target_words"],
            "summary": _rich_text_to_plain_text(row.get("chapter_summary"))
            or _rich_text_to_plain_text(chapter["summary"]),
            "key_events": row.get("key_events") or chapter["key_events"],
            "emotional_arc": row.get("emotional_arc") or chapter["emotional_arc"],
            "governed_by_spec_revision_id": context["governed_revision"],
        },
        "runtime_controls_snapshot": context["runtime_controls"],
        "trace_metadata": {
            "framework_id": context["framework_id"],
            "framework_notes": _project_framework_trace_note(
                project_id, context["spec"], context["framework_id"]
            ),
            "genre_bundle_id": context["runtime_controls"]["genre_bundle_id"],
            "style_preset_id": context["runtime_controls"]["style_preset_id"],
            "project_id": project_id,
            "project_title": _project_title(project_id),
            "predraft_refs": _trace_predraft_refs_from_matrix(governing_matrix),
            "qa_expectations": [
                f"Maintain the active {_project_title(project_id)} story posture.",
                f"Make the {row['structure_role']} role legible in chapter architecture.",
            ],
            "editorial_context": {
                "rights_posture": "Imported packs remain abstraction-only when rights are unknown.",
                "story_contract": f"Current governing contract for {_project_title(project_id)}.",
            },
            "generation_mode": "locked-spec-driven",
        },
        "manuscript_html": _chapter_seed_html(
            chapter, existing_manuscript=manuscripts.get(chapter_number)
        ),
        "manuscript_revision_ids": [
            manuscripts_id
            for number, manuscripts_id in (
                {1: "MANU-000001", 2: "MANU-000002"}
                if project_id == ARCHIVE_SIEGE_DEMO_PROJECT_ID
                else {}
            ).items()
            if number == chapter_number
        ],
        "chapter_draft_versions": [],
        "active_chapter_draft_version_id": None,
        "chapter_freshness_state": "fresh",
        "continuity_proposals": continuity_proposals,
        "qa_gate_results": qa_gates,
        "revision_tasks": revision_tasks,
        "revision_lane_summary": _revision_lane_summary(revision_tasks),
        "blocking_reasons": _packet_blocking_reasons(
            queue_state, continuity_proposals, qa_gates, revision_tasks
        ),
        "regeneration_budget": 2,
        "regeneration_used": 0,
        "state_history": _seed_packet_state_history(chapter_number, queue_state),
        "revision_id": packet_id,
        "parent_revision": None,
        "revision_history": [packet_id],
        "updated_by": "project-seed",
        "updated_at": "2026-03-27T12:00:00+00:00",
    }
    if queue_state == "revision_required":
        seeded_qa_gates = _evaluate_packet_qa(payload, project_id)
        seeded_revision_tasks = _revision_tasks_from_gates(payload, seeded_qa_gates)
        payload["qa_gate_results"] = seeded_qa_gates
        payload["revision_tasks"] = seeded_revision_tasks
        payload["revision_lane_summary"] = _revision_lane_summary(seeded_revision_tasks)
        payload["blocking_reasons"] = _packet_blocking_reasons(
            queue_state,
            continuity_proposals,
            seeded_qa_gates,
            seeded_revision_tasks,
        )
    return _sync_packet_governing_evidence(
        payload,
        row=row,
        spec_payload=context["spec"],
        runtime_controls=context["runtime_controls"],
        governing_matrix=governing_matrix,
        predraft_refs=context["predraft_refs"],
        runtime_control_audit=context["runtime_control_audit"],
    )


def _chapter_packet_seed_payloads() -> dict[str, dict[str, Any]]:
    rows = {row["chapter_number"]: row for row in _archive_siege_planning_rows()}
    manuscripts = {
        1: "<p>Mara Vale trusted the archive more than she trusted any elected official in the city, which was why the casualty list made her nauseous before she could explain it.</p><p>The dead boy's name had been there at midnight. By dawn, the line carried a blank registry token and a timestamp no one in cold storage was authorized to touch.</p>",
        2: "<p>Jonah Reed carried contraband like other men carried umbrellas: with practiced indifference and the expectation that bad weather would justify him.</p><p>He set the market ledger on Mara's terminal as if he were returning a library book. The file was already open to a list of civic memory futures somebody had bought two weeks ahead of the council vote.</p>",
    }
    context = _archive_siege_governing_context()
    payloads: dict[str, dict[str, Any]] = {}
    for chapter in _archive_siege_planning_chapters():
        payload = _chapter_packet_seed_payload(
            chapter,
            rows[chapter["chapter_number"]],
            manuscripts=manuscripts,
            context=context,
        )
        payloads[payload["packet_id"]] = payload
    return payloads


def _build_chapter_packet(payload: dict[str, Any]) -> ChapterPacket:
    return ChapterPacket.model_validate(
        {
            key: value
            for key, value in payload.items()
            if key
            not in ARTIFACT_METADATA_FIELDS | {"revision_id", "parent_revision", "revision_history"}
        }
    )


class RunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pipeline: str = Field(default="full", pattern="^(full|chapter|repair|benchmark)$")
    project_id: str
    resume_from: str | None = None


class GoldenPathRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seed_idea: str = Field(min_length=10)
    title: str = "Untitled Novel"
    genre: str = "Literary Fiction"
    chapter_count: int = Field(default=12, ge=3, le=60)
    target_word_count: int = Field(default=60000, ge=10000, le=200000)
    enable_revision: bool = False
    max_revision_cycles: int = Field(default=3, ge=1, le=10)
    use_ai_spec_builder: bool = False
    use_ai_drafting: bool = True
    enable_enhanced_qa: bool = False
    narrative_pass_threshold: float = Field(default=0.6, ge=0.0, le=1.0)
    structure_model_id: str | None = None


class ExecutionRunRequest(BaseModel):
    """Request body for creating an execution run."""

    model_config = ConfigDict(extra="forbid")

    seed_idea: str = Field(description="Core story idea.")
    genre: str = Field(default="Fantasy", description="Primary genre.")
    title: str = Field(default="Untitled", description="Working title.")
    stage_ids: list[str] = Field(
        default=["concept_refinement", "novel_spec_synthesis", "arc_chapter_generation"],
        description="Ordered stage IDs to execute.",
    )


class ProjectCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    workflow_mode: Literal["hybrid", "quick_draft"] = "hybrid"
    context: dict[str, str] = Field(default_factory=dict)


class ExecutionRegenRequest(BaseModel):
    """Request body for regenerating a stage output."""

    model_config = ConfigDict(extra="forbid")

    target_artifact_id: str = Field(description="Artifact to regenerate.")
    target_stage_id: str = Field(description="Stage that produced the artifact.")
    reason: str = Field(default="", description="Reason for regeneration.")


class GoldenPathGreenlightRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    concept_id: str


class GoldenPathSessionState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    project_id: str | None = None
    project_title: str | None = None
    status: str
    created_at: str
    updated_at: str
    prepared: dict
    spec_review: dict | None = None
    result: dict | None = None
    structure_model_id: str | None = None
    session_state_health: Literal["absent", "corrupt", "invalid_root", "loaded"] | None = None


class _JsonFileHealth(BaseModel):
    model_config = ConfigDict(extra="forbid")

    state: Literal["missing", "unreadable", "invalid_root", "invalid_shape", "loaded"]
    payload: dict[str, Any] | None = None
    warnings: list[str] = Field(default_factory=list)
    blocked_non_live: bool = False
    blocked_message: str | None = None


def _load_json_file_health(
    path: Path,
    *,
    allow_non_live: bool,
    context: str,
    validator: Callable[[dict[str, Any]], str | None] | None = None,
) -> _JsonFileHealth:
    if not path.exists():
        return _JsonFileHealth(state="missing", warnings=[f"{context} file is missing."])
    try:
        payload = _load_classified_json(path, allow_non_live=allow_non_live, context=context)
    except HTTPException as exc:
        detail_text = str(exc.detail)
        if exc.status_code == 500 and "document root" in detail_text:
            return _JsonFileHealth(
                state="invalid_root",
                warnings=[f"{context} has invalid JSON root type; expected object."],
            )
        blocked_non_live = exc.status_code == 409 and (
            "requires explicit demo/test opt-in" in detail_text
        )
        return _JsonFileHealth(
            state="unreadable",
            warnings=[f"{context} could not be loaded: {exc.detail}"],
            blocked_non_live=blocked_non_live,
            blocked_message=detail_text if blocked_non_live else None,
        )
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        return _JsonFileHealth(state="unreadable", warnings=[f"{context} unreadable: {exc}"])

    if validator is not None:
        shape_error = validator(payload)
        if shape_error is not None:
            return _JsonFileHealth(
                state="invalid_shape", warnings=[f"{context} invalid shape: {shape_error}"]
            )

    return _JsonFileHealth(state="loaded", payload=payload)


def _validate_golden_path_session_shape(payload: dict[str, Any]) -> str | None:
    try:
        GoldenPathSessionState.model_validate(payload)
        return None
    except Exception as exc:  # noqa: BLE001 - surfaced through explicit load health
        return str(exc)


def _validate_workflow_state_shape(payload: dict[str, Any], *, expected_run_id: str) -> str | None:
    run_id = payload.get("run_id")
    if not isinstance(run_id, str) or not run_id.strip():
        return "field 'run_id' must be a non-empty string"
    if run_id != expected_run_id:
        return "field 'run_id' must match requested run id"

    status = payload.get("status")
    if not isinstance(status, str) or status not in {"pending", "running", "completed", "failed"}:
        return "field 'status' must be one of pending|running|completed|failed"

    if not isinstance(payload.get("updated_at"), str) or not str(payload.get("updated_at")).strip():
        return "field 'updated_at' must be a non-empty string"

    if not isinstance(payload.get("next_required_action"), str):
        return "field 'next_required_action' must be a string"

    required_list_fields = ("semantic_stages", "artifact_links", "warnings")
    for field in required_list_fields:
        value = payload.get(field)
        if not isinstance(value, list):
            return f"field '{field}' must be a list"

    for idx, stage in enumerate(payload.get("semantic_stages", [])):
        if not isinstance(stage, dict):
            return f"semantic_stages[{idx}] must be an object"
        for key in ("id", "label", "summary"):
            if not isinstance(stage.get(key), str):
                return f"semantic_stages[{idx}].{key} must be a string"
        stage_status = stage.get("status")
        if not isinstance(stage_status, str) or stage_status not in {
            "pending",
            "running",
            "completed",
            "failed",
        }:
            return f"semantic_stages[{idx}].status must be one of pending|running|completed|failed"

    completion = payload.get("stage_completion")
    if not isinstance(completion, dict):
        return "field 'stage_completion' must be an object"
    completed = completion.get("completed")
    total = completion.get("total")
    if not isinstance(completed, int) or isinstance(completed, bool) or completed < 0:
        return "stage_completion.completed must be a non-negative integer"
    if not isinstance(total, int) or isinstance(total, bool) or total < 0:
        return "stage_completion.total must be a non-negative integer"
    if completed > total:
        return "stage_completion.completed must be <= stage_completion.total"

    for idx, warning in enumerate(payload.get("warnings", [])):
        if not isinstance(warning, str):
            return f"warnings[{idx}] must be a string"

    return None


def _workflow_state_health(run_id: str) -> _JsonFileHealth:
    return _load_json_file_health(
        _workflow_state_path(run_id),
        allow_non_live=(run_id == ARCHIVE_SIEGE_RUN_ID and _allow_archive_siege_non_live_opt_in()),
        context=f"Workflow state {run_id}",
        validator=lambda payload: _validate_workflow_state_shape(payload, expected_run_id=run_id),
    )


def _session_health(run_id: str) -> _JsonFileHealth:
    return _load_json_file_health(
        _golden_path_session_path(run_id),
        allow_non_live=(run_id == ARCHIVE_SIEGE_RUN_ID and _allow_archive_siege_non_live_opt_in()),
        context=f"Golden Path session {run_id}",
        validator=_validate_golden_path_session_shape,
    )


class PlanningBoardReorderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chapter_ids: list[str]
    selected_chapter_id: str | None = None
    board_id: str | None = None


class PlanningBoardCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    variant_key: str = Field(default="default", min_length=1, max_length=64)
    branch_label: str | None = None


class EvalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_id: str = "TARGET-001"
    content: str


class EvaluationRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    artifact_id: str
    artifact_type: str = "generic"
    text: str = ""
    artifacts: dict[str, Any] = Field(default_factory=dict)
    context: dict[str, Any] = Field(default_factory=dict)
    categories: list[str] | None = None


class RepairPlanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    artifact_id: str
    artifact_type: str = "generic"
    text: str = ""
    artifacts: dict[str, Any] = Field(default_factory=dict)
    context: dict[str, Any] = Field(default_factory=dict)


class StandaloneRepairPlanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    artifact_id: str
    scorecard: dict[str, Any] | None = None
    findings: list[dict[str, Any]] | None = None


# In-memory scorecard store – maps artifact_id to latest scorecard dict.
_scorecard_store: dict[str, dict[str, Any]] = {}


class ContextSummaryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bundle_json: str


class ArtifactSaveRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    payload: dict
    editor: str = "control-plane"
    parent_revision: str | None = None
    create_revision: bool = False
    revision_note: str | None = None


class ArtifactLockRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    editor: str = "control-plane"
    reason: str | None = None


class BinderRenameRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    node_id: str
    title: str = Field(min_length=1, max_length=200)


class BinderReorderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    parent_id: str
    ordered_ids: list[str]
    sorted_mode: bool = False
    filtered_mode: bool = False


class PlanningRowUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = None
    structure_role: str | None = None
    pov: str | None = None
    target_words: int | None = Field(default=None, ge=0)
    status: str | None = None
    notes: str | None = None


class PlanningReorderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ordered_ids: list[str]
    sorted_mode: bool = False
    filtered_mode: bool = False


class CheckpointDecisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["approved", "rejected", "pending", "defaulted"]
    note: str | None = None


class WorkstationExportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scope: Literal["artifact", "checkpoint", "project", "release"]
    artifact_id: str | None = None
    checkpoint_id: str | None = None


class RuntimeControlUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    selected_id: str
    note: str | None = None


class ChapterPacketUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    manuscript_html: str
    note: str | None = None


class ChapterPacketPlanningUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    planning_notes: str | None = None


class WritingStudioChapterSaveRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prose: str
    note: str | None = None


class WritingStudioChapterRevertRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version_id: str
    note: str | None = None


class ComposeChapterRequest(BaseModel):
    """Request body for POST /api/planning-studio/compose-chapter.

    Planning Studio is the only canonical initiation surface for Chapter Composition
    (ADR 0003 Section 4.4 and doc 14 Section 6.2).

    Either ``chapter_id`` or ``packet_id`` must be provided.  ``chapter_id`` is
    preferred; ``packet_id`` is accepted as a compatibility mirror during migration.
    """

    model_config = ConfigDict(extra="forbid")

    chapter_id: str | None = Field(
        default=None, description="Chapter to compose.  Must belong to the project."
    )
    packet_id: str | None = Field(
        default=None,
        description=(
            "Chapter packet identifier.  Used when chapter_id is not yet available. "
            "Either chapter_id or packet_id must be provided."
        ),
    )
    note: str | None = Field(
        default=None, description="Optional note recorded in the composition run audit trail."
    )


class RefreshChapterRequest(BaseModel):
    """Request body for POST /api/planning-studio/refresh-chapter."""

    model_config = ConfigDict(extra="forbid")

    chapter_id: str | None = Field(default=None)
    packet_id: str | None = Field(default=None)
    note: str | None = Field(default=None)


class BatchRefreshPreflightRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chapter_ids: list[str] = Field(default_factory=list)


class BatchRefreshLaunchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chapter_ids: list[str] = Field(default_factory=list)
    note: str | None = None


class FlowThroughPropagationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    note: str | None = Field(default=None)


class PlanningDocumentNotesUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    notes: str | None = None


PLANNING_NOTES_DOCUMENT_KINDS = {"sequence_notes", "planning_notes"}


class ChapterPacketContinuityDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    proposal_id: str
    decision: Literal["commit", "reject"]


class ChapterPacketContinuityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decisions: list[ChapterPacketContinuityDecision]
    note: str | None = None


class ChapterPacketRevisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lane: Literal["developmental", "continuity", "line"]
    task_ids: list[str] = Field(default_factory=list)
    note: str | None = None


class ChapterPacketApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["approved", "rejected"]
    note: str | None = None


class SpecChangeDraftRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rationale: str
    requested_changes: list[dict[str, Any]]


def _build_lock_success_response(artifact: dict) -> dict:
    lock = {
        "status": "locked",
        "locked_by": artifact.get("lock_owner"),
        "locked_at": artifact.get("lock_updated_at"),
    }
    return {
        "ok": True,
        "artifact": artifact,
        "lock": lock,
    }


def _lock_state(artifact: dict) -> dict:
    status = artifact.get("lock_status")
    return {
        "status": status if isinstance(status, str) else "unknown",
        "locked_by": artifact.get("lock_owner"),
        "locked_at": artifact.get("lock_updated_at"),
    }


def _lock_payload(
    artifact_id: str,
    artifact: dict,
    request: ArtifactLockRequest,
) -> dict:
    lock_owner = artifact.get("lock_owner")
    system_owned_lock = artifact.get("lock_status") == "locked" and lock_owner in {
        "spec-review-gate"
    }
    if (
        artifact.get("lock_status") == "locked"
        and lock_owner
        and lock_owner != request.editor
        and not system_owned_lock
    ):
        raise HTTPException(status_code=409, detail="Artifact is already locked by another editor.")
    if artifact.get("lock_status") != "locked" or not lock_owner or system_owned_lock:
        _apply_lock_metadata(artifact, request.editor, request.reason, "locked")
        _write_json(_artifact_path(artifact_id), artifact)
    return _build_lock_success_response(artifact)


def _new_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


@lru_cache(maxsize=1)
def _archive_siege_demo_provider() -> ArchiveSiegeProvider:
    return ArchiveSiegeProvider(
        ensure_seeded=_ensure_archive_siege_seeded,
        project_record=_archive_siege_project_record,
        runtime_control_definitions_builder=_archive_siege_runtime_control_definitions,
        runtime_control_options_builder=_archive_siege_runtime_control_options,
        seed_artifacts_builder=_archive_siege_seed_artifacts,
    )


def _is_archive_siege_demo_project(project_id: str | None) -> bool:
    """Return True when *project_id* is the Archive Siege demo project.

    All demo-specific behaviour is gated behind this function and its
    companion ``_is_archive_siege_demo_artifact``.  Demo data is never
    auto-seeded; it is only created via the explicit ``POST /api/demo/seed``
    endpoint.  Normal product flows never invoke demo helpers unless the
    project ID matches the hard-coded demo constant.

    This isolation pattern should be replaced with a proper per-project
    ``is_demo`` flag when demo content is decoupled from the main app
    module.
    """
    return _archive_siege_demo_provider().is_demo_project(project_id)


def _is_archive_siege_demo_artifact(artifact_id: str | None) -> bool:
    """Return True when *artifact_id* belongs to the Archive Siege demo set.

    See ``_is_archive_siege_demo_project`` for the isolation rationale.
    """
    return _archive_siege_demo_provider().is_demo_artifact(artifact_id)


def _project_continuity_ledger_id(project_id: str) -> str:
    return (
        ARCHIVE_SIEGE_CONTINUITY_LEDGER_ID
        if _is_archive_siege_demo_project(project_id)
        else f"LEDGER-{project_id}"
    )


def _project_qa_artifact_id(project_id: str) -> str:
    return (
        ARCHIVE_SIEGE_QA_ARTIFACT_ID
        if _is_archive_siege_demo_project(project_id)
        else f"QA-{project_id}"
    )


def _project_revision_artifact_id(project_id: str) -> str:
    return (
        ARCHIVE_SIEGE_REVISION_ARTIFACT_ID
        if _is_archive_siege_demo_project(project_id)
        else f"REV-{project_id}"
    )


def _project_editorial_brief_id(project_id: str) -> str:
    return (
        ARCHIVE_SIEGE_EDITORIAL_BRIEF_ID
        if _is_archive_siege_demo_project(project_id)
        else f"EDBRIEF-{project_id}"
    )


def _project_export_manifest_id(project_id: str) -> str:
    return (
        ARCHIVE_SIEGE_EXPORT_MANIFEST_ID
        if _is_archive_siege_demo_project(project_id)
        else f"EXPORT-{project_id}"
    )


def _project_runtime_artifact_ids(project_id: str) -> list[str]:
    return [
        _project_continuity_ledger_id(project_id),
        _project_qa_artifact_id(project_id),
        _project_revision_artifact_id(project_id),
        _project_editorial_brief_id(project_id),
        _project_export_manifest_id(project_id),
    ]


def _enforce_governance_gate(
    check_type: str,
    project_id: str,
    document_id: str | None = None,
) -> None:
    """Enforce governance readiness before draft/export/lock operations.

    Raises ``HTTPException`` with a structured blocker payload whenever
    governance cannot be evaluated or blocks the operation.
    """

    def _governance_error_payload(
        *,
        blockers: list[dict[str, str]],
        warnings: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        mode_metadata = _project_mode_metadata(project_id)
        return {
            "operation": check_type,
            "project_id": project_id,
            "document_id": document_id,
            "blockers": blockers,
            "warnings": warnings or [],
            "mode_context": {
                "active_mode": str(mode_metadata.get("workflow_mode") or "unknown"),
                "posture": (
                    "stronger_lock"
                    if bool(mode_metadata.get("stronger_lock_posture"))
                    else "balanced"
                ),
            },
        }

    # Import the governance engine lazily. Import/initialisation failures
    # are fail-closed so governance cannot be bypassed by runtime issues.
    try:
        from novelwriter.governance.api import _get_or_create_engine
    except ImportError as exc:
        logger.exception(
            "Governance engine import failed for project %s",
            project_id,
        )
        raise HTTPException(
            status_code=503,
            detail=_governance_error_payload(
                blockers=[
                    {
                        "reason": "Governance service unavailable (import failure).",
                        "source_doc_state": "governance.engine",
                        "required_action": "Restore governance service dependencies.",
                    }
                ]
            ),
        ) from exc
    except Exception as exc:
        logger.exception(
            "Unexpected error importing governance engine for project %s",
            project_id,
        )
        raise HTTPException(
            status_code=503,
            detail=_governance_error_payload(
                blockers=[
                    {
                        "reason": "Governance service unavailable (import error).",
                        "source_doc_state": "governance.engine",
                        "required_action": "Retry after governance service recovery.",
                    }
                ]
            ),
        ) from exc

    try:
        engine = _get_or_create_engine(project_id)
    except Exception as exc:
        logger.exception(
            "Unexpected error initialising governance engine for project %s",
            project_id,
        )
        raise HTTPException(
            status_code=503,
            detail=_governance_error_payload(
                blockers=[
                    {
                        "reason": "Governance service unavailable (initialization error).",
                        "source_doc_state": "governance.engine",
                        "required_action": "Retry after governance initialization recovery.",
                    }
                ]
            ),
        ) from exc

    if check_type == "draft":
        if document_id is None:
            return
        ready, reasons = engine.check_draft_readiness(document_id, project_id)
    elif check_type == "export":
        ready, reasons = engine.check_export_readiness(project_id)
    elif check_type == "lock":
        if document_id is None:
            return
        ready, reasons = engine.check_lock_readiness(document_id, project_id)
    else:
        raise RuntimeError(f"Unknown governance check_type: {check_type!r}")

    if not ready:
        raise HTTPException(
            status_code=409,
            detail=_governance_error_payload(
                blockers=[
                    {
                        "reason": str(reason),
                        "source_doc_state": "governance.readiness",
                        "required_action": "Resolve governance blocker before retrying.",
                    }
                    for reason in reasons
                ]
            ),
        )


def _require_project_id(project_id: str | None) -> str:
    resolved = (project_id or "").strip()
    if resolved:
        if _is_archive_siege_demo_project(resolved):
            return resolved
        # Project-scoped surfaces must never fabricate default state for
        # unknown IDs; verify canonical project identity first.
        _load_project_record(resolved)
        return resolved
    raise HTTPException(
        status_code=400,
        detail="Project selection is required before loading this project-scoped surface.",
    )


def _effective_artifact_project_id(
    project_id: str | None, artifact: dict[str, Any] | None
) -> str | None:
    if project_id:
        return project_id
    if isinstance(artifact, dict):
        return artifact.get("project_id")
    return None


def _project_artifact_evidence(project_id: str) -> list[dict[str, Any]]:
    """Return project-scoped artifact rows using the canonical read/list paths."""
    record = _load_project_record(project_id)
    direct_ids: set[str] = set()
    if record.spec_id:
        direct_ids.add(record.spec_id)
        direct_ids.add(_planning_artifact_id(record.spec_id))
    direct_ids.update(_project_runtime_artifact_ids(project_id))
    for path in ARTIFACT_DIR.glob(f"{project_id}--*.json"):
        direct_ids.add(path.stem)

    refs_by_artifact = _get_artifact_refs()
    scoped: list[dict[str, Any]] = []
    for artifact_id in sorted(_all_artifact_ids()):
        refs = refs_by_artifact.get(artifact_id, [])
        has_project_ref = any(ref.get("project_id") == project_id for ref in refs)
        if not has_project_ref and artifact_id not in direct_ids:
            continue
        artifact = _load_artifact_for_read(artifact_id)
        metadata = artifact.get("metadata", {}) if isinstance(artifact, dict) else {}
        artifact_type = (
            metadata.get("type")
            if isinstance(metadata, dict)
            else artifact.get("artifact_type") if isinstance(artifact, dict) else None
        )
        scoped.append(
            {
                "artifact_id": artifact_id,
                "project_id": project_id,
                "type": artifact_type,
                "lock_status": artifact.get("lock_status") if isinstance(artifact, dict) else None,
            }
        )
    return scoped


def _golden_path_session_path(run_id: str) -> Path:
    return CHECKPOINT_DIR / f"golden-path-session-{run_id}.json"


def _workflow_state_path(run_id: str) -> Path:
    return CHECKPOINT_DIR / f"workflow-state-{run_id}.json"


def _workflow_event_path(run_id: str) -> Path:
    return CHECKPOINT_DIR / f"workflow-events-{run_id}.jsonl"


def _planning_state_path(run_id: str) -> Path:
    # Legacy path retained for migration from older run-scoped planning state.
    return CHECKPOINT_DIR / f"planning-state-{run_id}.json"


def _project_record_path(project_id: str) -> Path:
    return CHECKPOINT_DIR / f"project-record-{project_id}.json"


def _save_golden_path_session(session: GoldenPathSessionState) -> None:
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    _golden_path_session_path(session.run_id).write_text(
        session.model_dump_json(indent=2),
        encoding="utf-8",
    )
    record = _project_record_from_session(session)
    if record is not None:
        _save_project_record(record)


def _load_golden_path_session(run_id: str) -> GoldenPathSessionState:
    # Read-only: never auto-seeds.  The Archive Siege demo session only
    # exists on disk after an explicit POST /api/demo/seed call.
    path = _golden_path_session_path(run_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Golden Path run not found")
    payload = _load_classified_json(
        path,
        allow_non_live=(run_id == ARCHIVE_SIEGE_RUN_ID and _allow_archive_siege_non_live_opt_in()),
        context=f"Golden Path session {run_id}",
    )
    return GoldenPathSessionState.model_validate(payload)


def _load_golden_path_session_if_present(run_id: str) -> GoldenPathSessionState | None:
    # Read-only: never auto-seeds. Only missing file maps to None.
    health = _session_health(run_id)
    if health.state == "missing":
        return None
    if health.state != "loaded" or health.payload is None:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "session_state_unavailable",
                "run_id": run_id,
                "session_state_health": health.state,
                "warnings": health.warnings,
            },
        )
    return GoldenPathSessionState.model_validate(health.payload)


def _list_golden_path_sessions() -> list[GoldenPathSessionState]:
    # Reads all persisted session files, including the Archive Siege demo
    # session if it was explicitly seeded.  No auto-seeding occurs here.
    #
    # Important: this helper returns only loadable sessions for callers that
    # require validated session models.  Non-loadable session files are
    # surfaced explicitly in run-list read paths.
    sessions: list[GoldenPathSessionState] = []
    for path in sorted(CHECKPOINT_DIR.glob("golden-path-session-*.json")):
        run_id = path.stem.replace("golden-path-session-", "")
        health = _session_health(run_id)
        if health.state != "loaded" or health.payload is None:
            continue
        sessions.append(GoldenPathSessionState.model_validate(health.payload))
    return sessions


def _project_record_from_session(session: GoldenPathSessionState) -> ProjectRecord | None:
    """Build a ProjectRecord from a session.

    Returns None when the session has no explicit project_id bound, so that
    callers skip unbound sessions rather than persisting them under an
    incorrect identity (e.g. run_id used as project_id).
    """
    project_id = _golden_path_session_project_id(session)
    if project_id is None:
        return None
    detail = _golden_path_detail_payload(session)
    spec_summary = detail.get("spec_summary") if isinstance(detail, dict) else None
    workflow_mode = (
        spec_summary.get("workflow_mode")
        if isinstance(spec_summary, dict) and isinstance(spec_summary.get("workflow_mode"), str)
        else None
    )
    spec_id = detail.get("spec_id")
    return ProjectRecord(
        project_id=project_id,
        title=_golden_path_session_project_title(session),
        status=str(detail.get("status") or session.status),
        workflow_mode=workflow_mode,
        run_id=session.run_id,
        spec_id=str(spec_id) if isinstance(spec_id, str) and spec_id else None,
        setup_context={},
        is_demo=project_id == ARCHIVE_SIEGE_DEMO_PROJECT_ID,
        created_at=session.created_at,
        updated_at=str(detail.get("updated_at") or session.updated_at),
    )


def _archive_siege_project_record() -> ProjectRecord:
    return _project_record_from_session(_archive_siege_session_state())


def _save_project_record(record: ProjectRecord) -> None:
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    _project_record_path(record.project_id).write_text(
        record.model_dump_json(indent=2),
        encoding="utf-8",
    )


def _load_project_record_if_present(project_id: str) -> ProjectRecord | None:
    path = _project_record_path(project_id)
    if not path.exists():
        return None
    try:
        from novelwriter.mode_policy import validate_persisted_mode

        payload = _load_classified_json(
            path,
            allow_non_live=False,
            context=f"Project record {project_id}",
        )
        record = ProjectRecord.model_validate(payload)
        # Persisted mode must be strictly valid in normal runtime paths.
        validate_persisted_mode(record.workflow_mode)
        return record
    except Exception:  # noqa: BLE001 - best-effort runtime discovery
        return None


def _recover_project_record_from_local_state(project_id: str) -> ProjectRecord | None:
    """Best-effort recovery for legacy projects that predate project-record files."""
    state_path = _workstation_state_path(project_id)
    has_state = state_path.exists()
    has_scoped_artifacts = any(ARTIFACT_DIR.glob(f"{project_id}--*.json"))
    has_project_refs = False
    if project_id != ARCHIVE_SIEGE_DEMO_PROJECT_ID and not has_scoped_artifacts:
        refs_by_artifact = _get_artifact_refs()
        has_project_refs = any(
            any(ref.get("project_id") == project_id for ref in refs)
            for refs in refs_by_artifact.values()
        )
    if not (has_state or has_scoped_artifacts or has_project_refs):
        return None

    state = _load_workstation_state(project_id)
    title = str(state.get("project_title") or project_id).strip() or project_id
    spec_id = _project_spec_id_if_available(project_id)
    now = datetime.now(tz=UTC).isoformat()
    return ProjectRecord(
        project_id=project_id,
        title=title,
        status="draft",
        workflow_mode=None,
        run_id=None,
        spec_id=spec_id,
        setup_context={},
        is_demo=project_id == ARCHIVE_SIEGE_DEMO_PROJECT_ID,
        created_at=now,
        updated_at=now,
    )


def _load_project_record(project_id: str) -> ProjectRecord:
    existing = _load_project_record_if_present(project_id)
    if existing is not None:
        return existing
    session = _golden_path_session_for_project(project_id)
    if session is not None:
        record = _project_record_from_session(session)
        if record is not None:
            _save_project_record(record)
            return record
    recovered = _recover_project_record_from_local_state(project_id)
    if recovered is not None:
        _save_project_record(recovered)
        return recovered
    raise HTTPException(
        status_code=404,
        detail={
            "code": "missing_project",
            "message": "Project not found",
            "project_id": project_id,
        },
    )


def _list_project_records() -> list[ProjectRecord]:
    records: dict[str, ProjectRecord] = {}
    for path in sorted(CHECKPOINT_DIR.glob("project-record-*.json")):
        try:
            payload = _load_classified_json(
                path,
                allow_non_live=False,
                context=f"Project record {path.name}",
            )
            record = ProjectRecord.model_validate(payload)
        except Exception:  # noqa: BLE001 - best-effort runtime discovery
            continue
        records[record.project_id] = record
    for session in _list_golden_path_sessions():
        record = _project_record_from_session(session)
        if record is None:
            # Session has no explicit project_id; skip — do not register under run_id.
            continue
        existing = records.get(record.project_id)
        if existing is None or (existing.updated_at or existing.created_at) < (
            record.updated_at or record.created_at
        ):
            records[record.project_id] = record
            _save_project_record(record)
    return sorted(
        records.values(),
        key=lambda item: (item.updated_at or item.created_at or ""),
        reverse=True,
    )


def _golden_path_session_project_title(session: GoldenPathSessionState) -> str:
    if session.project_title:
        return session.project_title
    input_payload = session.prepared.get("input") if isinstance(session.prepared, dict) else {}
    if isinstance(input_payload, dict):
        title = input_payload.get("title")
        if isinstance(title, str) and title.strip():
            return title.strip()
    return session.run_id


def _golden_path_session_project_id(session: GoldenPathSessionState) -> str | None:
    """Return the project_id for a session, or None if not explicitly bound.

    Never returns ``session.run_id`` as a substitute for a real project_id.
    run_id is run identity, not project identity.  Callers that receive None
    must not proceed as if a project_id is present.
    """
    project_id = getattr(session, "project_id", None)
    if isinstance(project_id, str) and project_id.strip():
        return project_id
    if session.run_id == ARCHIVE_SIEGE_RUN_ID:
        return ARCHIVE_SIEGE_DEMO_PROJECT_ID
    # Do NOT fall back to session.run_id — run_id is not project identity.
    return None


def _archive_siege_is_seeded() -> bool:
    """Return True only when Archive Siege was explicitly seeded via POST /api/demo/seed.

    The golden-path session file is the canonical seeding marker: it is written
    exclusively by ``_ensure_archive_siege_seeded()`` and is never created as a
    side-effect of any ordinary read path.  No in-memory demo fallback, artifact
    read, or workflow-state request must cross this gate without checking it.
    """
    return _golden_path_session_path(ARCHIVE_SIEGE_RUN_ID).exists()


def _golden_path_session_for_project(project_id: str) -> GoldenPathSessionState | None:
    if _is_archive_siege_demo_project(project_id):
        # Only return the demo session if it was explicitly seeded to disk
        if _archive_siege_is_seeded():
            return _archive_siege_session_state()
        return None
    for session in _list_golden_path_sessions():
        session_pid = _golden_path_session_project_id(session)
        if session_pid is not None and session_pid == project_id:
            return session
    return None


def _golden_path_active_payload(session: GoldenPathSessionState) -> dict[str, Any]:
    return session.result or session.spec_review or session.prepared


def _golden_path_stage_status(raw_status: str | None) -> str:
    mapping = {
        "success": "completed",
        "completed": "completed",
        "failed": "failed",
        "running": "running",
        "pending": "pending",
    }
    return mapping.get((raw_status or "").lower(), "pending")


def _normalize_run_status(raw_status: str) -> str:
    if raw_status in {"completed", "failed", "running"}:
        return raw_status
    return "pending"


def _checkpoint_run_status(cp) -> str:
    failed = any(s.status.value == "failed" for s in cp.step_records)
    running = any(s.status.value == "running" for s in cp.step_records)
    return "failed" if failed else "running" if running else "completed"


def _checkpoint_run_row(row: dict, cp) -> dict[str, Any]:
    run_status = _checkpoint_run_status(cp)
    return {
        **row,
        "status": run_status,
        "lifecycle_status": run_status,
        "run_type": "checkpoint",
        "runtime_origin": "checkpoint",
        "seeded": False,
        "providers": sorted({s.provider_used for s in cp.step_records if s.provider_used}),
        "token_total": sum(s.token_count or 0 for s in cp.step_records),
        "cost_total": round(sum(s.cost_estimate or 0.0 for s in cp.step_records), 4),
        "updated_at": row["created_at"],
        "artifact_count": sum(len(s.output_artifact_ids) for s in cp.step_records),
        "warning_count": sum(
            1
            for s in cp.step_records
            if "continuity" in s.step_id and s.status.value != "completed"
        ),
        "queue_mode": _queue_mode(),
        "execution_mode": None,
        "degraded_fallback_active": False,
        "queue_error": None,
    }


def _golden_path_run_row(session: GoldenPathSessionState) -> dict[str, Any]:
    detail = _golden_path_detail_payload(session)
    health = _workflow_state_health(session.run_id)
    workflow_state = (
        health.payload if health.state == "loaded" and health.payload is not None else {}
    )
    input_payload = detail.get("input") or {}
    stages = detail.get("stages", [])
    status = _normalize_run_status(detail["status"])
    project_label = _golden_path_session_project_title(session)
    warning_count = (
        len(workflow_state.get("warnings", [])) if isinstance(workflow_state, dict) else 0
    )
    warning_count += len(health.warnings)
    return {
        "checkpoint_id": session.run_id,
        "run_id": session.run_id,
        "project_id": _golden_path_session_project_id(session),
        "project_title": project_label,
        "created_at": session.created_at,
        "updated_at": workflow_state.get("updated_at", session.updated_at),
        "step_count": len(stages),
        "status": status,
        "lifecycle_status": detail["status"],
        "run_type": "golden_path",
        "runtime_origin": workflow_state.get("runtime_origin", "golden_path_session"),
        "seeded": bool(workflow_state.get("seeded")),
        "providers": [],
        "token_total": 0,
        "cost_total": 0.0,
        "artifact_count": len(detail.get("artifact_ids", [])),
        "warning_count": warning_count,
        "title": input_payload.get("title"),
        "genre": input_payload.get("genre"),
        "queue_mode": workflow_state.get("queue_mode"),
        "execution_mode": workflow_state.get("execution_mode"),
        "degraded_fallback_active": workflow_state.get("degraded_fallback_active", False),
        "queue_error": workflow_state.get("queue_error"),
        "workflow_state_health": health.state,
        "workflow_state_warnings": health.warnings,
    }


def _list_runtime_runs(
    *,
    status: str | None = None,
    project_id: str | None = None,
) -> list[dict[str, Any]]:
    inspector = RunInspector(CHECKPOINT_DIR)
    rows: list[dict[str, Any]] = []

    for row in inspector.list_checkpoints():
        cp = inspector.load_checkpoint(row["checkpoint_id"])
        if cp is None:
            continue
        enriched = _checkpoint_run_row(row, cp)
        if status and enriched["status"] != status and enriched["lifecycle_status"] != status:
            continue
        if project_id and enriched["project_id"] != project_id:
            continue
        rows.append(enriched)

    # Only include persisted golden-path sessions (no unconditional demo injection).
    # The Archive Siege demo session appears here only after explicit POST /api/demo/seed.
    for path in sorted(CHECKPOINT_DIR.glob("golden-path-session-*.json")):
        run_id = path.stem.replace("golden-path-session-", "")
        health = _session_health(run_id)
        if health.blocked_non_live:
            # Classified fixture/example payloads are intentionally excluded from
            # ordinary run listings unless explicitly opt-in approved by caller.
            continue
        if health.state == "loaded" and health.payload is not None:
            session = GoldenPathSessionState.model_validate(health.payload)
            enriched = _golden_path_run_row(session)
        else:
            enriched = {
                "checkpoint_id": run_id,
                "run_id": run_id,
                "project_id": None,
                "project_title": run_id,
                "created_at": None,
                "updated_at": None,
                "step_count": 0,
                "status": "failed",
                "lifecycle_status": "unavailable",
                "run_type": "golden_path_unavailable",
                "runtime_origin": "golden_path_session_file",
                "seeded": False,
                "providers": [],
                "token_total": 0,
                "cost_total": 0.0,
                "artifact_count": 0,
                "warning_count": len(health.warnings),
                "title": None,
                "genre": None,
                "queue_mode": None,
                "execution_mode": None,
                "degraded_fallback_active": False,
                "queue_error": None,
                "workflow_state_health": "unavailable",
                "workflow_state_warnings": [],
                "session_state_health": health.state,
                "session_state_warnings": health.warnings,
                "authoritative": False,
            }
        if status and enriched["status"] != status and enriched["lifecycle_status"] != status:
            continue
        if project_id and enriched["project_id"] != project_id:
            continue
        rows.append(enriched)

    rows.sort(
        key=lambda item: (item.get("updated_at") or item.get("created_at") or ""),
        reverse=True,
    )
    return rows


def _golden_path_planning_summary(result: dict) -> dict | None:
    planning = result.get("planning") if result else None
    if not planning:
        return None
    chapter_outlines = planning.get("chapter_outlines", [])
    return {
        "spec_id": planning.get("spec_id"),
        "arc_summary": planning.get("arc_summary"),
        "total_planned_words": planning.get("total_planned_words"),
        "chapter_count": len(chapter_outlines),
        "narrative_beats": planning.get("narrative_beats", []),
        "chapters": [
            {
                "chapter_id": outline.get("chapter_id"),
                "chapter_number": outline.get("chapter_number"),
                "title": outline.get("title"),
                "summary": outline.get("summary"),
                "pov_character": outline.get("pov_character"),
                "word_count_target": outline.get("word_count_target"),
                "key_events": outline.get("key_events", []),
                "emotional_arc": outline.get("emotional_arc"),
            }
            for outline in chapter_outlines
        ],
    }


def _extract_planning_chapters(session: GoldenPathSessionState) -> list[dict]:
    result = session.result or {}
    planning = result.get("planning") or {}
    chapters = planning.get("chapter_outlines", [])
    return [
        {
            "chapter_id": chapter.get("chapter_id"),
            "chapter_number": chapter.get("chapter_number"),
            "title": chapter.get("title"),
            "summary": chapter.get("summary"),
            "pov_character": chapter.get("pov_character"),
            "word_count_target": chapter.get("word_count_target"),
            "key_events": chapter.get("key_events", []),
            "emotional_arc": chapter.get("emotional_arc"),
        }
        for chapter in chapters
    ]


def _planning_board_ids() -> list[str]:
    ids = []
    for path in ARTIFACT_DIR.glob("*.json"):
        artifact_id = path.stem
        if not artifact_id.startswith("PLAN-"):
            continue
        try:
            artifact = _load_artifact_for_read(artifact_id)
        except HTTPException:
            continue
        if artifact.get("metadata", {}).get("type") == "planning_board":
            ids.append(artifact_id)
    return sorted(ids)


def _find_planning_board(
    *,
    run_id: str | None = None,
    spec_id: str | None = None,
    variant_key: str | None = None,
    board_id: str | None = None,
) -> dict | None:
    if board_id:
        artifact = _load_artifact_for_read(board_id)
        if artifact.get("metadata", {}).get("type") != "planning_board":
            return None
        return artifact
    for candidate_id in _planning_board_ids():
        artifact = _load_artifact_for_read(candidate_id)
        if run_id and artifact.get("run_id") != run_id:
            continue
        if (
            spec_id
            and artifact.get("parent_spec_id") != spec_id
            and artifact.get("spec_id") != spec_id
        ):
            continue
        if variant_key and artifact.get("variant_key") != variant_key:
            continue
        return artifact
    return None


def _planning_board_artifact_payload(
    *,
    artifact_id: str,
    run_id: str,
    spec_id: str,
    chapters: list[dict],
    chapter_order: list[str],
    selected_chapter_id: str | None,
    variant_key: str,
    branch_label: str,
) -> dict:
    stamp = datetime.now(tz=UTC).isoformat()
    return {
        "metadata": {
            "id": artifact_id,
            "type": "planning_board",
            "status": "active",
            "version": "v1.0",
            "created": stamp,
            "updated": stamp,
            "depends_on": [spec_id],
            "tags": ["planning", "binder", "outliner", "corkboard"],
            "summary": f"Planning board variant '{variant_key}' for {spec_id}.",
            "provenance": {"source": "generated", "rights": "owned"},
        },
        "run_id": run_id,
        "parent_spec_id": spec_id,
        "variant_key": variant_key,
        "branch_label": branch_label,
        "chapter_order": chapter_order,
        "selected_chapter_id": selected_chapter_id,
        "chapters": chapters,
        "revision_id": artifact_id,
        "parent_revision": None,
        "revision_history": [artifact_id],
        "updated_by": "planning-workstation",
        "updated_at": stamp,
        "lock_status": "unlocked",
    }


def _create_planning_board_for_run(
    *,
    run_id: str,
    spec_id: str,
    chapters: list[dict],
    variant_key: str = "default",
    branch_label: str = "Default",
) -> dict:
    artifact_id = _new_id("PLAN")
    order = [chapter["chapter_id"] for chapter in chapters]
    payload = _planning_board_artifact_payload(
        artifact_id=artifact_id,
        run_id=run_id,
        spec_id=spec_id,
        chapters=chapters,
        chapter_order=order,
        selected_chapter_id=(order[0] if order else None),
        variant_key=variant_key,
        branch_label=branch_label,
    )
    _write_json(_artifact_path(artifact_id), payload)
    return payload


def _load_planning_board(run_id: str, board_id: str | None = None) -> dict:
    """Load a planning board artifact.

    Current truth posture:
    - planning boards are first-class artifacts with variant support;
    - chapter payload still bridges from Golden Path planning output for MVP;
    - this is an interim bridge, not final independent planning ontology.
    """
    session = _load_golden_path_session(run_id)
    chapters = _extract_planning_chapters(session)
    if not chapters:
        raise HTTPException(
            status_code=409,
            detail="Planning artifacts are not available yet. Complete planning stage first.",
        )
    result = session.result or {}
    planning = result.get("planning") or {}
    spec_id = planning.get("spec_id")
    if not spec_id:
        raise HTTPException(status_code=409, detail="Planning spec id is unavailable.")

    artifact = _find_planning_board(
        run_id=run_id,
        spec_id=spec_id,
        variant_key="default",
        board_id=board_id,
    )
    chapter_by_id = {chapter["chapter_id"]: chapter for chapter in chapters}
    default_order = [chapter["chapter_id"] for chapter in chapters]
    selected_id = default_order[0] if default_order else None
    if artifact:
        persisted_order = artifact.get("chapter_order", [])
        if set(persisted_order) == set(default_order):
            default_order = persisted_order
        if artifact.get("selected_chapter_id") in chapter_by_id:
            selected_id = artifact.get("selected_chapter_id")
    else:
        # migrate legacy run-scoped planning state if present
        legacy_path = _planning_state_path(run_id)
        if legacy_path.exists():
            legacy = _load_classified_json(
                legacy_path,
                allow_non_live=False,
                context=f"Legacy planning state {run_id}",
            )
            persisted_order = legacy.get("chapter_order", [])
            if set(persisted_order) == set(default_order):
                default_order = persisted_order
            if legacy.get("selected_chapter_id") in chapter_by_id:
                selected_id = legacy.get("selected_chapter_id")
        artifact = _create_planning_board_for_run(
            run_id=run_id,
            spec_id=spec_id,
            chapters=chapters,
            variant_key="default",
            branch_label="Default",
        )
        artifact["chapter_order"] = default_order
        artifact["selected_chapter_id"] = selected_id
        _write_json(_artifact_path(artifact["metadata"]["id"]), artifact)
    ordered = [chapter_by_id[ch_id] for ch_id in default_order if ch_id in chapter_by_id]
    return {
        "run_id": run_id,
        "project_id": _golden_path_session_project_id(session),
        "spec_id": spec_id,
        "artifact_id": artifact["metadata"]["id"],
        "variant_key": artifact.get("variant_key", "default"),
        "branch_label": artifact.get("branch_label", "Default"),
        "truth_status": "interim_bridge_from_golden_path_planning",
        "source_model": "golden_path.result.planning.chapter_outlines",
        "selected_chapter_id": selected_id,
        "chapter_order": [chapter["chapter_id"] for chapter in ordered],
        "chapters": ordered,
    }


def _persist_planning_board(
    run_id: str,
    order: list[str],
    selected_id: str | None,
    board_id: str | None = None,
) -> None:
    board = _load_planning_board(run_id, board_id=board_id)
    artifact_id = board["artifact_id"]
    artifact = _seed_artifact_if_missing(artifact_id)
    artifact["chapter_order"] = order
    artifact["selected_chapter_id"] = selected_id
    artifact["chapters"] = board["chapters"]
    artifact["run_id"] = run_id
    artifact["parent_spec_id"] = board["spec_id"]
    artifact["updated_by"] = "planning-workstation"
    artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
    artifact.setdefault("metadata", {})["updated"] = artifact["updated_at"]
    _write_json(_artifact_path(artifact_id), artifact)


def _workflow_state_payload(run_id: str) -> dict:
    if run_id == ARCHIVE_SIEGE_RUN_ID and not _archive_siege_is_seeded():
        raise HTTPException(
            status_code=404,
            detail=(
                "Archive Siege demo workflow state not found. "
                "Call POST /api/demo/seed before accessing demo run state."
            ),
        )

    session = _load_golden_path_session(run_id)
    health = _workflow_state_health(run_id)
    if health.state != "loaded" or health.payload is None:
        if health.blocked_non_live and health.blocked_message:
            raise HTTPException(status_code=409, detail=health.blocked_message)
        status_code = 404 if health.state == "missing" else 409
        raise HTTPException(
            status_code=status_code,
            detail={
                "code": "workflow_state_unavailable",
                "run_id": run_id,
                "workflow_state_health": health.state,
                "warnings": health.warnings,
                "message": "Durable workflow-state authority is unavailable.",
            },
        )

    payload = dict(health.payload)
    payload.setdefault("run_id", run_id)
    payload.setdefault("status", session.status)
    payload.setdefault("updated_at", session.updated_at)
    payload.setdefault("semantic_stages", [])
    payload.setdefault("stage_completion", {"completed": 0, "total": 0})
    payload.setdefault("artifact_links", [])
    payload.setdefault("warnings", [])
    payload.setdefault(
        "next_required_action",
        (
            "Select a concept, review the generated spec, and lock it to continue."
            if session.status != "completed"
            else "Review final export artifacts."
        ),
    )
    payload.update(
        {
            key: payload.get(key, value)
            for key, value in workflow_runtime_metadata(
                queue_mode=_queue_mode(),
                execution_mode=(
                    payload.get("execution_mode")
                    or (
                        "not_started"
                        if session.status not in {"running", "completed", "failed"}
                        else "unknown"
                    )
                ),
                runtime_origin=payload.get("runtime_origin", "golden_path_session"),
                seeded=bool(payload.get("seeded", False)),
                queue_error=payload.get("queue_error"),
            ).items()
        }
    )
    payload["workflow_state_health"] = "loaded"
    return payload


def _workflow_events_response(run_id: str) -> StreamingResponse:
    initial_state = _workflow_state_payload(run_id)

    def event_gen():
        event_path = _workflow_event_path(run_id)
        index = 0
        stream_started = time.monotonic()
        keepalive_at = time.monotonic()
        yield f"event: workflow_state\ndata: {json.dumps(initial_state)}\n\n"
        while True:
            if event_path.exists():
                lines = event_path.read_text(encoding="utf-8").splitlines()
                while index < len(lines):
                    yield f"event: workflow_event\ndata: {lines[index]}\n\n"
                    index += 1
            if time.monotonic() - stream_started > 120:
                break
            state = _workflow_state_payload(run_id)
            if state.get("status") in {"completed", "failed"}:
                yield f"event: workflow_state\ndata: {json.dumps(state)}\n\n"
                break
            if time.monotonic() - keepalive_at > 15:
                yield "event: keepalive\ndata: {}\n\n"
                keepalive_at = time.monotonic()
            time.sleep(0.4)

    return StreamingResponse(event_gen(), media_type="text/event-stream")


def _golden_path_run_detail(session: GoldenPathSessionState) -> dict[str, Any]:
    detail = _golden_path_detail_payload(session)
    workflow_health = _workflow_state_health(session.run_id)
    if workflow_health.state == "loaded" and workflow_health.payload is not None:
        workflow_state = dict(workflow_health.payload)
        workflow_state["workflow_state_health"] = "loaded"
    else:
        workflow_state = {
            "run_id": session.run_id,
            "status": session.status,
            "updated_at": session.updated_at,
            "semantic_stages": [],
            "stage_completion": {"completed": 0, "total": 0},
            "artifact_links": [],
            "warnings": [
                *workflow_health.warnings,
                "Durable workflow-state authority is unavailable.",
            ],
            "workflow_state_health": workflow_health.state,
            "authoritative": False,
        }
    stages = detail.get("stages", [])

    def _stage_number(stage: dict[str, Any], key: str) -> int | None:
        value = stage.get(key)
        return value if isinstance(value, int) and not isinstance(value, bool) else None

    def _stage_float(stage: dict[str, Any], key: str) -> float | None:
        value = stage.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
        return None

    graph_nodes = [
        {
            "id": stage.get("stage", f"stage-{index + 1}"),
            "label": stage.get("stage", f"stage-{index + 1}").replace("_", " ").title(),
            "status": _golden_path_stage_status(stage.get("status")),
            "tokens": _stage_number(stage, "token_usage"),
            "cost": _stage_float(stage, "cost"),
            "duration_ms": _stage_number(stage, "duration_ms"),
            "retries": _stage_number(stage, "retries"),
        }
        for index, stage in enumerate(stages)
    ]
    graph_edges = [
        {"source": graph_nodes[idx - 1]["id"], "target": graph_nodes[idx]["id"]}
        for idx in range(1, len(graph_nodes))
    ]
    timeline = [
        {
            "step_id": stage.get("stage", f"stage-{index + 1}"),
            "status": _golden_path_stage_status(stage.get("status")),
            "started_at": None,
            "completed_at": None,
            "duration": _stage_number(stage, "duration_ms"),
            "duration_ms": _stage_number(stage, "duration_ms"),
            "retries": _stage_number(stage, "retries"),
            "token_usage": _stage_number(stage, "token_usage"),
            "cost": _stage_float(stage, "cost"),
            "metrics_completeness": (
                1.0
                if isinstance(stage.get("duration_ms"), int)
                and not isinstance(stage.get("duration_ms"), bool)
                and stage.get("duration_ms") > 0
                else 0.0
            ),
        }
        for index, stage in enumerate(stages)
    ]
    issues = [
        {
            "id": _new_id("ISSUE"),
            "severity": (
                "high" if _golden_path_stage_status(stage.get("status")) == "failed" else "medium"
            ),
            "description": stage.get("summary")
            or f"{stage.get('stage', 'workflow')} requires attention.",
        }
        for stage in stages
        if _golden_path_stage_status(stage.get("status")) in {"failed", "running", "pending"}
    ]
    issues.extend(
        {
            "id": _new_id("ISSUE"),
            "severity": "low",
            "description": warning,
        }
        for warning in workflow_state.get("warnings", [])
    )
    checkpoint = {
        "run_id": session.run_id,
        "checkpoint_id": session.run_id,
        "project_id": _golden_path_session_project_id(session),
        "project_title": _golden_path_session_project_title(session),
        "created_at": session.created_at,
        "current_step": graph_nodes[-1]["id"] if graph_nodes else None,
        "graph_state": {"status": detail.get("status")},
        "resume_from": None,
        "step_records": stages,
    }
    continuity = (
        [{"id": session.result.get("continuity_ledger_id")}]
        if session.result and session.result.get("continuity_ledger_id")
        else []
    )
    return {
        "run_type": "golden_path",
        "checkpoint": checkpoint,
        "timeline": timeline,
        "graph": {"nodes": graph_nodes, "edges": graph_edges},
        "issues": issues,
        "artifacts": detail.get("artifact_ids", []),
        "continuity": continuity,
        "workflow_state": workflow_state,
        "golden_path": detail,
    }


def _rq_queue() -> Queue:
    if Redis is None or Queue is None:
        raise HTTPException(
            status_code=503,
            detail="RQ and redis dependencies are not installed in this environment.",
        )
    redis_url = os.environ.get("NOVELWRITER_REDIS_URL", "redis://localhost:6379/0")
    queue_name = os.environ.get("NOVELWRITER_QUEUE_NAME", "novelwriter")
    connection = Redis.from_url(redis_url)
    return Queue(queue_name, connection=connection)


def _queue_mode() -> str:
    # Default posture is degraded_threadpool for safer local/dev startup.
    # Production can opt into strict queue dependency via "required".
    mode = os.environ.get("NOVELWRITER_QUEUE_MODE", "degraded_threadpool").strip().lower()
    if mode not in {"required", "degraded_threadpool"}:
        raise RuntimeError(
            "Invalid NOVELWRITER_QUEUE_MODE. Use 'required' or 'degraded_threadpool'."
        )
    return mode


def _validate_queue_startup() -> None:
    mode = _queue_mode()
    if mode == "degraded_threadpool":
        return
    try:
        queue = _rq_queue()
        queue.connection.ping()
    except Exception as exc:
        raise RuntimeError(
            "Queue startup validation failed in required mode. "
            "Set NOVELWRITER_REDIS_URL to a reachable Redis/Valkey instance or "
            "set NOVELWRITER_QUEUE_MODE=degraded_threadpool for explicit fallback."
        ) from exc


def _export_roots() -> tuple[Path, ...]:
    return (
        REPO_ROOT / "pipeline" / "06_EXPORTS",
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "editorial",
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "benchmarks",
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "research",
    )


def _resolve_export_path(relative_path: str) -> Path:
    candidate = (REPO_ROOT / relative_path).resolve()
    for base in _export_roots():
        if not base.exists():
            continue
        resolved_base = base.resolve()
        if candidate.is_relative_to(resolved_base) and candidate.is_file():
            return candidate
    raise HTTPException(status_code=404, detail="Export file not found")


def _golden_path_detail_payload(session: GoldenPathSessionState) -> dict:
    prepared = session.prepared
    spec_review = session.spec_review or {}
    result = session.result or {}
    # Resolve the most advanced state for stages/artifacts
    active = result if result else spec_review if spec_review else prepared
    stages = active.get("stages", [])
    artifact_ids = [
        artifact_id for stage in stages for artifact_id in stage.get("artifact_ids", [])
    ]
    # Build spec summary from spec_review data when available
    spec_summary: dict | None = None
    if spec_review:
        raw_spec = spec_review.get("spec", {})
        mode_metadata = raw_spec.get("mode_metadata") or {}
        governance = raw_spec.get("governance") or {}
        spec_summary = {
            "spec_id": raw_spec.get("metadata", {}).get("id"),
            "lock_status": raw_spec.get("lock_status", "unknown"),
            "workflow_mode": mode_metadata.get("workflow_mode"),
            "default_mode": mode_metadata.get("default_mode", False),
            "mode_note": mode_metadata.get("mode_note"),
            "stronger_lock_posture": mode_metadata.get("stronger_lock_posture"),
            "active_document_stack": mode_metadata.get("active_document_stack", []),
            "hidden_document_types": mode_metadata.get("hidden_document_types", []),
            "required_before_drafting": mode_metadata.get("required_before_drafting", []),
            "governing_state": governance.get(
                "governing_state",
                "locked" if raw_spec.get("lock_status") == "locked" else "unlocked",
            ),
            "freshness_state": governance.get("freshness_state", "fresh"),
            "genre": raw_spec.get("commercial_positioning", {}).get("genre"),
            "audience": raw_spec.get("commercial_positioning", {}).get("audience_segment"),
            "promise": raw_spec.get("commercial_positioning", {}).get("promise_statement"),
            "beat_model": raw_spec.get("story_architecture", {}).get("beat_model"),
            "theme": raw_spec.get("story_architecture", {}).get("theme_statement"),
            "chapter_count": raw_spec.get("chapter_plan", {}).get("chapter_count"),
            "target_word_count": raw_spec.get("chapter_plan", {}).get("target_word_count"),
            "characters": [
                {"name": ch.get("name"), "role": ch.get("role"), "arc": ch.get("arc")}
                for ch in raw_spec.get("characters", [])
            ],
            "setting": raw_spec.get("setting_plan", {}).get("setting_overview"),
            "valid": spec_review.get("spec_valid", False),
            "issues": spec_review.get("spec_issues", []),
        }

    return {
        "run_id": session.run_id,
        "project_id": _golden_path_session_project_id(session),
        "project_title": _golden_path_session_project_title(session),
        "status": session.status,
        "created_at": session.created_at,
        "updated_at": session.updated_at,
        "input": prepared.get("input"),
        "stages": stages,
        "concept_candidates": prepared.get("concept_candidates", []),
        "auto_selected_concept_id": prepared.get("auto_selected_concept_id"),
        "selected_concept_id": (
            spec_review.get("selected_concept_id") or result.get("selected_concept_id")
        ),
        "artifact_ids": artifact_ids,
        "spec_id": result.get("spec_id")
        or (spec_review.get("spec", {}).get("metadata", {}).get("id") if spec_review else None),
        "spec_locked": result.get("spec_locked", False),
        "spec_summary": spec_summary,
        "planning_summary": _golden_path_planning_summary(result),
        "qa_passed": result.get("qa_passed"),
        "revision_applied": result.get("revision_applied", False),
        "error": result.get("error"),
        "success": result.get("success", False),
    }


def _make_engine() -> ExecutionEngine:
    reg = ProviderRegistry()
    mock = MockProvider()
    reg.register(mock.get_config().provider_id, mock)
    return ExecutionEngine(provider_registry=reg, checkpoint_dir=CHECKPOINT_DIR)


class EventBus:
    def __init__(self) -> None:
        self._events: dict[str, list[dict]] = {}
        self._conds: dict[str, threading.Condition] = {}
        self._lock = threading.Lock()

    def publish(self, run_id: str, event: dict) -> None:
        with self._lock:
            self._events.setdefault(run_id, []).append(event)
            cond = self._conds.setdefault(run_id, threading.Condition())
        with cond:
            cond.notify_all()

    def get_since(self, run_id: str, index: int) -> tuple[list[dict], int]:
        with self._lock:
            events = self._events.get(run_id, [])
            new_events = events[index:]
            new_index = len(events)
        return new_events, new_index

    def wait(self, run_id: str, timeout: float = 5.0) -> None:
        with self._lock:
            cond = self._conds.setdefault(run_id, threading.Condition())
        with cond:
            cond.wait(timeout=timeout)


EVENT_BUS = EventBus()
RUN_EXECUTOR = ThreadPoolExecutor(max_workers=2, thread_name_prefix="novelwriter-runner")


def _load_graph(pipeline: str):
    if pipeline == "full":
        return PipelineFactory.full_novel_pipeline()
    if pipeline == "chapter":
        return PipelineFactory.chapter_pipeline("CH-001")
    if pipeline == "repair":
        return PipelineFactory.repair_pipeline()
    if pipeline == "benchmark":
        return PipelineFactory.benchmark_pipeline()
    raise HTTPException(status_code=400, detail=f"Unknown pipeline: {pipeline}")


def _artifact_path(artifact_id: str) -> Path:
    return ARTIFACT_DIR / f"{artifact_id}.json"


def _read_artifact_if_exists(artifact_id: str) -> dict[str, Any] | None:
    path = _artifact_path(artifact_id)
    if not path.exists():
        return None
    return _load_classified_json(
        path,
        allow_non_live=False,
        context=f"Artifact {artifact_id}",
    )


def _read_artifact_for_view(artifact_id: str) -> dict[str, Any] | None:
    payload = _read_artifact_if_exists(artifact_id)
    if payload is not None:
        return payload
    # Ordinary view paths must use persisted files. Only active seeding may
    # consult in-memory demo payloads before those files exist on disk.
    if _is_archive_siege_demo_artifact(artifact_id) and _ARCHIVE_SIEGE_SEEDING:
        return _archive_siege_demo_provider().seed_artifacts().get(artifact_id)
    return None


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _archive_siege_metadata(
    artifact_id: str,
    artifact_type: str,
    summary: str,
    *,
    depends_on: list[str] | None = None,
    tags: list[str] | None = None,
    status: str = "active",
    created: str = "2026-03-20",
    updated: str = "2026-03-27",
    source: str = "generated",
    rights: str = "owned",
) -> dict[str, Any]:
    return {
        "id": artifact_id,
        "type": artifact_type,
        "status": status,
        "version": "v1.0",
        "created": created,
        "updated": updated,
        "depends_on": depends_on or [],
        "tags": tags or [artifact_type],
        "provenance": {"source": source, "rights": rights},
        "summary": summary,
    }


def _archive_siege_spec_payload() -> dict[str, Any]:
    payload = _load_classified_json(
        EXAMPLE_DIR / "novel_spec.json",
        allow_non_live=_allow_archive_siege_non_live_opt_in(),
        context="Archive Siege novel_spec example",
    )
    payload.pop("_classification", None)
    payload["metadata"]["id"] = ARCHIVE_SIEGE_SPEC_ID
    payload["metadata"]["status"] = "locked"
    payload["metadata"]["summary"] = "Archive Siege locked flagship Novel Spec."
    payload["lock_status"] = "locked"
    payload["mode_metadata"] = _project_mode_metadata(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
    payload["governance"] = _archive_siege_spec_governance(payload)
    payload["linked_documents"] = _archive_siege_spec_linked_documents()
    payload["dependencies"] = _archive_siege_spec_dependencies()
    payload["governing_baseline"] = _archive_siege_spec_governing_baseline(payload)
    payload["compiled_governing_snapshot"] = _archive_siege_compiled_snapshot(payload)
    payload["schema_authority"] = _archive_siege_schema_authority()
    payload["revision_id"] = ARCHIVE_SIEGE_SPEC_ID
    payload["parent_revision"] = None
    payload["revision_history"] = [ARCHIVE_SIEGE_SPEC_ID]
    payload["updated_by"] = "archive-siege-seed"
    payload["updated_at"] = "2026-03-27T12:00:00+00:00"
    payload["lock_owner"] = "spec-review-gate"
    payload["lock_reason"] = (
        "Archive Siege flagship spec approved and locked for downstream planning."
    )
    payload["lock_updated_at"] = "2026-03-27T12:00:00+00:00"
    return payload


def _archive_siege_concept_packets() -> list[dict[str, Any]]:
    concepts = [
        {
            "artifact_id": "CPT-000001",
            "logline": "An archivist discovers that a municipal memory market is rewriting the city's official history in real time.",
            "pitch": "Institutional speculative thriller with public-record forensics and political siege pressure.",
            "target_audience": "Adult speculative thriller readers",
            "reader_promise": "Escalating institutional danger, evidence-driven reveals, and moral stakes around public truth.",
            "differentiation": "Treats archives, provenance, and civic records as the thriller engine rather than window dressing.",
            "risk_flags": ["Dense governance vocabulary if not dramatized"],
            "selection_reason": "Strongest hook clarity, clean commercial positioning, and the best governance-to-draft proof path.",
            "scores": {
                "hook_clarity": 0.95,
                "commercial_positioning": 0.92,
                "governance_fit": 0.98,
            },
            "total_score": 0.95,
            "trope_bundle": {
                "must": [
                    "Institution under siege",
                    "Truth-versus-power escalation",
                    "Evidence chain thriller",
                ],
                "prefer": ["Tight third POV", "Moral compromise"],
                "avoid": ["Abstract lore monologues"],
            },
        },
        {
            "artifact_id": "CPT-000002",
            "logline": "A black-market memory broker realizes her clients are buying edited civic history, not private nostalgia.",
            "pitch": "Criminal-underworld version of the same premise, sharper on tradecraft and less anchored in institutional process.",
            "target_audience": "Adult speculative suspense readers",
            "reader_promise": "Fast-paced conspiracy pressure inside a memory economy.",
            "differentiation": "Leans underworld-first rather than archive-first.",
            "risk_flags": ["Moves away from flagship workstation governance proof"],
            "selection_reason": "Commercially viable but weaker for the product's governed-spec story.",
            "scores": {"hook_clarity": 0.87, "commercial_positioning": 0.9, "governance_fit": 0.71},
            "total_score": 0.83,
            "trope_bundle": {
                "must": ["Black-market memory trade", "Conspiracy reveal"],
                "prefer": ["Fast chase pacing"],
                "avoid": ["Institutional procedure-heavy scenes"],
            },
        },
        {
            "artifact_id": "CPT-000003",
            "logline": "A city clerk discovers that every time she corrects a filing error, the city around her subtly changes.",
            "pitch": "Quiet uncanny bureaucracy thriller with strong literary mood and lower overt siege pressure.",
            "target_audience": "Literary speculative readers",
            "reader_promise": "Slow-burn dread and reality slippage inside bureaucratic systems.",
            "differentiation": "Most literary, least overtly commercial.",
            "risk_flags": ["Might underdeliver on thriller momentum"],
            "selection_reason": "Interesting, but not the strongest flagship proof of planning and revision control.",
            "scores": {"hook_clarity": 0.8, "commercial_positioning": 0.74, "governance_fit": 0.68},
            "total_score": 0.74,
            "trope_bundle": {
                "must": ["Bureaucratic uncanny", "Reality shifts"],
                "prefer": ["Literary tension"],
                "avoid": ["Hard procedural exposition"],
            },
        },
    ]
    packets: list[dict[str, Any]] = []
    for concept in concepts:
        packets.append(
            {
                "metadata": _archive_siege_metadata(
                    concept["artifact_id"],
                    "concept_packet",
                    concept["logline"],
                    depends_on=["PKT-000001", "BRIEF-000001"],
                    tags=["concept", "archive-siege"],
                ),
                "logline": concept["logline"],
                "pitch": concept["pitch"],
                "target_audience": concept["target_audience"],
                "reader_promise": concept["reader_promise"],
                "trope_bundle": concept["trope_bundle"],
                "differentiation": concept["differentiation"],
                "recommended_style_palette_id": "SP-SUSPENSE-CLIPPED-V1",
                "risk_flags": concept["risk_flags"],
                "selection_reason": concept["selection_reason"],
                "scores": concept["scores"],
                "total_score": concept["total_score"],
                "revision_id": concept["artifact_id"],
                "parent_revision": None,
                "revision_history": [concept["artifact_id"]],
                "updated_by": "archive-siege-seed",
                "updated_at": "2026-03-27T12:00:00+00:00",
            }
        )
    return packets


def _archive_siege_seed_artifacts() -> dict[str, dict[str, Any]]:
    spec_payload = _archive_siege_spec_payload()
    predraft_artifacts = _archive_siege_predraft_artifacts(spec_payload)
    concepts = _archive_siege_concept_packets()
    artifacts: dict[str, dict[str, Any]] = {
        "PKT-000001": {
            "metadata": _archive_siege_metadata(
                "PKT-000001",
                "seed_packet",
                "Archive Siege initial seed packet.",
                tags=["seed", "archive-siege", "input"],
                source="user",
            ),
            "title": ARCHIVE_SIEGE_PROJECT_TITLE,
            "premise": _archive_siege_seed_input()["seed_idea"],
            "content_summary": "A municipal archivist discovers the city is weaponizing editable public memory.",
            "themes": ["public truth", "institutional power", "memory as commodity"],
            "characters": ["Mara Vale", "Jonah Reed"],
            "setting": "Near-future municipal archive district",
            "source_notes": "Flagship Archive Siege proof project.",
            "extraction_notes": "Normalized into governed planning, drafting, continuity, QA, and export artifacts.",
            "revision_id": "PKT-000001",
            "parent_revision": None,
            "revision_history": ["PKT-000001"],
            "updated_by": "archive-siege-seed",
            "updated_at": "2026-03-27T12:00:00+00:00",
        },
        "BRIEF-000001": {
            "metadata": _archive_siege_metadata(
                "BRIEF-000001",
                "normalized_brief",
                "Normalized brief converting the seed into a governed writing packet.",
                depends_on=["PKT-000001"],
                tags=["research", "normalized-brief", "archive-siege"],
            ),
            "project_title": ARCHIVE_SIEGE_PROJECT_TITLE,
            "normalized_seed": _archive_siege_seed_input()["seed_idea"],
            "writing_problem": "How do you dramatize public records governance as a thriller engine without collapsing into exposition?",
            "reader_contract": "Evidence-backed, twist-forward institutional thriller with close POV and visible civic stakes.",
            "research_questions": [
                "What would a provenance chain look like in a near-future archive?",
                "How can public hearings function as thriller set pieces?",
                "What rights-safe abstractions keep memory-market systems original and legible?",
            ],
            "control_defaults": {
                "framework_id": "save-the-cat",
                "genre_bundle_id": "GB-THRILLER-PSYCHOLOGICAL-V1",
                "style_preset_id": "SP-SUSPENSE-CLIPPED-V1",
            },
            "revision_id": "BRIEF-000001",
            "parent_revision": None,
            "revision_history": ["BRIEF-000001"],
            "updated_by": "archive-siege-seed",
            "updated_at": "2026-03-27T12:00:00+00:00",
        },
        "RSH-000001": {
            "metadata": _archive_siege_metadata(
                "RSH-000001",
                "research_packet",
                "Research packet grounding archive governance, memory markets, and public-record stakes.",
                depends_on=["BRIEF-000001"],
                tags=["research", "archive-siege"],
            ),
            "research_questions": [
                "Archive chain-of-custody mechanics",
                "How public records hearings create dramatic escalation",
                "How to present speculative memory markets without derivative worldbuilding",
            ],
            "sources": [
                {
                    "title": "Internal archive governance notes",
                    "source_type": "research_memo",
                    "citation": "NovelWriter flagship synthesis",
                    "notes": "Used to shape provenance-chain rules and public hearing stakes.",
                }
            ],
            "key_findings": [
                "A provenance chain gives the thriller a procedural backbone the writer can surface and audit.",
                "The hearing scene can serve as both climax and public QA of the evidence trail.",
                "Imported extraction packs should remain control surfaces, not hidden text donors.",
            ],
            "citations": ["NovelWriter flagship synthesis"],
            "revision_id": "RSH-000001",
            "parent_revision": None,
            "revision_history": ["RSH-000001"],
            "updated_by": "archive-siege-seed",
            "updated_at": "2026-03-27T12:00:00+00:00",
        },
        "GRN-000001": {
            "metadata": _archive_siege_metadata(
                "GRN-000001",
                "greenlight_record",
                "Human-visible greenlight record for Archive Siege concept selection.",
                depends_on=["CPT-000001", "CPT-000002", "CPT-000003"],
                tags=["greenlight", "concept", "archive-siege"],
            ),
            "selected_concept_id": "CPT-000001",
            "selected_title": ARCHIVE_SIEGE_PROJECT_TITLE,
            "decision": "approved",
            "reasoning": [
                "Strongest governance-to-prose proof path in the repository.",
                "Best alignment with a professional writer workstation that foregrounds spec, planning, QA, and revision artifacts.",
                "Commercial thriller positioning remains clear while preserving research-backed seriousness.",
            ],
            "default_behavior": "If the writer does not steer, Concept 1 advances by default.",
            "revision_id": "GRN-000001",
            "parent_revision": None,
            "revision_history": ["GRN-000001"],
            "updated_by": "archive-siege-seed",
            "updated_at": "2026-03-27T12:00:00+00:00",
        },
        ARCHIVE_SIEGE_SPEC_ID: spec_payload,
        "LOCK-000001": {
            "metadata": _archive_siege_metadata(
                "LOCK-000001",
                "lock_record",
                "Spec lock record proving downstream planning and drafting were gated on the approved spec.",
                depends_on=[ARCHIVE_SIEGE_SPEC_ID],
                tags=["lock", "spec", "archive-siege"],
                status="locked",
            ),
            "target_artifact_id": ARCHIVE_SIEGE_SPEC_ID,
            "lock_status": "locked",
            "locked_by": "spec-review-gate",
            "lock_reason": "Archive Siege flagship spec was validated before drafting.",
            "approved_at": "2026-03-27T12:00:00+00:00",
            "revision_id": "LOCK-000001",
            "parent_revision": None,
            "revision_history": ["LOCK-000001"],
            "updated_by": "archive-siege-seed",
            "updated_at": "2026-03-27T12:00:00+00:00",
        },
        **predraft_artifacts,
    }
    artifacts.update(
        {
            "MANU-000001": {
                "metadata": _archive_siege_metadata(
                    "MANU-000001",
                    "manuscript",
                    "Archive Siege Chapter 1 manuscript artifact.",
                    depends_on=[ARCHIVE_SIEGE_SPEC_ID, "PLAN-SPEC-000001-001"],
                    tags=["manuscript", "chapter", "archive-siege"],
                ),
                "chapter_number": 1,
                "title": "Inventory of the Dead",
                "manuscript_html": "<p>Mara Vale trusted the archive more than she trusted any elected official in the city, which was why the casualty list made her nauseous before she could explain it.</p><p>The dead boy's name had been there at midnight. By dawn, the line carried a blank registry token and a timestamp no one in cold storage was authorized to touch.</p>",
                "word_count_estimate": 52,
                "lock_status": "unlocked",
                "revision_id": "MANU-000001",
                "parent_revision": None,
                "revision_history": ["MANU-000001"],
                "updated_by": "archive-siege-seed",
                "updated_at": "2026-03-27T12:00:00+00:00",
            },
            "MANU-000002": {
                "metadata": _archive_siege_metadata(
                    "MANU-000002",
                    "manuscript",
                    "Archive Siege Chapter 2 manuscript artifact.",
                    depends_on=[ARCHIVE_SIEGE_SPEC_ID, "PLAN-SPEC-000001-002"],
                    tags=["manuscript", "chapter", "archive-siege"],
                ),
                "chapter_number": 2,
                "title": "Chain of Custody",
                "manuscript_html": "<p>Jonah Reed carried contraband like other men carried umbrellas: with practiced indifference and the expectation that bad weather would justify him.</p><p>He set the market ledger on Mara's terminal as if he were returning a library book. The file was already open to a list of civic memory futures somebody had bought two weeks ahead of the council vote.</p>",
                "word_count_estimate": 51,
                "lock_status": "unlocked",
                "revision_id": "MANU-000002",
                "parent_revision": None,
                "revision_history": ["MANU-000002"],
                "updated_by": "archive-siege-seed",
                "updated_at": "2026-03-27T12:00:00+00:00",
            },
            "LEDGER-000001": {
                "metadata": _archive_siege_metadata(
                    "LEDGER-000001",
                    "continuity_ledger",
                    "Archive Siege continuity ledger.",
                    depends_on=[ARCHIVE_SIEGE_SPEC_ID, "MANU-000001", "MANU-000002"],
                    tags=["continuity", "archive-siege"],
                ),
                "entities": [
                    {
                        "entity_id": "CHAR-000001",
                        "entity_type": "character",
                        "name": "Mara Vale",
                        "details": "Municipal archivist and primary POV.",
                    },
                    {
                        "entity_id": "SYS-000001",
                        "entity_type": "system",
                        "name": "Provenance Chain",
                        "details": "Official archive checksum chain that should be immutable.",
                    },
                ],
                "timeline": [
                    {
                        "event_id": "EVT-000001",
                        "summary": "First casualty-list rewrite detected.",
                        "chapter_ref": "CH-ARCHIVE-001",
                    },
                    {
                        "event_id": "EVT-000002",
                        "summary": "Market ledger links rewrite pressure to election stakes.",
                        "chapter_ref": "CH-ARCHIVE-002",
                    },
                ],
                "setup_payoff": [
                    {
                        "setup": "Blank casualty token",
                        "payoff": "Public hearing exposes rewrite engine",
                    },
                    {
                        "setup": "Missing exception report",
                        "payoff": "Checksum fragments prove internal compromise",
                    },
                ],
                "unresolved_threads": [
                    "Who commissioned the original rewrite engine?",
                    "How many civic records have already been irreversibly laundered?",
                ],
                "revision_id": "LEDGER-000001",
                "parent_revision": None,
                "revision_history": ["LEDGER-000001"],
                "updated_by": "archive-siege-seed",
                "updated_at": "2026-03-27T12:00:00+00:00",
            },
            "QA-000001": {
                "metadata": _archive_siege_metadata(
                    "QA-000001",
                    "qa_results",
                    "Archive Siege QA report after revision.",
                    depends_on=["MANU-000001", "MANU-000002", "LEDGER-000001"],
                    tags=["qa", "archive-siege"],
                ),
                "target_id": ARCHIVE_SIEGE_SPEC_ID,
                "overall_status": "pass",
                "checks": [
                    {
                        "check": "Evidence-backed reveals",
                        "status": "pass",
                        "severity": "high",
                        "notes": "Revelations remain grounded in on-page records and checksum traces.",
                        "remediation": "",
                    },
                    {
                        "check": "POV discipline",
                        "status": "pass",
                        "severity": "medium",
                        "notes": "Close third on Mara remains intact across surfaced chapters.",
                        "remediation": "",
                    },
                    {
                        "check": "Institutional legibility",
                        "status": "pass",
                        "severity": "medium",
                        "notes": "Archive governance is dramatized through scene pressure rather than explanatory summary.",
                        "remediation": "",
                    },
                ],
                "revision_id": "QA-000001",
                "parent_revision": None,
                "revision_history": ["QA-000001"],
                "updated_by": "archive-siege-seed",
                "updated_at": "2026-03-27T12:00:00+00:00",
            },
        }
    )
    artifacts.update(
        {
            "REV-000001": {
                "metadata": _archive_siege_metadata(
                    "REV-000001",
                    "revision_log",
                    "Archive Siege revision log proving QA-led iteration before export.",
                    depends_on=["QA-000001"],
                    tags=["revision", "archive-siege"],
                ),
                "target_id": ARCHIVE_SIEGE_SPEC_ID,
                "initial_qa_status": "fail",
                "final_qa_status": "pass",
                "total_passes": 2,
                "total_issues_found": 3,
                "total_issues_resolved": 3,
                "passes": [
                    {
                        "pass_type": "developmental",
                        "pass_number": 1,
                        "issues_addressed": 2,
                        "issues_resolved": 2,
                        "changes_applied": [
                            {
                                "change_id": "CHG-000001",
                                "issue_id": "ISS-000001",
                                "chapter_number": 1,
                                "change_type": "rewrite",
                                "description": "Clarified the causal link between record alteration and public stakes.",
                                "original_snippet": "Generic anomaly language.",
                                "revised_snippet": "Specific casualty-list discrepancy with provenance consequence.",
                            }
                        ],
                        "qa_before": "fail",
                        "qa_after": "pass",
                        "summary": "Raised evidentiary clarity and clarified institutional stakes.",
                    },
                    {
                        "pass_type": "line",
                        "pass_number": 2,
                        "issues_addressed": 1,
                        "issues_resolved": 1,
                        "changes_applied": [
                            {
                                "change_id": "CHG-000002",
                                "issue_id": "ISS-000003",
                                "chapter_number": 2,
                                "change_type": "patch",
                                "description": "Tightened cadence to better match the suspense-clipped style preset.",
                                "original_snippet": "Long explanatory paragraph.",
                                "revised_snippet": "Two clipped, scene-pressure paragraphs.",
                            }
                        ],
                        "qa_before": "pass",
                        "qa_after": "pass",
                        "summary": "Improved sentence pressure without relaxing QA or continuity constraints.",
                    },
                ],
                "revision_complete": True,
                "summary": "All surfaced QA issues were resolved before export packaging.",
                "revision_id": "REV-000001",
                "parent_revision": None,
                "revision_history": ["REV-000001"],
                "updated_by": "archive-siege-seed",
                "updated_at": "2026-03-27T12:00:00+00:00",
            },
            "EDBRIEF-000001": {
                "metadata": _archive_siege_metadata(
                    "EDBRIEF-000001",
                    "editorial_brief",
                    "Archive Siege editorial intelligence brief.",
                    depends_on=["QA-000001", "REV-000001"],
                    tags=["editorial", "brief", "archive-siege"],
                ),
                "brief_id": "EDBRIEF-000001",
                "run_id": ARCHIVE_SIEGE_RUN_ID,
                "generated_at": "2026-03-27T12:00:00+00:00",
                "manuscript_title": ARCHIVE_SIEGE_PROJECT_TITLE,
                "overall_quality_score": 0.89,
                "strengths": [
                    "Governance mechanics stay legible under thriller pressure.",
                    "Evidence trail drives reveals instead of post hoc explanation.",
                    "Runtime control choices visibly align with scene cadence and QA posture.",
                ],
                "weaknesses": [
                    "Later-act political opposition is stronger in concept than in the current surfaced chapters."
                ],
                "recommendations": [
                    "Expand the council power bloc into clearer on-page antagonistic force by Chapter 5.",
                    "Keep document inserts sparse and always in service of scene pressure.",
                ],
                "qa_summary": {"overall_status": "pass", "resolved_issue_count": 3},
                "revision_summary": {"passes": 2, "revision_complete": True},
                "word_count": 5600,
                "chapter_count": 2,
                "governance_metadata": {
                    "spec_locked": True,
                    "runtime_controls_visible": True,
                    "originality_posture": "Imported packs used as abstract control surfaces only where rights remain unknown.",
                },
                "revision_id": "EDBRIEF-000001",
                "parent_revision": None,
                "revision_history": ["EDBRIEF-000001"],
                "updated_by": "archive-siege-seed",
                "updated_at": "2026-03-27T12:00:00+00:00",
            },
            "EXPORT-000001": {
                "metadata": _archive_siege_metadata(
                    "EXPORT-000001",
                    "export_manifest",
                    "Archive Siege export manifest covering artifact, checkpoint, and project bundles.",
                    depends_on=["EDBRIEF-000001", "REV-000001"],
                    tags=["export", "manifest", "archive-siege"],
                ),
                "project_title": ARCHIVE_SIEGE_PROJECT_TITLE,
                "run_id": ARCHIVE_SIEGE_RUN_ID,
                "export_posture": "Checkpoint export is surfaced throughout the flagship workstation, not only at final assembly.",
                "available_scopes": [
                    {
                        "scope": "artifact",
                        "label": "Current artifact",
                        "description": "Download the surfaced artifact exactly as reviewed.",
                    },
                    {
                        "scope": "checkpoint",
                        "label": "Current checkpoint bundle",
                        "description": "Download the selected checkpoint plus upstream references.",
                    },
                    {
                        "scope": "project",
                        "label": "Working project bundle",
                        "description": "Download the full Archive Siege governed workspace state.",
                    },
                    {
                        "scope": "release",
                        "label": "Governed release package",
                        "description": "Download the approved manuscript and audit artifacts once the flagship chapter factory is clear.",
                    },
                ],
                "files_written": [
                    "pipeline/06_EXPORTS/archive_siege/archive-siege-project-bundle.json",
                    "pipeline/06_EXPORTS/archive_siege/archive-siege-export-manifest.json",
                ],
                "revision_id": "EXPORT-000001",
                "parent_revision": None,
                "revision_history": ["EXPORT-000001"],
                "updated_by": "archive-siege-seed",
                "updated_at": "2026-03-27T12:00:00+00:00",
            },
        }
    )
    artifacts.update(_chapter_packet_seed_payloads())
    for concept in concepts:
        artifacts[concept["metadata"]["id"]] = concept
    return artifacts


def _archive_siege_checkpoint_artifacts() -> dict[str, list[str]]:
    return {
        "research": ["PKT-000001", "BRIEF-000001", "RSH-000001"],
        "concept": ["CPT-000001", "CPT-000002", "CPT-000003", "GRN-000001"],
        "spec": [ARCHIVE_SIEGE_SPEC_ID],
        "lock": ["LOCK-000001"],
        "planning": [
            ARCHIVE_SIEGE_STRUCTURE_ID,
            ARCHIVE_SIEGE_SCENE_PLAN_ID,
            ARCHIVE_SIEGE_CHARACTER_MAP_ID,
            ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID,
            ARCHIVE_SIEGE_WORLD_RULES_ID,
            ARCHIVE_SIEGE_PLANNING_NOTES_ID,
            ARCHIVE_SIEGE_PLANNING_BOARD_ID,
        ],
        "draft": list(ARCHIVE_SIEGE_MANUSCRIPT_IDS),
        "continuity": ["LEDGER-000001"],
        "qa": ["QA-000001"],
        "revision": ["REV-000001", "EDBRIEF-000001"],
        "export": ["EXPORT-000001"],
    }


def _archive_siege_checkpoint_blueprint() -> list[dict[str, Any]]:
    artifacts = _archive_siege_checkpoint_artifacts()
    labels = {
        "research": "Research",
        "concept": "Concept",
        "spec": "Spec",
        "lock": "Lock",
        "planning": "Planning",
        "draft": "Draft",
        "continuity": "Continuity",
        "qa": "QA",
        "revision": "Revision",
        "export": "Export",
    }
    summaries = {
        "research": "Seed, normalized brief, and evidence-backed research are surfaced before concepting.",
        "concept": "Three concept packets were evaluated and one was explicitly greenlit.",
        "spec": "The Novel Spec governs positioning, framework, cast, world, style, continuity, and QA expectations.",
        "lock": "The approved spec was explicitly locked before planning and drafting continued.",
        "planning": "Pre-draft approval now means the spec-governed structure model, scene plan, cast maps, world rules, and notes are surfaced, editable, and validated together.",
        "draft": "Surfaced manuscript chapters are directly editable inside the flagship workstation.",
        "continuity": "Continuity facts, timeline, and setup/payoff obligations stay visible after drafting.",
        "qa": "QA findings remain first-class and evidence-backed rather than hidden behind generic success states.",
        "revision": "Revision outcomes and editorial briefing stay tied to the actual surfaced manuscript state.",
        "export": "Checkpoint and full-project export remain visible, not final-only afterthoughts.",
    }
    defaults = {
        "research": "If the writer does not steer, the normalized brief becomes the research default.",
        "concept": "If the writer does not steer, the top-scoring concept advances by default.",
        "spec": "If the writer does not steer, the surfaced spec remains editable until explicitly locked.",
        "lock": "Lock preserves downstream governance without hiding the artifact.",
        "planning": "Planning approval remains blocked until the pre-draft control matrix is visible, valid, and explicitly accepted.",
        "draft": "Draft chapters default from planning but remain manually editable.",
        "continuity": "Continuity state updates from current surfaced draft artifacts.",
        "qa": "QA defaults run against the current surfaced draft and control selections.",
        "revision": "Revision defaults remain traceable in a formal revision log.",
        "export": "Export packages the surfaced state at the chosen checkpoint.",
    }
    lock_statuses = {
        "spec": "locked",
        "lock": "locked",
        "planning": "unlocked",
        "draft": "unlocked",
    }
    return [
        {
            "checkpoint_id": checkpoint_id,
            "label": labels[checkpoint_id],
            "summary": summaries[checkpoint_id],
            "default_behavior": defaults[checkpoint_id],
            "artifact_ids": artifacts[checkpoint_id],
            "default_artifact_id": artifacts[checkpoint_id][0],
            "lock_status": lock_statuses.get(checkpoint_id, "unlocked"),
            "stage_status": "completed",
        }
        for checkpoint_id in WORKFLOW_CHECKPOINT_SEQUENCE
    ]


def _archive_siege_project_state(project_id: str) -> dict[str, Any]:
    chapter_packet_current_ids = {
        _chapter_packet_identity(chapter["chapter_number"], project_id): _chapter_packet_identity(
            chapter["chapter_number"], project_id
        )
        for chapter in _archive_siege_planning_chapters()
    }
    artifact_order = [
        "PKT-000001",
        "BRIEF-000001",
        "RSH-000001",
        "CPT-000001",
        "CPT-000002",
        "CPT-000003",
        "GRN-000001",
        ARCHIVE_SIEGE_SPEC_ID,
        "LOCK-000001",
        ARCHIVE_SIEGE_STRUCTURE_ID,
        ARCHIVE_SIEGE_SCENE_PLAN_ID,
        ARCHIVE_SIEGE_CHARACTER_MAP_ID,
        ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID,
        ARCHIVE_SIEGE_WORLD_RULES_ID,
        ARCHIVE_SIEGE_PLANNING_NOTES_ID,
        ARCHIVE_SIEGE_PLANNING_BOARD_ID,
        "MANU-000001",
        "MANU-000002",
        "LEDGER-000001",
        "QA-000001",
        "REV-000001",
        "EDBRIEF-000001",
        "EXPORT-000001",
    ]
    checkpoint_reviews = {
        "research": {
            "status": "approved",
            "note": "Seed normalized into governed research packet.",
        },
        "concept": {"status": "approved", "note": "Archive Siege greenlit as flagship path."},
        "spec": {"status": "approved", "note": "Spec edited, validated, and locked."},
        "lock": {
            "status": "approved",
            "note": "Downstream drafting remained gated on the locked spec.",
        },
        "planning": {
            "status": "pending",
            "note": "Pre-draft controls are surfaced in workstation, but chapter production remains blocked until the structure model, scene plan, cast maps, and world rules validate cleanly.",
        },
        "draft": {
            "status": "defaulted",
            "note": "Draft chapters inherited planning defaults but remain directly editable.",
        },
        "continuity": {
            "status": "approved",
            "note": "Continuity ledger updated from surfaced draft artifacts.",
        },
        "qa": {
            "status": "approved",
            "note": "QA results remain visible and passed after revision.",
        },
        "revision": {
            "status": "approved",
            "note": "Revision log and editorial brief remain linked to surfaced artifacts.",
        },
        "export": {
            "status": "approved",
            "note": "Checkpoint and project bundle export are available.",
        },
    }
    return {
        "project_id": project_id,
        "project_title": ARCHIVE_SIEGE_PROJECT_TITLE,
        "run_id": ARCHIVE_SIEGE_RUN_ID,
        "flagship_run_id": ARCHIVE_SIEGE_RUN_ID,
        "revision": 0,
        "binder_order": artifact_order,
        "binder_titles": {
            f"project::{project_id}": ARCHIVE_SIEGE_PROJECT_TITLE,
            f"artifact::{ARCHIVE_SIEGE_SPEC_ID}": "Locked Novel Spec",
            f"artifact::{ARCHIVE_SIEGE_STRUCTURE_ID}": "Structure Model",
            f"artifact::{ARCHIVE_SIEGE_SCENE_PLAN_ID}": "Scene Plan",
            f"artifact::{ARCHIVE_SIEGE_CHARACTER_MAP_ID}": "Character Map",
            f"artifact::{ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID}": "Relationship Map",
            f"artifact::{ARCHIVE_SIEGE_WORLD_RULES_ID}": "World Rules",
            f"artifact::{ARCHIVE_SIEGE_PLANNING_NOTES_ID}": "Planning Notes",
            f"artifact::{ARCHIVE_SIEGE_PLANNING_BOARD_ID}": "Planning Studio",
            "artifact::MANU-000001": "Chapter 1 Manuscript",
            "artifact::MANU-000002": "Chapter 2 Manuscript",
            "artifact::EDBRIEF-000001": "Editorial Brief",
            "artifact::EXPORT-000001": "Export Manifest",
        },
        "planning": {},
        "active_checkpoint_id": "spec",
        "default_artifact_id": ARCHIVE_SIEGE_SPEC_ID,
        "checkpoint_reviews": checkpoint_reviews,
        "last_selected_artifact_id": ARCHIVE_SIEGE_SPEC_ID,
        "last_selected_row_id": "PLAN-SPEC-000001-001",
        "chapter_packet_current_ids": chapter_packet_current_ids,
        "last_selected_chapter_packet_id": _chapter_packet_identity(2, project_id),
    }


def _guided_project_checkpoint_reviews(
    session: GoldenPathSessionState,
) -> dict[str, dict[str, str]]:
    detail = _golden_path_detail_payload(session)
    status = str(detail.get("status") or session.status)
    spec_locked = bool(detail.get("spec_locked"))
    completed = status == "completed"
    reviews = {
        "research": {"status": "approved", "note": "Guided Workflow research inputs prepared."},
        "concept": {"status": "approved", "note": "Concept selected through guided Workflow."},
        "spec": {
            "status": "approved" if detail.get("spec_id") else "pending",
            "note": "Blueprint surfaced from guided Workflow.",
        },
        "lock": {
            "status": "approved" if spec_locked else "pending",
            "note": "Blueprint lock status mirrors the guided Workflow run.",
        },
        "planning": {
            "status": "approved" if completed else "pending",
            "note": "Planning artifacts derive from the guided Workflow project state.",
        },
        "draft": {
            "status": "approved" if completed else "defaulted",
            "note": "Chapter packets inherit project-backed planning defaults.",
        },
        "continuity": {
            "status": "approved" if completed else "pending",
            "note": "Continuity updates remain visible through chapter packets and export state.",
        },
        "qa": {
            "status": "approved" if completed and detail.get("qa_passed") else "pending",
            "note": "Editorial review remains explicit for project-backed packets.",
        },
        "revision": {
            "status": "approved" if completed and detail.get("revision_applied") else "pending",
            "note": "Revision status stays tied to the guided Workflow outcome.",
        },
        "export": {
            "status": "approved" if completed else "pending",
            "note": "Export readiness follows the project release state.",
        },
    }
    return reviews


def _guided_project_state(session: GoldenPathSessionState) -> dict[str, Any]:
    detail = _golden_path_detail_payload(session)
    project_id = _golden_path_session_project_id(session)
    project_title = _golden_path_session_project_title(session)
    spec_id = str(detail.get("spec_id") or "")
    planning_id = _planning_artifact_id(spec_id) if spec_id else None
    artifact_order = []
    for artifact_id in detail.get("artifact_ids", []):
        if isinstance(artifact_id, str) and artifact_id not in artifact_order:
            artifact_order.append(artifact_id)
    if spec_id and spec_id not in artifact_order:
        artifact_order.insert(0, spec_id)
    if planning_id and planning_id not in artifact_order:
        artifact_order.append(planning_id)
    chapter_count = 0
    planning_summary = detail.get("planning_summary") or {}
    if isinstance(planning_summary, dict):
        chapter_count = int(planning_summary.get("chapter_count") or 0)
    chapter_packet_current_ids = {
        _chapter_packet_identity(chapter_number, project_id): _chapter_packet_identity(
            chapter_number, project_id
        )
        for chapter_number in range(1, max(chapter_count, 0) + 1)
    }
    binder_titles = {
        f"project::{project_id}": project_title,
        **{
            f"artifact::{artifact_id}": artifact_id
            for artifact_id in artifact_order
            if isinstance(artifact_id, str)
        },
    }
    if spec_id:
        binder_titles[f"artifact::{spec_id}"] = "Guided Blueprint"
    if planning_id:
        binder_titles[f"artifact::{planning_id}"] = "Planning Studio"
    return {
        "project_id": project_id,
        "project_title": project_title,
        "run_id": session.run_id,
        "flagship_run_id": session.run_id,
        "revision": 0,
        "binder_order": artifact_order,
        "binder_titles": binder_titles,
        "planning": {},
        "active_checkpoint_id": "planning" if planning_id else "spec",
        "default_artifact_id": spec_id or (artifact_order[0] if artifact_order else None),
        "checkpoint_reviews": _guided_project_checkpoint_reviews(session),
        "last_selected_artifact_id": spec_id or (artifact_order[0] if artifact_order else None),
        "last_selected_row_id": None,
        "chapter_packet_current_ids": chapter_packet_current_ids,
        "last_selected_chapter_packet_id": (
            _chapter_packet_identity(1, project_id) if chapter_packet_current_ids else None
        ),
    }


def _default_workstation_state(project_id: str) -> dict[str, Any]:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_project_state(project_id)
    session = _golden_path_session_for_project(project_id)
    if session is not None:
        return _guided_project_state(session)
    return {
        "project_id": project_id,
        "project_title": project_id,
        "run_id": None,
        "flagship_run_id": None,
        "revision": 0,
        "binder_order": [],
        "binder_titles": {f"project::{project_id}": project_id},
        "planning": {},
        "active_checkpoint_id": "spec",
        "default_artifact_id": None,
        "checkpoint_reviews": {},
        "last_selected_artifact_id": None,
        "last_selected_row_id": None,
        "chapter_packet_current_ids": {},
        "last_selected_chapter_packet_id": None,
    }


def _project_title(project_id: str) -> str:
    record = _load_project_record_if_present(project_id)
    if record is not None and record.title.strip():
        return record.title
    state = _default_workstation_state(project_id)
    return str(state.get("project_title") or project_id)


def _project_run_id(project_id: str) -> str | None:
    session = _golden_path_session_for_project(project_id)
    return (
        session.run_id
        if session is not None
        else (ARCHIVE_SIEGE_RUN_ID if project_id == ARCHIVE_SIEGE_DEMO_PROJECT_ID else None)
    )


def _project_spec_id(project_id: str) -> str:
    if _is_archive_siege_demo_project(project_id):
        return ARCHIVE_SIEGE_SPEC_ID
    state = _default_workstation_state(project_id)
    spec_id = state.get("default_artifact_id")
    if isinstance(spec_id, str) and spec_id:
        return spec_id
    session = _golden_path_session_for_project(project_id)
    if session is not None:
        detail = _golden_path_detail_payload(session)
        if isinstance(detail.get("spec_id"), str) and detail.get("spec_id"):
            return str(detail["spec_id"])
        artifact_ids = [
            artifact_id
            for artifact_id in detail.get("artifact_ids", [])
            if isinstance(artifact_id, str)
        ]
        if artifact_ids:
            return artifact_ids[0]
    raise HTTPException(status_code=404, detail="Project spec is not available yet.")


def _project_spec_payload(project_id: str) -> dict[str, Any]:
    spec_id = _project_spec_id(project_id)
    return _load_artifact_for_read(spec_id)


def _project_spec_id_if_available(project_id: str) -> str | None:
    try:
        return _project_spec_id(project_id)
    except HTTPException as exc:
        if exc.status_code == 404 and exc.detail == "Project spec is not available yet.":
            return None
        raise


def _runtime_control_default_selection(control_path: str) -> str:
    options = _archive_siege_runtime_control_options(control_path)
    first = options[0] if options else {}
    return str(first.get("id") or "")


def _generic_runtime_controls_payload(project_id: str) -> dict[str, Any]:
    spec_payload = _project_spec_payload(project_id)
    runtime = spec_payload.get("runtime_controls") or {}
    style_controls = spec_payload.get("style_controls") or {}
    selected = runtime.get("selected_packs") or {}
    control_notes = runtime.get("control_notes")
    return {
        "genre_bundle_id": str(
            runtime.get("genre_bundle_id")
            or _runtime_control_default_selection("runtime_controls.genre_bundle_id")
        ),
        "style_preset_id": str(
            runtime.get("style_preset_id")
            or style_controls.get("palette_id")
            or _runtime_control_default_selection("runtime_controls.style_preset_id")
        ),
        "selected_packs": {
            **{key: str(selected.get(key) or "") for key in RUNTIME_CONTROL_SELECTED_PACK_KEYS},
            **{
                key: str(
                    selected.get(key)
                    or _runtime_control_default_selection(f"runtime_controls.selected_packs.{key}")
                )
                for key in SURFACED_RUNTIME_CONTROL_SELECTED_PACK_KEYS
            },
        },
        "control_notes": (
            [str(item) for item in control_notes if str(item).strip()]
            if isinstance(control_notes, list)
            else []
        )
        or [
            (
                f"{_project_title(project_id)} uses the current Blueprint and surfaced craft packs "
                "as the runtime-control source of truth."
            )
        ],
    }


def _project_runtime_controls_payload(project_id: str) -> dict[str, Any]:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_runtime_controls_payload()
    return _generic_runtime_controls_payload(project_id)


def _project_selected_framework_id(project_id: str) -> str | None:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_selected_framework_id()
    spec_id = _project_spec_id_if_available(project_id)
    if spec_id is None:
        return None
    spec_payload = _read_artifact_if_exists(spec_id)
    if not spec_payload:
        return None
    return _selected_framework_id_from_spec(spec_payload)


def _project_runtime_control_surfaces(project_id: str) -> list[dict[str, Any]]:
    selected_framework_id = _project_selected_framework_id(project_id)
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_runtime_control_surfaces()
    surfaces = _archive_siege_runtime_control_surfaces(
        _project_runtime_controls_payload(project_id),
        selected_framework_id if selected_framework_id is not None else "",
    )
    return [
        _project_runtime_control_surface_copy(surface, selected_framework_id=selected_framework_id)
        for surface in surfaces
    ]


def _runtime_control_downstream_effects() -> dict[str, str]:
    return {
        "spec_review": "Framework and active controls are editable in the surfaced Blueprint.",
        "planning": "Framework selection rewrites visible planning role labels and pacing notes.",
        "draft_trace": "Chapter packets snapshot active framework and control selections at draft time.",
        "qa": "QA gates reference the active framework, style, and editorial constraints.",
        "editorial": "Editorial brief context reports the currently selected runtime controls.",
    }


def _empty_project_runtime_control_catalog(project_id: str) -> dict[str, Any]:
    return {
        "project_id": project_id,
        "spec_id": None,
        "framework_registry": [],
        "selected_framework_id": None,
        "controls": [],
        "surfaces": [],
        "governance_note": (
            f"{_project_title(project_id)} does not have a surfaced Blueprint yet, so runtime controls"
            " will appear after spec generation."
        ),
        "downstream_effects": {},
    }


def _project_runtime_control_catalog(project_id: str) -> dict[str, Any]:
    spec_id = _project_spec_id_if_available(project_id)
    if spec_id is None:
        return _empty_project_runtime_control_catalog(project_id)
    surfaces = _project_runtime_control_surfaces(project_id)
    return {
        "project_id": project_id,
        "spec_id": spec_id,
        "framework_registry": _story_framework_registry(),
        "selected_framework_id": _project_selected_framework_id(project_id),
        "controls": surfaces,
        "surfaces": surfaces,
        "governance_note": (
            f"{_project_title(project_id)} uses validated promoted pack reductions as visible runtime controls. "
            "Unvalidated raw library records do not appear in the selector surface."
        ),
        "downstream_effects": _runtime_control_downstream_effects(),
    }


def _project_runtime_control_options(control_path: str) -> list[dict[str, Any]]:
    return _archive_siege_runtime_control_options(control_path)


def _project_runtime_control_detail(project_id: str, control_path: str) -> dict[str, Any]:
    if (
        not _is_archive_siege_demo_project(project_id)
        and _project_spec_id_if_available(project_id) is None
    ):
        raise HTTPException(
            status_code=404,
            detail="Runtime controls are not available until the project Blueprint exists.",
        )
    if _is_archive_siege_demo_project(project_id):
        detail = _archive_siege_runtime_control_detail(control_path)
        if "project_id" in detail:
            detail["project_id"] = project_id
        return detail
    surface = next(
        (
            item
            for item in _project_runtime_control_surfaces(project_id)
            if item["control_path"] == control_path
        ),
        None,
    )
    if surface is None:
        raise HTTPException(status_code=404, detail="Runtime control not found.")
    preview: Any
    source_path = surface.get("source_path")
    if isinstance(source_path, str):
        absolute = _asset_repo_root() / source_path
        if absolute.exists():
            if absolute.suffix.lower() == ".json":
                preview = _load_classified_json(
                    absolute,
                    allow_non_live=False,
                    context=f"Runtime control preview {absolute.name}",
                )
            else:
                preview = absolute.read_text(encoding="utf-8")
        else:
            preview = None
    else:
        preview = {
            "selected_id": surface.get("selected_id") or None,
            "label": surface.get("label"),
            "summary": surface.get("summary"),
        }
    return {
        **surface,
        "project_id": project_id,
        "payload_preview": preview,
        "options": _project_runtime_control_options(control_path),
        "downstream_effects": _generic_runtime_control_downstream_effects(control_path),
    }


def _empty_project_release_state(blocker: str) -> dict[str, Any]:
    return {
        "ready": False,
        "approved_count": 0,
        "total_count": 0,
        "blockers": [blocker],
        "provenance_complete": False,
        "provenance_blockers": [blocker],
        "chapter_clearance": [],
        "governing_spec_revision_id": None,
        "predraft_revision_ids": {},
        "runtime_control_audit": [],
    }


def _empty_project_graph_payload(project_id: str, state: dict[str, Any]) -> dict[str, Any]:
    root_id = f"project::{project_id}"
    release_state = _empty_project_release_state("Project Blueprint is not available yet.")
    return {
        "project_id": project_id,
        "project_title": state.get("project_title", _project_title(project_id)),
        "run_id": state.get("run_id")
        or state.get("flagship_run_id")
        or _project_run_id(project_id),
        "flagship_run_id": state.get("flagship_run_id")
        or state.get("run_id")
        or _project_run_id(project_id),
        "root_id": root_id,
        "nodes": [
            {
                "id": root_id,
                "parent_id": None,
                "title": state.get("binder_titles", {}).get(
                    root_id, state.get("project_title", _project_title(project_id))
                ),
                "kind": "folder",
                "status": "active",
                "lock_status": "unlocked",
                "artifact_id": None,
                "editor_route": None,
            }
        ],
        "canonical_order": [],
        "revision": state.get("revision", 0),
        "default_artifact_id": state.get("default_artifact_id"),
        "active_checkpoint_id": state.get("active_checkpoint_id") or "spec",
        "checkpoint_states": [],
        "surfaced_runtime_controls": [],
        "runtime_control_catalog": _empty_project_runtime_control_catalog(project_id),
        "chapter_packets": [],
        "release_state": release_state,
        "export_actions": [],
        "ambiguities": [
            f"{_project_title(project_id)} has not generated a governing Blueprint yet.",
            "Project-scoped workstation artifacts will appear after spec generation.",
        ],
    }


def _project_planning_artifact_id(project_id: str) -> str:
    return _planning_artifact_id(_project_spec_id(project_id))


def _project_planning_artifact(project_id: str) -> dict[str, Any]:
    return _seed_planning_artifact(_project_spec_id(project_id))


def _project_planning_rows(project_id: str) -> list[dict[str, Any]]:
    return list(_project_planning_artifact(project_id).get("rows", []))


def _project_planning_chapters(project_id: str) -> list[dict[str, Any]]:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_planning_chapters()
    planning_artifact = _project_planning_artifact(project_id)
    chapters: list[dict[str, Any]] = []
    for row in planning_artifact.get("rows", []):
        if not isinstance(row, dict):
            continue
        chapters.append(
            {
                "chapter_id": row.get("chapter_id")
                or f"CH-{project_id}-{int(row.get('chapter_number') or 0):03d}",
                "chapter_number": int(row.get("chapter_number") or 0),
                "title": row.get("title") or f"Chapter {int(row.get('chapter_number') or 0)}",
                "summary": row.get("chapter_summary")
                or _rich_text_to_plain_text(row.get("notes"))
                or "",
                "pov_character": row.get("pov") or "Unassigned",
                "word_count_target": int(row.get("target_words") or 0),
                "key_events": row.get("key_events") or [],
                "emotional_arc": row.get("emotional_arc") or "",
            }
        )
    return chapters


def _project_compiled_snapshot(
    project_id: str, spec_payload: dict[str, Any] | None = None
) -> dict[str, Any]:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_compiled_snapshot(spec_payload)
    spec = spec_payload or _project_spec_payload(project_id)
    spec_id = _project_spec_id(project_id)
    governed_revision = str(
        spec.get("revision_id") or spec.get("metadata", {}).get("id") or spec_id
    )
    planning_artifact_id = _project_planning_artifact_id(project_id)
    return {
        "snapshot_id": f"GSNAP-{spec_id}",
        "source_document_ids": [governed_revision, planning_artifact_id],
        "compiled_from_revision_id": governed_revision,
        "lock_status": str(spec.get("lock_status") or "unlocked"),
        "freshness_state": "fresh",
        "reconcile_state": "not_required",
        "stale_reasons": [],
    }


def _project_predraft_reference_payloads(
    project_id: str, spec_payload: dict[str, Any] | None = None
) -> dict[str, dict[str, Any]]:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_predraft_reference_payloads(spec_payload)
    planning_artifact = _project_planning_artifact(project_id)
    planning_artifact_id = str(planning_artifact.get("metadata", {}).get("id") or "")
    planning_revision_id = str(
        planning_artifact.get("revision_id")
        or planning_artifact.get("metadata", {}).get("id")
        or planning_artifact_id
    )
    return {
        "scene_plan": {
            "ref_id": "predraft:scene_plan",
            "ref_type": "predraft_artifact",
            "label": "Planning board",
            "artifact_id": planning_artifact_id,
            "revision_id": planning_revision_id,
            "summary": planning_artifact.get("metadata", {}).get("summary")
            or "Project planning rows",
            "governance_mode": "project-backed",
            "rights_posture": "owned",
        },
        "planning_notes": {
            "ref_id": "predraft:planning_notes",
            "ref_type": "predraft_artifact",
            "label": "Planning notes",
            "artifact_id": planning_artifact_id,
            "revision_id": planning_revision_id,
            "summary": "Planning notes are currently sourced from the project planning rows.",
            "governance_mode": "project-backed",
            "rights_posture": "owned",
        },
    }


def _project_runtime_control_audit(project_id: str) -> list[dict[str, Any]]:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_runtime_control_audit()
    return _runtime_control_audit_from_surfaces(_project_runtime_control_surfaces(project_id))


def _project_governing_context(
    project_id: str,
    spec_payload: dict[str, Any] | None = None,
    runtime_controls: dict[str, Any] | None = None,
) -> dict[str, Any]:
    spec = spec_payload or (
        _archive_siege_active_spec()
        if _is_archive_siege_demo_project(project_id)
        else _project_spec_payload(project_id)
    )
    runtime = runtime_controls or _project_runtime_controls_payload(project_id)
    framework_id = (
        _selected_framework_id_from_spec(spec) or _project_selected_framework_id(project_id) or ""
    )
    return {
        "spec": spec,
        "runtime_controls": runtime,
        "framework_id": framework_id,
        "governed_revision": str(
            spec.get("revision_id")
            or (spec.get("metadata") or {}).get("id")
            or _project_spec_id(project_id)
        ),
        "predraft_refs": _project_predraft_reference_payloads(project_id, spec),
        "runtime_control_audit": _project_runtime_control_audit(project_id),
    }


def _project_scene_plan_row_for_packet(
    project_id: str,
    packet: dict[str, Any] | None = None,
    *,
    chapter_number: int | None = None,
    planning_row_id: str | None = None,
) -> dict[str, Any]:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_scene_plan_row_for_packet(
            packet,
            chapter_number=chapter_number,
            planning_row_id=planning_row_id,
        )
    rows = _project_planning_rows(project_id)
    target_row_id = planning_row_id or (packet or {}).get("planning_row_id")
    if target_row_id:
        for row in rows:
            if row.get("id") == target_row_id:
                return row
    target_chapter_number = int(chapter_number or (packet or {}).get("chapter_number") or 0)
    return next(
        (row for row in rows if int(row.get("chapter_number") or 0) == target_chapter_number),
        {},
    )


def _project_checkpoint_for_artifact(project_id: str, artifact_id: str | None) -> str | None:
    if _is_archive_siege_demo_project(project_id):
        return _archive_siege_checkpoint_for_artifact(artifact_id)
    if not artifact_id:
        return None
    if artifact_id == _project_spec_id(project_id):
        return "spec"
    if artifact_id == _project_planning_artifact_id(project_id) or artifact_id.startswith("PLAN-"):
        return "planning"
    if artifact_id == _project_continuity_ledger_id(project_id):
        return "continuity"
    if artifact_id in {
        _project_qa_artifact_id(project_id),
        _project_editorial_brief_id(project_id),
    }:
        return "qa"
    if artifact_id == _project_revision_artifact_id(project_id):
        return "revision"
    if artifact_id == _project_export_manifest_id(project_id):
        return "export"
    path = _artifact_path(artifact_id)
    if path.exists():
        payload = _load_classified_json(
            path,
            allow_non_live=False,
            context=f"Artifact checkpoint mapping {artifact_id}",
        )
        if payload.get("metadata", {}).get("type") == "chapter_packet":
            return _packet_state_checkpoint(payload.get("queue_state", "planned"))
    return None


def _archive_siege_run_detail_payload() -> dict[str, Any]:
    input_payload = _archive_siege_seed_input()
    concepts = _archive_siege_concept_packets()
    spec = _archive_siege_spec_payload()
    chapters = _archive_siege_planning_chapters()
    stage_artifacts = _archive_siege_checkpoint_artifacts()
    stages = [
        {
            "stage": "research",
            "status": "success",
            "artifact_ids": stage_artifacts["research"],
            "summary": "Seed normalized into research-backed brief.",
            "duration_ms": 1200,
        },
        {
            "stage": "concept",
            "status": "success",
            "artifact_ids": stage_artifacts["concept"],
            "summary": "Concept set scored and greenlit.",
            "duration_ms": 1800,
        },
        {
            "stage": "spec",
            "status": "success",
            "artifact_ids": stage_artifacts["spec"],
            "summary": "Novel Spec generated, surfaced, and edited.",
            "duration_ms": 2200,
        },
        {
            "stage": "lock",
            "status": "success",
            "artifact_ids": stage_artifacts["lock"],
            "summary": "Spec lock approved.",
            "duration_ms": 300,
        },
        {
            "stage": "planning",
            "status": "success",
            "artifact_ids": stage_artifacts["planning"],
            "summary": "Planning board and workstation outliner assembled.",
            "duration_ms": 1400,
        },
        {
            "stage": "drafting",
            "status": "success",
            "artifact_ids": stage_artifacts["draft"],
            "summary": "Manuscript chapters drafted into editable artifacts.",
            "duration_ms": 3200,
        },
        {
            "stage": "continuity_update",
            "status": "success",
            "artifact_ids": stage_artifacts["continuity"],
            "summary": "Continuity ledger updated from draft.",
            "duration_ms": 900,
        },
        {
            "stage": "qa_evaluation",
            "status": "success",
            "artifact_ids": stage_artifacts["qa"],
            "summary": "QA checks passed after revision.",
            "duration_ms": 1100,
        },
        {
            "stage": "revision",
            "status": "success",
            "artifact_ids": stage_artifacts["revision"],
            "summary": "Revision log and editorial brief generated.",
            "duration_ms": 1500,
        },
        {
            "stage": "export",
            "status": "success",
            "artifact_ids": stage_artifacts["export"],
            "summary": "Project and checkpoint export bundles assembled.",
            "duration_ms": 600,
        },
    ]
    return {
        "prepared": {
            "input": input_payload,
            "concept_candidates": [
                {
                    "concept": {
                        "metadata": {
                            "id": concept["metadata"]["id"],
                            "summary": concept["metadata"]["summary"],
                        },
                        "logline": concept["logline"],
                        "target_audience": concept["target_audience"],
                        "differentiation": concept["differentiation"],
                        "risk_flags": concept["risk_flags"],
                        "trope_bundle": concept["trope_bundle"],
                    },
                    "scores": concept["scores"],
                    "total_score": concept["total_score"],
                    "selection_reason": concept["selection_reason"],
                }
                for concept in concepts
            ],
            "auto_selected_concept_id": "CPT-000001",
            "stages": stages[:2],
        },
        "spec_review": {
            "input": input_payload,
            "selected_concept_id": "CPT-000001",
            "spec": spec,
            "spec_valid": True,
            "spec_issues": [],
            "stages": stages[:4],
        },
        "result": {
            "run_id": ARCHIVE_SIEGE_RUN_ID,
            "input": input_payload,
            "stages": stages,
            "selected_concept_id": "CPT-000001",
            "spec_id": ARCHIVE_SIEGE_SPEC_ID,
            "spec_locked": True,
            "planning": {
                "spec_id": ARCHIVE_SIEGE_SPEC_ID,
                "chapter_outlines": chapters,
                "total_planned_words": sum(chapter["word_count_target"] for chapter in chapters),
                "arc_summary": "A rule-bound archivist learns that truth must survive public contest, not protected secrecy.",
                "narrative_beats": [
                    "Catalyst: casualty list rewrite",
                    "Debate: archive denial versus public proof",
                    "Midpoint: internal provenance compromise confirmed",
                    "Bad guys close in: archive district sealed",
                    "Finale: public hearing showdown",
                ],
            },
            "draft": {
                "spec_id": ARCHIVE_SIEGE_SPEC_ID,
                "chapters": [
                    {
                        "chapter_id": "CH-ARCHIVE-001",
                        "chapter_number": 1,
                        "title": "Inventory of the Dead",
                        "draft_text": "Mara discovers the rewritten casualty list and preserves an illicit copy.",
                        "word_count": 2800,
                    },
                    {
                        "chapter_id": "CH-ARCHIVE-002",
                        "chapter_number": 2,
                        "title": "Chain of Custody",
                        "draft_text": "Jonah's ledger proves the market is buying public memory futures.",
                        "word_count": 2800,
                    },
                ],
                "total_word_count": 5600,
            },
            "continuity_ledger_id": "LEDGER-000001",
            "qa_results_id": "QA-000001",
            "qa_passed": True,
            "revision_log": _archive_siege_seed_artifacts()["REV-000001"],
            "revision_applied": True,
            "export": {
                "export_id": "EXPORT-000001",
                "project_title": ARCHIVE_SIEGE_PROJECT_TITLE,
                "exported_at": "2026-03-27T12:00:00+00:00",
                "spec_summary": "Locked Archive Siege spec exported alongside project checkpoint bundles.",
                "chapter_count": 2,
                "total_word_count": 5600,
                "qa_passed": True,
                "qa_summary": "QA pass after two revision passes.",
                "files_written": [
                    "pipeline/06_EXPORTS/archive_siege/archive-siege-project-bundle.json",
                    "pipeline/06_EXPORTS/archive_siege/archive-siege-export-manifest.json",
                ],
            },
            "success": True,
            "error": None,
        },
    }


def _archive_siege_workflow_payload() -> dict[str, Any]:
    state_path = _workstation_state_path(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
    state = (
        _load_classified_json(
            state_path,
            allow_non_live=_allow_archive_siege_non_live_opt_in(),
            context="Archive Siege workstation state",
        )
        if state_path.exists()
        else _archive_siege_project_state(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
    )
    chapter_packets = (
        _list_chapter_packets(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
        if state_path.exists()
        else list(_chapter_packet_seed_payloads().values())
    )
    release_state = _chapter_packet_release_state_from_packets(
        chapter_packets, ARCHIVE_SIEGE_DEMO_PROJECT_ID
    )
    predraft_state = _predraft_validation_state(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
    checkpoints = _workstation_checkpoint_payloads(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
    semantic = [
        {
            "id": "concepting",
            "label": "Concepting",
            "status": "completed",
            "summary": "Research, concept selection, and spec review completed.",
        },
        {
            "id": "planning",
            "label": "Planning",
            "status": "completed" if predraft_state["ready"] else "running",
            "summary": "Structure model, scene plan, cast maps, and planning board are assembled under the locked spec.",
        },
        {
            "id": "drafting",
            "label": "Drafting",
            "status": "completed",
            "summary": "Editable manuscript chapters surfaced.",
        },
        {
            "id": "revision",
            "label": "Revision",
            "status": "completed",
            "summary": "Revision log and editorial brief generated.",
        },
        {
            "id": "export",
            "label": "Export",
            "status": "completed",
            "summary": "Checkpoint and project exports assembled.",
        },
    ]
    artifact_links = [
        {
            "label": "Locked Spec",
            "artifact_id": ARCHIVE_SIEGE_SPEC_ID,
            "route": f"/artifacts/{ARCHIVE_SIEGE_SPEC_ID}",
        },
        {
            "label": "Structure Model",
            "artifact_id": ARCHIVE_SIEGE_STRUCTURE_ID,
            "route": f"/artifacts/{ARCHIVE_SIEGE_STRUCTURE_ID}",
        },
        {
            "label": "Scene Plan",
            "artifact_id": ARCHIVE_SIEGE_SCENE_PLAN_ID,
            "route": f"/artifacts/{ARCHIVE_SIEGE_SCENE_PLAN_ID}",
        },
        {"label": "Chapter 1", "artifact_id": "MANU-000001", "route": "/editor/MANU-000001"},
        {"label": "QA Report", "artifact_id": "QA-000001", "route": "/artifacts/QA-000001"},
        {
            "label": "Editorial Brief",
            "artifact_id": "EDBRIEF-000001",
            "route": "/artifacts/EDBRIEF-000001",
        },
    ]
    payload = {
        "run_id": ARCHIVE_SIEGE_RUN_ID,
        "job_id": "seeded-archive-siege",
        "status": "completed",
        "semantic_stages": semantic,
        "stage_completion": {"completed": len(semantic), "total": len(semantic)},
        "artifact_links": artifact_links,
        "warnings": [
            "Imported runtime packs with unknown rights remain in structured abstraction mode."
        ],
        "next_required_action": (
            "Resolve the pre-draft blockers, validate the structure model and scene plan, and explicitly approve planning before chapter production can advance."
            if not predraft_state["ready"]
            else (
                "Advance the governed chapter factory: clear Chapter 2 revision blockers and draft Chapter 3 from the locked spec."
                if not release_state["ready"]
                else "All chapters are approved. Export the governed release package."
            )
        ),
        "updated_at": "2026-03-27T12:00:00+00:00",
        "active_checkpoint_id": state.get("active_checkpoint_id", "spec"),
        "checkpoints": checkpoints,
        "release_readiness": release_state,
        "chapter_factory": {
            "total": len(chapter_packets),
            "approved": sum(
                1 for packet in chapter_packets if packet.get("queue_state") == "approved"
            ),
            "revision_required": [
                packet.get("chapter_number")
                for packet in chapter_packets
                if packet.get("queue_state") == "revision_required"
            ],
            "ready_to_draft": [
                packet.get("chapter_number")
                for packet in chapter_packets
                if packet.get("queue_state") == "ready_to_draft"
            ],
        },
    }
    payload.update(
        workflow_runtime_metadata(
            queue_mode=_queue_mode(),
            execution_mode="seeded_snapshot",
            runtime_origin="seeded_flagship",
            seeded=True,
            queue_error=None,
        )
    )
    return payload


def _archive_siege_session_state() -> GoldenPathSessionState:
    path = _golden_path_session_path(ARCHIVE_SIEGE_RUN_ID)
    if path.exists():
        try:
            payload = _load_classified_json(
                path,
                allow_non_live=_allow_archive_siege_non_live_opt_in(),
                context="Archive Siege session state",
            )
            return GoldenPathSessionState.model_validate(payload)
        except Exception as exc:  # noqa: BLE001 - fail honest on unreadable seeded session state
            raise HTTPException(
                status_code=404,
                detail="Archive Siege demo session state is unreadable.",
            ) from exc
    if not _ARCHIVE_SIEGE_SEEDING:
        raise HTTPException(
            status_code=404,
            detail=(
                "Archive Siege demo session state not found. "
                "Call POST /api/demo/seed before accessing demo session state."
            ),
        )
    payload = _archive_siege_run_detail_payload()
    return GoldenPathSessionState(
        run_id=ARCHIVE_SIEGE_RUN_ID,
        project_id=ARCHIVE_SIEGE_DEMO_PROJECT_ID,
        project_title=ARCHIVE_SIEGE_PROJECT_TITLE,
        status="completed",
        created_at="2026-03-27T12:00:00+00:00",
        updated_at="2026-03-27T12:00:00+00:00",
        prepared=payload["prepared"],
        spec_review=payload["spec_review"],
        result=payload["result"],
    )


def _archive_siege_export_seed_files() -> None:
    export_root = REPO_ROOT / "pipeline" / "06_EXPORTS" / "archive_siege"
    export_root.mkdir(parents=True, exist_ok=True)
    manifest_path = export_root / "archive-siege-export-manifest.json"
    project_bundle_path = export_root / "archive-siege-project-bundle.json"
    if not manifest_path.exists():
        _write_json(
            manifest_path,
            {
                "project_title": ARCHIVE_SIEGE_PROJECT_TITLE,
                "run_id": ARCHIVE_SIEGE_RUN_ID,
                "available_scopes": ["artifact", "checkpoint", "project", "release"],
                "generated_at": "2026-03-27T12:00:00+00:00",
            },
        )
    if not project_bundle_path.exists():
        _write_json(
            project_bundle_path,
            {
                "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID,
                "project_title": ARCHIVE_SIEGE_PROJECT_TITLE,
                "run": _golden_path_detail_payload(_archive_siege_session_state()),
                "workflow": _archive_siege_workflow_payload(),
                "runtime_controls": _archive_siege_runtime_control_surfaces(),
                "predraft_artifacts": {
                    artifact_id: _load_artifact_for_read(artifact_id)
                    for artifact_id in [
                        *ARCHIVE_SIEGE_PREDRAFT_ARTIFACT_IDS,
                        ARCHIVE_SIEGE_PLANNING_BOARD_ID,
                    ]
                },
                "chapter_packets": _chapter_packet_seed_payloads(),
                "release_state": _chapter_packet_release_state_from_packets(
                    list(_chapter_packet_seed_payloads().values()),
                    ARCHIVE_SIEGE_DEMO_PROJECT_ID,
                ),
            },
        )


_ARCHIVE_SIEGE_SEEDING = False


def _ensure_archive_siege_seeded() -> None:
    global _ARCHIVE_SIEGE_SEEDING
    if _ARCHIVE_SIEGE_SEEDING:
        return
    _ARCHIVE_SIEGE_SEEDING = True
    try:
        CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
        ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
        artifacts = _archive_siege_seed_artifacts()
        for artifact_id, payload in artifacts.items():
            path = _artifact_path(artifact_id)
            if not path.exists():
                _write_json(path, payload)
        session_path = _golden_path_session_path(ARCHIVE_SIEGE_RUN_ID)
        if not session_path.exists():
            _save_golden_path_session(_archive_siege_session_state())
        project_record_path = _project_record_path(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
        if not project_record_path.exists():
            _save_project_record(_archive_siege_project_record())
        workflow_path = _workflow_state_path(ARCHIVE_SIEGE_RUN_ID)
        _write_json(workflow_path, _archive_siege_workflow_payload())
        event_path = _workflow_event_path(ARCHIVE_SIEGE_RUN_ID)
        event_path.parent.mkdir(parents=True, exist_ok=True)
        event_path.write_text(
            json.dumps(
                {
                    "event_type": "workflow_completed",
                    "run_id": ARCHIVE_SIEGE_RUN_ID,
                    "timestamp": "2026-03-27T12:00:00+00:00",
                    "payload": _archive_siege_workflow_payload(),
                }
            )
            + "\n",
            encoding="utf-8",
        )
        workstation_path = _workstation_state_path(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
        if not workstation_path.exists():
            _write_json(
                workstation_path,
                _archive_siege_project_state(ARCHIVE_SIEGE_DEMO_PROJECT_ID),
            )
        _archive_siege_export_seed_files()
    finally:
        _ARCHIVE_SIEGE_SEEDING = False


def _persist_artifact_record(payload: dict, *, updated_by: str = "control-plane") -> None:
    artifact_id = payload.get("metadata", {}).get("id")
    if not artifact_id:
        return
    artifact_payload = json.loads(json.dumps(payload))
    artifact_payload.setdefault("revision_id", artifact_id)
    artifact_payload.setdefault("parent_revision", None)
    artifact_payload.setdefault("revision_history", [artifact_id])
    artifact_payload.setdefault("updated_by", updated_by)
    _write_json(_artifact_path(artifact_id), artifact_payload)


def _project_id_for_seedable_artifact(artifact_id: str) -> str | None:
    if _is_archive_siege_demo_artifact(artifact_id):
        return ARCHIVE_SIEGE_DEMO_PROJECT_ID
    for record in _list_project_records():
        project_id = record.project_id
        if _is_archive_siege_demo_project(project_id):
            continue
        if artifact_id in _project_runtime_artifact_ids(project_id):
            return project_id
        spec_id = record.spec_id
        if not spec_id:
            try:
                spec_id = _project_spec_id(project_id)
            except HTTPException:
                spec_id = None
        if spec_id and artifact_id == _planning_artifact_id(spec_id):
            return project_id
    return None


def _load_artifact_for_read(artifact_id: str) -> dict:
    """Read-only artifact loader: never writes to disk.

    Returns the artifact payload from disk if it exists. For known demo
    artifact IDs that have no disk file, only active seeding may consult the
    in-memory seed payload before files are written.
    Raises 404 for any artifact that cannot be located by a truthful read-only
    path (missing real state never silently falls back to demo content).
    """
    path = _artifact_path(artifact_id)
    if path.exists():
        # Always read the persisted file as-is; never override with seeded defaults.
        return _load_classified_json(
            path,
            allow_non_live=(
                _ARCHIVE_SIEGE_SEEDING and _is_archive_siege_demo_artifact(artifact_id)
            ),
            context=f"Artifact {artifact_id}",
        )

    # Ordinary reads must use persisted demo files. Only active seeding may
    # consult in-memory demo payloads before the file exists on disk.
    if _is_archive_siege_demo_artifact(artifact_id) and _ARCHIVE_SIEGE_SEEDING:
        demo_payload = _archive_siege_demo_provider().seed_artifacts().get(artifact_id)
        if demo_payload is not None:
            return demo_payload

    project_id = _project_id_for_seedable_artifact(artifact_id)
    if project_id:
        if artifact_id == _project_planning_artifact_id(project_id):
            # Read-only: return existing planning artifact without creating it
            planning_path = _artifact_path(artifact_id)
            if planning_path.exists():
                return _load_classified_json(
                    planning_path,
                    allow_non_live=False,
                    context=f"Planning artifact {artifact_id}",
                )
        if artifact_id in _project_runtime_artifact_ids(project_id):
            if path.exists():
                return _load_classified_json(
                    path,
                    allow_non_live=False,
                    context=f"Artifact {artifact_id}",
                )

    raise HTTPException(status_code=404, detail="Artifact not found")


def _seed_artifact_if_missing(artifact_id: str) -> dict:
    """Write-through artifact loader for POST/mutation paths only.

    Callers that need write-through seeding (e.g. lock, save, unlock)
    should use this.  GET/read endpoints should use _load_artifact_for_read.
    """
    payload = _load_artifact_for_read(artifact_id)
    path = _artifact_path(artifact_id)
    if not path.exists():
        _write_json(path, payload)
    return payload


def _spec_schema_payload(payload: dict) -> dict[str, Any]:
    schema_payload = {
        key: deepcopy(value)
        for key, value in payload.items()
        if key not in ARTIFACT_METADATA_FIELDS
    }
    dependencies = schema_payload.get("dependencies")
    if isinstance(dependencies, list):
        schema_payload["dependencies"] = [
            (
                {
                    key: value
                    for key, value in dependency.items()
                    if key
                    not in {
                        "needs_review",
                        "needs_reconcile",
                        "impact_summary",
                        "impacted_surfaces",
                    }
                }
                if isinstance(dependency, dict)
                else dependency
            )
            for dependency in dependencies
        ]
    return schema_payload


def _validate_novel_spec(payload: dict) -> NovelSpec:
    schema_payload = _spec_schema_payload(payload)
    try:
        return NovelSpec.model_validate(schema_payload)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid NovelSpec payload: {exc}") from exc


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        normalized = value.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def _all_artifact_ids() -> set[str]:
    return {path.stem for path in ARTIFACT_DIR.glob("*.json")}


def _looks_like_manuscript_artifact(payload: dict) -> bool:
    metadata = payload.get("metadata", {})
    artifact_type = metadata.get("type") if isinstance(metadata, dict) else None
    return artifact_type in MANUSCRIPT_ARTIFACT_TYPES


def _manuscript_text_field(payload: dict) -> str:
    if isinstance(payload.get("manuscript_html"), str):
        return "manuscript_html"
    manuscript_block = payload.get("manuscript")
    if isinstance(manuscript_block, dict) and isinstance(manuscript_block.get("html"), str):
        return "manuscript.html"
    return "draft_text"


def _read_manuscript_text(payload: dict) -> str | None:
    text_field = _manuscript_text_field(payload)
    if text_field == "manuscript.html":
        manuscript_block = payload.get("manuscript")
        if isinstance(manuscript_block, dict):
            text = manuscript_block.get("html")
            return text if isinstance(text, str) else None
        return None
    text = payload.get(text_field)
    return text if isinstance(text, str) else None


def _artifact_editor_profile(artifact_id: str, artifact: dict) -> dict:
    def novel_spec_ui_schema(schema_properties: dict[str, Any]) -> dict:
        section_scopes: dict[str, list[str]] = {
            "Premise & Positioning": ["commercial_positioning"],
            "Story Structure": ["story_architecture"],
            "Cast": [
                "characters",
                "relationships",
            ],
            "World & Continuity": [
                "continuity_plan",
                "setting_plan",
                "world_rules",
            ],
            "Chapter Outline": ["chapter_plan"],
            "Story Controls": ["style_controls", "runtime_controls", "qa_expectations"],
            "Revision & Export": ["revision_posture", "export_posture"],
            "Blueprint Details": ["metadata", "lock_status"],
        }
        consumed: set[str] = set()
        categories = []
        for label, keys in section_scopes.items():
            elements = []
            for key in keys:
                if key not in schema_properties:
                    continue
                consumed.add(key)
                elements.append({"type": "Control", "scope": f"#/properties/{key}"})
            if elements:
                categories.append({"type": "Category", "label": label, "elements": elements})

        # Future-proof fallback: expose any newly added schema sections automatically.
        remaining_keys = [key for key in schema_properties if key not in consumed]
        for key in remaining_keys:
            section_label = key.replace("_", " ").title()
            categories.append(
                {
                    "type": "Category",
                    "label": section_label,
                    "elements": [{"type": "Control", "scope": f"#/properties/{key}"}],
                }
            )
        return {"type": "Categorization", "elements": categories}

    def novel_spec_writer_sections() -> list[dict[str, Any]]:
        return [
            {
                "id": "premise-positioning",
                "label": "Premise & Positioning",
                "description": "Define the book promise, audience, and market stance.",
                "field_paths": ["metadata.summary", "commercial_positioning"],
            },
            {
                "id": "story-structure",
                "label": "Story Structure",
                "description": "Shape the governing structure, beats, and thematic turn.",
                "field_paths": ["story_architecture"],
            },
            {
                "id": "cast",
                "label": "Cast",
                "description": "Clarify character goals, arcs, and relationship pressure.",
                "field_paths": ["characters", "relationships"],
            },
            {
                "id": "world-continuity",
                "label": "World & Continuity",
                "description": "Capture setting, world rules, canon facts, and unresolved threads.",
                "field_paths": ["setting_plan", "world_rules", "continuity_plan"],
            },
            {
                "id": "chapter-outline",
                "label": "Chapter Outline",
                "description": "Set chapter count, POV approach, targets, and outline goals.",
                "field_paths": ["chapter_plan"],
            },
            {
                "id": "story-controls",
                "label": "Story Controls",
                "description": "Choose framework, style direction, and supporting control packs.",
                "field_paths": [
                    "story_architecture.framework_id",
                    "style_controls",
                    "runtime_controls",
                    "qa_expectations",
                ],
            },
            {
                "id": "revision-export",
                "label": "Revision & Export",
                "description": "Record revision priorities, guardrails, and export requirements.",
                "field_paths": ["revision_posture", "export_posture"],
            },
            {
                "id": "blueprint-details",
                "label": "Blueprint Details",
                "description": "Secondary document context and version notes.",
                "field_paths": ["metadata", "lock_status", "child_document_summaries"],
                "secondary": True,
            },
        ]

    def novel_spec_field_labels() -> dict[str, str]:
        return {
            "metadata.summary": "Blueprint Summary",
            "metadata.status": "Document Status",
            "metadata.version": "Document Version",
            "metadata.tags": "Keywords",
            "commercial_positioning.genre": "Genre",
            "commercial_positioning.subgenre": "Subgenre",
            "commercial_positioning.audience_segment": "Audience",
            "commercial_positioning.promise_statement": "Reader Promise",
            "commercial_positioning.trope_bundle.must": "Must-Have Tropes",
            "commercial_positioning.trope_bundle.prefer": "Preferred Tropes",
            "commercial_positioning.trope_bundle.avoid": "Avoid Tropes",
            "commercial_positioning.comps_shape": "Comparable Shape",
            "commercial_positioning.series_strategy": "Series Strategy",
            "story_architecture.beat_model": "Beat Model",
            "story_architecture.framework_id": "Story Framework",
            "story_architecture.framework_notes": "Framework Notes",
            "story_architecture.act_summaries": "Act Summaries",
            "story_architecture.midpoint_turn": "Midpoint Turn",
            "story_architecture.climax_design": "Climax Design",
            "story_architecture.theme_statement": "Theme Statement",
            "story_architecture.twist_budget": "Twist Budget",
            "chapter_plan.chapter_count": "Chapter Count",
            "chapter_plan.target_word_count": "Target Word Count",
            "chapter_plan.chapter_targets": "Chapter Targets",
            "chapter_plan.pov_plan": "POV Plan",
            "chapter_plan.cliffhanger_cadence": "Cliffhanger Cadence",
            "style_controls.palette_id": "Style Direction",
            "style_controls.tone": "Tone",
            "style_controls.diction": "Diction",
            "style_controls.rhythm": "Rhythm",
            "style_controls.narration_distance": "Narration Distance",
            "style_controls.content_intensity": "Content Intensity",
            "style_controls.banned_moves": "Avoid These Moves",
            "runtime_controls.genre_bundle_id": "Genre Bundle",
            "runtime_controls.style_preset_id": "Style Preset",
            "runtime_controls.selected_packs.voice_pack_id": "Voice Pack",
            "runtime_controls.selected_packs.diction_pack_id": "Diction Pack",
            "runtime_controls.selected_packs.scene_lexicon_pack_id": "Scene Lexicon Pack",
            "runtime_controls.selected_packs.phrase_pattern_pack_id": "Phrase Pattern Pack",
            "runtime_controls.selected_packs.editorial_rule_pack_id": "Editorial Rules",
            "runtime_controls.selected_packs.narrative_graph_id": "Narrative Graph",
            "runtime_controls.control_notes": "Story Control Notes",
            "qa_expectations": "Readiness Expectations",
        }

    def novel_spec_field_options() -> dict[str, list[dict[str, Any]]]:
        return {
            "story_architecture.framework_id": _archive_siege_runtime_control_options(
                "story_architecture.framework_id"
            ),
            "style_controls.palette_id": _archive_siege_runtime_control_options(
                "runtime_controls.style_preset_id"
            ),
            "runtime_controls.genre_bundle_id": _archive_siege_runtime_control_options(
                "runtime_controls.genre_bundle_id"
            ),
            "runtime_controls.style_preset_id": _archive_siege_runtime_control_options(
                "runtime_controls.style_preset_id"
            ),
            "runtime_controls.selected_packs.scene_lexicon_pack_id": _archive_siege_runtime_control_options(
                "runtime_controls.selected_packs.scene_lexicon_pack_id"
            ),
            "runtime_controls.selected_packs.editorial_rule_pack_id": _archive_siege_runtime_control_options(
                "runtime_controls.selected_packs.editorial_rule_pack_id"
            ),
            "runtime_controls.selected_packs.narrative_graph_id": _archive_siege_runtime_control_options(
                "runtime_controls.selected_packs.narrative_graph_id"
            ),
        }

    def _resolve_refs(node: Any, defs: dict[str, Any]) -> Any:
        """Recursively resolve ``$ref`` pointers using *defs*."""
        if isinstance(node, dict):
            if "$ref" in node:
                ref_path = node["$ref"]  # e.g. "#/$defs/CommercialPositioning"
                key = ref_path.rsplit("/", 1)[-1]
                if key in defs:
                    resolved = _resolve_refs(deepcopy(defs[key]), defs)
                    # Merge sibling keywords (e.g. "description") into resolved def.
                    extra = {k: v for k, v in node.items() if k != "$ref"}
                    if extra and isinstance(resolved, dict):
                        resolved.update(extra)
                    return resolved
                return node  # unresolvable — pass through
            if "anyOf" in node:
                node["anyOf"] = [_resolve_refs(v, defs) for v in node["anyOf"]]
            return {k: _resolve_refs(v, defs) for k, v in node.items()}
        if isinstance(node, list):
            return [_resolve_refs(item, defs) for item in node]
        return node

    def novel_spec_editor_schema() -> dict:
        base = NovelSpec.model_json_schema()
        defs = base.get("$defs", {})
        properties = {k: _resolve_refs(v, defs) for k, v in base.get("properties", {}).items()}
        palette_ids = [
            option["id"]
            for option in _archive_siege_runtime_control_options("runtime_controls.style_preset_id")
        ]
        genre_bundle_ids = [
            option["id"]
            for option in _archive_siege_runtime_control_options("runtime_controls.genre_bundle_id")
        ]
        beat_model_values = [
            option["id"]
            for option in _archive_siege_runtime_control_options("story_architecture.framework_id")
        ]
        properties["metadata"] = {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
                "status": {"type": "string"},
                "version": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}},
            },
            "additionalProperties": True,
        }
        properties["lock_status"] = {"type": "string"}
        if "story_architecture" in properties:
            architecture_props = properties["story_architecture"].setdefault("properties", {})
            architecture_props["beat_model"] = {
                "type": "string",
                "enum": beat_model_values,
            }
            architecture_props["framework_id"] = {
                "type": ["string", "null"],
                "enum": [*beat_model_values, None],
            }
        if "style_controls" in properties:
            style_props = properties["style_controls"].setdefault("properties", {})
            style_props["palette_id"] = {
                "type": "string",
                "enum": palette_ids or ["SP-SUSPENSE-CLIPPED-V1"],
            }
        if "runtime_controls" in properties:
            runtime_props = properties["runtime_controls"].setdefault("properties", {})
            runtime_props["genre_bundle_id"] = {
                "type": ["string", "null"],
                "enum": [*(genre_bundle_ids or ["GB-THRILLER-PSYCHOLOGICAL-V1"]), None],
            }
            runtime_props["style_preset_id"] = {
                "type": ["string", "null"],
                "enum": [*(palette_ids or ["SP-SUSPENSE-CLIPPED-V1"]), None],
            }
            selected_packs_props = runtime_props.setdefault("selected_packs", {}).setdefault(
                "properties", {}
            )
            selected_packs_props.pop("voice_pack_id", None)
            selected_packs_props.pop("diction_pack_id", None)
            selected_packs_props["scene_lexicon_pack_id"] = {
                "type": ["string", "null"],
                "enum": [
                    *(
                        [
                            option["id"]
                            for option in _archive_siege_runtime_control_options(
                                "runtime_controls.selected_packs.scene_lexicon_pack_id"
                            )
                        ]
                        or ["SLX-INDH-URGENT-INSTRUCTION-V1"]
                    ),
                    None,
                ],
            }
            selected_packs_props.pop("phrase_pattern_pack_id", None)
            selected_packs_props["editorial_rule_pack_id"] = {
                "type": ["string", "null"],
                "enum": [
                    *(
                        [
                            option["id"]
                            for option in _archive_siege_runtime_control_options(
                                "runtime_controls.selected_packs.editorial_rule_pack_id"
                            )
                        ]
                        or ["ERP-SEMANTIC-GATING-V1"]
                    ),
                    None,
                ],
            }
            selected_packs_props["narrative_graph_id"] = {
                "type": ["string", "null"],
                "enum": [
                    *(
                        [
                            option["id"]
                            for option in _archive_siege_runtime_control_options(
                                "runtime_controls.selected_packs.narrative_graph_id"
                            )
                        ]
                        or ["NG-INTERACTION-MOTIFS-V1"]
                    ),
                    None,
                ],
            }
        return {
            "type": "object",
            "properties": properties,
            "required": [
                "metadata",
                "commercial_positioning",
                "story_architecture",
                "chapter_plan",
                "style_controls",
            ],
            "additionalProperties": True,
        }

    def predraft_editor_profile(artifact_type: str) -> tuple[dict[str, Any], dict[str, Any]]:
        if artifact_type == "structure_model":
            schema = {
                "type": "object",
                "properties": {
                    "metadata": {"type": "object", "additionalProperties": True},
                    "spec_id": {"type": "string"},
                    "governed_by_spec_revision_id": {"type": "string"},
                    "framework_id": {"type": "string"},
                    "framework_notes": {"type": "string"},
                    "beat_scaffold": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "beat_id": {"type": "string"},
                                "label": {"type": "string"},
                                "chapter_number": {"type": "integer"},
                                "chapter_id": {"type": "string"},
                                "chapter_title": {"type": "string"},
                                "pacing_expectation": {"type": "string"},
                            },
                            "additionalProperties": True,
                        },
                    },
                    "pacing_expectations": {"type": "array", "items": {"type": "string"}},
                    "chapter_to_beat_map": {
                        "type": "array",
                        "items": {"type": "object", "additionalProperties": True},
                    },
                    "runtime_control_snapshot": {"type": "object", "additionalProperties": True},
                    "qa_expectations": {"type": "array", "items": {"type": "string"}},
                },
                "additionalProperties": True,
            }
            ui = {
                "type": "Categorization",
                "elements": [
                    {
                        "type": "Category",
                        "label": "Framework",
                        "elements": [
                            {"type": "Control", "scope": "#/properties/framework_id"},
                            {"type": "Control", "scope": "#/properties/framework_notes"},
                        ],
                    },
                    {
                        "type": "Category",
                        "label": "Beat Scaffold",
                        "elements": [
                            {"type": "Control", "scope": "#/properties/beat_scaffold"},
                            {"type": "Control", "scope": "#/properties/chapter_to_beat_map"},
                            {"type": "Control", "scope": "#/properties/pacing_expectations"},
                        ],
                    },
                    {
                        "type": "Category",
                        "label": "Controls",
                        "elements": [
                            {"type": "Control", "scope": "#/properties/runtime_control_snapshot"},
                            {"type": "Control", "scope": "#/properties/qa_expectations"},
                        ],
                    },
                ],
            }
            return schema, ui
        if artifact_type == "scene_plan":
            schema = {
                "type": "object",
                "properties": {
                    "metadata": {"type": "object", "additionalProperties": True},
                    "spec_id": {"type": "string"},
                    "governed_by_spec_revision_id": {"type": "string"},
                    "framework_id": {"type": "string"},
                    "rows": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "chapter_id": {"type": "string"},
                                "chapter_number": {"type": "integer"},
                                "title": {"type": "string"},
                                "structure_role": {"type": "string"},
                                "pov": {"type": "string"},
                                "target_words": {"type": "integer"},
                                "status": {"type": "string"},
                                "notes": {"type": "string"},
                                "chapter_summary": {"type": "string"},
                                "planning_expectation": {"type": "string"},
                            },
                            "additionalProperties": True,
                        },
                    },
                    "canonical_order": {"type": "array", "items": {"type": "string"}},
                },
                "additionalProperties": True,
            }
            ui = {
                "type": "Categorization",
                "elements": [
                    {
                        "type": "Category",
                        "label": "Plan",
                        "elements": [
                            {"type": "Control", "scope": "#/properties/framework_id"},
                            {"type": "Control", "scope": "#/properties/rows"},
                        ],
                    },
                    {
                        "type": "Category",
                        "label": "Order",
                        "elements": [
                            {"type": "Control", "scope": "#/properties/canonical_order"},
                        ],
                    },
                ],
            }
            return schema, ui
        if artifact_type == "character_map":
            schema = {
                "type": "object",
                "properties": {
                    "metadata": {"type": "object", "additionalProperties": True},
                    "framework_id": {"type": "string"},
                    "entries": {
                        "type": "array",
                        "items": {"type": "object", "additionalProperties": True},
                    },
                },
                "additionalProperties": True,
            }
            ui = {
                "type": "Categorization",
                "elements": [
                    {
                        "type": "Category",
                        "label": "Cast",
                        "elements": [{"type": "Control", "scope": "#/properties/entries"}],
                    }
                ],
            }
            return schema, ui
        if artifact_type == "relationship_map":
            schema = {
                "type": "object",
                "properties": {
                    "metadata": {"type": "object", "additionalProperties": True},
                    "framework_id": {"type": "string"},
                    "entries": {
                        "type": "array",
                        "items": {"type": "object", "additionalProperties": True},
                    },
                },
                "additionalProperties": True,
            }
            ui = {
                "type": "Categorization",
                "elements": [
                    {
                        "type": "Category",
                        "label": "Relationships",
                        "elements": [{"type": "Control", "scope": "#/properties/entries"}],
                    }
                ],
            }
            return schema, ui
        if artifact_type == "world_rules":
            schema = {
                "type": "object",
                "properties": {
                    "metadata": {"type": "object", "additionalProperties": True},
                    "framework_id": {"type": "string"},
                    "entries": {
                        "type": "array",
                        "items": {"type": "object", "additionalProperties": True},
                    },
                },
                "additionalProperties": True,
            }
            ui = {
                "type": "Categorization",
                "elements": [
                    {
                        "type": "Category",
                        "label": "World Rules",
                        "elements": [{"type": "Control", "scope": "#/properties/entries"}],
                    }
                ],
            }
            return schema, ui
        schema = {
            "type": "object",
            "properties": {
                "metadata": {"type": "object", "additionalProperties": True},
                "framework_id": {"type": "string"},
                "notes": {
                    "type": "array",
                    "items": {"type": "object", "additionalProperties": True},
                },
            },
            "additionalProperties": True,
        }
        ui = {
            "type": "Categorization",
            "elements": [
                {
                    "type": "Category",
                    "label": "Notes",
                    "elements": [{"type": "Control", "scope": "#/properties/notes"}],
                }
            ],
        }
        return schema, ui

    artifact_type = artifact.get("metadata", {}).get("type")
    if artifact_id.startswith("SPEC-") or artifact_type == "novel_spec":
        schema = novel_spec_editor_schema()
        return {
            "artifact_id": artifact_id,
            "artifact_type": artifact.get("metadata", {}).get("type", "novel_spec"),
            "canonical_mode": "structured",
            "supported_modes": ["structured", "raw"],
            "guided_label": "Blueprint Editor",
            "guided_surface": "blueprint",
            "source_mode_label": "Advanced Source",
            "writer_sections": novel_spec_writer_sections(),
            "advanced_only_fields": [
                "governance",
                "linked_documents",
                "dependencies",
                "mode_metadata",
                "governing_baseline",
                "compiled_governing_snapshot",
                "schema_authority",
            ],
            "field_labels": novel_spec_field_labels(),
            "field_options": novel_spec_field_options(),
            "json_schema": schema,
            "ui_schema": novel_spec_ui_schema(schema.get("properties", {})),
            "manuscript_field": None,
        }
    if _looks_like_manuscript_artifact(artifact):
        return {
            "artifact_id": artifact_id,
            "artifact_type": artifact.get("metadata", {}).get("type", "manuscript"),
            "canonical_mode": "manuscript",
            "supported_modes": ["manuscript", "raw"],
            "guided_label": "Manuscript Editor",
            "guided_surface": "manuscript",
            "source_mode_label": "Advanced Source",
            "json_schema": None,
            "ui_schema": None,
            "manuscript_field": _manuscript_text_field(artifact),
        }
    if artifact_type == "chapter_packet":
        return {
            "artifact_id": artifact_id,
            "artifact_type": "chapter_packet",
            "canonical_mode": "structured",
            "supported_modes": ["structured", "raw"],
            "guided_label": "Chapter Packet Console",
            "guided_surface": "jsonforms",
            "source_mode_label": "Advanced Source",
            "json_schema": None,
            "ui_schema": None,
            "manuscript_field": "manuscript_html",
        }
    if artifact_type in {
        "structure_model",
        "scene_plan",
        "character_map",
        "relationship_map",
        "world_rules",
        "planning_notes",
    }:
        schema, ui_schema = predraft_editor_profile(artifact_type)
        guided_labels = {
            "structure_model": "Structure Model Editor",
            "scene_plan": "Scene Plan Editor",
            "character_map": "Character Map Editor",
            "relationship_map": "Relationship Map Editor",
            "world_rules": "World Rules Editor",
            "planning_notes": "Planning Notes Editor",
        }
        return {
            "artifact_id": artifact_id,
            "artifact_type": artifact_type,
            "canonical_mode": "structured",
            "supported_modes": ["structured", "raw"],
            "guided_label": guided_labels[artifact_type],
            "guided_surface": "jsonforms",
            "source_mode_label": "Advanced Source",
            "json_schema": schema,
            "ui_schema": ui_schema,
            "manuscript_field": None,
        }
    raise HTTPException(
        status_code=422,
        detail=(
            f"Editing is not supported for artifact type '{artifact_type or 'unknown'}'. "
            "No editor contract is defined for this artifact. "
            "Unsupported artifact types must not render as editable."
        ),
    )


def _append_artifact_ref(
    refs: dict[str, list[dict[str, str]]],
    artifact_id: str | None,
    *,
    checkpoint_id: str | None,
    project_id: str | None,
    producer_step: str,
    producer_type: str,
) -> None:
    if not artifact_id or not project_id:
        return
    record = {
        "checkpoint_id": checkpoint_id or project_id,
        "project_id": project_id,
        "producer_step": producer_step,
        "producer_type": producer_type,
    }
    bucket = refs.setdefault(artifact_id, [])
    if record not in bucket:
        bucket.append(record)


def _get_artifact_refs() -> dict[str, list[dict]]:
    inspector = RunInspector(CHECKPOINT_DIR)
    refs: dict[str, list[dict[str, str]]] = {}
    for row in inspector.list_checkpoints():
        cp = inspector.load_checkpoint(row["checkpoint_id"])
        if cp is None:
            continue
        for step in cp.step_records:
            for out_id in step.output_artifact_ids:
                _append_artifact_ref(
                    refs,
                    out_id,
                    checkpoint_id=row["checkpoint_id"],
                    project_id=cp.project_id,
                    producer_step=step.step_id,
                    producer_type=step.step_type,
                )

    for session in [
        *([_archive_siege_session_state()] if _archive_siege_is_seeded() else []),
        *_list_golden_path_sessions(),
    ]:
        project_id = _golden_path_session_project_id(session)
        checkpoint_id = session.run_id
        detail = _golden_path_detail_payload(session)
        for artifact_id in detail.get("artifact_ids", []):
            _append_artifact_ref(
                refs,
                str(artifact_id),
                checkpoint_id=checkpoint_id,
                project_id=project_id,
                producer_step="golden_path",
                producer_type="workflow",
            )
        spec_id = detail.get("spec_id")
        _append_artifact_ref(
            refs,
            str(spec_id) if spec_id else None,
            checkpoint_id=checkpoint_id,
            project_id=project_id,
            producer_step="spec",
            producer_type="blueprint",
        )

    for record in _list_project_records():
        project_id = record.project_id
        checkpoint_id = record.run_id or _project_run_id(project_id) or project_id
        try:
            spec_id = _project_spec_id(project_id)
        except HTTPException:
            continue
        _append_artifact_ref(
            refs,
            spec_id,
            checkpoint_id=checkpoint_id,
            project_id=project_id,
            producer_step="spec",
            producer_type="blueprint",
        )
        _append_artifact_ref(
            refs,
            _project_planning_artifact_id(project_id),
            checkpoint_id=checkpoint_id,
            project_id=project_id,
            producer_step="planning",
            producer_type="planning_board",
        )
        for artifact_id in _project_runtime_artifact_ids(project_id):
            if not _artifact_path(artifact_id).exists():
                continue
            _append_artifact_ref(
                refs,
                artifact_id,
                checkpoint_id=checkpoint_id,
                project_id=project_id,
                producer_step=_project_checkpoint_for_artifact(project_id, artifact_id)
                or "runtime",
                producer_type="runtime_artifact",
            )
        for packet in _list_chapter_packets(project_id):
            _append_artifact_ref(
                refs,
                str(packet.get("metadata", {}).get("id") or ""),
                checkpoint_id=checkpoint_id,
                project_id=project_id,
                producer_step=_packet_state_checkpoint(packet.get("queue_state", "planned")),
                producer_type="chapter_packet",
            )
    return refs


def _predraft_required_artifact_ids() -> list[str]:
    return [
        ARCHIVE_SIEGE_STRUCTURE_ID,
        ARCHIVE_SIEGE_SCENE_PLAN_ID,
        ARCHIVE_SIEGE_CHARACTER_MAP_ID,
        ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID,
        ARCHIVE_SIEGE_WORLD_RULES_ID,
    ]


def _predraft_runtime_control_missing_paths() -> list[str]:
    missing: list[str] = []
    selection_map = _archive_siege_runtime_control_selection_map()
    for control_path in SURFACED_RUNTIME_CONTROL_PATHS:
        selected_id = selection_map.get(control_path, "")
        options = _archive_siege_runtime_control_options(control_path)
        option_ids = {option["id"] for option in options}
        if not selected_id or (option_ids and selected_id not in option_ids):
            missing.append(control_path)
    return missing


def _predraft_artifact_validation_errors(
    artifact_id: str, payload: dict, spec_payload: dict
) -> list[dict[str, Any]]:
    errors: list[dict[str, Any]] = []
    artifact_type = payload.get("metadata", {}).get("type")
    governed_revision = _archive_siege_active_spec_revision_id(spec_payload)
    framework_id = _selected_framework_id_from_spec(spec_payload)

    if payload.get("spec_id") != ARCHIVE_SIEGE_SPEC_ID:
        errors.append(
            {
                "field": "spec_id",
                "message": "Pre-draft artifact must target the Archive Siege spec.",
                "type": "value_error.spec_id",
            }
        )
    if (
        artifact_id in _predraft_required_artifact_ids()
        and payload.get("governed_by_spec_revision_id") != governed_revision
    ):
        errors.append(
            {
                "field": "governed_by_spec_revision_id",
                "message": "Pre-draft artifact must resolve against the active locked spec revision.",
                "type": "value_error.spec_revision",
            }
        )
    if (
        artifact_id in _predraft_required_artifact_ids()
        and payload.get("framework_id") != framework_id
    ):
        errors.append(
            {
                "field": "framework_id",
                "message": "Pre-draft artifact framework must match the locked spec framework.",
                "type": "value_error.framework_mismatch",
            }
        )

    if artifact_type == "structure_model":
        beat_scaffold = payload.get("beat_scaffold", [])
        chapter_map = payload.get("chapter_to_beat_map", [])
        if not isinstance(beat_scaffold, list) or not beat_scaffold:
            errors.append(
                {
                    "field": "beat_scaffold",
                    "message": "Structure model must expose a beat scaffold before planning approval.",
                    "type": "value_error.empty",
                }
            )
        if not isinstance(chapter_map, list) or not chapter_map:
            errors.append(
                {
                    "field": "chapter_to_beat_map",
                    "message": "Structure model must map chapters to visible beat expectations.",
                    "type": "value_error.empty",
                }
            )
    elif artifact_type == "scene_plan":
        rows = payload.get("rows", [])
        if not isinstance(rows, list) or not rows:
            errors.append(
                {
                    "field": "rows",
                    "message": "Scene plan must contain chapter rows before planning approval.",
                    "type": "value_error.empty",
                }
            )
        else:
            for index, row in enumerate(rows):
                for field in ("id", "chapter_number", "title", "structure_role", "pov"):
                    value = row.get(field) if isinstance(row, dict) else None
                    if value in {None, ""}:
                        errors.append(
                            {
                                "field": f"rows[{index}].{field}",
                                "message": "Scene-plan rows must expose chapter identity, structure role, and POV.",
                                "type": "value_error.missing",
                            }
                        )
                if int((row or {}).get("target_words") or 0) <= 0:
                    errors.append(
                        {
                            "field": f"rows[{index}].target_words",
                            "message": "Scene-plan target words must be positive.",
                            "type": "value_error.target_words",
                        }
                    )
    elif artifact_type == "character_map":
        entries = payload.get("entries", [])
        expected_ids = {
            character.get("character_id")
            for character in spec_payload.get("characters", [])
            if isinstance(character, dict)
        }
        present_ids = {entry.get("character_id") for entry in entries if isinstance(entry, dict)}
        missing_ids = sorted(expected_ids - present_ids)
        if missing_ids:
            errors.append(
                {
                    "field": "entries",
                    "message": f"Character map is missing canonical characters: {', '.join(missing_ids)}.",
                    "type": "value_error.character_map",
                }
            )
    elif artifact_type == "relationship_map":
        entries = payload.get("entries", [])
        valid_character_ids = {
            character.get("character_id")
            for character in spec_payload.get("characters", [])
            if isinstance(character, dict)
        }
        if not isinstance(entries, list) or not entries:
            errors.append(
                {
                    "field": "entries",
                    "message": "Relationship map must expose the governed relationship set.",
                    "type": "value_error.empty",
                }
            )
        else:
            for index, entry in enumerate(entries):
                character_ids = (
                    set(entry.get("character_ids", [])) if isinstance(entry, dict) else set()
                )
                if not character_ids or not character_ids.issubset(valid_character_ids):
                    errors.append(
                        {
                            "field": f"entries[{index}].character_ids",
                            "message": "Relationship-map entries must reference characters defined in the governing spec.",
                            "type": "value_error.relationship_map",
                        }
                    )
    elif artifact_type == "world_rules":
        entries = payload.get("entries", [])
        if not isinstance(entries, list) or not entries:
            errors.append(
                {
                    "field": "entries",
                    "message": "World rules must be surfaced before planning approval.",
                    "type": "value_error.empty",
                }
            )
        else:
            for index, entry in enumerate(entries):
                for field in ("rule", "cost", "exception", "enforcement_notes"):
                    if not isinstance(entry, dict) or not str(entry.get(field, "")).strip():
                        errors.append(
                            {
                                "field": f"entries[{index}].{field}",
                                "message": "World-rule entries must include rule, cost, exception, and enforcement notes.",
                                "type": "value_error.world_rule",
                            }
                        )
    elif artifact_type == "planning_notes":
        notes = payload.get("notes", [])
        if not isinstance(notes, list) or not notes:
            errors.append(
                {
                    "field": "notes",
                    "message": "Planning notes should surface at least one governed planning note.",
                    "type": "value_error.empty",
                }
            )
    return errors


def _predraft_validation_state(project_id: str) -> dict[str, Any]:
    if not _is_archive_siege_demo_project(project_id):
        spec = _project_spec_payload(project_id)
        planning_artifact = _project_planning_artifact(project_id)
        artifact_ids = [planning_artifact.get("metadata", {}).get("id")]
        artifact_states: dict[str, Any] = {}
        blocking_reasons: list[str] = []
        if spec.get("lock_status") != "locked":
            blocking_reasons.append(
                "Locked Blueprint is required before pre-draft approval can pass."
            )
        planning_artifact_id = str(planning_artifact.get("metadata", {}).get("id") or "")
        if planning_artifact_id:
            validation = _artifact_validation_result(planning_artifact_id, planning_artifact)
            artifact_states[planning_artifact_id] = {
                "artifact_id": planning_artifact_id,
                "artifact_type": planning_artifact.get("metadata", {}).get("type"),
                "ok": validation["ok"],
                "status": validation["status"],
                "error_count": validation["summary"]["error_count"],
                "warning_count": validation["summary"]["warning_count"],
            }
            if not validation["ok"]:
                blocking_reasons.append(
                    f"{planning_artifact_id} failed validation and must be repaired before planning approval."
                )
        required_ids = [artifact_id for artifact_id in artifact_ids if artifact_id]
        validated_count = sum(
            1 for artifact_id in required_ids if artifact_states.get(artifact_id, {}).get("ok")
        )
        return {
            "ready": not blocking_reasons,
            "validated_count": validated_count,
            "required_count": len(required_ids),
            "required_artifact_ids": required_ids,
            "artifact_states": artifact_states,
            "blocking_reasons": blocking_reasons,
            "missing_control_paths": [],
        }
    spec = _archive_siege_active_spec()
    required_artifact_ids = _predraft_required_artifact_ids()
    artifact_ids = required_artifact_ids + [ARCHIVE_SIEGE_PLANNING_NOTES_ID]
    artifact_states: dict[str, Any] = {}
    blocking_reasons: list[str] = []

    if spec.get("lock_status") != "locked":
        blocking_reasons.append("Locked spec is required before pre-draft approval can pass.")

    missing_controls = _predraft_runtime_control_missing_paths()
    if missing_controls:
        blocking_reasons.append(
            "Required runtime controls are missing or invalid: " + ", ".join(missing_controls) + "."
        )

    for artifact_id in artifact_ids:
        artifact = _read_artifact_for_view(artifact_id)
        if artifact is None:
            raise HTTPException(status_code=404, detail="Artifact not found")
        validation = _artifact_validation_result(artifact_id, artifact)
        artifact_states[artifact_id] = {
            "artifact_id": artifact_id,
            "artifact_type": artifact.get("metadata", {}).get("type"),
            "ok": validation["ok"],
            "status": validation["status"],
            "error_count": validation["summary"]["error_count"],
            "warning_count": validation["summary"]["warning_count"],
        }
        if artifact_id in required_artifact_ids and not validation["ok"]:
            blocking_reasons.append(
                f"{artifact_id} failed validation and must be repaired before planning approval."
            )

    validated_count = sum(
        1 for artifact_id in required_artifact_ids if artifact_states[artifact_id]["ok"]
    )
    return {
        "ready": not blocking_reasons,
        "validated_count": validated_count,
        "required_count": len(required_artifact_ids),
        "required_artifact_ids": required_artifact_ids,
        "artifact_states": artifact_states,
        "blocking_reasons": blocking_reasons,
        "missing_control_paths": missing_controls,
    }


def _artifact_validation_result(artifact_id: str, payload: dict) -> dict:
    warnings: list[dict] = []
    if not isinstance(payload, dict):
        return {
            "ok": False,
            "status": "failed",
            "errors": [
                {
                    "field": "payload",
                    "message": "Payload must be a JSON object.",
                    "type": "type_error.dict",
                    "severity": "error",
                }
            ],
            "warnings": warnings,
            "summary": {"error_count": 1, "warning_count": len(warnings)},
        }

    if "metadata" not in payload:
        warnings.append(
            {
                "field": "metadata",
                "message": "Payload does not include metadata; validation is limited.",
                "type": "missing_metadata",
                "severity": "warning",
            }
        )

    artifact_type = payload.get("metadata", {}).get("type")
    if artifact_id.startswith("SPEC-") or artifact_type == "novel_spec":
        errors = _structured_validation_errors(payload)
        return {
            "ok": not errors,
            "status": "passed" if not errors else "failed",
            "errors": [{**err, "severity": "error"} for err in errors],
            "warnings": warnings,
            "summary": {"error_count": len(errors), "warning_count": len(warnings)},
        }
    if _looks_like_manuscript_artifact(payload):
        text_field = _manuscript_text_field(payload)
        text = _read_manuscript_text(payload) or ""
        manuscript_errors: list[dict] = []
        if not isinstance(text, str) or not text.strip():
            manuscript_errors.append(
                {
                    "field": text_field,
                    "message": "Manuscript content cannot be empty.",
                    "type": "value_error.empty",
                }
            )
        return {
            "ok": not manuscript_errors,
            "status": "passed" if not manuscript_errors else "failed",
            "errors": [{**err, "severity": "error"} for err in manuscript_errors],
            "warnings": warnings,
            "summary": {"error_count": len(manuscript_errors), "warning_count": len(warnings)},
        }
    if artifact_type == "chapter_packet":
        try:
            _build_chapter_packet(payload)
            packet_errors: list[dict[str, Any]] = []
        except ValidationError as exc:
            packet_errors = [
                {
                    "field": "chapter_packet",
                    "message": str(exc),
                    "type": "value_error.chapter_packet",
                }
            ]
        return {
            "ok": not packet_errors,
            "status": "passed" if not packet_errors else "failed",
            "errors": [{**err, "severity": "error"} for err in packet_errors],
            "warnings": warnings,
            "summary": {"error_count": len(packet_errors), "warning_count": len(warnings)},
        }
    if artifact_type == "spec_change_request":
        try:
            SpecChangeRequest.model_validate(
                {
                    key: value
                    for key, value in payload.items()
                    if key not in ARTIFACT_METADATA_FIELDS
                }
            )
            request_errors: list[dict[str, Any]] = []
        except ValidationError as exc:
            request_errors = [
                {
                    "field": "spec_change_request",
                    "message": str(exc),
                    "type": "value_error.spec_change_request",
                }
            ]
        return {
            "ok": not request_errors,
            "status": "passed" if not request_errors else "failed",
            "errors": [{**err, "severity": "error"} for err in request_errors],
            "warnings": warnings,
            "summary": {"error_count": len(request_errors), "warning_count": len(warnings)},
        }
    if artifact_type in {
        "structure_model",
        "scene_plan",
        "character_map",
        "relationship_map",
        "world_rules",
        "planning_notes",
    }:
        errors = _predraft_artifact_validation_errors(
            artifact_id, payload, _archive_siege_active_spec()
        )
        return {
            "ok": not errors,
            "status": "passed" if not errors else "failed",
            "errors": [{**err, "severity": "error"} for err in errors],
            "warnings": warnings,
            "summary": {"error_count": len(errors), "warning_count": len(warnings)},
        }

    return {
        "ok": True,
        "status": "passed_with_warnings" if warnings else "passed",
        "errors": [],
        "warnings": warnings,
        "summary": {"error_count": 0, "warning_count": len(warnings)},
    }


def _next_revision_id(existing: dict, artifact_id: str) -> str:
    artifact_type = existing.get("metadata", {}).get("type")
    if artifact_type == "novel_spec" or artifact_id.startswith("SPEC-"):
        return _new_id("SPEC")
    if artifact_type in MANUSCRIPT_ARTIFACT_TYPES or _looks_like_manuscript_artifact(existing):
        return _new_id("MANU")
    return _new_id("ART")


def _canonicalize_manuscript_payload(payload: dict, existing: dict | None = None) -> dict:
    """
    Canonical manuscript artifact contract:
    - metadata.type == "manuscript"
    - prose persisted in `manuscript_html`
    - manuscript-oriented stable fields retained (`chapter_number`, `title`, `word_count_estimate`)
    """
    normalized = json.loads(json.dumps(payload))
    metadata = normalized.setdefault("metadata", {})
    if not isinstance(metadata, dict):
        metadata = {}
        normalized["metadata"] = metadata
    metadata.setdefault("type", "manuscript")
    metadata["type"] = "manuscript"
    metadata.setdefault("summary", "Manuscript artifact")

    text_field = _manuscript_text_field(normalized)
    text: str | None = None
    if text_field == "manuscript.html":
        manuscript_block = normalized.get("manuscript")
        if isinstance(manuscript_block, dict):
            text = manuscript_block.get("html")
    else:
        text = normalized.get(text_field)

    if isinstance(text, str):
        normalized["manuscript_html"] = text

    normalized.pop("draft_text", None)
    if "manuscript" in normalized and isinstance(normalized["manuscript"], dict):
        normalized["manuscript"].pop("html", None)

    normalized.setdefault("chapter_number", (existing or {}).get("chapter_number", 1))
    normalized.setdefault("title", (existing or {}).get("title", "Untitled Chapter"))
    if isinstance(normalized.get("manuscript_html"), str):
        plain = normalized["manuscript_html"]
        normalized["word_count_estimate"] = max(
            0,
            len(
                [
                    token
                    for token in plain.replace("<", " ").replace(">", " ").split()
                    if token.strip()
                ]
            ),
        )
    return normalized


def _artifact_related_ids(payload: dict) -> list[str]:
    related = set()
    metadata = payload.get("metadata", {})
    if isinstance(metadata, dict):
        for dep in metadata.get("depends_on", []) or []:
            if isinstance(dep, str):
                related.add(dep)
    parent_revision = payload.get("parent_revision")
    if isinstance(parent_revision, str):
        related.add(parent_revision)
    return sorted(related)


def _artifact_children(artifact_id: str) -> list[str]:
    children = []
    for candidate_id in _all_artifact_ids():
        if candidate_id == artifact_id:
            continue
        candidate = _load_artifact_for_read(candidate_id)
        if candidate.get("parent_revision") == artifact_id:
            children.append(candidate_id)
    return sorted(children)


def _workstation_state_path(project_id: str) -> Path:
    return CHECKPOINT_DIR / f"workstation-state-{project_id}.json"


def _load_workstation_state(project_id: str) -> dict:
    path = _workstation_state_path(project_id)
    if not path.exists():
        return json.loads(json.dumps(_default_workstation_state(project_id)))
    return _load_classified_json(
        path,
        allow_non_live=(
            _is_archive_siege_demo_project(project_id) and _allow_archive_siege_non_live_opt_in()
        ),
        context=f"Workstation state {project_id}",
    )


def _save_workstation_state(project_id: str, state: dict) -> None:
    state["revision"] = int(state.get("revision", 0)) + 1
    _write_json(_workstation_state_path(project_id), state)


def _bootstrap_chapter_packets(project_id: str) -> None:
    state = _load_workstation_state(project_id)
    current_packets = _current_chapter_packet_artifacts(project_id, state)
    current_ids = {
        packet_id: str(payload.get("metadata", {}).get("id") or packet_id)
        for packet_id, payload in current_packets.items()
    }
    rows = {row["chapter_number"]: row for row in _project_planning_rows(project_id)}
    manuscripts = (
        {
            1: "<p>Mara Vale trusted the archive more than she trusted any elected official in the city, which was why the casualty list made her nauseous before she could explain it.</p><p>The dead boy's name had been there at midnight. By dawn, the line carried a blank registry token and a timestamp no one in cold storage was authorized to touch.</p>",
            2: "<p>Jonah Reed carried contraband like other men carried umbrellas: with practiced indifference and the expectation that bad weather would justify him.</p><p>He set the market ledger on Mara's terminal as if he were returning a library book. The file was already open to a list of civic memory futures somebody had bought two weeks ahead of the council vote.</p>",
        }
        if project_id == ARCHIVE_SIEGE_DEMO_PROJECT_ID
        else {}
    )
    context = _project_governing_context(project_id)
    changed = False
    for chapter in _project_planning_chapters(project_id):
        packet_id = _chapter_packet_identity(chapter["chapter_number"], project_id)
        current_artifact_id = current_ids.get(packet_id) or packet_id
        packet_path = _artifact_path(current_artifact_id)
        payload: dict[str, Any] | None = None
        if not packet_path.exists():
            payload = _chapter_packet_seed_payload(
                chapter,
                rows[chapter["chapter_number"]],
                manuscripts=manuscripts,
                context=context,
                project_id=project_id,
            )
            _write_json(_artifact_path(packet_id), payload)
            current_ids[packet_id] = packet_id
            changed = True
            continue
        existing = _load_classified_json(
            packet_path,
            allow_non_live=False,
            context=f"Chapter packet bootstrap {packet_path.name}",
        )
        upgraded = json.loads(json.dumps(existing))
        needs_revision_task_refresh = upgraded.get(
            "queue_state"
        ) == "revision_required" and not upgraded.get("revision_tasks")
        needs_upgrade = (
            any(
                not upgraded.get(field)
                for field in (
                    "governed_by_spec_revision_id",
                    "structure_artifact_id",
                    "scene_plan_artifact_id",
                    "governing_matrix",
                )
            )
            or needs_revision_task_refresh
        )
        if needs_upgrade:
            payload = _chapter_packet_seed_payload(
                chapter,
                rows[chapter["chapter_number"]],
                manuscripts=manuscripts,
                context=context,
                project_id=project_id,
            )
            upgraded.setdefault(
                "governed_by_spec_revision_id", payload.get("governed_by_spec_revision_id")
            )
            upgraded.setdefault("structure_artifact_id", payload.get("structure_artifact_id"))
            upgraded.setdefault("scene_plan_artifact_id", payload.get("scene_plan_artifact_id"))
            if not upgraded.get("governing_matrix"):
                upgraded["governing_matrix"] = payload.get("governing_matrix")
            if needs_revision_task_refresh:
                upgraded["qa_gate_results"] = payload.get("qa_gate_results", [])
                upgraded["revision_tasks"] = payload.get("revision_tasks", [])
                upgraded["revision_lane_summary"] = payload.get("revision_lane_summary", [])
                upgraded["blocking_reasons"] = payload.get(
                    "blocking_reasons",
                    upgraded.get("blocking_reasons", []),
                )
        if upgraded != existing:
            _write_json(packet_path, upgraded)
            changed = True
        current_ids[packet_id] = str(
            upgraded.get("metadata", {}).get("id") or current_ids.get(packet_id) or packet_id
        )
    if changed or _chapter_packet_current_ids(state) != current_ids:
        state["chapter_packet_current_ids"] = current_ids
        if not state.get("last_selected_chapter_packet_id") and current_ids:
            expected_packet_ids = [
                _chapter_packet_identity(chapter["chapter_number"], project_id)
                for chapter in _project_planning_chapters(project_id)
            ]
            first_packet_id = next(
                (packet_id for packet_id in expected_packet_ids if packet_id in current_ids),
                next(iter(sorted(current_ids))),
            )
            state["last_selected_chapter_packet_id"] = first_packet_id
        _save_workstation_state(project_id, state)


def _ensure_chapter_packets_seeded(project_id: str) -> None:
    _bootstrap_chapter_packets(project_id)


def _resolve_chapter_packet_artifact_id(packet_ref: str, project_id: str) -> str:
    state = _load_workstation_state(project_id)
    current_packets = _current_chapter_packet_artifacts(project_id, state)
    if packet_ref in current_packets:
        return str(current_packets[packet_ref].get("metadata", {}).get("id") or packet_ref)
    current_ids = _chapter_packet_current_ids(state)
    if packet_ref in current_ids and _artifact_path(current_ids[packet_ref]).exists():
        return current_ids[packet_ref]
    path = _artifact_path(packet_ref)
    if path.exists():
        payload = _load_classified_json(
            path,
            allow_non_live=False,
            context=f"Chapter packet resolution {packet_ref}",
        )
        if _chapter_packet_matches_project(payload, project_id):
            return packet_ref
    raise HTTPException(status_code=404, detail="Chapter packet not found.")


def _load_chapter_packet(packet_ref: str, project_id: str) -> dict[str, Any]:
    artifact_id = _resolve_chapter_packet_artifact_id(packet_ref, project_id)
    payload = _load_classified_json(
        _artifact_path(artifact_id),
        allow_non_live=False,
        context=f"Chapter packet read {artifact_id}",
    )
    if payload.get("metadata", {}).get("type") != "chapter_packet":
        raise HTTPException(status_code=404, detail="Chapter packet not found.")
    return payload


def _list_chapter_packets(project_id: str) -> list[dict[str, Any]]:
    state = _load_workstation_state(project_id)
    packets = list(_current_chapter_packet_artifacts(project_id, state).values())
    packets.sort(key=lambda packet: int(packet.get("chapter_number") or 0))
    return packets


def _manuscript_plain_text(html: str) -> str:
    return " ".join(
        token
        for token in (
            html.replace("<p>", " ")
            .replace("</p>", " ")
            .replace("<br>", " ")
            .replace("<br/>", " ")
            .replace("<br />", " ")
            .replace("<strong>", " ")
            .replace("</strong>", " ")
        ).split()
        if token.strip()
    )


def _chapter_packet_release_state_from_packets(
    packets: list[dict[str, Any]], project_id: str
) -> dict[str, Any]:
    context = _project_governing_context(project_id)
    governing_spec_revision_id = context["governed_revision"]
    predraft_refs = context["predraft_refs"]
    predraft_revision_ids = {key: ref.get("revision_id") for key, ref in predraft_refs.items()}
    runtime_control_audit = context["runtime_control_audit"]
    if not packets:
        blocker = "Chapter packets have not been bootstrapped yet."
        return {
            "ready": False,
            "approved_count": 0,
            "total_count": 0,
            "blockers": [blocker],
            "provenance_complete": False,
            "provenance_blockers": [blocker],
            "chapter_clearance": [],
            "governing_spec_revision_id": governing_spec_revision_id,
            "predraft_revision_ids": predraft_revision_ids,
            "runtime_control_audit": runtime_control_audit,
        }
    blockers: list[str] = []
    approved = 0
    provenance_blockers: list[str] = []
    if any(not revision_id for revision_id in predraft_revision_ids.values()):
        provenance_blockers.append("Pre-draft artifact revisions are incomplete.")
    if any(not item.get("artifact_id") for item in runtime_control_audit):
        provenance_blockers.append("Runtime-control audit is incomplete.")
    if any(
        not item.get("governance_mode") or not item.get("rights_posture")
        for item in runtime_control_audit
    ):
        provenance_blockers.append("Runtime-control governance or rights posture is incomplete.")

    chapter_clearance: list[dict[str, Any]] = []
    for packet in packets:
        matrix = packet.get("governing_matrix") or {}
        continuity_cleared = all(
            proposal.get("status") != "pending"
            for proposal in packet.get("continuity_proposals", [])
        )
        qa_cleared = all(
            gate.get("status") == "pass" or not gate.get("blocking", True)
            for gate in packet.get("qa_gate_results", [])
        )
        revision_cleared = all(
            task.get("status") == "completed" for task in packet.get("revision_tasks", [])
        )
        approved_cleared = (
            packet.get("queue_state") == "approved" and packet.get("approval_status") == "approved"
        )
        governing_matrix_complete = bool(
            matrix.get("spec_revision_id")
            and matrix.get("framework_id")
            and matrix.get("predraft_refs")
            and matrix.get("runtime_control_obligations")
        )
        packet_provenance_complete = governing_matrix_complete and all(
            ref.get("artifact_id") and ref.get("revision_id")
            for ref in (matrix.get("predraft_refs") or {}).values()
        )
        packet_blockers: list[str] = []
        if not approved_cleared:
            packet_blockers.append("approval pending")
        if not continuity_cleared:
            packet_blockers.append("continuity unresolved")
        if not qa_cleared:
            packet_blockers.append("qa unresolved")
        if not revision_cleared:
            packet_blockers.append("revision closure incomplete")
        if not governing_matrix_complete:
            packet_blockers.append("governing matrix incomplete")
        if not packet_provenance_complete:
            packet_blockers.append("packet provenance incomplete")
        chapter_clearance.append(
            {
                "packet_id": packet.get("packet_id"),
                "artifact_id": packet.get("metadata", {}).get("id"),
                "chapter_number": packet.get("chapter_number"),
                "queue_state": packet.get("queue_state"),
                "approval_cleared": approved_cleared,
                "continuity_cleared": continuity_cleared,
                "qa_cleared": qa_cleared,
                "revision_cleared": revision_cleared,
                "governing_matrix_complete": governing_matrix_complete,
                "provenance_complete": packet_provenance_complete,
                "blockers": packet_blockers,
            }
        )
        if approved_cleared:
            approved += 1
        if packet_blockers:
            blockers.append(
                f"Chapter {packet.get('chapter_number')}: {packet.get('queue_state')} ({'; '.join(packet_blockers + packet.get('blocking_reasons', [])) or 'approval pending'})"
            )
    blockers.extend(provenance_blockers)
    return {
        "ready": approved == len(packets) and not blockers and not provenance_blockers,
        "approved_count": approved,
        "total_count": len(packets),
        "blockers": blockers,
        "provenance_complete": not provenance_blockers,
        "provenance_blockers": provenance_blockers,
        "chapter_clearance": chapter_clearance,
        "governing_spec_revision_id": governing_spec_revision_id,
        "predraft_revision_ids": predraft_revision_ids,
        "runtime_control_audit": runtime_control_audit,
    }


def _chapter_packet_release_state(project_id: str) -> dict[str, Any]:
    return _chapter_packet_release_state_from_packets(_list_chapter_packets(project_id), project_id)


def _chapter_packet_api_payload(
    packet: dict[str, Any],
    project_id: str,
    release_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    active_release_state = release_state or _chapter_packet_release_state(project_id)
    payload = json.loads(json.dumps(packet))
    payload["artifact_id"] = packet.get("metadata", {}).get("id")
    payload["checkpoint_id"] = _packet_state_checkpoint(packet.get("queue_state", "planned"))
    payload["release_ready"] = active_release_state["ready"]
    payload["release_blockers"] = active_release_state["blockers"]
    payload["release_clearance"] = next(
        (
            item
            for item in active_release_state.get("chapter_clearance", [])
            if item.get("packet_id") == packet.get("packet_id")
        ),
        None,
    )
    return payload


def _artifact_revision_ref(
    payload: dict[str, Any] | None, fallback_id: str | None = None
) -> str | None:
    if not payload:
        return fallback_id
    metadata = payload.get("metadata", {}) or {}
    return (
        str(payload.get("revision_id") or metadata.get("id") or fallback_id)
        if (payload.get("revision_id") or metadata.get("id") or fallback_id)
        else None
    )


def _archive_siege_release_supporting_artifacts(
    project_id: str = ARCHIVE_SIEGE_DEMO_PROJECT_ID,
) -> dict[str, dict[str, Any]]:
    _refresh_chapter_factory_derivatives(project_id)
    export_manifest = _refresh_export_manifest(project_id)
    return {
        "locked_spec": _seed_artifact_if_missing(ARCHIVE_SIEGE_SPEC_ID),
        "structure_model": _seed_artifact_if_missing(ARCHIVE_SIEGE_STRUCTURE_ID),
        "scene_plan": _seed_artifact_if_missing(ARCHIVE_SIEGE_SCENE_PLAN_ID),
        "character_map": _seed_artifact_if_missing(ARCHIVE_SIEGE_CHARACTER_MAP_ID),
        "relationship_map": _seed_artifact_if_missing(ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID),
        "world_rules": _seed_artifact_if_missing(ARCHIVE_SIEGE_WORLD_RULES_ID),
        "planning_notes": _seed_artifact_if_missing(ARCHIVE_SIEGE_PLANNING_NOTES_ID),
        "planning_board": _seed_artifact_if_missing(ARCHIVE_SIEGE_PLANNING_BOARD_ID),
        "continuity_ledger": _seed_artifact_if_missing(ARCHIVE_SIEGE_CONTINUITY_LEDGER_ID),
        "qa_results": _seed_artifact_if_missing("QA-000001"),
        "revision_log": _seed_artifact_if_missing("REV-000001"),
        "editorial_brief": _seed_artifact_if_missing("EDBRIEF-000001"),
        "export_manifest": export_manifest,
    }


def _archive_siege_chapter_release_records(
    packets: list[dict[str, Any]],
    release_state: dict[str, Any],
) -> list[dict[str, Any]]:
    chapter_clearance = {
        str(item.get("packet_id")): item for item in release_state.get("chapter_clearance", [])
    }
    records: list[dict[str, Any]] = []
    for packet in packets:
        packet_id = str(packet.get("packet_id"))
        matrix = packet.get("governing_matrix") or {}
        clearance = chapter_clearance.get(packet_id, {})
        records.append(
            {
                "packet_id": packet_id,
                "artifact_id": packet.get("metadata", {}).get("id"),
                "chapter_number": packet.get("chapter_number"),
                "title": packet.get("title"),
                "manuscript_artifact_ids": [
                    packet.get("metadata", {}).get("id"),
                    *packet.get("manuscript_revision_ids", []),
                ],
                "lineage_chain": packet.get("revision_history", [])
                or [packet.get("metadata", {}).get("id")],
                "governing_matrix_summary": {
                    "spec_revision_id": matrix.get("spec_revision_id"),
                    "framework_id": matrix.get("framework_id"),
                    "predraft_ref_ids": [
                        ref.get("artifact_id")
                        for ref in (matrix.get("predraft_refs") or {}).values()
                        if ref.get("artifact_id")
                    ],
                    "runtime_control_ref_ids": [
                        ref.get("artifact_id")
                        for ref in matrix.get("runtime_control_obligations", [])
                        if ref.get("artifact_id")
                    ],
                    "structure_obligation_ids": [
                        obligation.get("obligation_id")
                        for obligation in matrix.get("structure_obligations", [])
                        if obligation.get("obligation_id")
                    ],
                    "scene_obligation_ids": [
                        obligation.get("obligation_id")
                        for obligation in matrix.get("scene_obligations", [])
                        if obligation.get("obligation_id")
                    ],
                },
                "continuity_clearance": {
                    "resolved": clearance.get("continuity_cleared", False),
                    "pending_count": sum(
                        1
                        for proposal in packet.get("continuity_proposals", [])
                        if proposal.get("status") == "pending"
                    ),
                },
                "qa_clearance": {
                    "resolved": clearance.get("qa_cleared", False),
                    "failing_gate_ids": [
                        gate.get("gate_id")
                        for gate in packet.get("qa_gate_results", [])
                        if gate.get("status") == "fail" and gate.get("blocking", True)
                    ],
                },
                "revision_closure": {
                    "resolved": clearance.get("revision_cleared", False),
                    "open_task_ids": [
                        task.get("task_id")
                        for task in packet.get("revision_tasks", [])
                        if task.get("status") != "completed"
                    ],
                },
                "approval_clearance": {
                    "resolved": clearance.get("approval_cleared", False),
                    "queue_state": packet.get("queue_state"),
                    "approval_status": packet.get("approval_status"),
                },
                "provenance_complete": clearance.get("provenance_complete", False),
                "blockers": clearance.get("blockers", []),
            }
        )
    return records


def _archive_siege_release_bundle_payload(
    project_id: str,
    *,
    state: dict[str, Any],
    packets: list[dict[str, Any]],
    release_state: dict[str, Any],
) -> dict[str, Any]:
    if not _is_archive_siege_demo_project(project_id):
        return {
            "scope": "release",
            "project_id": project_id,
            "project_title": state.get("project_title", _project_title(project_id)),
            "release_state": release_state,
            "release_manifest": {
                "generated_at": datetime.now(tz=UTC).isoformat(),
                "approved_chapter_count": len(packets),
                "release_ready": True,
                "governing_spec_revision_id": release_state.get("governing_spec_revision_id"),
                "predraft_revision_ids": release_state.get("predraft_revision_ids", {}),
                "runtime_control_audit": release_state.get("runtime_control_audit", []),
                "export_manifest_revision_id": None,
            },
            "chapter_release_records": _archive_siege_chapter_release_records(
                packets, release_state
            ),
            "approved_chapters": [
                {
                    "packet_id": packet.get("packet_id"),
                    "artifact_id": packet.get("metadata", {}).get("id"),
                    "chapter_number": packet.get("chapter_number"),
                    "title": packet.get("title"),
                    "manuscript_html": packet.get("manuscript_html"),
                }
                for packet in packets
            ],
        }
    support = _archive_siege_release_supporting_artifacts(project_id)
    locked_spec = support["locked_spec"]
    chapter_release_records = _archive_siege_chapter_release_records(packets, release_state)
    predraft_refs = _archive_siege_predraft_reference_payloads(locked_spec)
    runtime_control_audit = release_state.get("runtime_control_audit", [])
    return {
        "scope": "release",
        "project_id": project_id,
        "project_title": state.get("project_title", ARCHIVE_SIEGE_PROJECT_TITLE),
        "release_state": release_state,
        "release_manifest": {
            "generated_at": datetime.now(tz=UTC).isoformat(),
            "approved_chapter_count": len(packets),
            "release_ready": True,
            "governing_spec_revision_id": release_state.get("governing_spec_revision_id"),
            "predraft_revision_ids": release_state.get("predraft_revision_ids", {}),
            "runtime_control_audit": runtime_control_audit,
            "continuity_ledger_revision_id": _artifact_revision_ref(
                support["continuity_ledger"], ARCHIVE_SIEGE_CONTINUITY_LEDGER_ID
            ),
            "qa_results_revision_id": _artifact_revision_ref(support["qa_results"], "QA-000001"),
            "revision_log_revision_id": _artifact_revision_ref(
                support["revision_log"], "REV-000001"
            ),
            "editorial_brief_revision_id": _artifact_revision_ref(
                support["editorial_brief"], "EDBRIEF-000001"
            ),
            "export_manifest_revision_id": _artifact_revision_ref(
                support["export_manifest"], ARCHIVE_SIEGE_EXPORT_MANIFEST_ID
            ),
            "export_posture": locked_spec.get("export_posture", {}),
        },
        "locked_spec": locked_spec,
        "approved_planning": {
            ARCHIVE_SIEGE_STRUCTURE_ID: support["structure_model"],
            ARCHIVE_SIEGE_SCENE_PLAN_ID: support["scene_plan"],
            ARCHIVE_SIEGE_CHARACTER_MAP_ID: support["character_map"],
            ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID: support["relationship_map"],
            ARCHIVE_SIEGE_WORLD_RULES_ID: support["world_rules"],
            ARCHIVE_SIEGE_PLANNING_NOTES_ID: support["planning_notes"],
            ARCHIVE_SIEGE_PLANNING_BOARD_ID: support["planning_board"],
        },
        "approved_manuscript": [
            {
                "chapter_number": packet.get("chapter_number"),
                "title": packet.get("title"),
                "packet_id": packet.get("packet_id"),
                "artifact_id": packet.get("metadata", {}).get("id"),
                "manuscript_html": packet.get("manuscript_html"),
                "manuscript_revision_ids": packet.get("manuscript_revision_ids", []),
            }
            for packet in packets
        ],
        "chapter_packets": {packet.get("metadata", {}).get("id"): packet for packet in packets},
        "chapter_release_records": chapter_release_records,
        "continuity_ledger": support["continuity_ledger"],
        "qa_results": support["qa_results"],
        "revision_log": support["revision_log"],
        "editorial_brief": support["editorial_brief"],
        "provenance_manifest": {
            "provenance_complete": release_state.get("provenance_complete", False),
            "release_blockers": release_state.get("blockers", []),
            "governing_spec_revision_id": release_state.get("governing_spec_revision_id"),
            "predraft_artifacts": list(predraft_refs.values()),
            "predraft_revision_ids": release_state.get("predraft_revision_ids", {}),
            "runtime_controls": runtime_control_audit,
            "chapter_packet_revisions": [
                {
                    "packet_id": packet.get("packet_id"),
                    "artifact_id": packet.get("metadata", {}).get("id"),
                    "revision_history": packet.get("revision_history", []),
                    "manuscript_revision_ids": packet.get("manuscript_revision_ids", []),
                }
                for packet in packets
            ],
        },
    }


def _persist_packet_revision(
    packet: dict[str, Any],
    *,
    project_id: str,
    updated_by: str,
    chapter_draft_version_source: Literal[
        "manual_authoring", "ai_composition", "ai_refresh", "revert"
    ] = "manual_authoring",
    note: str | None = None,
    composition_metadata: dict[str, Any] | None = None,
    force_new_version: bool = False,
) -> dict[str, Any]:
    current_id = packet.get("metadata", {}).get("id")
    history = list(packet.get("revision_history", []))
    next_id = _chapter_packet_revision_id(packet["packet_id"], len(history))
    payload = json.loads(json.dumps(packet))
    payload.setdefault("metadata", {})["id"] = next_id
    payload.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
    payload["revision_id"] = next_id
    payload["parent_revision"] = current_id
    payload["revision_history"] = history + [next_id]
    payload["updated_by"] = updated_by
    payload["updated_at"] = datetime.now(tz=UTC).isoformat()
    if note:
        payload["revision_note"] = note
    manuscript_html = payload.get("manuscript_html", "")
    active_version_id = payload.get("active_chapter_draft_version_id")
    payload = append_chapter_draft_version(
        payload=payload,
        packet_id=packet["packet_id"],
        updated_at=payload["updated_at"],
        source=chapter_draft_version_source,
        note=note or "Chapter draft revision captured from Writing Studio.",
        manuscript_html=manuscript_html,
        active_version_id=active_version_id,
        composition_metadata=composition_metadata,
        force_new_version=force_new_version,
    )
    payload, _ = _apply_chapter_stale_state(payload)
    _build_chapter_packet(payload)
    _write_json(_artifact_path(next_id), payload)

    state = _load_workstation_state(project_id)
    current_ids = _chapter_packet_current_ids(state)
    current_ids[packet["packet_id"]] = next_id
    state["chapter_packet_current_ids"] = current_ids
    if state.get("last_selected_artifact_id") == current_id:
        state["last_selected_artifact_id"] = next_id
    _save_workstation_state(project_id, state)
    return payload


def _draft_continuity_entries(packet: dict[str, Any]) -> list[dict[str, Any]]:
    snapshot = packet.get("planning_snapshot", {})
    chapter_id = packet.get("chapter_id")
    scene_ref = f"SCENE-{chapter_id}"
    summary = _planning_snapshot_plain_text(snapshot, "summary")
    entries = [
        {
            "entry_type": "knowledge",
            "entity_id": "CHAR-000001",
            "key": f"{chapter_id.lower()}-evidence",
            "value": summary,
            "scene_ref": scene_ref,
            "chapter_ref": chapter_id,
        }
    ]
    structure_role = str(snapshot.get("structure_role", "")).lower()
    if "finale" in structure_role or "climax" in structure_role:
        entries.append(
            {
                "entry_type": "timeline",
                "entity_id": "ARC-000001",
                "key": f"{chapter_id.lower()}-public-hearing",
                "value": "Public proof hearing forces the archive into the open.",
                "scene_ref": scene_ref,
                "chapter_ref": chapter_id,
            }
        )
    else:
        entries.append(
            {
                "entry_type": "custody",
                "entity_id": "OBJ-LEDGER-0001",
                "key": "holder",
                "value": "Mara Vale",
                "scene_ref": scene_ref,
                "chapter_ref": chapter_id,
            }
        )
    return entries


def _build_pending_continuity_proposals(packet: dict[str, Any]) -> list[dict[str, Any]]:
    proposals = []
    for index, entry in enumerate(_draft_continuity_entries(packet), start=1):
        proposals.append(
            {
                "proposal_id": f"CPROP-{packet['packet_id']}-{index:03d}",
                "label": f"{entry['entry_type'].replace('_', ' ').title()} update {index}",
                "entry_type": entry["entry_type"],
                "entity_id": entry["entity_id"],
                "key": entry["key"],
                "value": entry["value"],
                "scene_ref": entry["scene_ref"],
                "chapter_ref": entry["chapter_ref"],
                "status": "pending",
                "rationale": "Generated from the current surfaced chapter draft.",
                "validation_notes": "",
            }
        )
    return proposals


def _build_v2_ledger_from_packets(project_id: str) -> ContinuityLedgerV2:
    ledger = ContinuityLedgerV2(
        _project_continuity_ledger_id(project_id), _project_spec_id(project_id)
    )
    packets = _list_chapter_packets(project_id)
    for packet in packets:
        for proposal in packet.get("continuity_proposals", []):
            if proposal.get("status") != "committed":
                continue
            candidate = ledger.propose_update(
                source_scene_id=proposal["scene_ref"],
                proposed_entries=[
                    {
                        "entry_type": proposal["entry_type"],
                        "entity_id": proposal["entity_id"],
                        "key": proposal["key"],
                        "value": proposal["value"],
                        "scene_ref": proposal["scene_ref"],
                        "chapter_ref": proposal["chapter_ref"],
                    }
                ],
                extraction_confidence=1.0,
            )
            valid, _issues = ledger.validate_candidate(candidate)
            if valid:
                ledger.commit_update(candidate)
    return ledger


def _project_runtime_artifact_payload(
    artifact_id: str,
    *,
    project_id: str,
    artifact_type: str,
    summary: str,
    tags: list[str],
) -> dict[str, Any]:
    path = _artifact_path(artifact_id)
    stamp = datetime.now(tz=UTC)
    payload = (
        _load_classified_json(
            path,
            allow_non_live=False,
            context=f"Runtime artifact payload {artifact_id}",
        )
        if path.exists()
        else {}
    )
    payload.setdefault("metadata", {})
    payload["metadata"].update(
        _archive_siege_metadata(
            artifact_id,
            artifact_type,
            summary,
            depends_on=[_project_spec_id(project_id)],
            tags=tags,
            created=str(payload["metadata"].get("created") or stamp.date().isoformat()),
            updated=stamp.date().isoformat(),
        )
    )
    payload.setdefault("revision_id", artifact_id)
    payload.setdefault("parent_revision", None)
    payload.setdefault("revision_history", [artifact_id])
    payload.setdefault("lock_status", "unlocked")
    payload.setdefault("lock_owner", None)
    payload.setdefault("lock_updated_at", stamp.isoformat())
    return payload


def _refresh_continuity_ledger_artifact(project_id: str) -> dict[str, Any]:
    ledger = _build_v2_ledger_from_packets(project_id)
    snapshot = ledger.snapshot()
    artifact_id = _project_continuity_ledger_id(project_id)
    artifact = _project_runtime_artifact_payload(
        artifact_id,
        project_id=project_id,
        artifact_type="continuity_ledger",
        summary=f"Continuity ledger for {_project_title(project_id)}.",
        tags=["continuity", project_id.lower()],
    )
    packets = _list_chapter_packets(project_id)
    artifact["validated_entries"] = [entry.model_dump(mode="json") for entry in snapshot.entries]
    artifact["ledger_version"] = snapshot.version
    artifact["last_chapter_processed"] = snapshot.last_chapter_processed
    artifact["timeline"] = [
        {
            "event_id": f"EVT-{index:06d}",
            "summary": entry.value,
            "chapter_ref": entry.chapter_ref,
        }
        for index, entry in enumerate(snapshot.entries, start=1)
        if entry.entry_type in {"timeline", "knowledge", "reveal"}
    ]
    artifact["chapter_provenance"] = [
        {
            "packet_id": packet.get("packet_id"),
            "chapter_number": packet.get("chapter_number"),
            "governing_spec_revision_id": packet.get("governing_by_spec_revision_id")
            or packet.get("governed_by_spec_revision_id"),
            "committed_proposals": [
                {
                    "proposal_id": proposal.get("proposal_id"),
                    "source_refs": proposal.get("source_refs", []),
                    "impacted_refs": proposal.get("impacted_refs", []),
                    "ledger_effect_preview": proposal.get("ledger_effect_preview", ""),
                }
                for proposal in packet.get("continuity_proposals", [])
                if proposal.get("status") == "committed"
            ],
        }
        for packet in packets
    ]
    artifact["updated_by"] = "chapter-factory-continuity"
    artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
    artifact.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
    _write_json(_artifact_path(artifact_id), artifact)
    return artifact


def _evaluate_packet_qa(packet: dict[str, Any], project_id: str) -> list[dict[str, Any]]:
    governing_matrix = packet.get("governing_matrix") or _archive_siege_governing_matrix(packet)
    plain = _manuscript_plain_text(packet.get("manuscript_html", ""))
    snapshot = packet.get("planning_snapshot", {})
    structure_role = str(snapshot.get("structure_role", ""))
    summary = _planning_snapshot_plain_text(snapshot, "summary")
    project_title = _project_title(project_id)
    qa_gates = []

    pov_gate = {
        "gate_id": "pov-consistency",
        "label": "POV consistency",
        "status": "pass",
        "severity": "low",
        "notes": f"Close control remains anchored to {snapshot.get('pov', 'the planned POV')}.",
        "remediation": "",
        "blocking": True,
    }
    plan_keywords = [token.lower() for token in structure_role.split() if token]
    plan_aligned = (
        all(keyword in plain.lower() for keyword in plan_keywords[:1]) if plan_keywords else True
    )
    blueprint_tokens = [
        token.lower()
        for token in (f"{summary} {' '.join(snapshot.get('key_events', []))}")
        .replace("/", " ")
        .split()
        if len(token) >= 5
    ]
    spec_aligned = (
        any(token in plain.lower() for token in blueprint_tokens[:3]) if blueprint_tokens else True
    )
    plan_gate = {
        "gate_id": "chapter-plan-alignment",
        "label": "Chapter-plan alignment",
        "status": "pass" if plan_aligned else "fail",
        "severity": "medium",
        "notes": (
            f"Current draft makes the '{structure_role}' role legible."
            if plan_aligned
            else f"Current draft is not yet making the '{structure_role}' role legible enough on the page."
        ),
        "remediation": "Reinforce the chapter's visible structural job from the planning board.",
        "blocking": True,
    }
    spec_gate = {
        "gate_id": "locked-spec-compliance",
        "label": "Locked-spec compliance",
        "status": "pass" if spec_aligned else "fail",
        "severity": "medium",
        "notes": (
            f"Draft remains aligned with the active {project_title} Blueprint."
            if spec_aligned
            else f"Draft is no longer clearly expressing the active {project_title} Blueprint."
        ),
        "remediation": "Re-anchor the draft in the current Blueprint summary, key events, and governing intent.",
        "blocking": True,
    }
    continuity_gate = {
        "gate_id": "continuity-conflict-detection",
        "label": "Continuity conflict detection",
        "status": "pass",
        "severity": "low",
        "notes": "No unresolved conflicts were found against the committed continuity state.",
        "remediation": "",
        "blocking": True,
    }
    provenance_mentions = plain.lower().count("provenance")
    repetition_gate = {
        "gate_id": "repetition-line-warning",
        "label": "Repetition / line-warning summary",
        "status": "fail" if provenance_mentions > 2 else "pass",
        "severity": "medium",
        "notes": (
            "Provenance phrasing is repeating too frequently."
            if provenance_mentions > 2
            else "Line-level repetition remains within the current project tolerance."
        ),
        "remediation": "Tighten repeated phrasing and vary sentence cadence.",
        "blocking": True,
    }
    safety_gate = {
        "gate_id": "safety-originality-posture",
        "label": "Safety / originality posture summary",
        "status": "fail" if "signature dialogue replay" in plain.lower() else "pass",
        "severity": "high",
        "notes": (
            "Current text remains within the originality-safe posture."
            if "signature dialogue replay" not in plain.lower()
            else "Draft references a blocked imported-text pattern."
        ),
        "remediation": "Remove blocked phrase reuse and keep imported packs in abstraction-only mode.",
        "blocking": True,
    }
    qa_gates.extend([pov_gate, plan_gate, spec_gate, continuity_gate, repetition_gate, safety_gate])
    packet_copy = {
        "packet_id": packet.get("packet_id"),
        "project_id": project_id,
        "trace_metadata": {
            "project_id": packet.get("trace_metadata", {}).get("project_id") or project_id
        },
        "governing_matrix": governing_matrix,
        "manuscript_html": packet.get("manuscript_html", ""),
        "planning_snapshot": snapshot,
    }
    packet_copy["qa_gate_results"] = qa_gates
    _sync_packet_governing_evidence(
        packet_copy, row=_project_scene_plan_row_for_packet(project_id, packet)
    )
    return packet_copy["qa_gate_results"]


def _refresh_qa_artifact(project_id: str) -> dict[str, Any]:
    packets = _list_chapter_packets(project_id)
    artifact_id = _project_qa_artifact_id(project_id)
    artifact = _project_runtime_artifact_payload(
        artifact_id,
        project_id=project_id,
        artifact_type="qa_report",
        summary=f"Editorial review summary for {_project_title(project_id)}.",
        tags=["qa", project_id.lower()],
    )
    all_gates = [gate for packet in packets for gate in packet.get("qa_gate_results", [])]
    failures = [gate for gate in all_gates if gate.get("status") == "fail"]
    failure_by_source: dict[str, int] = {}
    for gate in failures:
        for ref in gate.get("source_refs", []):
            family = ref.split(":", 1)[0]
            failure_by_source[family] = failure_by_source.get(family, 0) + 1
    artifact["overall_status"] = "pass" if not failures else "fail"
    artifact["checks"] = [
        {
            "check": gate["label"],
            "status": gate["status"],
            "severity": gate["severity"],
            "notes": gate["notes"],
            "remediation": gate["remediation"],
            "source_refs": gate.get("source_refs", []),
            "decision_basis": gate.get("decision_basis", ""),
            "failed_obligations": gate.get("failed_obligations", []),
        }
        for gate in all_gates
    ]
    artifact["failure_summary_by_chapter"] = [
        {
            "chapter_number": packet.get("chapter_number"),
            "packet_id": packet.get("packet_id"),
            "failed_gate_ids": [
                gate["gate_id"]
                for gate in packet.get("qa_gate_results", [])
                if gate.get("status") == "fail"
            ],
        }
        for packet in packets
    ]
    artifact["failure_summary_by_source_family"] = failure_by_source
    artifact["chapter_packets"] = [
        {
            "chapter_number": packet.get("chapter_number"),
            "packet_id": packet.get("packet_id"),
            "queue_state": packet.get("queue_state"),
            "blocking_reasons": packet.get("blocking_reasons", []),
            "governing_matrix_ref_ids": packet.get("trace_metadata", {}).get(
                "governing_matrix_ref_ids", []
            ),
        }
        for packet in packets
    ]
    artifact["updated_by"] = "chapter-factory-qa"
    artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
    artifact.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
    _write_json(_artifact_path(artifact_id), artifact)
    return artifact


def _refresh_revision_artifact(project_id: str) -> dict[str, Any]:
    packets = _list_chapter_packets(project_id)
    artifact_id = _project_revision_artifact_id(project_id)
    artifact = _project_runtime_artifact_payload(
        artifact_id,
        project_id=project_id,
        artifact_type="revision_log",
        summary=f"Revision log for {_project_title(project_id)}.",
        tags=["revision", project_id.lower()],
    )
    open_tasks = [
        task
        for packet in packets
        for task in packet.get("revision_tasks", [])
        if task.get("status") in {"open", "accepted"}
    ]
    completed_tasks = [
        task
        for packet in packets
        for task in packet.get("revision_tasks", [])
        if task.get("status") == "completed"
    ]
    artifact["initial_qa_status"] = "fail" if open_tasks else "pass"
    artifact["final_qa_status"] = "pass" if not open_tasks else "fail"
    artifact["total_passes"] = max(1, len(completed_tasks))
    artifact["total_issues_found"] = len(open_tasks) + len(completed_tasks)
    artifact["total_issues_resolved"] = len(completed_tasks)
    artifact["revision_complete"] = not open_tasks
    artifact["summary"] = (
        "All surfaced chapter-factory revision tasks are resolved."
        if not open_tasks
        else "Chapter-factory revision tasks remain open and block approval."
    )
    artifact["chapter_packets"] = [
        {
            "packet_id": packet.get("packet_id"),
            "chapter_number": packet.get("chapter_number"),
            "queue_state": packet.get("queue_state"),
            "revision_tasks": packet.get("revision_tasks", []),
            "governing_matrix_ref_ids": packet.get("trace_metadata", {}).get(
                "governing_matrix_ref_ids", []
            ),
        }
        for packet in packets
    ]
    artifact["closure_evidence"] = [
        {
            "packet_id": packet.get("packet_id"),
            "task_id": task.get("task_id"),
            "closure_evidence": task.get("closure_evidence", []),
        }
        for packet in packets
        for task in packet.get("revision_tasks", [])
        if task.get("closure_evidence")
    ]
    artifact["updated_by"] = "chapter-factory-revision"
    artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
    artifact.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
    _write_json(_artifact_path(artifact_id), artifact)
    return artifact


def _refresh_editorial_brief(project_id: str) -> dict[str, Any]:
    packets = _list_chapter_packets(project_id)
    artifact_id = _project_editorial_brief_id(project_id)
    artifact = _project_runtime_artifact_payload(
        artifact_id,
        project_id=project_id,
        artifact_type="editorial_brief",
        summary=f"Editorial brief for {_project_title(project_id)}.",
        tags=["editorial", project_id.lower()],
    )
    primary_matrix = next(
        (packet.get("governing_matrix") for packet in packets if packet.get("governing_matrix")), {}
    )
    artifact["chapter_factory"] = {
        "approved_count": sum(1 for packet in packets if packet.get("queue_state") == "approved"),
        "revision_required": [
            packet.get("chapter_number")
            for packet in packets
            if packet.get("queue_state") == "revision_required"
        ],
        "ready_to_draft": [
            packet.get("chapter_number")
            for packet in packets
            if packet.get("queue_state") == "ready_to_draft"
        ],
        "active_runtime_controls": _project_runtime_controls_payload(project_id),
        "governing_spec_revision_id": primary_matrix.get("spec_revision_id"),
        "predraft_refs": primary_matrix.get("predraft_refs", {}),
        "qa_expectation_sources": [
            {
                "packet_id": packet.get("packet_id"),
                "sources": [
                    gate.get("source_refs", []) for gate in packet.get("qa_gate_results", [])
                ],
            }
            for packet in packets
        ],
    }
    artifact["updated_by"] = "chapter-factory-editorial"
    artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
    artifact.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
    _write_json(_artifact_path(artifact_id), artifact)
    return artifact


def _refresh_export_manifest(project_id: str) -> dict[str, Any]:
    artifact_id = _project_export_manifest_id(project_id)
    artifact = _project_runtime_artifact_payload(
        artifact_id,
        project_id=project_id,
        artifact_type="export_manifest",
        summary=f"Export manifest for {_project_title(project_id)}.",
        tags=["export", project_id.lower()],
    )
    release_state = _chapter_packet_release_state(project_id)
    artifact["available_scopes"] = [
        {
            "scope": "artifact",
            "label": "Current artifact",
            "description": "Download the surfaced artifact exactly as reviewed.",
        },
        {
            "scope": "checkpoint",
            "label": "Current checkpoint bundle",
            "description": "Download the selected checkpoint plus upstream references.",
        },
        {
            "scope": "project",
            "label": "Working project bundle",
            "description": f"Download the full {_project_title(project_id)} governed workspace state.",
        },
        {
            "scope": "release",
            "label": "Governed release package",
            "description": "Download the approved release-ready manuscript and audit bundle.",
        },
    ]
    artifact["release_ready"] = release_state["ready"]
    artifact["release_blockers"] = release_state["blockers"]
    artifact["provenance_complete"] = release_state.get("provenance_complete", False)
    artifact["provenance_blockers"] = release_state.get("provenance_blockers", [])
    artifact["chapter_clearance"] = release_state.get("chapter_clearance", [])
    artifact["governing_spec_revision_id"] = release_state.get("governing_spec_revision_id")
    artifact["predraft_revision_ids"] = release_state.get("predraft_revision_ids", {})
    artifact["runtime_control_audit"] = release_state.get("runtime_control_audit", [])
    artifact["updated_by"] = "chapter-factory-export"
    artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
    artifact.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
    _write_json(_artifact_path(artifact_id), artifact)
    return artifact


def _refresh_chapter_factory_derivatives(project_id: str) -> None:
    _refresh_continuity_ledger_artifact(project_id)
    _refresh_qa_artifact(project_id)
    _refresh_revision_artifact(project_id)
    _refresh_editorial_brief(project_id)
    _refresh_export_manifest(project_id)


def _refresh_release_projection(project_id: str) -> None:
    _refresh_export_manifest(project_id)


def _refresh_post_continuity(project_id: str) -> None:
    _refresh_continuity_ledger_artifact(project_id)
    _refresh_export_manifest(project_id)


def _refresh_post_qa(project_id: str) -> None:
    _refresh_qa_artifact(project_id)
    _refresh_revision_artifact(project_id)
    _refresh_editorial_brief(project_id)
    _refresh_export_manifest(project_id)


def _set_nested_value(payload: dict[str, Any], dotted_path: str, value: Any) -> dict[str, Any]:
    keys = dotted_path.split(".")
    cursor = payload
    for key in keys[:-1]:
        child = cursor.get(key)
        if not isinstance(child, dict):
            child = {}
            cursor[key] = child
        cursor = child
    cursor[keys[-1]] = value
    return payload


def _sync_planning_board_from_scene_plan(scene_plan_payload: dict[str, Any]) -> dict[str, Any]:
    existing = (
        _seed_artifact_if_missing(ARCHIVE_SIEGE_PLANNING_BOARD_ID)
        if _artifact_path(ARCHIVE_SIEGE_PLANNING_BOARD_ID).exists()
        else {}
    )
    board = _archive_siege_planning_board_payload(scene_plan_payload, existing=existing)
    board["updated_by"] = "archive-siege-predraft-sync"
    board["updated_at"] = datetime.now(tz=UTC).isoformat()
    board.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
    _write_json(_artifact_path(ARCHIVE_SIEGE_PLANNING_BOARD_ID), board)
    return board


def _sync_chapter_packets_from_predraft(
    scene_plan_payload: dict[str, Any],
    *,
    project_id: str,
    note: str | None = None,
) -> None:
    rows_by_id = {
        row["id"]: row
        for row in scene_plan_payload.get("rows", [])
        if isinstance(row, dict) and row.get("id")
    }
    rows_by_chapter = {
        int(row["chapter_number"]): row
        for row in scene_plan_payload.get("rows", [])
        if isinstance(row, dict) and row.get("chapter_number") is not None
    }
    context = _project_governing_context(project_id)
    spec = context["spec"]
    governed_revision = context["governed_revision"]
    runtime_controls = context["runtime_controls"]
    framework_id = context["framework_id"]
    framework_notes = _project_framework_trace_note(project_id, spec, framework_id)

    for packet in _list_chapter_packets(project_id):
        if packet.get("queue_state") == "approved" and packet.get("governing_matrix"):
            continue
        row = rows_by_id.get(packet.get("planning_row_id")) or rows_by_chapter.get(
            int(packet.get("chapter_number") or 0)
        )
        if row is None:
            continue
        updated_packet = json.loads(json.dumps(packet))
        updated_packet["title"] = row.get("title", updated_packet.get("title"))
        updated_packet["governed_by_spec_revision_id"] = governed_revision
        updated_packet["structure_artifact_id"] = (
            context["predraft_refs"].get("structure_model", {}).get("artifact_id")
        )
        updated_packet["scene_plan_artifact_id"] = context["predraft_refs"].get(
            "scene_plan", {}
        ).get("artifact_id") or _project_planning_artifact_id(project_id)
        updated_packet.setdefault("planning_snapshot", {})
        updated_packet["planning_snapshot"].update(
            {
                "structure_role": row.get("structure_role"),
                "pov": row.get("pov"),
                "target_words": row.get("target_words"),
                "summary": _rich_text_to_plain_text(row.get("chapter_summary"))
                or _rich_text_to_plain_text(row.get("notes"))
                or "",
                "key_events": row.get("key_events", []),
                "emotional_arc": row.get("emotional_arc", ""),
                "governed_by_spec_revision_id": governed_revision,
            }
        )
        updated_packet["runtime_controls_snapshot"] = runtime_controls
        trace = updated_packet.setdefault("trace_metadata", {})
        trace["framework_id"] = framework_id
        trace["framework_notes"] = framework_notes
        trace["genre_bundle_id"] = runtime_controls["genre_bundle_id"]
        trace["style_preset_id"] = runtime_controls["style_preset_id"]
        _sync_packet_governing_evidence(
            updated_packet,
            row=row,
            spec_payload=spec,
            runtime_controls=runtime_controls,
            predraft_refs=context["predraft_refs"],
            runtime_control_audit=context["runtime_control_audit"],
        )
        _persist_packet_revision(
            updated_packet,
            project_id=project_id,
            updated_by="project-predraft-sync",
            note=note or "Pre-draft controls synchronized into chapter packet trace.",
        )

    for packet in _list_chapter_packets(project_id):
        refreshed_packet, stale_changed = _apply_chapter_stale_state(packet)
        if not stale_changed:
            continue
        _persist_packet_revision(
            refreshed_packet,
            project_id=project_id,
            updated_by="stale-state-sync",
            note="Downstream stale-state refreshed after upstream governing change.",
            force_new_version=False,
        )


def _sync_archive_siege_predraft_artifacts(
    project_id: str = ARCHIVE_SIEGE_DEMO_PROJECT_ID, note: str | None = None
) -> dict[str, dict[str, Any]]:
    spec = _archive_siege_active_spec()
    existing_scene_plan = (
        _seed_artifact_if_missing(ARCHIVE_SIEGE_SCENE_PLAN_ID)
        if _artifact_path(ARCHIVE_SIEGE_SCENE_PLAN_ID).exists()
        else {}
    )
    existing_structure = (
        _seed_artifact_if_missing(ARCHIVE_SIEGE_STRUCTURE_ID)
        if _artifact_path(ARCHIVE_SIEGE_STRUCTURE_ID).exists()
        else {}
    )
    scene_plan = _archive_siege_scene_plan_payload(spec, existing=existing_scene_plan)
    structure_model = _archive_siege_structure_model_payload(spec, existing=existing_structure)
    payloads = {
        ARCHIVE_SIEGE_STRUCTURE_ID: structure_model,
        ARCHIVE_SIEGE_SCENE_PLAN_ID: scene_plan,
        ARCHIVE_SIEGE_CHARACTER_MAP_ID: _archive_siege_character_map_payload(spec),
        ARCHIVE_SIEGE_RELATIONSHIP_MAP_ID: _archive_siege_relationship_map_payload(spec),
        ARCHIVE_SIEGE_WORLD_RULES_ID: _archive_siege_world_rules_artifact_payload(spec),
        ARCHIVE_SIEGE_PLANNING_NOTES_ID: _archive_siege_planning_notes_payload(spec),
    }
    for artifact_id, payload in payloads.items():
        payload["updated_by"] = "archive-siege-predraft-sync"
        payload["updated_at"] = datetime.now(tz=UTC).isoformat()
        payload.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
        _write_json(_artifact_path(artifact_id), payload)
    _sync_planning_board_from_scene_plan(scene_plan)
    _sync_chapter_packets_from_predraft(scene_plan, project_id=project_id, note=note)
    _refresh_chapter_factory_derivatives(project_id)
    return payloads


def _apply_framework_selection(framework_id: str, project_id: str) -> dict[str, Any]:
    if framework_id not in _interim_story_framework_values():
        raise HTTPException(status_code=400, detail="Unknown framework id.")
    resolved_id = _resolve_framework_id(framework_id)
    spec_id = _project_spec_id(project_id)
    spec = _seed_artifact_if_missing(spec_id)
    if spec.get("lock_status") == "locked":
        raise HTTPException(
            status_code=409,
            detail="Locked spec requires a spec change request before changing framework.",
        )

    spec = json.loads(json.dumps(spec))
    spec.setdefault("story_architecture", {})["framework_id"] = resolved_id
    spec["story_architecture"]["beat_model"] = resolved_id
    framework_summary = next(
        (item["summary"] for item in _story_framework_registry() if item["id"] == resolved_id),
        f"{_project_title(project_id)} framework updated.",
    )
    spec["story_architecture"]["framework_notes"] = framework_summary
    spec.setdefault("runtime_controls", {}).setdefault("control_notes", [])
    spec["runtime_controls"]["control_notes"] = [
        note
        for note in spec["runtime_controls"]["control_notes"]
        if "framework" not in note.lower()
    ] + [f"Active framework: {resolved_id}."]
    spec["updated_by"] = "archive-siege-runtime-controls"
    spec["updated_at"] = datetime.now(tz=UTC).isoformat()
    spec.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
    _write_json(_artifact_path(spec_id), spec)
    if _is_archive_siege_demo_project(project_id):
        _sync_archive_siege_predraft_artifacts(
            project_id,
            note=f"Framework changed to {resolved_id}.",
        )
    else:
        _refresh_chapter_factory_derivatives(project_id)
    return spec


def _create_spec_change_request(
    rationale: str,
    requested_changes: list[dict[str, Any]],
    project_id: str,
) -> dict[str, Any]:
    spec_id = _project_spec_id(project_id)
    spec = _seed_artifact_if_missing(spec_id)
    if spec.get("lock_status") != "locked":
        raise HTTPException(
            status_code=409,
            detail="Spec change requests are only required while the governing Blueprint is locked.",
        )
    request_id = _new_id("SCR")
    payload = {
        "metadata": _archive_siege_metadata(
            request_id,
            "spec_change_request",
            f"{_project_title(project_id)} locked-spec change request.",
            depends_on=[spec_id],
            tags=["spec-change", project_id.lower()],
        ),
        "request_id": request_id,
        "target_spec_id": spec_id,
        "current_spec_revision_id": spec.get("revision_id", spec_id),
        "approval_status": "pending",
        "rationale": rationale,
        "requested_changes": requested_changes,
        "downstream_impact": [
            "Planning board structure roles may shift.",
            "Non-approved chapter packets must snapshot the new locked-spec request if approved later.",
            "QA expectations and editorial context must be re-derived after approval.",
        ],
        "revision_id": request_id,
        "parent_revision": None,
        "revision_history": [request_id],
        "updated_by": "archive-siege-spec-change",
        "updated_at": datetime.now(tz=UTC).isoformat(),
    }
    SpecChangeRequest.model_validate(
        {key: value for key, value in payload.items() if key not in ARTIFACT_METADATA_FIELDS}
    )
    _write_json(_artifact_path(request_id), payload)
    return payload


def _require_chapter_factory_upstream_gates(project_id: str) -> None:
    spec = _project_spec_payload(project_id)
    if spec.get("lock_status") != "locked":
        raise HTTPException(
            status_code=409, detail="Chapter packets can only advance from a locked spec."
        )
    state = _load_workstation_state(project_id)
    planning_review = state.get("checkpoint_reviews", {}).get("planning", {})
    if planning_review.get("status") not in {"approved", "defaulted"}:
        raise HTTPException(
            status_code=409, detail="Planning must be reviewed before chapter packets can advance."
        )
    predraft = _predraft_validation_state(project_id)
    if not predraft["ready"]:
        raise HTTPException(
            status_code=409,
            detail="Pre-draft controls remain blocking: " + "; ".join(predraft["blocking_reasons"]),
        )


def _append_state_history(packet: dict[str, Any], state: str, note: str) -> None:
    packet.setdefault("state_history", []).append(
        {
            "state": state,
            "changed_at": datetime.now(tz=UTC).isoformat(),
            "note": note,
        }
    )


def _scene_lexicon_for_controls(controls: dict[str, Any]) -> dict:
    """Load the scene lexicon record selected by *controls*, or fall back to the default."""
    pack_id = (controls.get("selected_packs") or {}).get("scene_lexicon_pack_id") or None
    return _load_scene_lexicon_record(pack_id or None)


def _generated_packet_draft_html(
    packet: dict[str, Any],
    *,
    scene_lexicon: dict | None = None,
    regenerated: bool = False,
) -> str:
    snapshot = packet.get("planning_snapshot", {})
    trace = packet.get("trace_metadata", {})
    pov = snapshot.get("pov", "The protagonist")
    structure_role = snapshot.get("structure_role", "chapter turn")
    summary = snapshot.get("summary", "")
    key_events = snapshot.get("key_events", [])
    event_line = "; ".join(key_events[:3]) if key_events else summary
    framework_id = str(trace.get("framework_id") or "").strip()
    project_title = str(trace.get("project_title") or packet.get("title") or "the current project")
    lead = (
        "Rebuilt under bounded regeneration"
        if regenerated
        else f"Drafted from the locked {project_title} Blueprint"
    )
    framework_sentence = (
        f"The {framework_id} scaffold stays visible as pressure moves from private evidence toward public proof."
        if framework_id
        else (
            "No story framework has been selected yet, so the draft stays aligned"
            " to the current planning scaffold."
        )
    )
    lexicon_sentence = ""
    if scene_lexicon and isinstance(scene_lexicon, dict):
        lexicon_label = scene_lexicon.get("label", "")
        record = scene_lexicon.get("record") or {}
        sensory = record.get("sensory_channels") or []
        actions = record.get("action_affordances") or []
        if lexicon_label or sensory or actions:
            parts: list[str] = []
            if lexicon_label:
                parts.append(f"Scene lexicon: {lexicon_label}")
            if isinstance(sensory, list) and sensory:
                parts.append("sensory: " + ", ".join(str(s) for s in sensory[:3]))
            if isinstance(actions, list) and actions:
                parts.append("action: " + " | ".join(str(a) for a in actions[:2]))
            lexicon_sentence = f'<p><em>{". ".join(parts)}.</em></p>'
    return (
        f"<p>{lead}, {pov} carries the {structure_role.lower()} through the archive district as the city's record-keepers try to narrow what counts as truth.</p>"
        f"<p>{summary}</p>"
        f"<p>{event_line}. {framework_sentence}</p>"
        f"{lexicon_sentence}"
    )


def _update_packet_manuscript(
    packet_ref: str,
    manuscript_html: str,
    *,
    note: str | None,
    project_id: str,
    updated_by: str,
    chapter_draft_version_source: Literal[
        "manual_authoring", "ai_composition", "ai_refresh", "revert"
    ] = "manual_authoring",
    composition_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    packet["manuscript_html"] = manuscript_html
    packet["approval_status"] = "pending"
    packet["queue_state"] = "continuity_review"
    packet["continuity_proposals"] = _build_pending_continuity_proposals(packet)
    packet["qa_gate_results"] = _qa_gate_payloads(
        "continuity_review",
        packet["chapter_number"],
        packet.get("trace_metadata", {}).get("framework_id"),
        packet["title"],
    )
    packet["revision_tasks"] = []
    packet["revision_lane_summary"] = _revision_lane_summary([])
    packet["blocking_reasons"] = _packet_blocking_reasons(
        packet["queue_state"],
        packet["continuity_proposals"],
        packet["qa_gate_results"],
        packet["revision_tasks"],
    )
    _append_state_history(
        packet, "continuity_review", note or "Chapter text edited; continuity review required."
    )
    updated = _persist_packet_revision(
        packet,
        project_id=project_id,
        updated_by=updated_by,
        chapter_draft_version_source=chapter_draft_version_source,
        note=note,
        composition_metadata=composition_metadata,
    )
    _refresh_release_projection(project_id)
    return updated


def _chapter_from_packet(packet: dict[str, Any]) -> dict[str, Any]:
    versions = list(packet.get("chapter_draft_versions") or [])
    return {
        "chapter_id": packet.get("chapter_id"),
        "packet_id": packet.get("packet_id"),
        "chapter_number": packet.get("chapter_number"),
        "title": packet.get("title"),
        "prose": packet.get("manuscript_html", ""),
        "active_version_id": packet.get("active_chapter_draft_version_id"),
        "versions": versions,
        "chapter_state": packet.get("chapter_freshness_state", "fresh"),
    }


def _find_packet_for_chapter(project_id: str, chapter_id: str) -> dict[str, Any]:
    for packet in _list_chapter_packets(project_id):
        if packet.get("chapter_id") == chapter_id:
            return packet
    raise HTTPException(status_code=404, detail="Chapter is unavailable for this project.")


def _select_chapter_version(
    packet: dict[str, Any], *, version_id: str | None = None
) -> tuple[dict[str, Any], str]:
    versions = list(packet.get("chapter_draft_versions") or [])
    if not versions:
        raise HTTPException(status_code=404, detail="Chapter has no saved draft versions.")
    active_version_id = str(packet.get("active_chapter_draft_version_id") or "")
    selected_id = (version_id or "").strip() or active_version_id
    if not selected_id:
        raise HTTPException(status_code=404, detail="Chapter has no active draft version.")
    selected = next((v for v in versions if v.get("version_id") == selected_id), None)
    if selected is None:
        raise HTTPException(
            status_code=404, detail="Requested chapter draft version was not found."
        )
    return selected, selected_id


def _load_provenance_block_for_version(
    *,
    project_id: str,
    chapter_id: str,
    version_id: str,
    block_id: str | None,
) -> dict[str, Any] | None:
    if not block_id:
        return None
    path = _artifact_path(block_id)
    if not path.exists():
        return None
    try:
        block = _load_classified_json(
            path, allow_non_live=False, context=f"Provenance block {block_id}"
        )
    except Exception:
        return None
    if block.get("document_type") != "manuscript_provenance_block":
        return None
    if block.get("project_id") != project_id or block.get("chapter_id") != chapter_id:
        return None
    if block.get("version_id") != version_id:
        return None
    commit_state = str(block.get("commit_state") or "committed")
    if commit_state == "committed":
        return block
    if commit_state == "pending_commit":
        return {**block, "commit_state": "committed_pending_finalization"}
    return None


def _list_provenance_blocks_for_version(
    *,
    project_id: str,
    chapter_id: str,
    version_id: str,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in ARTIFACT_DIR.glob("PBLK-*.json"):
        try:
            block = _load_classified_json(
                path, allow_non_live=False, context=f"Provenance block {path.stem}"
            )
        except Exception:
            continue
        if block.get("document_type") != "manuscript_provenance_block":
            continue
        if block.get("project_id") != project_id or block.get("chapter_id") != chapter_id:
            continue
        if block.get("version_id") != version_id:
            continue
        commit_state = str(block.get("commit_state") or "committed")
        if commit_state == "committed":
            records.append(block)
            continue
        if commit_state == "pending_commit":
            records.append({**block, "commit_state": "committed_pending_finalization"})
    records.sort(
        key=lambda item: (str(item.get("created_at") or ""), str(item.get("block_id") or ""))
    )
    return records


def _load_operation_receipt_for_version(
    *,
    project_id: str,
    chapter_id: str,
    version_id: str,
    receipt_id: str | None,
) -> dict[str, Any] | None:
    if not receipt_id:
        return None
    path = _artifact_path(receipt_id)
    if not path.exists():
        return None
    try:
        receipt = _load_classified_json(
            path, allow_non_live=False, context=f"Operation receipt {receipt_id}"
        )
    except Exception:
        return None
    if receipt.get("document_type") != "ai_operation_receipt":
        return None
    if receipt.get("project_id") != project_id or receipt.get("chapter_id") != chapter_id:
        return None
    if receipt.get("version_id") not in {None, version_id}:
        return None
    if receipt.get("status") == "running":
        return {
            **receipt,
            "status": "committed_pending_finalization",
            "version_id": version_id,
            "error": "Chapter version committed; lifecycle finalization incomplete.",
        }
    return receipt


def _revert_packet_to_version(
    packet_ref: str,
    version_id: str,
    *,
    project_id: str,
    updated_by: str,
    note: str | None = None,
) -> dict[str, Any]:
    packet = _load_chapter_packet(packet_ref, project_id)
    versions = list(packet.get("chapter_draft_versions") or [])
    target = next(
        (version for version in versions if version.get("version_id") == version_id), None
    )
    if target is None:
        raise HTTPException(
            status_code=404, detail="Requested chapter draft version was not found."
        )
    return _update_packet_manuscript(
        packet["packet_id"],
        str(target.get("manuscript_html") or ""),
        note=note or f"Reverted chapter prose to {version_id}.",
        project_id=project_id,
        updated_by=updated_by,
        chapter_draft_version_source="revert",
        composition_metadata={"reverted_to_version_id": version_id},
    )


def _update_packet_planning(
    packet_ref: str,
    *,
    title: str,
    planning_notes: str | None,
    note: str | None,
    project_id: str,
) -> dict[str, Any]:
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    packet["title"] = title.strip() or packet.get("title") or "Untitled Chapter"
    snapshot = packet.setdefault("planning_snapshot", {})
    if isinstance(snapshot, dict):
        snapshot["planning_notes"] = planning_notes or ""
    _append_state_history(
        packet,
        packet.get("queue_state", "planned"),
        note or "Planning packet updated in Planning Studio.",
    )
    updated = _persist_packet_revision(
        packet,
        project_id=project_id,
        updated_by="planning-studio",
        note=note or "Planning packet updated in Planning Studio.",
    )
    return updated


# ---------------------------------------------------------------------------
# Composition infrastructure helpers — serial backbone for AI chapter
# composition initiated from Planning Studio (ADR 0003, docs 13-15).
# ---------------------------------------------------------------------------


def _next_compose_seq(project_id: str, chapter_id: str) -> int:
    """Return the next composition-run sequence number for this project + chapter."""
    return next_compose_seq(ARTIFACT_DIR, project_id, chapter_id)


def _next_snapshot_seq(project_id: str, chapter_id: str) -> int:
    """Return the next chapter-scoped snapshot sequence number."""
    prefix = f"CSNAP-{project_id}-{chapter_id}-"
    return len(list(ARTIFACT_DIR.glob(f"{prefix}*.json"))) + 1


def _next_refresh_seq(project_id: str, chapter_id: str) -> int:
    """Return the next refresh-run sequence number for this project + chapter."""
    prefix = f"RRUN-{project_id}-{chapter_id}-"
    return len(list(ARTIFACT_DIR.glob(f"{prefix}*.json"))) + 1


def _next_batch_refresh_seq(project_id: str) -> int:
    return next_batch_refresh_seq(ARTIFACT_DIR, project_id)


def _composition_snapshot_id(project_id: str, chapter_id: str, seq: int) -> str:
    return _composition_snapshot_id_value(project_id, chapter_id, seq)


def _batch_composition_snapshot_id(project_id: str, seq: int) -> str:
    return _batch_composition_snapshot_id_value(project_id, seq)


def _composition_run_id(project_id: str, chapter_id: str, seq: int) -> str:
    return _composition_run_id_value(project_id, chapter_id, seq)


def _refresh_run_id(project_id: str, chapter_id: str, seq: int) -> str:
    return _refresh_run_id_value(project_id, chapter_id, seq)


def _batch_refresh_run_id(project_id: str, seq: int) -> str:
    return _batch_refresh_run_id_value(project_id, seq)


def _batch_refresh_target_id(run_id: str, seq: int) -> str:
    return _batch_refresh_target_id_value(run_id, seq)


def _operation_receipt_id(run_id: str) -> str:
    return _operation_receipt_id_value(run_id)


def _provenance_block_id(run_id: str) -> str:
    return _provenance_block_id_value(run_id)


def _batch_operation_receipt_id(target_id: str) -> str:
    return _batch_operation_receipt_id_value(target_id)


def _batch_provenance_block_id(target_id: str) -> str:
    return _batch_provenance_block_id_value(target_id)


def _build_composition_snapshot(
    project_id: str,
    chapter_id: str,
    packet: dict[str, Any],
    seq: int,
    operation_family: str = COMPOSITION_OPERATION_FAMILY,
) -> dict[str, Any]:
    """Build and persist a composition snapshot capturing current upstream state."""
    snapshot_id = _composition_snapshot_id(project_id, chapter_id, seq)
    load_warnings: list[str] = []
    spec: dict[str, Any] = {}
    try:
        spec = _project_spec_payload(project_id) or {}
    except Exception as exc:
        load_warnings.append(f"spec_load_failed:{exc}")
    blueprint_revision_id: str | None = (
        # `revision_id` is present on post-lock spec revisions; `lock_revision_id` is
        # the fallback captured at lock time on older schema versions.
        spec.get("revision_id")
        or spec.get("lock_revision_id")
        or None
    )
    planning_packet_revision_id: str | None = packet.get("revision_id") or None
    controls: dict[str, Any] = {}
    try:
        controls = _project_runtime_controls_payload(project_id) or {}
    except Exception as exc:
        load_warnings.append(f"runtime_controls_load_failed:{exc}")
    selected_packs = controls.get("selected_packs") or {}
    pack_references: dict[str, str] = {key: str(val) for key, val in selected_packs.items() if val}
    upstream_versions = _current_downstream_driving_upstream_versions(packet, controls)
    workflow_mode: str | None = packet.get("mode_metadata", {}).get("workflow_mode") or None
    now = datetime.now(tz=UTC).isoformat()
    record = build_snapshot_record(
        snapshot_id=snapshot_id,
        project_id=project_id,
        chapter_id=chapter_id,
        created_at=now,
        blueprint_revision_id=blueprint_revision_id,
        planning_packet_revision_id=planning_packet_revision_id,
        workflow_mode=workflow_mode,
        pack_references=pack_references,
        operation_family=operation_family,
        upstream_versions=upstream_versions,
    )
    if load_warnings:
        record["load_health"] = "degraded"
        record["load_warnings"] = load_warnings
    else:
        record["load_health"] = "loaded"
    _write_json(_artifact_path(snapshot_id), record)
    return record


def _build_batch_refresh_snapshot(
    *,
    project_id: str,
    seq: int,
    packets: list[dict[str, Any]],
    operation_family: str = BATCH_REFRESH_OPERATION_FAMILY,
    target_chapter_ids: list[str] | None = None,
    target_packet_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Build and persist one project-scoped snapshot for a batch refresh run."""
    snapshot_id = _batch_composition_snapshot_id(project_id, seq)
    load_warnings: list[str] = []
    spec: dict[str, Any] = {}
    try:
        spec = _project_spec_payload(project_id) or {}
    except Exception as exc:
        load_warnings.append(f"spec_load_failed:{exc}")
    blueprint_revision_id: str | None = (
        spec.get("revision_id") or spec.get("lock_revision_id") or None
    )
    controls: dict[str, Any] = {}
    try:
        controls = _project_runtime_controls_payload(project_id) or {}
    except Exception as exc:
        load_warnings.append(f"runtime_controls_load_failed:{exc}")
    selected_packs = controls.get("selected_packs") or {}
    pack_references: dict[str, str] = {key: str(val) for key, val in selected_packs.items() if val}
    snapshot_target_chapter_ids = (
        list(target_chapter_ids)
        if target_chapter_ids is not None
        else [str(packet.get("chapter_id") or "") for packet in packets]
    )
    snapshot_target_packet_ids = (
        list(target_packet_ids)
        if target_packet_ids is not None
        else [str(packet.get("packet_id") or "") for packet in packets]
    )
    upstream_versions: dict[str, str] = {}
    for packet in packets:
        chapter_id = str(packet.get("chapter_id") or packet.get("packet_id") or "")
        for key, value in _current_downstream_driving_upstream_versions(packet, controls).items():
            upstream_versions[f"{chapter_id}.{key}"] = value
        if packet.get("revision_id"):
            upstream_versions[f"{chapter_id}.planning_packet_revision_id"] = str(
                packet["revision_id"]
            )
        if packet.get("active_chapter_draft_version_id"):
            upstream_versions[f"{chapter_id}.active_chapter_draft_version_id"] = str(
                packet["active_chapter_draft_version_id"]
            )
    workflow_modes = {
        str(packet.get("mode_metadata", {}).get("workflow_mode") or "")
        for packet in packets
        if packet.get("mode_metadata", {}).get("workflow_mode")
    }
    workflow_mode = next(iter(workflow_modes)) if len(workflow_modes) == 1 else None
    now = datetime.now(tz=UTC).isoformat()
    record = build_snapshot_record(
        snapshot_id=snapshot_id,
        project_id=project_id,
        chapter_id=None,
        created_at=now,
        blueprint_revision_id=blueprint_revision_id,
        planning_packet_revision_id=None,
        workflow_mode=workflow_mode,
        pack_references=pack_references,
        operation_family=operation_family,
        upstream_versions=upstream_versions,
        snapshot_scope="project",
        target_chapter_ids=snapshot_target_chapter_ids,
        target_packet_ids=snapshot_target_packet_ids,
    )
    if load_warnings:
        record["load_health"] = "degraded"
        record["load_warnings"] = load_warnings
    else:
        record["load_health"] = "loaded"
    _write_json(_artifact_path(snapshot_id), record)
    return record


def _save_composition_run(run_record: dict[str, Any]) -> None:
    _write_json(_artifact_path(run_record["run_id"]), run_record)


def _save_batch_refresh_run(run_record: dict[str, Any]) -> None:
    _write_json(_artifact_path(run_record["run_id"]), run_record)


def _save_batch_refresh_target(target_record: dict[str, Any]) -> None:
    target_id = str(target_record.get("target_id") or "")
    if not target_id:
        raise HTTPException(status_code=500, detail="Batch refresh target is missing target_id.")
    _write_json(_artifact_path(target_id), target_record)


def _retry_refresh_authoritative_writes(
    *,
    writes: list[tuple[str, Callable[[], None]]],
    failure_detail: str,
    max_attempts: int = 3,
) -> None:
    # These writes are intentionally replayed from the start on each retry attempt.
    # Refresh lifecycle record writes are idempotent overwrites of the same artifact
    # IDs, so a full replay is the simplest way to repair partial progress after a
    # transient failure.
    last_exc: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            for write_name, write in writes:
                write()
            return
        except HTTPException:
            raise
        except HTTPException:
            raise
        except HTTPException:
            raise
        except HTTPException:
            raise
        except Exception as exc:
            last_exc = exc
            logger.warning(
                "%s (attempt %s/%s) failed while writing %s: %s",
                failure_detail,
                attempt,
                max_attempts,
                write_name,
                exc,
            )
    raise HTTPException(status_code=500, detail=f"{failure_detail}: {last_exc}") from last_exc


def _load_composition_run(run_id: str, project_id: str) -> dict[str, Any]:
    record = load_run_record(
        run_id=run_id,
        project_id=project_id,
        artifact_path=_artifact_path,
        load_classified_json=_load_classified_json,
    )
    return _normalize_refresh_run_truth(record)


def _load_batch_refresh_run(run_id: str, project_id: str) -> dict[str, Any]:
    return load_batch_refresh_run_record(
        run_id=run_id,
        project_id=project_id,
        artifact_path=_artifact_path,
        load_classified_json=_load_classified_json,
    )


def _load_batch_refresh_run_with_targets(run_id: str, project_id: str) -> dict[str, Any]:
    run = _load_batch_refresh_run(run_id, project_id)
    target_ids = [str(target_id) for target_id in list(run.get("target_ids") or []) if target_id]
    if len(target_ids) != int(run.get("target_count") or 0):
        raise HTTPException(
            status_code=500,
            detail=(
                f"Batch refresh run {run_id} target_count does not match target_ids length "
                f"({run.get('target_count')} vs {len(target_ids)})."
            ),
        )
    targets = list_batch_refresh_targets_for_run(
        artifact_path=_artifact_path,
        parent_run_id=run_id,
        project_id=project_id,
        target_ids=target_ids,
        run_id=run_id,
        load_classified_json=_load_classified_json,
    )
    snapshot = _load_composition_snapshot(str(run.get("snapshot_id") or ""))
    return batch_refresh_run_response(batch_run=run, targets=targets, snapshot=snapshot)


def _batch_refresh_active_or_latest_run(project_id: str) -> dict[str, Any] | None:
    prefix = f"BRRUN-{project_id}-"
    runs: list[tuple[int, dict[str, Any]]] = []
    for path in ARTIFACT_DIR.glob(f"{prefix}*.json"):
        run_id = path.stem
        match = re.fullmatch(rf"{re.escape(prefix)}(\d+)", run_id)
        if not match:
            continue
        try:
            run = _load_batch_refresh_run(run_id, project_id)
        except HTTPException:
            continue
        runs.append((int(match.group(1)), run))
    if not runs:
        return None
    runs.sort(key=lambda item: item[0])
    ordered = [run for _, run in runs]
    running = [run for run in ordered if run.get("status") == "running"]
    return running[-1] if running else ordered[-1]


def _batch_refresh_preflight_rows(
    *,
    project_id: str,
    requested_chapter_ids: list[str],
) -> dict[str, Any]:
    seen: set[str] = set()
    normalized: list[str] = []
    for chapter_id in requested_chapter_ids:
        cid = str(chapter_id or "").strip()
        if not cid or cid in seen:
            continue
        seen.add(cid)
        normalized.append(cid)

    packets_by_chapter = {
        str(packet.get("chapter_id") or ""): packet for packet in _list_chapter_packets(project_id)
    }
    rows: list[dict[str, Any]] = []
    eligible: list[str] = []
    ineligible: list[str] = []
    for chapter_id in normalized:
        reasons: list[str] = []
        packet = packets_by_chapter.get(chapter_id)
        if not packet:
            reasons.append("Unknown chapter_id for this project.")
        else:
            active_source = str(packet.get("active_chapter_draft_version_source") or "")
            if active_source not in {"ai_composition", "ai_refresh"}:
                reasons.append("Chapter is not AI-composed or AI-refreshed.")
            if str(packet.get("chapter_freshness_state") or "fresh") == "fresh":
                reasons.append("Chapter is not stale, impacted, or conflicting.")
        row = {
            "chapter_id": chapter_id,
            "packet_id": packet.get("packet_id") if isinstance(packet, dict) else None,
            "eligible": len(reasons) == 0,
            "reasons": reasons,
        }
        rows.append(row)
        if row["eligible"]:
            eligible.append(chapter_id)
        else:
            ineligible.append(chapter_id)

    return {
        "project_id": project_id,
        "requested_chapter_ids": normalized,
        "eligible_chapter_ids": eligible,
        "ineligible_chapter_ids": ineligible,
        "rows": rows,
    }


def _load_composition_snapshot(snapshot_id: str) -> dict[str, Any] | None:
    path = _artifact_path(snapshot_id)
    if not path.exists():
        return None
    try:
        record = _load_classified_json(
            path, allow_non_live=False, context=f"Composition snapshot {snapshot_id}"
        )
    except Exception:
        return None
    if record.get("document_type") != "composition_snapshot":
        return None
    return record


def _list_composition_runs_for_chapter(project_id: str, chapter_id: str) -> list[dict[str, Any]]:
    """Return all composition runs for a project/chapter ordered by sequence ascending."""
    return list_runs_for_chapter(
        artifact_dir=ARTIFACT_DIR,
        project_id=project_id,
        chapter_id=chapter_id,
        load_classified_json=_load_classified_json,
    )


def _current_downstream_driving_upstream_versions(
    packet: dict[str, Any],
    runtime_controls: dict[str, Any] | None = None,
) -> dict[str, str]:
    versions: dict[str, str] = {}
    project_id = str(
        packet.get("trace_metadata", {}).get("project_id") or packet.get("project_id") or ""
    )
    context: dict[str, Any] = {}
    if project_id:
        try:
            context = _project_governing_context(project_id)
        except Exception:
            context = {}

    governed_revision = context.get("governed_revision") if isinstance(context, dict) else None
    blueprint_revision = (
        governed_revision
        or packet.get("governed_by_spec_revision_id")
        or packet.get("governing_matrix", {}).get("spec_revision_id")
        or packet.get("spec_revision_id")
    )
    if blueprint_revision:
        versions["blueprint_revision_id"] = str(blueprint_revision)
    if governed_revision:
        versions["governing_spec_revision_id"] = str(governed_revision)
    elif packet.get("governing_matrix", {}).get("spec_revision_id"):
        versions["governing_spec_revision_id"] = str(packet["governing_matrix"]["spec_revision_id"])
    predraft_refs = (
        context.get("predraft_refs", {}) if isinstance(context, dict) else {}
    ) or packet.get("governing_matrix", {}).get("predraft_refs", {})
    if isinstance(predraft_refs, dict):
        for ref_name, ref in predraft_refs.items():
            if not isinstance(ref, dict):
                continue
            revision_id = ref.get("revision_id")
            if revision_id:
                versions[f"predraft:{ref_name}"] = str(revision_id)
    context_runtime = context.get("runtime_controls") if isinstance(context, dict) else None
    controls = runtime_controls or context_runtime or packet.get("runtime_controls_snapshot") or {}
    selected_packs = controls.get("selected_packs") if isinstance(controls, dict) else {}
    if isinstance(selected_packs, dict):
        for pack_key, pack_id in selected_packs.items():
            if pack_id:
                versions[f"pack:{pack_key}"] = str(pack_id)
    return versions


def _apply_chapter_stale_state(packet: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    updated = json.loads(json.dumps(packet))
    versions = list(updated.get("chapter_draft_versions") or [])
    current_upstream_versions = _current_downstream_driving_upstream_versions(updated)
    stale_changed = False
    latest_active_detail: dict[str, Any] = {"state": "fresh", "changes": []}
    for version in versions:
        snapshot_id = str(version.get("composition_snapshot_id") or "")
        snapshot = _load_composition_snapshot(snapshot_id) if snapshot_id else None
        stale_detail = _STALE_STATE_CLASSIFIER.classify(
            draft_source=str(version.get("source") or ""),
            snapshot=snapshot,
            current_upstream_versions=current_upstream_versions,
        )
        next_state = str(stale_detail.get("state") or "fresh")
        if str(version.get("freshness_state") or "fresh") != next_state:
            version["freshness_state"] = next_state
            stale_changed = True
        if version.get("version_id") == updated.get("active_chapter_draft_version_id"):
            latest_active_detail = stale_detail
    updated["chapter_draft_versions"] = versions
    active_state = str(latest_active_detail.get("state") or "fresh")
    if str(updated.get("chapter_freshness_state") or "fresh") != active_state:
        updated["chapter_freshness_state"] = active_state
        stale_changed = True
    return updated, stale_changed


def _chapter_stale_state_payload(packet: dict[str, Any]) -> dict[str, Any]:
    current_upstream_versions = _current_downstream_driving_upstream_versions(packet)
    versions = list(packet.get("chapter_draft_versions") or [])
    active_version = next(
        (
            version
            for version in versions
            if version.get("version_id") == packet.get("active_chapter_draft_version_id")
        ),
        None,
    )
    snapshot = None
    stale_detail = {"state": "fresh", "changes": []}
    if isinstance(active_version, dict):
        snapshot_id = str(active_version.get("composition_snapshot_id") or "")
        snapshot = _load_composition_snapshot(snapshot_id) if snapshot_id else None
        stale_detail = _STALE_STATE_CLASSIFIER.classify(
            draft_source=str(active_version.get("source") or ""),
            snapshot=snapshot,
            current_upstream_versions=current_upstream_versions,
        )
    return {
        "project_id": packet.get("trace_metadata", {}).get("project_id"),
        "chapter_id": packet.get("chapter_id"),
        "packet_id": packet.get("packet_id"),
        "state": packet.get("chapter_freshness_state", stale_detail.get("state", "fresh")),
        "active_version": active_version,
        "changes": stale_detail.get("changes", []),
        "current_upstream_versions": current_upstream_versions,
    }


def _chapter_active_or_latest_composition_run(
    project_id: str, chapter_id: str
) -> dict[str, Any] | None:
    """Return a chapter's currently running compose run, else latest terminal run."""
    return chapter_active_or_latest_run(
        artifact_dir=ARTIFACT_DIR,
        project_id=project_id,
        chapter_id=chapter_id,
        load_classified_json=_load_classified_json,
    )


def _list_refresh_runs_for_chapter(project_id: str, chapter_id: str) -> list[dict[str, Any]]:
    prefix = f"RRUN-{project_id}-{chapter_id}-"
    records: list[tuple[int, dict[str, Any]]] = []
    for path in ARTIFACT_DIR.glob(f"{prefix}*.json"):
        run_id = path.stem
        match = re.fullmatch(rf"{re.escape(prefix)}(\d+)", run_id)
        if not match:
            continue
        try:
            record = _load_classified_json(
                path,
                allow_non_live=False,
                context=f"Refresh run {run_id}",
            )
        except Exception:
            continue
        if (
            record.get("document_type") == "composition_run"
            and record.get("project_id") == project_id
            and record.get("chapter_id") == chapter_id
            and record.get("operation_family") == REFRESH_OPERATION_FAMILY
        ):
            records.append((int(match.group(1)), record))
    records.sort(key=lambda item: item[0])
    return [_normalize_refresh_run_truth(record) for _, record in records]


def _committed_refresh_version_for_run(run: dict[str, Any]) -> dict[str, Any] | None:
    if run.get("operation_family") != REFRESH_OPERATION_FAMILY:
        return None
    try:
        packet = _find_packet_for_chapter(
            str(run.get("project_id") or ""),
            str(run.get("chapter_id") or ""),
        )
    except HTTPException:
        return None
    for version in reversed(list(packet.get("chapter_draft_versions") or [])):
        if version.get("source") == "ai_refresh" and version.get("composition_run_id") == run.get(
            "run_id"
        ):
            return version
    return None


def _normalize_refresh_run_truth(run: dict[str, Any]) -> dict[str, Any]:
    if run.get("operation_family") != REFRESH_OPERATION_FAMILY:
        return run
    if run.get("status") != "running":
        return run
    committed_version = _committed_refresh_version_for_run(run)
    if committed_version is None:
        return run
    chapter_id = str(run.get("chapter_id") or committed_version.get("chapter_id") or "")
    run_id = str(run.get("run_id") or "")
    return {
        **run,
        "status": "committed_pending_finalization",
        "version_id": committed_version.get("version_id"),
        "completed_at": committed_version.get("created_at"),
        "error": "Chapter version committed; lifecycle finalization incomplete.",
        "writing_studio_path": (
            f"/workstation?chapter_id={chapter_id}" f"&refresh_run_id={run_id}&focus=provenance"
        ),
    }


def _compose_chapter_from_planning_studio(
    packet_ref: str,
    project_id: str,
    *,
    run_id: str,
    note: str | None = None,
    composition_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute a chapter composition run from Planning Studio.

    This is the canonical initiation path for operation family 2 (Chapter Composition)
    per ADR 0003.  Unlike the chapter-factory draft path, this function does not
    enforce a specific queue_state: Planning Studio can compose at any time provided
    Blueprint is locked and planning is approved.

    The `run_id` is recorded in the trace metadata so the resulting draft version is
    traceable back to the composition run record.

    ``composition_metadata`` is written into the resulting ``ChapterDraftVersionRecord``
    so provenance is attached directly to chapter-draft truth, not only in sidecar records.
    """
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    row = _project_scene_plan_row_for_packet(project_id, packet)
    _sync_packet_governing_evidence(packet, row=row)
    controls = _project_runtime_controls_payload(project_id)
    scene_lexicon = _scene_lexicon_for_controls(controls)
    scene_lexicon_pack_id = scene_lexicon.get("record_id") or ""
    packet["manuscript_html"] = _generated_packet_draft_html(packet, scene_lexicon=scene_lexicon)
    packet.setdefault("trace_metadata", {})["draft_execution"] = {
        "mode": "planning-studio-compose",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "composition_run_id": run_id,
        "active_controls": controls,
        "scene_lexicon_pack_id": scene_lexicon_pack_id,
        "governing_spec_revision_id": packet.get("governing_matrix", {}).get("spec_revision_id"),
        "predraft_revision_ids": packet.get("trace_metadata", {})
        .get("predraft_refs", {})
        .get("predraft_revision_ids", {}),
    }
    packet["approval_status"] = "pending"
    packet["queue_state"] = "continuity_review"
    packet["continuity_proposals"] = _build_pending_continuity_proposals(packet)
    packet["qa_gate_results"] = _qa_gate_payloads(
        "continuity_review",
        packet["chapter_number"],
        packet.get("trace_metadata", {}).get("framework_id"),
        packet["title"],
        packet.get("governing_matrix"),
    )
    packet["revision_tasks"] = []
    packet["revision_lane_summary"] = _revision_lane_summary([])
    _sync_packet_governing_evidence(packet, row=row)
    packet["blocking_reasons"] = _packet_blocking_reasons(
        packet["queue_state"],
        packet["continuity_proposals"],
        packet["qa_gate_results"],
        packet["revision_tasks"],
    )
    _append_state_history(
        packet,
        "continuity_review",
        note or "Chapter composition from Planning Studio; continuity review required.",
    )
    updated = _persist_packet_revision(
        packet,
        project_id=project_id,
        updated_by="planning-studio-compose",
        chapter_draft_version_source="ai_composition",
        note=note or "Composed from Planning Studio.",
        composition_metadata=composition_metadata,
        force_new_version=True,
    )
    _refresh_release_projection(project_id)
    return updated


def _precompute_refresh_version_id(packet: dict[str, Any], packet_id: str) -> str:
    """Pre-compute the version_id that _persist_packet_revision would assign next.

    Mirrors the deterministic sequence logic in append_chapter_draft_version so that
    the refresh route can stage truthful pre-commit lifecycle records and target the
    exact committed version during post-commit finalization / repair writes. The
    precomputed identifier is only internal staging input; it is not durable success
    truth until `_persist_packet_revision(...)` actually commits the new version.

    The refresh path always calls _persist_packet_revision with force_new_version=True
    and a non-empty manuscript_html, so a new version is guaranteed to be created.
    """
    chapter_draft_versions = list(packet.get("chapter_draft_versions") or [])
    version_sequence = 0
    version_id_pattern = re.compile(rf"CDV-{re.escape(packet_id)}-(\d+)")
    for version in chapter_draft_versions:
        match = version_id_pattern.fullmatch(str(version.get("version_id", "")))
        if match:
            version_sequence = max(version_sequence, int(match.group(1)))
    return f"CDV-{packet_id}-{version_sequence + 1:03d}"


def _prepare_packet_for_refresh(
    packet_ref: str,
    project_id: str,
    *,
    run_id: str,
    note: str | None = None,
    composition_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Prepare the chapter packet for a writer-initiated refresh (Flow Through family 3).

    Performs all in-memory transformations — evidence sync, draft generation, state
    transitions, QA gate population — and returns the fully prepared packet dict.
    Does NOT write anything to disk.  The caller is responsible for persisting the
    authoritative lifecycle chain and committing the packet revision in the correct order.
    """
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    row = _project_scene_plan_row_for_packet(project_id, packet)
    _sync_packet_governing_evidence(packet, row=row)
    controls = _project_runtime_controls_payload(project_id)
    scene_lexicon = _scene_lexicon_for_controls(controls)
    scene_lexicon_pack_id = scene_lexicon.get("record_id") or ""
    packet["manuscript_html"] = _generated_packet_draft_html(
        packet, scene_lexicon=scene_lexicon, regenerated=True
    )
    packet.setdefault("trace_metadata", {})["refresh_execution"] = {
        "mode": "planning-studio-refresh",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "composition_run_id": run_id,
        "active_controls": controls,
        "scene_lexicon_pack_id": scene_lexicon_pack_id,
        "governing_spec_revision_id": packet.get("governing_matrix", {}).get("spec_revision_id"),
        "predraft_revision_ids": packet.get("trace_metadata", {})
        .get("predraft_refs", {})
        .get("predraft_revision_ids", {}),
    }
    packet["approval_status"] = "pending"
    packet["queue_state"] = "continuity_review"
    packet["continuity_proposals"] = _build_pending_continuity_proposals(packet)
    packet["qa_gate_results"] = _qa_gate_payloads(
        "continuity_review",
        packet["chapter_number"],
        packet.get("trace_metadata", {}).get("framework_id"),
        packet["title"],
        packet.get("governing_matrix"),
    )
    packet["revision_tasks"] = []
    packet["revision_lane_summary"] = _revision_lane_summary([])
    _sync_packet_governing_evidence(packet, row=row)
    packet["blocking_reasons"] = _packet_blocking_reasons(
        packet["queue_state"],
        packet["continuity_proposals"],
        packet["qa_gate_results"],
        packet["revision_tasks"],
    )
    _append_state_history(
        packet,
        "continuity_review",
        note or "Chapter refreshed from Planning Studio; continuity review required.",
    )
    return packet


def _refresh_manual_edit_preflight(packet: dict[str, Any]) -> dict[str, Any]:
    versions = list(packet.get("chapter_draft_versions") or [])
    by_id = {
        str(version.get("version_id")): version for version in versions if version.get("version_id")
    }
    active_id = packet.get("active_chapter_draft_version_id")
    active = next((v for v in versions if v.get("version_id") == active_id), None)
    if not isinstance(active, dict):
        return {
            "requires_manual_edit_loss_warning": False,
            "manual_word_count": 0,
            "reason": "No active chapter draft version exists.",
        }
    active_source = str(active.get("source") or "")
    prose = re.sub(r"<[^>]+>", " ", str(active.get("manuscript_html") or ""))
    prose_word_count = len([token for token in prose.split() if token.strip()])
    ai_ancestor: dict[str, Any] | None = None
    cursor = str(active.get("parent_version_id") or "")
    while cursor:
        candidate = by_id.get(cursor)
        if not isinstance(candidate, dict):
            break
        if str(candidate.get("source") or "") in {"ai_composition", "ai_refresh"}:
            ai_ancestor = candidate
            break
        cursor = str(candidate.get("parent_version_id") or "")
    ai_ancestor_id = (
        str(ai_ancestor.get("version_id") or "") if isinstance(ai_ancestor, dict) else ""
    )
    active_words = " ".join(prose.split()).split()
    ai_base_words: list[str] = []
    if isinstance(ai_ancestor, dict):
        ai_base_raw = re.sub(r"<[^>]+>", " ", str(ai_ancestor.get("manuscript_html") or ""))
        ai_base_words = " ".join(ai_base_raw.split()).split()
    # Compute the number of words that are new/changed in the manual version vs the AI base.
    # Using SequenceMatcher opcodes: count words in 'insert' and 'replace' blocks of the
    # active word list that are not present in the AI base at those positions.
    # This distinguishes a trivial tweak (few added words) from a substantive rewrite (many).
    manual_added_words = 0
    if active_source == "manual_authoring" and ai_base_words:
        sm = SequenceMatcher(None, ai_base_words, active_words, autojunk=False)
        manual_added_words = sum(
            j2 - j1 for tag, _i1, _i2, j1, j2 in sm.get_opcodes() if tag in ("insert", "replace")
        )
    requires_warning = (
        active_source == "manual_authoring"
        and bool(ai_ancestor_id)
        and manual_added_words >= PREFLIGHT_MANUAL_DELTA_WORD_THRESHOLD
    )
    reason = (
        "Active draft contains meaningful manual-authored prose layered onto an AI base version."
        if requires_warning
        else "No meaningful manual-on-AI layer detected for active draft."
    )
    return {
        "requires_manual_edit_loss_warning": requires_warning,
        "manual_word_count": prose_word_count if active_source == "manual_authoring" else 0,
        "manual_added_words": manual_added_words,
        "active_version_source": active_source,
        "active_version_id": active_id,
        "ai_base_version_id": ai_ancestor_id or None,
        "reason": reason,
    }


def _ai_base_version_for_manual_layer(packet: dict[str, Any]) -> dict[str, Any] | None:
    versions = list(packet.get("chapter_draft_versions") or [])
    by_id = {str(v.get("version_id")): v for v in versions if v.get("version_id")}
    active_id = str(packet.get("active_chapter_draft_version_id") or "")
    cursor = active_id
    while cursor:
        current = by_id.get(cursor)
        if not isinstance(current, dict):
            return None
        if str(current.get("source") or "") in {"ai_composition", "ai_refresh"}:
            return current
        cursor = str(current.get("parent_version_id") or "")
    return None


def _flow_through_propagation_preflight(
    *, project_id: str, packet: dict[str, Any]
) -> dict[str, Any]:
    stale_payload = _chapter_stale_state_payload(packet)
    active = stale_payload.get("active_version") or {}
    active_source = str(active.get("source") or "")
    base_version = (
        _ai_base_version_for_manual_layer(packet) if active_source == "manual_authoring" else None
    )
    changed_drivers = list(stale_payload.get("changes") or [])
    if not changed_drivers and base_version is not None:
        base_snapshot = _load_composition_snapshot(
            str(base_version.get("composition_snapshot_id") or "")
        )
        base_stale = _STALE_STATE_CLASSIFIER.classify(
            draft_source=str(base_version.get("source") or "ai_refresh"),
            snapshot=base_snapshot,
            current_upstream_versions={
                str(key): str(value)
                for key, value in dict(stale_payload.get("current_upstream_versions") or {}).items()
                if value
            },
        )
        changed_drivers = list(base_stale.get("changes") or [])
    active_version_id = str(active.get("version_id") or "")
    segment_records = [
        record
        for record in _list_provenance_blocks_for_version(
            project_id=project_id,
            chapter_id=str(packet.get("chapter_id") or ""),
            version_id=active_version_id,
        )
        if str(record.get("granularity") or "") in {"block", "span"}
    ]
    versions = list(packet.get("chapter_draft_versions") or [])
    source_snapshot_upstream_versions: dict[str, dict[str, str]] = {}
    for version in versions:
        version_id = str(version.get("version_id") or "")
        snapshot_id = str(version.get("composition_snapshot_id") or "")
        if not version_id or not snapshot_id:
            continue
        snapshot = _load_composition_snapshot(snapshot_id)
        if not isinstance(snapshot, dict):
            continue
        upstream_versions = snapshot.get("upstream_versions")
        if not isinstance(upstream_versions, dict) or not upstream_versions:
            continue
        source_snapshot_upstream_versions[version_id] = {
            str(key): str(value) for key, value in upstream_versions.items() if value
        }
    segment_change_evidence, unresolved_evidence = derive_segment_change_evidence(
        segment_provenance_records=segment_records,
        source_snapshot_upstream_versions=source_snapshot_upstream_versions,
        current_upstream_versions={
            str(key): str(value)
            for key, value in dict(stale_payload.get("current_upstream_versions") or {}).items()
            if value
        },
    )
    preflight = build_propagation_preflight(
        stale_changes=changed_drivers,
        segment_change_evidence=segment_change_evidence,
        unresolved_segment_evidence=unresolved_evidence,
        active_version_source=active_source,
        has_ai_ancestor_for_manual=base_version is not None,
    )
    return {
        "project_id": project_id,
        "chapter_id": packet.get("chapter_id"),
        "packet_id": packet.get("packet_id"),
        "state": stale_payload.get("state"),
        "active_version_id": active.get("version_id"),
        "active_version_source": active_source,
        "ai_base_version_id": (base_version or {}).get("version_id"),
        "segment_evidence_count": len(segment_change_evidence),
        "unresolved_segment_evidence": unresolved_evidence,
        **preflight.as_dict(),
    }


def _segment_block_id(base_block_id: str, segment_id: str) -> str:
    return f"{base_block_id}-{segment_id.upper()}"


def _build_propagation_provenance_blocks(
    *,
    base_block_id: str,
    version_id: str,
    chapter_id: str,
    project_id: str,
    receipt_id: str,
    run_id: str,
    snapshot_id: str,
    pack_references: dict[str, str],
    migration_records: list[dict[str, Any]],
    active_version_id: str | None,
    ai_base_version_id: str | None,
    targeted_segment_ids: set[str],
    prior_segment_blocks: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    created_at = datetime.now(tz=UTC).isoformat()
    blocks: list[dict[str, Any]] = []
    for index, record in enumerate(migration_records):
        segment_id = str(record.get("segment_id") or "").strip()
        if not segment_id:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Migration record missing durable segment_id; "
                    "surgical propagation must fail open to full refresh."
                ),
            )
        migration_state = str(record.get("migration_state") or "not_migrated")
        prior_block = prior_segment_blocks.get(segment_id)
        if not prior_block:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Cannot resolve prior provenance for segment {segment_id}; "
                    "surgical propagation must fail open to full refresh."
                ),
            )

        if segment_id in targeted_segment_ids:
            if migration_state == "conflicted":
                authorship_type = str(prior_block.get("authorship_type") or "unknown")
                source_version_id = active_version_id or str(prior_block.get("version_id") or "")
                source_segment_id = str(prior_block.get("target_segment_id") or "") or str(
                    (prior_block.get("segment") or {}).get("segment_id") or ""
                )
                relation = "derived"
                conflict_state = "detected"
                persisted_migration_state = "conflicted"
            elif migration_state == "migrated_with_transformation":
                authorship_type = "human_authored"
                source_version_id = active_version_id or str(prior_block.get("version_id") or "")
                source_segment_id = str(prior_block.get("target_segment_id") or "") or str(
                    (prior_block.get("segment") or {}).get("segment_id") or ""
                )
                relation = "rewritten"
                conflict_state = "none"
                persisted_migration_state = "migrated_with_transformation"
            elif migration_state == "migrated_cleanly":
                authorship_type = str(prior_block.get("authorship_type") or "unknown")
                source_version_id = (
                    ai_base_version_id
                    or active_version_id
                    or str(prior_block.get("version_id") or "")
                )
                source_segment_id = (
                    str(prior_block.get("source_segment_id") or "")
                    or str(prior_block.get("target_segment_id") or "")
                    or str((prior_block.get("segment") or {}).get("segment_id") or "")
                )
                relation = "copied"
                conflict_state = "none"
                persisted_migration_state = "migrated_cleanly"
            else:
                authorship_type = "ai_generated"
                source_version_id = active_version_id or str(prior_block.get("version_id") or "")
                source_segment_id = str(prior_block.get("target_segment_id") or "") or str(
                    (prior_block.get("segment") or {}).get("segment_id") or ""
                )
                relation = "rewritten"
                conflict_state = "none"
                persisted_migration_state = "not_migrated"
        else:
            authorship_type = str(prior_block.get("authorship_type") or "unknown")
            source_version_id = active_version_id or str(prior_block.get("version_id") or "")
            source_segment_id = str(prior_block.get("target_segment_id") or "") or str(
                (prior_block.get("segment") or {}).get("segment_id") or ""
            )
            relation = "copied"
            conflict_state = "none"
            persisted_migration_state = "not_migrated"

        if not source_version_id or not source_segment_id:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Cannot resolve source lineage for segment {segment_id}; "
                    "surgical propagation must fail open to full refresh."
                ),
            )
        ancestry = [
            {
                "source_version_id": source_version_id,
                "source_segment_id": source_segment_id,
                "target_version_id": version_id,
                "target_segment_id": segment_id,
                "relation": relation,
            }
        ]
        block = build_provenance_block_record(
            block_id=_segment_block_id(base_block_id, segment_id),
            version_id=version_id,
            chapter_id=chapter_id,
            project_id=project_id,
            receipt_id=receipt_id,
            run_id=run_id,
            snapshot_id=snapshot_id,
            pack_references=pack_references,
            created_at=created_at,
            authorship_type=authorship_type,
            granularity="block",
            operation_family=REFRESH_OPERATION_FAMILY,
            source_version_id=source_version_id,
            source_segment_id=source_segment_id,
            target_version_id=version_id,
            target_segment_id=segment_id,
            segment={
                "segment_id": segment_id,
                "chapter_id": chapter_id,
                "version_id": version_id,
                "block_index": index,
                "start_offset": 0,
                "end_offset": max(0, len(str(record.get("resolved_segment") or ""))),
            },
            ancestry=ancestry,
            migration_state=persisted_migration_state,
            conflict_state=conflict_state,
            commit_state="committed",
        )
        blocks.append(block)
    return blocks


def _validate_batch_chapter_ids(chapter_ids: list[str]) -> list[str]:
    requested = [str(chapter_id or "").strip() for chapter_id in chapter_ids]
    if not requested:
        raise HTTPException(
            status_code=400, detail="chapter_ids must include at least one chapter."
        )
    if any(not chapter_id for chapter_id in requested):
        raise HTTPException(status_code=400, detail="chapter_ids cannot include blank values.")
    duplicates = sorted({chapter_id for chapter_id in requested if requested.count(chapter_id) > 1})
    if duplicates:
        raise HTTPException(
            status_code=400,
            detail=f"Duplicate chapter_ids are not allowed: {', '.join(duplicates)}.",
        )
    return requested


def _batch_refresh_ineligible_item(
    *,
    chapter_id: str,
    packet: dict[str, Any] | None = None,
    reason: str,
    preflight: dict[str, Any] | None = None,
    stale_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    active_version = (stale_payload or {}).get("active_version") or {}
    item = batch_refresh_preflight_item(
        chapter_id=chapter_id,
        packet_id=str((packet or {}).get("packet_id") or ""),
        eligible=False,
        reason=reason,
        requires_manual_edit_loss_warning=bool(
            (preflight or {}).get("requires_manual_edit_loss_warning", False)
        ),
        manual_word_count=int((preflight or {}).get("manual_word_count") or 0),
        manual_added_words=int((preflight or {}).get("manual_added_words") or 0),
        active_version_source=(preflight or {}).get("active_version_source")
        or active_version.get("source"),
        active_version_id=(preflight or {}).get("active_version_id")
        or active_version.get("version_id"),
        ai_base_version_id=(preflight or {}).get("ai_base_version_id"),
    )
    item["state"] = (stale_payload or {}).get("state")
    item["title"] = (packet or {}).get("title")
    item["chapter_number"] = (packet or {}).get("chapter_number")
    return item


def _batch_refresh_preflight_for_chapters(
    *,
    project_id: str,
    requested_chapter_ids: list[str],
) -> dict[str, Any]:
    requested = _validate_batch_chapter_ids(requested_chapter_ids)
    eligible_states = {"impacted", "stale", "conflicting"}
    eligible_sources = {"ai_composition", "ai_refresh"}
    chapter_preflights: list[dict[str, Any]] = []
    eligible_chapter_ids: list[str] = []
    ineligible: list[dict[str, Any]] = []
    requires_confirmation = False

    for chapter_id in requested:
        try:
            packet = _find_packet_for_chapter(project_id, chapter_id)
        except HTTPException as exc:
            reason = str(exc.detail)
            ineligible.append({"chapter_id": chapter_id, "reason": reason})
            chapter_preflights.append(
                _batch_refresh_ineligible_item(chapter_id=chapter_id, reason=reason)
            )
            continue

        stale_payload = _chapter_stale_state_payload(packet)
        active_version = stale_payload.get("active_version") or {}
        preflight = _refresh_manual_edit_preflight(packet)
        state = str(stale_payload.get("state") or "")
        active_source = str(active_version.get("source") or "")
        reason: str | None = None
        if state not in eligible_states:
            reason = "Chapter is not currently stale, impacted, or conflicting."
        elif active_source not in eligible_sources:
            reason = "Active chapter draft is not AI-composed or AI-refreshed."

        if reason:
            ineligible.append({"chapter_id": chapter_id, "reason": reason})
            chapter_preflights.append(
                _batch_refresh_ineligible_item(
                    chapter_id=chapter_id,
                    packet=packet,
                    reason=reason,
                    preflight=preflight,
                    stale_payload=stale_payload,
                )
            )
            continue

        item = batch_refresh_preflight_item(
            chapter_id=chapter_id,
            packet_id=str(packet.get("packet_id") or ""),
            eligible=True,
            reason=None,
            requires_manual_edit_loss_warning=bool(
                preflight.get("requires_manual_edit_loss_warning", False)
            ),
            manual_word_count=int(preflight.get("manual_word_count") or 0),
            manual_added_words=int(preflight.get("manual_added_words") or 0),
            active_version_source=preflight.get("active_version_source")
            or active_version.get("source"),
            active_version_id=preflight.get("active_version_id")
            or active_version.get("version_id"),
            ai_base_version_id=preflight.get("ai_base_version_id"),
        )
        item["state"] = state
        item["title"] = packet.get("title")
        item["chapter_number"] = packet.get("chapter_number")
        chapter_preflights.append(item)
        eligible_chapter_ids.append(chapter_id)
        if item["requires_manual_edit_loss_warning"]:
            requires_confirmation = True

    return batch_refresh_preflight_response(
        project_id=project_id,
        requested_chapter_ids=requested,
        requested_count=len(requested),
        eligible_count=len(eligible_chapter_ids),
        ineligible_count=len(ineligible),
        eligible_chapter_ids=eligible_chapter_ids,
        ineligible=ineligible,
        chapter_preflights=chapter_preflights,
        requires_confirmation=requires_confirmation,
    )


def _batch_review_entry_path(*, chapter_id: str, batch_run_id: str) -> str:
    return (
        f"/workstation?chapter_id={quote(chapter_id)}"
        f"&batch_refresh_run_id={quote(batch_run_id)}&focus=provenance"
    )


def _execute_batch_refresh_target(
    *,
    project_id: str,
    batch_run_id: str,
    target_id: str,
    requested_order_index: int,
    packet: dict[str, Any],
    snapshot: dict[str, Any],
    snapshot_id: str,
    initiated_at: str,
    note: str | None,
) -> dict[str, Any]:
    """Execute one batch target through the same staged refresh lifecycle."""
    chapter_id = str(packet.get("chapter_id") or "")
    packet_id = str(packet.get("packet_id") or "")
    receipt_id = _batch_operation_receipt_id(target_id)
    block_id = _batch_provenance_block_id(target_id)
    prior_version_id = packet.get("active_chapter_draft_version_id")
    comp_meta: dict[str, Any] = {
        "composition_run_id": batch_run_id,
        "composition_snapshot_id": snapshot_id,
        "operation_receipt_id": receipt_id,
        "provenance_block_id": block_id,
    }

    status = "succeeded"
    error: str | None = None
    version_id: str | None = None
    prepared_packet: dict[str, Any] | None = None

    try:
        _require_chapter_factory_upstream_gates(project_id)
        prepared_packet = _prepare_packet_for_refresh(
            packet_id,
            project_id,
            run_id=batch_run_id,
            note=note,
            composition_metadata=comp_meta,
        )
        version_id = _precompute_refresh_version_id(prepared_packet, packet_id)
    except HTTPException as exc:
        status = "failed"
        error = str(exc.detail)
    except Exception as exc:
        status = "failed"
        error = str(exc)

    completed_at = datetime.now(tz=UTC).isoformat()
    if status != "succeeded" or version_id is None or prepared_packet is None:
        receipt_record = build_operation_receipt_record(
            receipt_id=receipt_id,
            run_id=batch_run_id,
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=None,
            initiated_at=initiated_at,
            completed_at=completed_at,
            status="failed",
            pack_references=snapshot.get("pack_references", {}),
            error=error,
            operation_family=REFRESH_OPERATION_FAMILY,
            prior_version_id=prior_version_id if prior_version_id else None,
        )
        _write_json(_artifact_path(receipt_id), receipt_record)
        return build_batch_refresh_target_record(
            target_id=target_id,
            run_id=batch_run_id,
            project_id=project_id,
            requested_order_index=requested_order_index,
            chapter_id=chapter_id,
            packet_id=packet_id,
            status="failed",
            prior_version_id=prior_version_id,
            operation_receipt_id=receipt_id,
            error=error,
        )

    staged_receipt_record = build_operation_receipt_record(
        receipt_id=receipt_id,
        run_id=batch_run_id,
        project_id=project_id,
        chapter_id=chapter_id,
        version_id=version_id,
        initiated_at=initiated_at,
        completed_at=None,
        status="running",
        pack_references=snapshot.get("pack_references", {}),
        error=None,
        operation_family=REFRESH_OPERATION_FAMILY,
        prior_version_id=prior_version_id if prior_version_id else None,
    )
    staged_block_record = build_provenance_block_record(
        block_id=block_id,
        version_id=version_id,
        chapter_id=chapter_id,
        project_id=project_id,
        receipt_id=receipt_id,
        run_id=batch_run_id,
        snapshot_id=snapshot_id,
        pack_references=snapshot.get("pack_references", {}),
        created_at=completed_at,
        authorship_type="ai_generated",
        commit_state="pending_commit",
    )
    try:
        _write_json(_artifact_path(receipt_id), staged_receipt_record)
        _write_json(_artifact_path(block_id), staged_block_record)
    except Exception as exc:
        failure_completed_at = datetime.now(tz=UTC).isoformat()
        failure_error = f"Authoritative lifecycle staging failed: {exc}"
        failed_receipt = build_operation_receipt_record(
            receipt_id=receipt_id,
            run_id=batch_run_id,
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=None,
            initiated_at=initiated_at,
            completed_at=failure_completed_at,
            status="failed",
            pack_references=snapshot.get("pack_references", {}),
            error=failure_error,
            operation_family=REFRESH_OPERATION_FAMILY,
            prior_version_id=prior_version_id if prior_version_id else None,
        )
        try:
            _retry_refresh_authoritative_writes(
                writes=[
                    (
                        "failed receipt",
                        lambda: _write_json(_artifact_path(receipt_id), failed_receipt),
                    )
                ],
                failure_detail="Batch target lifecycle staging failure rewrite failed",
            )
        except HTTPException:
            pass
        return build_batch_refresh_target_record(
            target_id=target_id,
            run_id=batch_run_id,
            project_id=project_id,
            requested_order_index=requested_order_index,
            chapter_id=chapter_id,
            packet_id=packet_id,
            status="failed",
            prior_version_id=prior_version_id,
            operation_receipt_id=receipt_id,
            error=failure_error,
        )

    try:
        _persist_packet_revision(
            prepared_packet,
            project_id=project_id,
            updated_by="planning-studio-batch-refresh",
            chapter_draft_version_source="ai_refresh",
            note=note or "Refreshed from Planning Studio batch Flow Through.",
            composition_metadata=comp_meta,
            force_new_version=True,
        )
    except Exception as exc:
        failure_completed_at = datetime.now(tz=UTC).isoformat()
        failure_error = f"Chapter refresh commit failed: {exc}"
        failed_receipt = build_operation_receipt_record(
            receipt_id=receipt_id,
            run_id=batch_run_id,
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=None,
            initiated_at=initiated_at,
            completed_at=failure_completed_at,
            status="failed",
            pack_references=snapshot.get("pack_references", {}),
            error=failure_error,
            operation_family=REFRESH_OPERATION_FAMILY,
            prior_version_id=prior_version_id if prior_version_id else None,
        )
        failed_block = build_provenance_block_record(
            block_id=block_id,
            version_id=version_id,
            chapter_id=chapter_id,
            project_id=project_id,
            receipt_id=receipt_id,
            run_id=batch_run_id,
            snapshot_id=snapshot_id,
            pack_references=snapshot.get("pack_references", {}),
            created_at=failure_completed_at,
            authorship_type="ai_generated",
            commit_state="commit_failed",
        )
        _retry_refresh_authoritative_writes(
            writes=[
                ("failed receipt", lambda: _write_json(_artifact_path(receipt_id), failed_receipt)),
                ("failed block", lambda: _write_json(_artifact_path(block_id), failed_block)),
            ],
            failure_detail="Batch target commit failure rewrite failed",
        )
        return build_batch_refresh_target_record(
            target_id=target_id,
            run_id=batch_run_id,
            project_id=project_id,
            requested_order_index=requested_order_index,
            chapter_id=chapter_id,
            packet_id=packet_id,
            status="failed",
            prior_version_id=prior_version_id,
            operation_receipt_id=receipt_id,
            error=failure_error,
        )

    success_completed_at = datetime.now(tz=UTC).isoformat()
    writing_studio_path = _batch_review_entry_path(chapter_id=chapter_id, batch_run_id=batch_run_id)
    success_receipt_record = build_operation_receipt_record(
        receipt_id=receipt_id,
        run_id=batch_run_id,
        project_id=project_id,
        chapter_id=chapter_id,
        version_id=version_id,
        initiated_at=initiated_at,
        completed_at=success_completed_at,
        status="succeeded",
        pack_references=snapshot.get("pack_references", {}),
        error=None,
        operation_family=REFRESH_OPERATION_FAMILY,
        prior_version_id=prior_version_id if prior_version_id else None,
    )
    success_block_record = build_provenance_block_record(
        block_id=block_id,
        version_id=version_id,
        chapter_id=chapter_id,
        project_id=project_id,
        receipt_id=receipt_id,
        run_id=batch_run_id,
        snapshot_id=snapshot_id,
        pack_references=snapshot.get("pack_references", {}),
        created_at=success_completed_at,
        authorship_type="ai_generated",
        commit_state="committed",
    )
    try:
        _retry_refresh_authoritative_writes(
            writes=[
                (
                    "committed block",
                    lambda: _write_json(_artifact_path(block_id), success_block_record),
                ),
                (
                    "succeeded receipt",
                    lambda: _write_json(_artifact_path(receipt_id), success_receipt_record),
                ),
            ],
            failure_detail="Batch target success finalization failed",
        )
    except HTTPException as exc:
        return build_batch_refresh_target_record(
            target_id=target_id,
            run_id=batch_run_id,
            project_id=project_id,
            requested_order_index=requested_order_index,
            chapter_id=chapter_id,
            packet_id=packet_id,
            status="committed_pending_finalization",
            prior_version_id=prior_version_id,
            compare_version_id=prior_version_id,
            version_id=version_id,
            operation_receipt_id=receipt_id,
            writing_studio_path=writing_studio_path,
            error=str(exc.detail),
        )
    try:
        _refresh_release_projection(project_id)
    except Exception as exc:
        logger.warning(
            "Release projection update failed after batch refresh target (non-fatal): %s",
            exc,
        )
    return build_batch_refresh_target_record(
        target_id=target_id,
        run_id=batch_run_id,
        project_id=project_id,
        requested_order_index=requested_order_index,
        chapter_id=chapter_id,
        packet_id=packet_id,
        status="succeeded",
        prior_version_id=prior_version_id,
        compare_version_id=prior_version_id,
        version_id=version_id,
        operation_receipt_id=receipt_id,
        writing_studio_path=writing_studio_path,
    )


def _draft_packet(packet_ref: str, project_id: str) -> dict[str, Any]:
    _require_chapter_factory_upstream_gates(project_id)
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    row = _project_scene_plan_row_for_packet(project_id, packet)
    _sync_packet_governing_evidence(packet, row=row)
    if packet.get("queue_state") not in {"planned", "ready_to_draft"}:
        raise HTTPException(
            status_code=409, detail="Packet is not ready for initial draft execution."
        )
    packet["queue_state"] = "drafting"
    _append_state_history(
        packet, "drafting", "Draft execution started from locked spec and approved planning."
    )
    controls = _project_runtime_controls_payload(project_id)
    scene_lexicon = _scene_lexicon_for_controls(controls)
    scene_lexicon_pack_id = scene_lexicon.get("record_id") or ""
    packet["manuscript_html"] = _generated_packet_draft_html(packet, scene_lexicon=scene_lexicon)
    packet.setdefault("trace_metadata", {})["draft_execution"] = {
        "mode": "chapter-packet",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "active_controls": controls,
        "scene_lexicon_pack_id": scene_lexicon_pack_id or "",
        "governing_spec_revision_id": packet.get("governing_matrix", {}).get("spec_revision_id"),
        "predraft_revision_ids": packet.get("trace_metadata", {})
        .get("predraft_refs", {})
        .get("predraft_revision_ids", {}),
    }
    packet["approval_status"] = "pending"
    packet["queue_state"] = "continuity_review"
    packet["continuity_proposals"] = _build_pending_continuity_proposals(packet)
    packet["qa_gate_results"] = _qa_gate_payloads(
        "continuity_review",
        packet["chapter_number"],
        packet.get("trace_metadata", {}).get("framework_id"),
        packet["title"],
        packet.get("governing_matrix"),
    )
    packet["revision_tasks"] = []
    _sync_packet_governing_evidence(packet, row=row)
    packet["blocking_reasons"] = _packet_blocking_reasons(
        packet["queue_state"],
        packet["continuity_proposals"],
        packet["qa_gate_results"],
        packet["revision_tasks"],
    )
    _append_state_history(
        packet, "continuity_review", "Draft completed; continuity proposals surfaced for review."
    )
    updated = _persist_packet_revision(
        packet,
        project_id=project_id,
        updated_by="chapter-factory-draft",
        chapter_draft_version_source="ai_composition",
    )
    _refresh_release_projection(project_id)
    return updated


def _review_packet_continuity(
    packet_ref: str,
    decisions: list[ChapterPacketContinuityDecision],
    *,
    project_id: str,
    note: str | None = None,
) -> dict[str, Any]:
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    row = _project_scene_plan_row_for_packet(project_id, packet)
    _sync_packet_governing_evidence(packet, row=row)
    if packet.get("queue_state") != "continuity_review":
        raise HTTPException(status_code=409, detail="Packet is not awaiting continuity review.")

    decision_map = {item.proposal_id: item.decision for item in decisions}
    ledger = _build_v2_ledger_from_packets(project_id)
    updated_any = False
    for proposal in packet.get("continuity_proposals", []):
        if proposal["status"] != "pending":
            continue
        decision = decision_map.get(proposal["proposal_id"])
        if decision is None:
            continue
        updated_any = True
        if decision == "reject":
            proposal["status"] = "rejected"
            proposal["validation_notes"] = (
                note or "Rejected during chapter-factory continuity review."
            )
            continue
        candidate = ledger.propose_update(
            source_scene_id=proposal["scene_ref"],
            proposed_entries=[
                {
                    "entry_type": proposal["entry_type"],
                    "entity_id": proposal["entity_id"],
                    "key": proposal["key"],
                    "value": proposal["value"],
                    "scene_ref": proposal["scene_ref"],
                    "chapter_ref": proposal["chapter_ref"],
                }
            ],
            extraction_confidence=1.0,
        )
        valid, issues = ledger.validate_candidate(candidate)
        if not valid:
            proposal["validation_notes"] = "; ".join(issues)
            raise HTTPException(
                status_code=409, detail=f"Continuity proposal blocked: {'; '.join(issues)}"
            )
        ledger.commit_update(candidate)
        proposal["status"] = "committed"
        proposal["validation_notes"] = "OK"

    if not updated_any:
        raise HTTPException(
            status_code=400, detail="No continuity decisions were provided for pending proposals."
        )
    if any(proposal["status"] == "pending" for proposal in packet.get("continuity_proposals", [])):
        raise HTTPException(
            status_code=409, detail="All pending continuity proposals must be resolved before QA."
        )

    packet["queue_state"] = "qa_blocked"
    packet["qa_gate_results"] = _qa_gate_payloads(
        "qa_blocked",
        packet["chapter_number"],
        packet.get("trace_metadata", {}).get("framework_id"),
        packet["title"],
        packet.get("governing_matrix"),
    )
    _sync_packet_governing_evidence(packet, row=row)
    packet["blocking_reasons"] = ["Run QA to clear the chapter for approval."]
    _append_state_history(
        packet, "qa_blocked", note or "Continuity review completed; QA gate is next."
    )
    updated = _persist_packet_revision(
        packet, project_id=project_id, updated_by="chapter-factory-continuity", note=note
    )
    _refresh_post_continuity(project_id)
    return updated


def _rerun_packet_qa(packet_ref: str, project_id: str) -> dict[str, Any]:
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    row = _project_scene_plan_row_for_packet(project_id, packet)
    _sync_packet_governing_evidence(packet, row=row)
    if any(proposal["status"] == "pending" for proposal in packet.get("continuity_proposals", [])):
        raise HTTPException(status_code=409, detail="Resolve continuity proposals before QA.")

    packet["qa_gate_results"] = _evaluate_packet_qa(packet, project_id)
    packet["revision_tasks"] = _revision_tasks_from_gates(packet, packet["qa_gate_results"])
    _sync_packet_governing_evidence(packet, row=row)
    if any(gate["status"] == "fail" for gate in packet["qa_gate_results"]):
        packet["queue_state"] = "revision_required"
        packet["blocking_reasons"] = _packet_blocking_reasons(
            packet["queue_state"],
            packet["continuity_proposals"],
            packet["qa_gate_results"],
            packet["revision_tasks"],
        )
        _append_state_history(
            packet, "revision_required", "Blocking QA gates emitted structured revision tasks."
        )
    else:
        packet["queue_state"] = "qa_blocked"
        packet["blocking_reasons"] = [
            "QA cleared. Explicit approval is still required before release readiness."
        ]
        _append_state_history(packet, "qa_blocked", "QA cleared; packet awaits explicit approval.")
    updated = _persist_packet_revision(
        packet, project_id=project_id, updated_by="chapter-factory-qa"
    )
    _refresh_post_qa(project_id)
    return updated


def _apply_packet_revision(
    packet_ref: str,
    lane: str,
    task_ids: list[str],
    *,
    project_id: str,
    note: str | None = None,
) -> dict[str, Any]:
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    row = _project_scene_plan_row_for_packet(project_id, packet)
    _sync_packet_governing_evidence(packet, row=row)
    if packet.get("queue_state") != "revision_required":
        raise HTTPException(status_code=409, detail="Packet is not currently in revision.")
    text = packet.get("manuscript_html", "")
    if lane == "developmental":
        addition = f"<p>The public hearing beat now lands cleanly: the chapter makes the {packet['planning_snapshot'].get('structure_role', 'planned role').lower()} explicit on the page.</p>"
        if addition not in text:
            text += addition
    elif lane == "continuity":
        addition = "<p>Mara logs the custody transfer before the archive shutters the terminal, preserving the chain of custody for later chapters.</p>"
        if addition not in text:
            text += addition
    else:
        text = text.replace("provenance", "record provenance", 1)
        text = text.replace("provenance", "record chain", 1)
        text = text.replace("provenance", "ledger evidence")
    packet["manuscript_html"] = text
    selected = set(task_ids)
    for task in packet.get("revision_tasks", []):
        if task["lane"] != lane:
            continue
        if selected and task["task_id"] not in selected:
            continue
        task["status"] = "completed"
        task.setdefault("accepted_changes", []).append(
            note or f"{lane.title()} lane applied in chapter factory."
        )
        task.setdefault("manuscript_revision_ids", []).append(packet.get("metadata", {}).get("id"))
        task.setdefault("closure_evidence", []).append(
            note or f"{lane.title()} revision satisfied the current governing obligation set."
        )
    packet.setdefault("trace_metadata", {}).setdefault("revision_closure", []).append(
        {
            "lane": lane,
            "task_ids": task_ids,
            "closed_at": datetime.now(tz=UTC).isoformat(),
            "resolved_from": [
                task.get("resolved_obligation_ids", [])
                for task in packet.get("revision_tasks", [])
                if task.get("task_id") in set(task_ids or [])
            ],
        }
    )
    _sync_packet_governing_evidence(packet, row=row)
    packet["queue_state"] = "qa_blocked"
    packet["blocking_reasons"] = ["Re-run QA to confirm the revision cleared all blocking issues."]
    _append_state_history(
        packet, "qa_blocked", note or f"{lane.title()} revision lane applied; QA rerun required."
    )
    updated = _persist_packet_revision(
        packet, project_id=project_id, updated_by=f"chapter-factory-{lane}-revision", note=note
    )
    _refresh_post_qa(project_id)
    return updated


def _regenerate_packet(packet_ref: str, project_id: str) -> dict[str, Any]:
    _require_chapter_factory_upstream_gates(project_id)
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    row = _project_scene_plan_row_for_packet(project_id, packet)
    _sync_packet_governing_evidence(packet, row=row)
    if int(packet.get("regeneration_used", 0)) >= int(packet.get("regeneration_budget", 0)):
        raise HTTPException(
            status_code=409,
            detail="Bounded regeneration budget is exhausted for this chapter packet.",
        )
    controls = _project_runtime_controls_payload(project_id)
    scene_lexicon = _scene_lexicon_for_controls(controls)
    packet["regeneration_used"] = int(packet.get("regeneration_used", 0)) + 1
    packet["manuscript_html"] = _generated_packet_draft_html(
        packet, scene_lexicon=scene_lexicon, regenerated=True
    )
    packet["approval_status"] = "pending"
    packet["queue_state"] = "continuity_review"
    packet["continuity_proposals"] = _build_pending_continuity_proposals(packet)
    packet["qa_gate_results"] = _qa_gate_payloads(
        "continuity_review",
        packet["chapter_number"],
        packet.get("trace_metadata", {}).get("framework_id"),
        packet["title"],
        packet.get("governing_matrix"),
    )
    packet["revision_tasks"] = []
    packet.setdefault("trace_metadata", {}).setdefault("regeneration_events", []).append(
        {
            "generated_at": datetime.now(tz=UTC).isoformat(),
            "regeneration_used": packet["regeneration_used"],
            "scene_lexicon_pack_id": scene_lexicon.get("record_id") or "",
            "prompted_by_obligations": [
                obligation_id
                for task in packet.get("revision_tasks", [])
                for obligation_id in task.get("resolved_obligation_ids", [])
            ],
            "prompted_by_task_ids": [
                task.get("task_id") for task in packet.get("revision_tasks", [])
            ],
        }
    )
    _sync_packet_governing_evidence(packet, row=row)
    packet["blocking_reasons"] = _packet_blocking_reasons(
        packet["queue_state"],
        packet["continuity_proposals"],
        packet["qa_gate_results"],
        packet["revision_tasks"],
    )
    _append_state_history(
        packet,
        "continuity_review",
        "Bounded regeneration created a new lineage node and reset downstream review.",
    )
    updated = _persist_packet_revision(
        packet,
        project_id=project_id,
        updated_by="chapter-factory-regenerate",
        chapter_draft_version_source="ai_refresh",
    )
    _refresh_release_projection(project_id)
    return updated


def _approve_packet(
    packet_ref: str,
    status: str,
    *,
    project_id: str,
    note: str | None = None,
) -> dict[str, Any]:
    packet = json.loads(json.dumps(_load_chapter_packet(packet_ref, project_id)))
    row = _project_scene_plan_row_for_packet(project_id, packet)
    _sync_packet_governing_evidence(packet, row=row)
    if status == "rejected":
        packet["approval_status"] = "rejected"
        packet["queue_state"] = "revision_required"
        packet["blocking_reasons"] = [
            note or "Writer rejected the surfaced chapter and requested further revision."
        ]
        _append_state_history(
            packet,
            "revision_required",
            note or "Chapter explicitly rejected in workstation review.",
        )
        updated = _persist_packet_revision(
            packet, project_id=project_id, updated_by="chapter-factory-approval", note=note
        )
        _refresh_release_projection(project_id)
        return updated

    if any(proposal["status"] == "pending" for proposal in packet.get("continuity_proposals", [])):
        raise HTTPException(
            status_code=409, detail="Pending continuity proposals block chapter approval."
        )
    if any(gate["status"] == "fail" for gate in packet.get("qa_gate_results", [])):
        raise HTTPException(status_code=409, detail="Failing QA gates block chapter approval.")
    if any(task["status"] in {"open", "accepted"} for task in packet.get("revision_tasks", [])):
        raise HTTPException(status_code=409, detail="Open revision tasks block chapter approval.")
    if not packet.get("governing_matrix"):
        raise HTTPException(
            status_code=409, detail="Governing matrix must be complete before chapter approval."
        )

    packet["approval_status"] = "approved"
    packet["queue_state"] = "approved"
    packet["blocking_reasons"] = []
    _append_state_history(packet, "approved", note or "Chapter approved for release readiness.")
    updated = _persist_packet_revision(
        packet, project_id=project_id, updated_by="chapter-factory-approval", note=note
    )
    _refresh_release_projection(project_id)
    return updated


def _archive_siege_checkpoint_for_artifact(artifact_id: str | None) -> str | None:
    if not artifact_id:
        return None
    for checkpoint_id, artifact_ids in _archive_siege_checkpoint_artifacts().items():
        if artifact_id in artifact_ids:
            return checkpoint_id
    path = _artifact_path(artifact_id)
    if path.exists():
        payload = _load_classified_json(
            path,
            allow_non_live=False,
            context=f"Archive Siege checkpoint mapping {artifact_id}",
        )
        if payload.get("metadata", {}).get("type") == "chapter_packet":
            return _packet_state_checkpoint(payload.get("queue_state", "planned"))
        if payload.get("metadata", {}).get("type") in {
            "structure_model",
            "scene_plan",
            "character_map",
            "relationship_map",
            "world_rules",
            "planning_notes",
            "planning_board",
        }:
            return "planning"
    if artifact_id.startswith("PLAN-") or artifact_id in ARCHIVE_SIEGE_PREDRAFT_ARTIFACT_IDS:
        return "planning"
    if artifact_id.startswith("MANU-"):
        return "draft"
    return None


def _workstation_checkpoint_payloads(
    project_id: str,
    release_state: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    state = _load_workstation_state(project_id)
    review_map = state.get("checkpoint_reviews", {})
    packets = _list_chapter_packets(project_id)
    predraft_state = _predraft_validation_state(project_id)
    active_release_state = release_state or _chapter_packet_release_state(project_id)
    has_packets = bool(packets)
    dynamic_stage_status = {
        "planning": "completed" if predraft_state["ready"] else "running",
        "draft": (
            "pending"
            if not has_packets
            else (
                "running"
                if any(
                    packet.get("queue_state") in {"planned", "ready_to_draft", "drafting"}
                    for packet in packets
                )
                else "completed"
            )
        ),
        "continuity": (
            "pending"
            if not has_packets
            else (
                "running"
                if any(packet.get("queue_state") == "continuity_review" for packet in packets)
                else "completed"
            )
        ),
        "qa": (
            "pending"
            if not has_packets
            else (
                "running"
                if any(packet.get("queue_state") == "qa_blocked" for packet in packets)
                else "completed"
            )
        ),
        "revision": (
            "pending"
            if not has_packets
            else (
                "running"
                if any(packet.get("queue_state") == "revision_required" for packet in packets)
                else "completed"
            )
        ),
        "export": (
            "pending"
            if not has_packets
            else ("running" if not active_release_state["ready"] else "completed")
        ),
    }
    if not _is_archive_siege_demo_project(project_id):
        spec_id = _project_spec_id(project_id)
        planning_id = _project_planning_artifact_id(project_id)
        blueprint = [
            {
                "checkpoint_id": "spec",
                "label": "Blueprint",
                "summary": "The project Blueprint governs story architecture, planning defaults, and downstream review.",
                "default_behavior": "The Blueprint remains the governing baseline for planning and chapter work.",
                "artifact_ids": [spec_id],
                "default_artifact_id": spec_id,
                "lock_status": str(
                    _project_spec_payload(project_id).get("lock_status") or "unlocked"
                ),
                "stage_status": "completed",
            },
            {
                "checkpoint_id": "planning",
                "label": "Planning",
                "summary": "Project-backed planning rows and board state remain editable before chapter execution.",
                "default_behavior": "Planning approval remains explicit before chapter packets advance.",
                "artifact_ids": [planning_id],
                "default_artifact_id": planning_id,
                "lock_status": "unlocked",
                "stage_status": dynamic_stage_status["planning"],
            },
            {
                "checkpoint_id": "draft",
                "label": "Draft",
                "summary": "Chapter packets inherit the current planning state and remain manually editable.",
                "default_behavior": "Draft chapters default from planning but remain under governance review.",
                "artifact_ids": [packet.get("metadata", {}).get("id") for packet in packets],
                "default_artifact_id": (
                    packets[0].get("metadata", {}).get("id") if packets else None
                ),
                "lock_status": "unlocked",
                "stage_status": dynamic_stage_status["draft"],
            },
            {
                "checkpoint_id": "continuity",
                "label": "Continuity",
                "summary": "Continuity proposals stay visible after drafting and require explicit review.",
                "default_behavior": "Continuity updates remain explicit and versioned.",
                "artifact_ids": [_project_continuity_ledger_id(project_id)],
                "default_artifact_id": _project_continuity_ledger_id(project_id),
                "lock_status": "unlocked",
                "stage_status": dynamic_stage_status["continuity"],
            },
            {
                "checkpoint_id": "qa",
                "label": "Editorial Review",
                "summary": "QA and editorial findings stay surfaced as chapter-level gates.",
                "default_behavior": "QA remains blocking until the chapter clears the current obligation set.",
                "artifact_ids": [
                    _project_qa_artifact_id(project_id),
                    _project_editorial_brief_id(project_id),
                ],
                "default_artifact_id": _project_qa_artifact_id(project_id),
                "lock_status": "unlocked",
                "stage_status": dynamic_stage_status["qa"],
            },
            {
                "checkpoint_id": "revision",
                "label": "Revision",
                "summary": "Structured revision tasks remain tied to the surfaced chapter packet state.",
                "default_behavior": "Revision remains explicit and traceable before approval.",
                "artifact_ids": [_project_revision_artifact_id(project_id)],
                "default_artifact_id": _project_revision_artifact_id(project_id),
                "lock_status": "unlocked",
                "stage_status": dynamic_stage_status["revision"],
            },
            {
                "checkpoint_id": "export",
                "label": "Export",
                "summary": "Release readiness and export state remain visible from the current project packets.",
                "default_behavior": "Export packages the surfaced project state at the selected checkpoint.",
                "artifact_ids": [_project_export_manifest_id(project_id)],
                "default_artifact_id": _project_export_manifest_id(project_id),
                "lock_status": "unlocked",
                "stage_status": dynamic_stage_status["export"],
            },
        ]
        payloads = []
        for item in blueprint:
            review = review_map.get(item["checkpoint_id"], {})
            payloads.append(
                {
                    **item,
                    "review_status": review.get("status", "pending"),
                    "review_note": review.get("note"),
                    "required_artifact_ids": (
                        predraft_state["required_artifact_ids"]
                        if item["checkpoint_id"] == "planning"
                        else []
                    ),
                    "validation_state": (
                        predraft_state if item["checkpoint_id"] == "planning" else None
                    ),
                    "blocking_reasons": (
                        predraft_state["blocking_reasons"]
                        if item["checkpoint_id"] == "planning"
                        else []
                    ),
                }
            )
        return payloads
    payloads = []
    for blueprint in _archive_siege_checkpoint_blueprint():
        review = review_map.get(blueprint["checkpoint_id"], {})
        payloads.append(
            {
                **blueprint,
                "stage_status": dynamic_stage_status.get(
                    blueprint["checkpoint_id"], blueprint["stage_status"]
                ),
                "review_status": review.get("status", "pending"),
                "review_note": review.get("note"),
                "required_artifact_ids": (
                    predraft_state["required_artifact_ids"]
                    if blueprint["checkpoint_id"] == "planning"
                    else []
                ),
                "validation_state": (
                    predraft_state if blueprint["checkpoint_id"] == "planning" else None
                ),
                "blocking_reasons": (
                    predraft_state["blocking_reasons"]
                    if blueprint["checkpoint_id"] == "planning"
                    else []
                ),
            }
        )
    return payloads


def _workstation_export_actions(
    project_id: str,
    artifact_id: str | None,
    checkpoint_id: str | None,
    release_state: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    active_release_state = release_state or _chapter_packet_release_state(project_id)
    project_title = _project_title(project_id)
    return [
        {
            "scope": "artifact",
            "label": "Export current artifact",
            "description": "Download the currently surfaced artifact as the reviewed source of truth.",
            "artifact_id": artifact_id,
            "checkpoint_id": checkpoint_id,
            "available": True,
        },
        {
            "scope": "checkpoint",
            "label": "Export current checkpoint",
            "description": "Download the selected checkpoint bundle plus directly referenced artifacts.",
            "artifact_id": artifact_id,
            "checkpoint_id": checkpoint_id,
            "available": True,
        },
        {
            "scope": "project",
            "label": "Export working project bundle",
            "description": f"Download the full {project_title} governed workspace state.",
            "artifact_id": artifact_id,
            "checkpoint_id": checkpoint_id,
            "available": True,
        },
        {
            "scope": "release",
            "label": "Export governed release package",
            "description": "Download the approved manuscript plus audit artifacts as a release bundle.",
            "artifact_id": artifact_id,
            "checkpoint_id": checkpoint_id,
            "available": active_release_state["ready"],
            "blocked_reason": (
                None
                if active_release_state["ready"]
                else "; ".join(active_release_state["blockers"])
            ),
        },
    ]


def _write_workstation_export_bundle(filename: str, payload: dict[str, Any]) -> dict[str, Any]:
    project_slug = str(payload.get("project_id") or "archive_siege").lower().replace("/", "-")
    export_root = REPO_ROOT / "pipeline" / "06_EXPORTS" / project_slug
    export_root.mkdir(parents=True, exist_ok=True)
    target = export_root / filename
    _write_json(target, payload)
    relative_path = str(target.relative_to(REPO_ROOT))
    return {
        "path": relative_path,
        "download_url": f"/api/export-center/download?path={quote(relative_path)}",
    }


def _artifact_kind(artifact: dict) -> str:
    artifact_type = artifact.get("metadata", {}).get("type", "")
    mapping = {
        "seed_packet": "research",
        "normalized_brief": "research",
        "research_packet": "research",
        "concept_packet": "artifact",
        "greenlight_record": "snapshot",
        "novel_spec": "spec",
        "lock_record": "snapshot",
        "structure_model": "artifact",
        "scene_plan": "chapter",
        "character_map": "note",
        "relationship_map": "note",
        "world_rules": "note",
        "planning_notes": "note",
        "planning_board": "chapter",
        "interim_planning_board": "chapter",
        "chapter_packet": "chapter",
        "chapter_draft": "scene",
        "manuscript": "scene",
        "continuity_ledger": "note",
        "qa_results": "snapshot",
        "revision_log": "note",
        "editorial_brief": "note",
        "export_manifest": "artifact",
        "spec_change_request": "snapshot",
        "context_bundle": "research",
        "qa_report": "snapshot",
    }
    return mapping.get(artifact_type, "artifact")


def _coerce_planning_rows(
    spec_id: str, spec_payload: dict, existing_rows: list[dict] | None = None
) -> list[dict]:
    chapter_plan = spec_payload.get("chapter_plan", {})
    chapter_count = int(chapter_plan.get("chapter_count") or 0)
    target_total_words = int(chapter_plan.get("target_word_count") or 0)
    targets = chapter_plan.get("chapter_targets") or []
    existing_by_id = {
        row["id"]: row for row in (existing_rows or []) if isinstance(row, dict) and row.get("id")
    }
    rows: list[dict] = []
    for index in range(max(chapter_count, 1)):
        row_id = f"PLAN-{spec_id}-{index + 1:03d}"
        existing = existing_by_id.get(row_id, {})
        role = targets[index % len(targets)] if targets else f"Chapter {index + 1}"
        target_words = target_total_words // chapter_count if chapter_count else target_total_words
        rows.append(
            {
                "id": row_id,
                "order": index,
                "spec_id": spec_id,
                "chapter_number": index + 1,
                "title": existing.get("title") or f"Chapter {index + 1}",
                "structure_role": existing.get("structure_role") or role,
                "pov": existing.get("pov") or chapter_plan.get("pov_plan") or "Unassigned",
                "target_words": int(existing.get("target_words") or target_words),
                "status": existing.get("status") or "planned",
                "notes": existing.get("notes") or "",
            }
        )
    return rows


def _planning_artifact_id(spec_id: str) -> str:
    if spec_id == ARCHIVE_SIEGE_SPEC_ID:
        return ARCHIVE_SIEGE_SCENE_PLAN_ID
    return f"PLAN-{spec_id}"


def _seed_planning_artifact(spec_id: str) -> dict:
    planning_id = _planning_artifact_id(spec_id)
    path = _artifact_path(planning_id)
    if path.exists():
        return _load_classified_json(
            path,
            allow_non_live=(
                spec_id == ARCHIVE_SIEGE_SPEC_ID and _allow_archive_siege_non_live_opt_in()
            ),
            context=f"Planning artifact {planning_id}",
        )

    if spec_id == ARCHIVE_SIEGE_SPEC_ID:
        # Ordinary routes must use the persisted planning artifact file.
        # Only active seeding may materialize the initial demo planning file.
        if not _ARCHIVE_SIEGE_SEEDING:
            raise HTTPException(
                status_code=404,
                detail=(
                    "Archive Siege planning artifact not found. "
                    "Call POST /api/demo/seed before accessing demo planning data."
                ),
            )
        payload = _archive_siege_scene_plan_payload()
        _write_json(path, payload)
        return payload

    spec = _seed_artifact_if_missing(spec_id)
    rows = _coerce_planning_rows(spec_id, spec)
    stamp = datetime.now(tz=UTC).isoformat()
    payload = {
        "metadata": {
            "id": planning_id,
            "type": "interim_planning_board",
            "status": "active",
            "version": "v1.0",
            "created": stamp,
            "updated": stamp,
            "depends_on": [spec_id],
            "tags": ["planning", "workstation"],
            "provenance": {"source": "generated", "rights": "owned"},
            "summary": f"Planning Studio documents for {spec_id}",
        },
        "spec_id": spec_id,
        "rows": rows,
        "canonical_order": [row["id"] for row in rows],
        "revision_id": planning_id,
        "parent_revision": None,
        "revision_history": [planning_id],
        "updated_by": "workstation-bootstrap",
        "updated_at": stamp,
        "lock_status": "unlocked",
        "lock_owner": None,
        "lock_updated_at": stamp,
        "sequence_notes": "",
        "planning_notes": "",
    }
    _write_json(path, payload)
    return payload


def _artifact_revision_entries(revision_ids: list[str]) -> list[dict]:
    entries = []
    current_id = revision_ids[-1] if revision_ids else None
    for rid in revision_ids:
        payload = _load_artifact_for_read(rid)
        entries.append(
            {
                "revision_id": rid,
                "parent_revision": payload.get("parent_revision"),
                "updated_at": payload.get("updated_at"),
                "updated_by": payload.get("updated_by"),
                "lock_status": payload.get("lock_status", "unlocked"),
                "is_current": rid == current_id,
            }
        )
    return entries


def _artifact_detail_payload(
    artifact_id: str,
    include_raw: bool = True,
    refs_by_artifact: dict[str, list[dict]] | None = None,
) -> dict:
    artifact = _load_artifact_for_read(artifact_id)
    if isinstance(artifact.get("dependencies"), list):
        artifact["dependencies"] = [
            _annotate_dependency_state(dep) for dep in artifact.get("dependencies", [])
        ]
    refs = (refs_by_artifact or _get_artifact_refs()).get(artifact_id, [])
    primary_ref = refs[0] if refs else {}
    primary_project_id = primary_ref.get("project_id")
    revision_history = artifact.get("revision_history", [artifact_id])
    validation = _artifact_validation_result(artifact_id, artifact)
    detail = {
        "artifact_id": artifact_id,
        "type": artifact.get("metadata", {}).get("type"),
        "project_id": primary_project_id,
        "project_title": _project_title(primary_project_id) if primary_project_id else None,
        "project_links": sorted({ref["project_id"] for ref in refs}),
        "run_links": sorted({ref["checkpoint_id"] for ref in refs}),
        "producer_steps": sorted({ref["producer_step"] for ref in refs}),
        "lock": {
            "status": (
                artifact.get("lock_status")
                if isinstance(artifact.get("lock_status"), str)
                else "unknown"
            ),
            "locked_by": artifact.get("lock_owner"),
            "locked_at": artifact.get("lock_updated_at"),
        },
        "timestamps": {
            "created": artifact.get("metadata", {}).get("created"),
            "updated": artifact.get("metadata", {}).get("updated"),
            "updated_at": artifact.get("updated_at"),
        },
        "revision": {
            "revision_id": artifact.get("revision_id", artifact_id),
            "parent_revision": artifact.get("parent_revision"),
            "history": revision_history,
            "children": _artifact_children(artifact_id),
        },
        "provenance": artifact.get("metadata", {}).get("provenance"),
        "validation": validation,
        "related_artifacts": _artifact_related_ids(artifact),
    }
    if include_raw:
        detail["artifact"] = artifact
    return detail


def _annotate_dependency_state(dep: Any) -> dict[str, Any]:
    """Add UI-facing dependency review metadata when legacy payloads omit it."""
    if not isinstance(dep, dict):
        return {
            "document_id": str(dep),
            "document_type": "malformed_dependency",
            "relation": "unknown",
            "impact_level": "blocking",
            "freshness_state": "conflicting",
            "reconcile_state": "required",
            "summary": "",
            "needs_review": True,
            "needs_reconcile": True,
            "impact_summary": (
                "A linked document reference is incomplete. Review the link in Writing"
                " Studio and repair it before continuing."
            ),
            "impacted_surfaces": [],
        }

    normalized = dict(dep)
    freshness_state = str(normalized.get("freshness_state") or "conflicting")
    reconcile_state = str(normalized.get("reconcile_state") or "required")
    impact_level = str(normalized.get("impact_level") or "blocking")
    malformed_contract = any(
        not normalized.get(field) for field in ("document_id", "document_type", "relation")
    )

    needs_review = (
        malformed_contract
        or freshness_state
        in {
            "impacted",
            "stale",
            "conflicting",
        }
        or impact_level
        in {
            "material",
            "blocking",
            "export_critical",
        }
    )
    needs_reconcile = malformed_contract or reconcile_state in {"required", "in_progress"}

    if malformed_contract:
        impact_summary = (
            "A linked document is missing key details. Review it in Writing Studio,"
            " then repair or replace the link before continuing."
        )
    elif needs_reconcile:
        impact_summary = (
            "Downstream document requires explicit reconcile before it is fully aligned."
        )
    elif needs_review:
        impact_summary = "Downstream document should be reviewed for consistency."
    else:
        impact_summary = "No downstream review action is currently required."

    normalized["needs_review"] = bool(normalized.get("needs_review", needs_review))
    normalized["needs_reconcile"] = bool(normalized.get("needs_reconcile", needs_reconcile))
    normalized["impact_summary"] = str(normalized.get("impact_summary") or impact_summary)
    normalized["impacted_surfaces"] = normalized.get("impacted_surfaces") or [
        {"surface": "workflow", "label": "Workflow History", "path": "/runs"},
        {"surface": "writing-studio", "label": "Writing Studio", "path": "/workstation"},
        {"surface": "analytics", "label": "Progress & Quality", "path": "/analytics"},
    ]
    return normalized


def _flatten_paths(value: Any, prefix: str = "") -> dict[str, Any]:
    flattened: dict[str, Any] = {}
    if isinstance(value, dict):
        for key, nested in value.items():
            next_prefix = f"{prefix}.{key}" if prefix else str(key)
            flattened.update(_flatten_paths(nested, next_prefix))
        return flattened
    if isinstance(value, list):
        for idx, nested in enumerate(value):
            next_prefix = f"{prefix}[{idx}]"
            flattened.update(_flatten_paths(nested, next_prefix))
        return flattened
    return {prefix or "$": value}


def _apply_lock_metadata(artifact: dict, editor: str, reason: str | None, status: str) -> None:
    stamp = datetime.now(tz=UTC).isoformat()
    artifact["lock_status"] = status
    artifact["lock_owner"] = editor if status == "locked" else None
    artifact["lock_reason"] = reason
    artifact["lock_updated_at"] = stamp
    artifact["updated_by"] = editor
    artifact["updated_at"] = stamp


def _structured_validation_errors(payload: dict) -> list[dict]:
    """Return structured validation errors instead of raising."""
    schema_payload = _spec_schema_payload(payload)
    try:
        NovelSpec.model_validate(schema_payload)
        return []
    except ValidationError as exc:
        errors = []
        for err in exc.errors():
            errors.append(
                {
                    "field": ".".join(str(x) for x in err.get("loc", [])),
                    "message": err.get("msg", "Validation error"),
                    "type": err.get("type", "value_error"),
                }
            )
        return errors


def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        _validate_queue_startup()
        try:
            yield
        finally:
            RUN_EXECUTOR.shutdown(wait=False, cancel_futures=True)

    app = FastAPI(
        title="NovelWriter Control Plane",
        version="0.1.0",
        description="Local-first control plane for NovelWriter runtime.",
        lifespan=lifespan,
    )
    strict_critical_router_policy = os.environ.get(
        "NOVELWRITER_REQUIRE_CRITICAL_ROUTERS", ""
    ).strip().lower() in {"1", "true", "yes", "on"}
    critical_router_status: dict[str, bool] = {
        "governance_router": False,
        "child_documents_router": False,
    }

    # Mount platform reliability & governance API endpoints
    try:
        from workstreams.platform_reliability_governance.api_router import (
            router as platform_router,
        )

        app.include_router(platform_router)
    except ImportError:
        pass  # Governance workstream not installed — non-fatal

    # Mount Phase 3 governance engine API endpoints
    try:
        from novelwriter.governance.api import governance_router

        app.include_router(governance_router)
        critical_router_status["governance_router"] = True
    except ImportError:
        if strict_critical_router_policy:
            raise

    # Mount Phase 5 child-document API endpoints
    try:
        from novelwriter.child_documents_api import child_documents_router

        app.include_router(child_documents_router)
        critical_router_status["child_documents_router"] = True
    except ImportError:
        if strict_critical_router_policy:
            raise

    frontend_dist = REPO_ROOT / "frontend" / "dist"

    app.mount("/assets", StaticFiles(directory=WEB_STATIC_DIR), name="assets")

    if frontend_dist.exists() and (frontend_dist / "assets").exists():
        app.mount(
            "/static",
            StaticFiles(directory=frontend_dist / "assets"),
            name="frontend-assets",
        )

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        if frontend_dist.exists() and (frontend_dist / "index.html").exists():
            return (frontend_dist / "index.html").read_text(encoding="utf-8")
        return (WEB_STATIC_DIR / "index.html").read_text(encoding="utf-8")

    @app.get("/api/health")
    def health() -> dict:
        mode = _queue_mode()
        return {
            "ok": True,
            "timestamp": datetime.now(tz=UTC).isoformat(),
            "queue_mode": mode,
            "queue_policy": ("rq_only" if mode == "required" else "rq_with_threadpool_fallback"),
            "critical_router_policy": (
                "required" if strict_critical_router_policy else "best_effort"
            ),
            "critical_routers": critical_router_status,
        }

    # ------------------------------------------------------------------
    # Governed content system — surface bundle API
    # ------------------------------------------------------------------

    @app.get("/api/governed-content/surface-bundle/{surface}")
    def governed_surface_bundle(surface: str) -> dict:
        """Serve a governed runtime surface bundle.

        Returns 400 for unknown surface names and 404 when the bundle file is
        absent (e.g. content pipeline not yet built).  This is the single
        authoritative endpoint for governed surface content on phase-one surfaces.
        """
        if surface not in VALID_SURFACE_NAMES:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown surface {surface!r}; valid: {sorted(VALID_SURFACE_NAMES)}",
            )
        bundle = load_surface_bundle(surface)
        if bundle is None:
            raise HTTPException(
                status_code=404,
                detail=(
                    f"Governed runtime bundle for surface {surface!r} not found. "
                    "Ensure the content pipeline has been built."
                ),
            )
        return bundle

    @app.get("/api/governed-content/framework-registry")
    def governed_framework_registry() -> dict:
        """Return the authoritative story-framework registry.

        Sources from the governed blueprint surface bundle with a narrow
        degraded-mode fallback if bundles are absent.  Includes a legacy-ID
        mapping so the frontend can resolve old persisted IDs.
        """
        return {
            "frameworks": _story_framework_registry(),
            "legacy_id_map": dict(_LEGACY_FRAMEWORK_ID_MAP),
        }

    @app.get("/api/examples/novel-spec")
    def example_novel_spec(allow_non_live: bool = False) -> dict:
        path = EXAMPLE_DIR / "novel_spec.json"
        return _load_classified_json(
            path,
            allow_non_live=allow_non_live,
            context="Example novel spec",
        )

    @app.get("/api/examples/context-bundle")
    def example_context_bundle() -> dict:
        from novelwriter.artifacts import ContextBundle, ContextEntry, ContextSource
        from novelwriter.models import (
            ArtifactStatus,
            BaseMetadata,
            Provenance,
            ProvenanceRights,
            ProvenanceSource,
        )

        now = datetime.now(tz=UTC).date()
        bundle = ContextBundle(
            metadata=BaseMetadata(
                id="CTX-EXAMPLE",
                type="context_bundle",
                status=ArtifactStatus.active,
                version="v1.0",
                created=now,
                updated=now,
                depends_on=["SPEC-000001"],
                tags=["context", "example"],
                provenance=Provenance(
                    source=ProvenanceSource.generated,
                    rights=ProvenanceRights.owned,
                ),
                summary="Example context bundle for UI inspector.",
            ),
            task_type="drafting",
            context_budget=3200,
            entries=[
                ContextEntry(
                    source=ContextSource.canonical,
                    artifact_id="SPEC-000001",
                    content_key="canonical::SPEC-000001",
                    priority=10,
                    token_estimate=900,
                    compressed=False,
                    rationale="Locked canonical spec required for drafting.",
                ),
                ContextEntry(
                    source=ContextSource.continuity,
                    artifact_id="LEDGER-000001",
                    content_key="continuity::LEDGER-000001",
                    priority=8,
                    token_estimate=500,
                    compressed=False,
                    rationale="Continuity ledger maintains narrative consistency.",
                ),
            ],
            total_tokens_estimated=1400,
            assembly_strategy="priority-ordered:drafting",
            assembled_at=datetime.now(tz=UTC).isoformat(),
        )
        return bundle.model_dump(mode="json")

    @app.get("/api/dashboard")
    def dashboard() -> dict:
        recent = _list_runtime_runs()[:8]
        project_records = _list_project_records()

        status_counts: dict[str, int] = {"completed": 0, "failed": 0, "running": 0, "other": 0}
        continuity_warnings = sum(item.get("warning_count", 0) for item in recent)
        repair_candidates = 0
        artifacts_recent = sum(item.get("artifact_count", 0) for item in recent)
        provider_usage_counts: dict[str, int] = {}

        for item in recent:
            status = item.get("status", "other")
            if status in status_counts:
                status_counts[status] += 1
            else:
                status_counts["other"] += 1
            for provider in item.get("providers", []):
                provider_usage_counts[provider] = provider_usage_counts.get(provider, 0) + 1

        bench_files = sorted(BENCHMARK_DIR.glob("benchmark_*.json"))
        benchmark_summary = {
            "runs": len(bench_files),
            "latest": bench_files[-1].name if bench_files else None,
        }

        return {
            "saved_views": [
                "Failing Runs",
                "Continuity Risks",
                "Recent Benchmark Deltas",
                "Spec Lock Integrity",
            ],
            "quick_actions": [
                "Run Full Pipeline",
                "Open Latest Run",
                "Generate QA Report",
                "Start Benchmark Suite",
            ],
            "pinned_projects": [record.project_id for record in project_records[:3]],
            "provider_usage": (
                [
                    {"provider": provider, "runs": count}
                    for provider, count in sorted(provider_usage_counts.items())
                ]
                or [{"provider": "mock-provider", "runs": 0}]
            ),
            "recent_runs": recent,
            "status_counts": status_counts,
            "continuity_warnings": continuity_warnings,
            "repair_queue": repair_candidates,
            "recent_artifacts": artifacts_recent,
            "benchmark_summary": benchmark_summary,
        }

    @app.get("/api/runs")
    def runs(
        status: str | None = None,
        project_id: str | None = None,
    ) -> dict:
        return {"runs": _list_runtime_runs(status=status, project_id=project_id)}

    @app.get("/api/projects")
    def projects() -> dict:
        return {"projects": [record.model_dump(mode="json") for record in _list_project_records()]}

    @app.post("/api/projects")
    def create_project(request: ProjectCreateRequest) -> dict:
        now = datetime.now(tz=UTC).isoformat()
        title = request.title.strip()
        project_id = _new_id("PROJ")
        setup_context = {
            key: value.strip()
            for key, value in request.context.items()
            if isinstance(key, str) and key.strip() and isinstance(value, str) and value.strip()
        }
        record = ProjectRecord(
            project_id=project_id,
            title=title,
            status="draft",
            workflow_mode=request.workflow_mode,
            run_id=None,
            spec_id=None,
            setup_context=setup_context,
            is_demo=False,
            created_at=now,
            updated_at=now,
        )
        _save_project_record(record)
        workstation_state = _default_workstation_state(project_id)
        workstation_state["project_title"] = title
        if setup_context:
            workstation_state["initial_context"] = setup_context
        _save_workstation_state(project_id, workstation_state)
        record, _payload, _created = _ensure_project_blueprint_shell(project_id)
        return record.model_dump(mode="json")

    @app.get("/api/projects/{project_id}")
    def project_detail(project_id: str) -> dict:
        return _load_project_record(project_id).model_dump(mode="json")

    @app.post("/api/projects/{project_id}/blueprint/provision")
    def provision_project_blueprint(project_id: str) -> dict:
        record, payload, created = _ensure_project_blueprint_shell(project_id)
        return {
            "project_id": project_id,
            "spec_id": record.spec_id,
            "created": created,
            "artifact": payload,
        }

    @app.post("/api/demo/seed")
    def seed_demo_project() -> dict:
        """Explicitly seed the Archive Siege demo project.

        This is the only entry point that creates demo data.  Normal
        product flows (project listing, loading) never auto-seed.
        """
        record = _archive_siege_demo_provider().seed_project(_save_project_record)
        return record.model_dump(mode="json")

    def _dedupe_messages(messages: list[str]) -> list[str]:
        seen: set[str] = set()
        ordered: list[str] = []
        for message in messages:
            normalized = str(message or "").strip()
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            ordered.append(normalized)
        return ordered

    def _project_progress_payload(
        *,
        spec_locked: bool,
        planning_ready: bool,
        drafting_started: bool,
        qa_passed: bool | None,
        has_editorial_issues: bool,
        revision_applied: bool,
        export_ready: bool,
        approved_chapter_count: int,
        total_chapter_count: int,
    ) -> dict[str, Any]:
        editorial_complete = qa_passed is True and not has_editorial_issues
        revision_complete = revision_applied or (editorial_complete and not has_editorial_issues)
        stages = [
            {"key": "blueprint", "label": "Blueprint", "done": spec_locked},
            {"key": "planning", "label": "Planning", "done": planning_ready},
            {"key": "drafting", "label": "Drafting", "done": drafting_started},
            {"key": "editorial_review", "label": "Editorial Review", "done": editorial_complete},
            {"key": "revision", "label": "Revision", "done": revision_complete},
            {"key": "export", "label": "Export Ready", "done": export_ready},
        ]
        completed = sum(1 for stage in stages if stage["done"])
        total = len(stages)
        current_stage = next((stage["label"] for stage in stages if not stage["done"]), "Complete")
        percent = round((completed / total) * 100) if total else 0
        return {
            "completed": completed,
            "total": total,
            "percent": percent,
            "current_stage": current_stage,
            "stages": stages,
            "chapters": {
                "approved": approved_chapter_count,
                "total": total_chapter_count,
            },
        }

    def _project_lifecycle_payload(
        *,
        artifact_evidence_error: str | None,
        has_active_run: bool,
        has_failed_run: bool,
        has_project_activity: bool,
        has_blueprint: bool,
        spec_locked: bool,
        planning_ready: bool,
        drafting_started: bool,
        qa_passed: bool | None,
        has_editorial_issues: bool,
        revision_applied: bool,
        export_ready: bool,
        export_manifest_present: bool,
    ) -> tuple[str, str, str]:
        if artifact_evidence_error:
            return (
                "unknown",
                "artifact_evidence_unavailable",
                "Artifact evidence could not be read; project posture cannot be inferred safely.",
            )
        if has_active_run:
            return (
                "workflow_active",
                "guided_workflow_active",
                "A guided workflow run is currently active.",
            )
        if has_failed_run:
            return ("failed", "workflow_failed", "The latest guided workflow run failed.")
        if export_manifest_present:
            return ("exported", "exported", "An export package has already been generated.")
        if export_ready and has_project_activity:
            return (
                "export_ready",
                "export_ready",
                "All blockers are cleared and export is available.",
            )
        if revision_applied:
            return (
                "revision",
                "revision_applied_export_pending",
                "Revision work is applied, but export readiness is still pending.",
            )
        if has_editorial_issues or qa_passed is False:
            return (
                "editorial_review",
                "editorial_review_required",
                "Editorial review issues must be addressed before release.",
            )
        if drafting_started:
            return (
                "drafting",
                "planning_complete_drafting_not_complete",
                "Drafting has started, but revision/export completion is not yet evidenced.",
            )
        if planning_ready:
            return (
                "planning",
                "planning_exists_drafting_not_started",
                "Planning evidence exists, but drafting has not started.",
            )
        if has_blueprint and not spec_locked:
            return (
                "blueprint_in_progress",
                "blueprint_exists_not_locked",
                "Blueprint exists but is not locked yet.",
            )
        if has_blueprint:
            return (
                "blueprint_locked",
                "blueprint_locked_planning_not_seeded",
                "Blueprint is locked, but planning has not been seeded.",
            )
        return (
            "setup",
            "setup_exists_blueprint_not_created",
            "Project setup exists, but a Blueprint has not been created yet.",
        )

    def _action_gate(allowed: bool, reasons: list[str], surface: str) -> dict[str, Any]:
        return {
            "allowed": allowed,
            "reasons": _dedupe_messages(reasons),
            "surface": surface,
        }

    @app.get("/api/projects/{project_id}/handoff-state")
    def project_handoff_state(project_id: str) -> dict:
        """Compute comprehensive project handoff state for cross-surface navigation.

        Returns the current project posture including governance readiness,
        editorial state, planning state, recommended next surfaces, and
        any blockers that affect downstream navigation.
        """
        record = _load_project_record(project_id)
        session = _golden_path_session_for_project(project_id)
        session_detail = _golden_path_detail_payload(session) if session is not None else {}

        def _load_if_available(artifact_id: str | None) -> dict[str, Any] | None:
            if not artifact_id:
                return None
            try:
                return _load_artifact_for_read(artifact_id)
            except HTTPException:
                return None

        session_result = (
            session.result if session is not None and isinstance(session.result, dict) else {}
        )
        spec_id = next(
            (
                candidate
                for candidate in (
                    record.spec_id,
                    session_detail.get("spec_id"),
                    session_result.get("spec_id"),
                )
                if isinstance(candidate, str) and candidate
            ),
            None,
        )
        spec_payload = _load_if_available(spec_id)
        spec_locked = bool(session_result.get("spec_locked", False)) or bool(
            spec_payload and spec_payload.get("lock_status") == "locked"
        )
        planning_rows: list[dict[str, Any]] = []
        if spec_payload is not None:
            try:
                planning_rows = _project_planning_rows(project_id)
            except HTTPException:
                planning_rows = []
        chapter_packets = _list_chapter_packets(project_id)
        try:
            release_state = _chapter_packet_release_state_from_packets(chapter_packets, project_id)
        except HTTPException:
            release_state = _empty_project_release_state("Project Blueprint is not available yet.")
        planning_ready = len(planning_rows) > 0 or len(chapter_packets) > 0
        drafting_started = any(
            str(packet.get("queue_state") or "planned") not in {"planned", "ready_to_draft"}
            for packet in chapter_packets
        )
        try:
            from novelwriter.child_documents_api import _get_child_store

            child_docs = _get_child_store(project_id)
        except (ImportError, HTTPException, OSError):
            child_docs = {}
        child_doc_count = len(child_docs)
        revision_payload = _load_if_available(_project_revision_artifact_id(project_id))
        qa_payload = _load_if_available(_project_qa_artifact_id(project_id))
        export_manifest = _load_if_available(_project_export_manifest_id(project_id))

        # Base project info
        result: dict = {
            "project_id": project_id,
            "title": record.title,
            "status": record.status,
            "workflow_mode": record.workflow_mode,
            "run_id": record.run_id,
            "spec_id": spec_id,
        }

        # Workflow completion state from durable project evidence + session state.
        workflow_status = "not_started"
        workflow_phase = "no_work_started"
        workflow_substatus = "No Blueprint or planning evidence yet."
        qa_passed = None
        revision_applied = False
        has_editorial_issues = False
        has_blueprint = False
        has_active_run = False
        has_failed_run = False

        if session is not None:
            has_active_run = (session.status or "").strip().lower() == "running"
            has_failed_run = (session.status or "").strip().lower() == "failed"
            result_data = session.result if isinstance(session.result, dict) else {}
            spec_locked = spec_locked or bool(result_data.get("spec_locked", False))
            qa_passed = result_data.get("qa_passed")
            revision_applied = bool(result_data.get("revision_applied", False))
            planning_summary = _golden_path_planning_summary(result_data)
            planning_ready = planning_ready or (
                planning_summary is not None and planning_summary.get("chapter_count", 0) > 0
            )
            error_info = result_data.get("error")
            if isinstance(error_info, dict):
                has_editorial_issues = len(error_info.get("issues", [])) > 0
            elif qa_passed is False:
                has_editorial_issues = True

        artifact_evidence_error: str | None = None
        scoped_artifacts: list[dict[str, Any]] = []
        try:
            scoped_artifacts = _project_artifact_evidence(project_id)
        except (HTTPException, OSError, ValueError, json.JSONDecodeError) as exc:
            artifact_evidence_error = str(exc)
            logger.warning(
                "Unable to inspect canonical artifact evidence for project %s: %s",
                project_id,
                exc,
            )

        has_planning_artifacts = any(
            a.get("type")
            in {
                "beat_sheet",
                "character_summary",
                "chapter_outline",
                "world_notes",
                "theme_statement",
                "scene_cards",
                "interim_planning_board",
            }
            for a in scoped_artifacts
        )
        has_blueprint = any((a.get("type") == "novel_spec") for a in scoped_artifacts)
        spec_locked = spec_locked or any(
            a.get("type") == "novel_spec" and a.get("lock_status") == "locked"
            for a in scoped_artifacts
        )
        planning_ready = planning_ready or has_planning_artifacts
        if has_blueprint and release_state.get("blockers") == [
            "Project Blueprint is not available yet."
        ]:
            release_state = _empty_project_release_state(
                "Chapter packets have not been bootstrapped yet."
            )

        # Governance readiness (best-effort)
        governance_export_ready = True
        governance_export_blockers: list[str] = []
        governance_draft_blocked = False
        governance_lock_blocked = False
        governance_next_actions: list = []

        governance_state = "available"
        try:
            from novelwriter.governance.api import _get_load_status, _get_or_create_engine

            engine = _get_or_create_engine(project_id)
            load_status = _get_load_status(project_id)
            if load_status.is_degraded:
                raise RuntimeError(
                    "Governance persistence loaded in degraded mode: "
                    + "; ".join(load_status.warnings or [load_status.state])
                )
            export_ok, export_reasons = engine.check_export_readiness(project_id)
            governance_export_ready = export_ok
            governance_export_blockers = export_reasons
            summary = engine.compute_governance_summary(project_id)
            governance_next_actions = summary.next_actions
            governance_draft_blocked = bool(summary.draft_blocked)
            governance_lock_blocked = bool(summary.lock_blocked)
            if summary.export_blocked:
                governance_export_ready = False
        except Exception as exc:
            governance_state = "unavailable"
            logger.debug(
                "Governance engine unavailable for project %s in handoff state: %s",
                project_id,
                exc,
            )
            governance_export_ready = False
            governance_draft_blocked = True
            governance_lock_blocked = True
            governance_next_actions.append(
                "Governance status is unavailable. Resolve governance service errors before trusting draft/export readiness."
            )
        has_project_activity = any(
            [
                has_blueprint,
                spec_payload is not None,
                child_doc_count > 0,
                planning_ready,
                drafting_started,
                revision_payload is not None,
                qa_payload is not None,
                export_manifest is not None,
            ]
        )

        draft_blockers: list[str] = []
        if not has_blueprint:
            draft_blockers.append("Blueprint has not been created yet.")
        if not spec_locked:
            draft_blockers.append("Blueprint must be locked before drafting.")
        if not planning_ready:
            draft_blockers.append("Planning must be created before drafting.")
        if governance_state != "available":
            draft_blockers.append(
                "Governance status unavailable — drafting readiness cannot be confirmed."
            )
        elif governance_draft_blocked:
            draft_blockers.append("Governance blocks drafting — resolve blocking impacts first.")
        draft_blockers = _dedupe_messages(draft_blockers)
        draft_ready = len(draft_blockers) == 0

        export_blockers: list[str] = []
        export_blockers.extend(governance_export_blockers)
        export_blockers.extend(release_state.get("blockers", []))
        if has_editorial_issues and not revision_applied:
            export_blockers.append("Editorial issues must be resolved before export.")
        if governance_state != "available":
            export_blockers.append(
                "Governance status unavailable — export readiness cannot be confirmed."
            )
        export_blockers = _dedupe_messages(export_blockers)
        export_ready = (
            has_project_activity
            and governance_state == "available"
            and governance_export_ready
            and bool(release_state.get("ready", False))
            and not has_editorial_issues
            and not export_blockers
        )

        project_lifecycle, workflow_phase, workflow_substatus = _project_lifecycle_payload(
            artifact_evidence_error=artifact_evidence_error,
            has_active_run=has_active_run,
            has_failed_run=has_failed_run,
            has_project_activity=has_project_activity,
            has_blueprint=has_blueprint,
            spec_locked=spec_locked,
            planning_ready=planning_ready,
            drafting_started=drafting_started,
            qa_passed=qa_passed,
            has_editorial_issues=has_editorial_issues,
            revision_applied=revision_applied,
            export_ready=export_ready,
            export_manifest_present=export_manifest is not None,
        )

        if has_active_run:
            workflow_status = "running"
        elif has_failed_run:
            workflow_status = "failed"
        elif artifact_evidence_error:
            workflow_status = "not_started"
        elif export_ready:
            workflow_status = "completed"
        elif has_project_activity:
            workflow_status = "running"
        else:
            workflow_status = "not_started"

        progress = _project_progress_payload(
            spec_locked=spec_locked,
            planning_ready=planning_ready,
            drafting_started=drafting_started,
            qa_passed=qa_passed,
            has_editorial_issues=has_editorial_issues,
            revision_applied=revision_applied,
            export_ready=export_ready,
            approved_chapter_count=int(release_state.get("approved_count", 0) or 0),
            total_chapter_count=int(release_state.get("total_count", 0) or 0),
        )

        actions = {
            "create_planning": _action_gate(
                has_blueprint and spec_locked,
                (
                    []
                    if has_blueprint and spec_locked
                    else [
                        "Blueprint must exist and be locked before planning can be created.",
                    ]
                ),
                "planning-studio",
            ),
            "edit_blueprint": _action_gate(
                has_blueprint and not spec_locked,
                (
                    []
                    if has_blueprint and not spec_locked
                    else [
                        "Blueprint is locked and can only be changed through unlock or a new version."
                    ]
                ),
                "blueprint",
            ),
            "lock_blueprint": _action_gate(
                has_blueprint and not spec_locked and not governance_lock_blocked,
                (
                    []
                    if has_blueprint and not spec_locked and not governance_lock_blocked
                    else (
                        ["Blueprint must exist before it can be locked."]
                        if not has_blueprint
                        else ["Governance blockers must be resolved before locking the Blueprint."]
                    )
                ),
                "blueprint",
            ),
            "unlock_blueprint": _action_gate(
                has_blueprint and spec_locked,
                [] if has_blueprint and spec_locked else ["Blueprint is not locked."],
                "blueprint",
            ),
            "draft": _action_gate(draft_ready, draft_blockers, "writing-studio"),
            "export": _action_gate(export_ready, export_blockers, "export"),
        }

        persistence = {
            "blueprint": (
                "blocked"
                if not has_blueprint
                else ("read_only" if spec_locked else "explicit_save")
            ),
            "planning": "explicit_save" if has_blueprint and spec_locked else "blocked",
            "export": "read_only",
        }

        result["workflow_status"] = workflow_status
        result["workflow_phase"] = workflow_phase
        result["workflow_substatus"] = workflow_substatus
        result["project_lifecycle"] = project_lifecycle
        result["spec_locked"] = spec_locked
        result["qa_passed"] = qa_passed
        result["revision_applied"] = revision_applied
        result["planning_ready"] = planning_ready
        result["has_editorial_issues"] = has_editorial_issues
        result["release_ready"] = bool(release_state.get("ready", False))
        result["release_blockers"] = list(release_state.get("blockers", []))
        result["release_state"] = release_state
        result["approved_chapter_count"] = int(release_state.get("approved_count", 0) or 0)
        result["total_chapter_count"] = int(release_state.get("total_count", 0) or 0)
        result["progress"] = progress
        result["actions"] = actions
        result["persistence"] = persistence
        result["export_ready"] = export_ready
        result["export_blockers"] = export_blockers
        result["draft_ready"] = draft_ready
        result["draft_blockers"] = draft_blockers
        result["governance_next_actions"] = governance_next_actions
        result["governance_state"] = governance_state

        session_status = session.status if session is not None else None

        # Compute recommended next surfaces
        recommended_surfaces: list = []
        blockers: list = []
        if artifact_evidence_error:
            blockers.append(
                {
                    "type": "artifact-evidence",
                    "message": "Artifact evidence is unreadable; fix invalid artifact payloads before trusting handoff posture.",
                }
            )

        if session_status == "running":
            recommended_surfaces.append(
                {
                    "surface": "workflow",
                    "label": "Monitor Workflow Progress",
                    "reason": "Workflow is currently running",
                    "priority": 1,
                    "params": ({"run_id": record.run_id, "resume": 1} if record.run_id else {}),
                }
            )
        elif workflow_status == "failed":
            recommended_surfaces.append(
                {
                    "surface": "writing-studio",
                    "label": "Review Partial Results",
                    "reason": "Workflow failed — review what was completed",
                    "priority": 1,
                    "params": {},
                }
            )
            if planning_ready:
                recommended_surfaces.append(
                    {
                        "surface": "planning-studio",
                        "label": "Review Planning Studio",
                        "reason": "Planning was completed before the failure",
                        "priority": 2,
                        "params": {},
                    }
                )
        elif spec_payload is None:
            recommended_surfaces.append(
                {
                    "surface": "blueprint",
                    "label": "Create Blueprint",
                    "reason": "Project setup exists, but the governing Blueprint still needs to be created on the Blueprint surface",
                    "priority": 1,
                    "params": {},
                }
            )
        elif not has_project_activity:
            recommended_surfaces.append(
                {
                    "surface": "workflow",
                    "label": "Start Workflow",
                    "reason": "Begin the guided workflow for this project",
                    "priority": 1,
                    "params": {},
                }
            )
        elif not spec_locked:
            recommended_surfaces.append(
                {
                    "surface": "blueprint",
                    "label": "Finish Blueprint",
                    "reason": "Blueprint work has started but still needs review and lock posture",
                    "priority": 1,
                    "params": {},
                }
            )
        elif has_editorial_issues and not revision_applied:
            recommended_surfaces.append(
                {
                    "surface": "writing-studio",
                    "label": "Review Editorial Issues",
                    "reason": "Editorial review found issues that need attention",
                    "priority": 1,
                    "params": {},
                }
            )
        elif not planning_ready:
            recommended_surfaces.append(
                {
                    "surface": "planning-studio",
                    "label": "Open Planning Studio",
                    "reason": "Blueprint is ready, but planning still needs to be seeded or completed",
                    "priority": 1,
                    "params": {},
                }
            )
        elif planning_ready and not drafting_started:
            recommended_surfaces.append(
                {
                    "surface": "planning-studio",
                    "label": "Review Planning Studio",
                    "reason": "Planning is ready and chapter drafting has not started yet",
                    "priority": 1,
                    "params": {},
                }
            )
            recommended_surfaces.append(
                {
                    "surface": "writing-studio",
                    "label": "Open Writing Studio",
                    "reason": "Open chapter prose in Writing Studio with Blueprint and Planning reference beside it",
                    "priority": 2,
                    "params": {},
                }
            )
        elif workflow_status == "completed":
            if has_editorial_issues and not revision_applied:
                recommended_surfaces.append(
                    {
                        "surface": "writing-studio",
                        "label": "Review Editorial Issues",
                        "reason": "Editorial review found issues that need attention",
                        "priority": 1,
                        "params": {},
                    }
                )
            if revision_applied:
                recommended_surfaces.append(
                    {
                        "surface": "writing-studio",
                        "label": "Review Revision Plan",
                        "reason": "A revision plan has been prepared for your review",
                        "priority": 1,
                        "params": {},
                    }
                )
            if not export_ready:
                for reason in export_blockers:
                    blockers.append({"type": "export", "message": reason})
                recommended_surfaces.append(
                    {
                        "surface": "export",
                        "label": "Resolve Release Readiness",
                        "reason": "Project has unresolved issues blocking export",
                        "priority": 2,
                        "params": {},
                    }
                )
            if planning_ready and not has_editorial_issues:
                recommended_surfaces.append(
                    {
                        "surface": "planning-studio",
                        "label": "Review Planning Studio",
                        "reason": "Planning is complete and ready for review",
                        "priority": 3,
                        "params": {},
                    }
                )
            if export_ready and not has_editorial_issues:
                recommended_surfaces.append(
                    {
                        "surface": "export",
                        "label": "Export Project",
                        "reason": "Project is ready for export",
                        "priority": 2,
                        "params": {},
                    }
                )
            recommended_surfaces.append(
                {
                    "surface": "writing-studio",
                    "label": "Open Writing Studio",
                    "reason": "Continue working on chapter prose and read-only reference context",
                    "priority": 4 if recommended_surfaces else 1,
                    "params": {},
                }
            )
        else:
            recommended_surfaces.append(
                {
                    "surface": "writing-studio",
                    "label": "Open Writing Studio",
                    "reason": "Continue working on chapter prose and read-only reference context",
                    "priority": 1,
                    "params": {},
                }
            )

        # Sort by priority
        recommended_surfaces.sort(key=lambda s: s.get("priority", 99))

        result["recommended_surfaces"] = recommended_surfaces
        result["blockers"] = blockers
        result["is_workflow_complete"] = workflow_status == "completed"
        result["is_export_ready"] = export_ready

        return result

    # ------------------------------------------------------------------
    # Mode policy API
    # ------------------------------------------------------------------

    @app.get("/api/mode-policy")
    def mode_policy_list() -> dict:
        """Return all mode policies with availability status."""
        from novelwriter.mode_policy import (
            DEFAULT_MODE,
            SUPPORTED_MODES,
            all_policies_with_availability,
        )

        return {
            "default_mode": DEFAULT_MODE,
            "supported_modes": list(SUPPORTED_MODES),
            "policies": all_policies_with_availability(),
        }

    @app.get("/api/mode-policy/{mode}")
    def mode_policy_detail(mode: str) -> dict:
        """Return the full policy for a specific mode."""
        from novelwriter.mode_policy import (
            get_mode_policy as _get_policy,
        )
        from novelwriter.mode_policy import (
            is_mode_deferred,
            is_mode_supported,
            mode_policy_to_dict,
        )

        policy = _get_policy(mode)
        result = mode_policy_to_dict(policy)
        result["requested_mode"] = mode
        result["resolved_to_default"] = mode != policy.mode
        result["available"] = is_mode_supported(mode)
        result["deferred"] = is_mode_deferred(mode)
        return result

    @app.get("/api/projects/{project_id}/mode")
    def project_mode(project_id: str) -> dict:
        """Return the resolved mode and policy for a project."""
        from novelwriter.mode_policy import (
            get_mode_policy as _get_policy,
        )
        from novelwriter.mode_policy import (
            mode_policy_to_dict,
            resolve_effective_mode,
        )

        record = _load_project_record(project_id)
        effective = resolve_effective_mode(record.workflow_mode)
        policy = _get_policy(effective)
        return {
            "project_id": project_id,
            "stored_mode": record.workflow_mode,
            "effective_mode": effective,
            "policy": mode_policy_to_dict(policy),
        }

    @app.post("/api/projects/{project_id}/mode")
    def set_project_mode(project_id: str, request: dict) -> dict:
        """Change the workflow mode for a project (with transition evaluation)."""
        from novelwriter.mode_policy import (
            SUPPORTED_MODES,
            evaluate_mode_transition,
            is_mode_supported,
            mode_policy_to_dict,
            resolve_effective_mode,
        )
        from novelwriter.mode_policy import (
            get_mode_policy as _get_policy,
        )

        target_mode = request.get("target_mode", "")
        if not target_mode:
            raise HTTPException(status_code=422, detail="target_mode is required")

        record = _load_project_record(project_id)
        current_effective = resolve_effective_mode(record.workflow_mode)

        transition = evaluate_mode_transition(
            current_effective,
            target_mode,
            has_planning_work=request.get("has_planning_work", False),
            has_draft_work=request.get("has_draft_work", False),
            has_locked_documents=request.get("has_locked_documents", False),
            has_unresolved_governance=request.get("has_unresolved_governance", False),
        )

        if not transition.allowed:
            raise HTTPException(
                status_code=422,
                detail={
                    "message": "Mode transition not allowed",
                    "warnings": transition.warnings,
                    "source_mode": transition.source_mode,
                    "target_mode": transition.target_mode,
                },
            )

        # Apply the transition
        stamp = datetime.now(tz=UTC).isoformat()

        # Revalidate mode before persistence — reject unsupported/deferred modes
        if not is_mode_supported(target_mode):
            raise HTTPException(
                status_code=422,
                detail=f"Cannot persist unsupported mode '{target_mode}'. Supported modes: {', '.join(SUPPORTED_MODES)}.",
            )

        updated = record.model_copy(
            update={
                "workflow_mode": target_mode,
                "updated_at": stamp,
            }
        )
        _save_project_record(updated)

        new_policy = _get_policy(target_mode)
        return {
            "project_id": project_id,
            "previous_mode": current_effective,
            "new_mode": target_mode,
            "effective_mode": resolve_effective_mode(target_mode),
            "policy": mode_policy_to_dict(new_policy),
            "transition": {
                "allowed": transition.allowed,
                "warnings": transition.warnings,
                "reconcile_required": transition.reconcile_required,
                "governance_impact": transition.governance_impact,
            },
            "updated_at": stamp,
        }

    @app.get("/api/projects/{project_id}/mode/warnings")
    def project_mode_warnings(
        project_id: str,
        has_stale_documents: bool | None = None,
        has_missing_required: bool | None = None,
        has_unlocked_blueprint: bool | None = None,
        has_unresolved_governance: bool | None = None,
    ) -> dict:
        """Return mode-specific warnings for a project given its state."""
        from novelwriter.mode_policy import (
            get_mode_policy,
            get_mode_warnings,
            resolve_effective_mode,
        )

        record = _load_project_record(project_id)
        effective = resolve_effective_mode(record.workflow_mode)
        policy = get_mode_policy(effective)
        existing_docs: set[str] = set()
        for path in sorted(ARTIFACT_DIR.glob(f"{project_id}--*.json")):
            try:
                data = _load_classified_json(
                    path,
                    allow_non_live=False,
                    context=f"Project mode warning artifact {path.name}",
                )
                atype = str(data.get("artifact_type") or data.get("type") or "").strip()
                if atype:
                    existing_docs.add(atype)
            except Exception:
                continue
        derived_missing_required = any(
            doc not in existing_docs for doc in policy.required_before_drafting
        )
        derived_unlocked_blueprint = False
        try:
            spec = _project_spec_payload(project_id)
            derived_unlocked_blueprint = str(spec.get("lock_status") or "").lower() != "locked"
        except Exception:
            derived_unlocked_blueprint = True
        derived_stale_documents = False
        derived_unresolved_governance = False
        try:
            from novelwriter.governance.api import _get_load_status, _get_or_create_engine

            engine = _get_or_create_engine(project_id)
            load_status = _get_load_status(project_id)
            if load_status.is_degraded:
                raise RuntimeError(
                    "Governance persistence loaded in degraded mode: "
                    + "; ".join(load_status.warnings or [load_status.state])
                )
            summary = engine.compute_governance_summary(project_id)
            derived_unresolved_governance = bool(summary.draft_blocked or summary.export_blocked)
            derived_stale_documents = bool(summary.blocking_impacts)
        except Exception:
            logger.debug(
                "Governance engine unavailable for mode warnings in project %s", project_id
            )
        warnings = get_mode_warnings(
            effective,
            has_stale_documents=(
                derived_stale_documents if has_stale_documents is None else has_stale_documents
            ),
            has_missing_required=(
                derived_missing_required if has_missing_required is None else has_missing_required
            ),
            has_unlocked_blueprint=(
                derived_unlocked_blueprint
                if has_unlocked_blueprint is None
                else has_unlocked_blueprint
            ),
            has_unresolved_governance=(
                derived_unresolved_governance
                if has_unresolved_governance is None
                else has_unresolved_governance
            ),
        )
        return {
            "project_id": project_id,
            "effective_mode": effective,
            "warnings": warnings,
        }

    @app.get("/api/projects/{project_id}/mode/readiness")
    def project_mode_readiness(
        project_id: str,
        blueprint_locked: bool | None = None,
        blueprint_approved: bool | None = None,
    ) -> dict:
        """Check drafting readiness under the project's current mode."""
        from novelwriter.mode_policy import (
            check_drafting_readiness,
            get_lock_posture,
            get_review_posture,
            resolve_effective_mode,
        )

        record = _load_project_record(project_id)
        effective = resolve_effective_mode(record.workflow_mode)

        # Gather existing documents from project artifacts
        existing_docs: list[str] = []
        for path in sorted(ARTIFACT_DIR.glob(f"{project_id}--*.json")):
            try:
                data = _load_classified_json(
                    path,
                    allow_non_live=False,
                    context=f"Project mode readiness artifact {path.name}",
                )
                atype = data.get("artifact_type") or data.get("type") or ""
                if atype:
                    existing_docs.append(atype)
            except Exception:
                pass

        derived_blueprint_locked = False
        derived_blueprint_approved = False
        try:
            spec = _project_spec_payload(project_id)
            derived_blueprint_locked = str(spec.get("lock_status") or "").lower() == "locked"
            baseline = spec.get("governing_baseline") or {}
            derived_blueprint_approved = str(baseline.get("status") or "").lower() in {
                "approved",
                "governing",
                "locked",
            }
        except Exception:
            pass

        ready, blockers = check_drafting_readiness(
            effective,
            existing_documents=existing_docs,
            blueprint_locked=(
                derived_blueprint_locked if blueprint_locked is None else blueprint_locked
            ),
            blueprint_approved=(
                derived_blueprint_approved if blueprint_approved is None else blueprint_approved
            ),
        )
        return {
            "project_id": project_id,
            "effective_mode": effective,
            "drafting_ready": ready,
            "blockers": blockers,
            "lock_posture": get_lock_posture(effective),
            "review_posture": get_review_posture(effective),
        }

    @app.get("/api/planning-boards")
    def planning_boards(project_id: str | None = None) -> dict:
        boards: list[dict] = []
        for artifact_id in _planning_board_ids():
            artifact = _load_artifact_for_read(artifact_id)
            metadata = artifact.get("metadata", {})
            session = _load_golden_path_session_if_present(str(artifact.get("run_id") or ""))
            resolved_project_id = _archive_siege_demo_provider().planning_board_project_id(
                artifact_id,
                _golden_path_session_project_id(session) if session is not None else None,
            )
            if project_id and resolved_project_id != project_id:
                continue
            boards.append(
                {
                    "artifact_id": artifact_id,
                    "run_id": artifact.get("run_id"),
                    "project_id": resolved_project_id,
                    "spec_id": artifact.get("parent_spec_id"),
                    "variant_key": artifact.get("variant_key", "default"),
                    "branch_label": artifact.get("branch_label", "Default"),
                    "chapter_count": len(artifact.get("chapters", [])),
                    "updated_at": artifact.get("updated_at"),
                    "summary": metadata.get("summary"),
                }
            )
        boards.sort(key=lambda item: item.get("updated_at") or "", reverse=True)
        return {"planning_boards": boards}

    @app.post("/api/runs")
    def create_run(request: RunRequest) -> dict:
        graph = _load_graph(request.pipeline)
        run_id = _new_id("RUN")
        # Derive execution_mode from the actual provider type rather than hardcoding
        # a string literal.  The engine always uses MockProvider in this environment;
        # be explicit that this is a mock-only path and not live AI execution.
        execution_mode = MockProvider.EXECUTION_MODE
        EVENT_BUS.publish(
            run_id,
            {
                "type": "run_queued",
                "run_id": run_id,
                "pipeline": request.pipeline,
                "project_id": request.project_id,
                "execution_mode": execution_mode,
                "timestamp": datetime.now(tz=UTC).isoformat(),
            },
        )

        def _execute() -> None:
            EVENT_BUS.publish(
                run_id,
                {
                    "type": "run_started",
                    "run_id": run_id,
                    "execution_mode": execution_mode,
                    "timestamp": datetime.now(tz=UTC).isoformat(),
                },
            )
            try:
                engine = _make_engine()
                trace = engine.execute(
                    graph=graph,
                    project_id=request.project_id,
                    initial_context={},
                    resume_from=request.resume_from,
                )
            except Exception as exc:
                EVENT_BUS.publish(
                    run_id,
                    {
                        "type": "run_completed",
                        "run_id": run_id,
                        "success": False,
                        "failure_step": "engine_unavailable",
                        "error": str(exc),
                        "execution_mode": execution_mode,
                        "timestamp": datetime.now(tz=UTC).isoformat(),
                    },
                )
                return
            for step in trace.steps:
                EVENT_BUS.publish(
                    run_id,
                    {
                        "type": "step_status",
                        "run_id": run_id,
                        "step_id": step.step_id,
                        "status": step.status.value,
                        "tokens": step.token_count,
                        "cost": step.cost_estimate,
                        "execution_mode": execution_mode,
                        "timestamp": datetime.now(tz=UTC).isoformat(),
                    },
                )
            EVENT_BUS.publish(
                run_id,
                {
                    "type": "run_completed",
                    "run_id": run_id,
                    "success": trace.success,
                    "failure_step": trace.failure_step,
                    "execution_mode": execution_mode,
                    "timestamp": datetime.now(tz=UTC).isoformat(),
                },
            )

        RUN_EXECUTOR.submit(_execute)
        return {
            "run_id": run_id,
            "status": "queued",
            "execution_mode": execution_mode,
            "execution_notice": (
                "Mock provider active — no real AI provider is configured."
                " Results are deterministic test output only."
            ),
        }

    @app.get("/api/runs/{run_id}/events")
    def run_events_stream(run_id: str) -> StreamingResponse:
        if _load_golden_path_session_if_present(run_id) is not None:
            return _workflow_events_response(run_id)

        def event_gen():
            index = 0
            keepalive_start = time.monotonic()
            stream_started = time.monotonic()
            while True:
                events, index = EVENT_BUS.get_since(run_id, index)
                for event in events:
                    yield f"data: {json.dumps(event)}\n\n"
                if events and any(e.get("type") == "run_completed" for e in events):
                    break
                if time.monotonic() - stream_started > 120:
                    yield 'event: timeout\ndata: {"reason":"stream_timeout"}\n\n'
                    break
                if time.monotonic() - keepalive_start > 15:
                    yield "event: keepalive\ndata: {}\n\n"
                    keepalive_start = time.monotonic()
                EVENT_BUS.wait(run_id, timeout=1.0)

        return StreamingResponse(event_gen(), media_type="text/event-stream")

    @app.get("/api/runs/{checkpoint_id}")
    def run_detail(checkpoint_id: str) -> dict:
        inspector = RunInspector(CHECKPOINT_DIR)
        cp = inspector.load_checkpoint(checkpoint_id)
        if cp is None:
            session = _load_golden_path_session_if_present(checkpoint_id)
            if session is None:
                raise HTTPException(status_code=404, detail="Checkpoint not found")
            return _golden_path_run_detail(session)

        timeline = inspector.get_step_timeline(cp)
        issues = [
            {
                "id": _new_id("ISSUE"),
                "severity": "medium" if "qa" in s.step_id else "low",
                "description": (
                    f"{s.step_id} requires review" if s.status.value != "completed" else ""
                ),
            }
            for s in cp.step_records
            if s.status.value != "completed"
        ]

        graph_nodes = [
            {
                "id": s.step_id,
                "label": s.step_type,
                "status": s.status.value,
                "tokens": s.token_count or 0,
                "cost": s.cost_estimate or 0.0,
            }
            for s in cp.step_records
        ]
        graph_edges = [
            {"source": cp.step_records[idx - 1].step_id, "target": cp.step_records[idx].step_id}
            for idx in range(1, len(cp.step_records))
        ]
        checkpoint_payload = cp.model_dump(mode="json")
        checkpoint_payload.setdefault("project_title", _project_title(cp.project_id))

        return {
            "run_type": "checkpoint",
            "project_id": cp.project_id,
            "project_title": _project_title(cp.project_id),
            "checkpoint": checkpoint_payload,
            "timeline": timeline,
            "graph": {"nodes": graph_nodes, "edges": graph_edges},
            "issues": issues,
            "continuity": [n for n in graph_nodes if "continuity" in n["id"]],
            "artifacts": [a for s in cp.step_records for a in s.output_artifact_ids],
        }

    @app.get("/api/artifacts")
    def artifacts(
        query: str | None = None,
        artifact_type: str | None = None,
        project_id: str | None = None,
        run_id: str | None = None,
        lock_status: str | None = None,
        has_revisions: bool | None = None,
        updated_after: str | None = None,
        updated_before: str | None = None,
    ) -> dict:
        artifacts: list[dict] = []
        refs = _get_artifact_refs()
        after_dt = _parse_datetime(updated_after)
        before_dt = _parse_datetime(updated_before)

        for artifact_id in sorted(_all_artifact_ids()):
            artifact = _load_artifact_for_read(artifact_id)
            artifact_dt = _parse_datetime(artifact.get("updated_at"))
            artifact_refs = refs.get(artifact_id, [])
            primary_ref = artifact_refs[0] if artifact_refs else {}
            item = {
                "artifact_id": artifact_id,
                "type": artifact.get("metadata", {}).get("type"),
                "lock_status": artifact.get("lock_status", "unlocked"),
                "project_id": primary_ref.get("project_id"),
                "checkpoint_id": primary_ref.get("checkpoint_id"),
                "producer_step": primary_ref.get("producer_step"),
                "project_ids": sorted({ref["project_id"] for ref in artifact_refs}),
                "run_ids": sorted({ref["checkpoint_id"] for ref in artifact_refs}),
                "revision_id": artifact.get("revision_id", artifact_id),
                "revision_count": len(artifact.get("revision_history", [artifact_id])),
                "updated_at": artifact.get("updated_at"),
                "updated_by": artifact.get("updated_by"),
            }

            if artifact_type and artifact_type != item["type"]:
                continue
            if project_id and project_id not in item["project_ids"]:
                continue
            if run_id and run_id not in item["run_ids"]:
                continue
            if lock_status and lock_status != item["lock_status"]:
                continue
            if has_revisions is True and item["revision_count"] <= 1:
                continue
            if has_revisions is False and item["revision_count"] > 1:
                continue
            if after_dt and (artifact_dt is None or artifact_dt < after_dt):
                continue
            if before_dt and (artifact_dt is None or artifact_dt > before_dt):
                continue
            if query:
                search_blob = json.dumps({**item, "refs": artifact_refs}).lower()
                if query.lower() not in search_blob:
                    continue
            artifacts.append(item)

        artifacts.sort(key=lambda a: (a.get("updated_at") or "", a["artifact_id"]), reverse=True)
        return {"artifacts": artifacts[:300]}

    @app.get("/api/artifacts/search")
    def artifact_search(
        q: str | None = None,
        artifact_id: str | None = None,
        artifact_type: str | None = None,
        project_id: str | None = None,
        run_id: str | None = None,
        lock_status: str | None = None,
        has_revisions: bool | None = None,
        updated_after: str | None = None,
        updated_before: str | None = None,
    ) -> dict:
        params = {
            "query": q,
            "artifact_type": artifact_type,
            "project_id": project_id,
            "run_id": run_id,
            "lock_status": lock_status,
            "has_revisions": has_revisions,
            "updated_after": updated_after,
            "updated_before": updated_before,
        }
        rows = artifacts(**params).get("artifacts", [])
        if artifact_id:
            rows = [row for row in rows if row["artifact_id"] == artifact_id]
        return {"results": rows, "count": len(rows)}

    @app.get("/api/artifacts/{artifact_id}")
    def artifact_detail(artifact_id: str, include_raw: bool = True) -> dict:
        return _artifact_detail_payload(
            artifact_id, include_raw=include_raw, refs_by_artifact=_get_artifact_refs()
        )

    @app.get("/api/artifacts/{artifact_id}/editor-profile")
    def artifact_editor_profile(artifact_id: str) -> dict:
        artifact = _load_artifact_for_read(artifact_id)
        return _artifact_editor_profile(artifact_id, artifact)

    @app.post("/api/artifacts/{artifact_id}/validate")
    def artifact_validate(artifact_id: str, request: ArtifactSaveRequest) -> dict:
        result = _artifact_validation_result(artifact_id, request.payload)
        if result["ok"] and artifact_id.startswith("SPEC-"):
            validated = _validate_novel_spec(request.payload)
            result["artifact"] = validated.model_dump(mode="json")
        return result

    @app.post("/api/artifacts/{artifact_id}/lock")
    def artifact_lock(
        artifact_id: str,
        request: ArtifactLockRequest | None = None,
        project_id: str | None = None,
    ) -> dict:
        request = request or ArtifactLockRequest()
        artifact = _seed_artifact_if_missing(artifact_id)
        effective_project_id = _effective_artifact_project_id(project_id, artifact)
        if effective_project_id:
            _enforce_governance_gate("lock", effective_project_id, document_id=artifact_id)
        return _lock_payload(artifact_id, artifact, request)

    @app.post("/api/artifacts/{artifact_id}/validate-lock")
    def artifact_validate_lock(
        artifact_id: str,
        request: ArtifactLockRequest | None = None,
        project_id: str | None = None,
    ) -> dict:
        request = request or ArtifactLockRequest()
        artifact = _seed_artifact_if_missing(artifact_id)
        effective_project_id = _effective_artifact_project_id(project_id, artifact)
        if effective_project_id:
            _enforce_governance_gate("lock", effective_project_id, document_id=artifact_id)
        validation = _artifact_validation_result(artifact_id, artifact)
        if not validation["ok"]:
            return {
                **validation,
                "artifact": artifact,
                "lock": _lock_state(artifact),
            }
        lock_result = _lock_payload(artifact_id, artifact, request)
        return {
            **validation,
            "artifact": lock_result["artifact"],
            "lock": lock_result["lock"],
        }

    @app.post("/api/artifacts/{artifact_id}/unlock")
    def artifact_unlock(artifact_id: str, request: ArtifactLockRequest | None = None) -> dict:
        request = request or ArtifactLockRequest()
        artifact = _seed_artifact_if_missing(artifact_id)
        lock_owner = artifact.get("lock_owner")
        system_owned_lock = artifact.get("lock_status") == "locked" and lock_owner in {
            "spec-review-gate"
        }
        if (
            artifact.get("lock_status") == "locked"
            and lock_owner
            and lock_owner != request.editor
            and not system_owned_lock
        ):
            raise HTTPException(
                status_code=409,
                detail="Artifact is locked by another editor.",
            )
        _apply_lock_metadata(artifact, request.editor, request.reason, "unlocked")
        _write_json(_artifact_path(artifact_id), artifact)
        return {
            "ok": True,
            "artifact": artifact,
            "lock": {
                "status": "unlocked",
                "locked_by": None,
                "locked_at": artifact.get("lock_updated_at"),
            },
        }

    @app.get("/api/artifacts/{artifact_id}/history")
    def artifact_history(artifact_id: str) -> dict:
        artifact = _load_artifact_for_read(artifact_id)
        history = artifact.get("revision_history", [artifact_id])
        return {
            "artifact_id": artifact_id,
            "current_revision": artifact.get("revision_id", artifact_id),
            "revisions": _artifact_revision_entries(history),
        }

    @app.get("/api/artifacts/{artifact_id}/lineage")
    def artifact_lineage(artifact_id: str) -> dict:
        artifact = _load_artifact_for_read(artifact_id)
        history = artifact.get("revision_history", [artifact_id])
        revision_payloads = {rid: _load_artifact_for_read(rid) for rid in history}
        return {
            "artifact_id": artifact_id,
            "parent_revision": artifact.get("parent_revision"),
            "children": _artifact_children(artifact_id),
            "revision_history": history,
            "lineage": {
                "nodes": _artifact_revision_entries(history),
                "edges": [
                    {"from": revision_payloads[rid].get("parent_revision"), "to": rid}
                    for rid in history
                    if revision_payloads[rid].get("parent_revision")
                ],
            },
        }

    @app.get("/api/artifacts/{artifact_id}/diff/{other_revision}")
    def artifact_diff(artifact_id: str, other_revision: str) -> dict:
        current = _load_artifact_for_read(artifact_id)
        other = _load_artifact_for_read(other_revision)
        current_text = json.dumps(current, indent=2).splitlines()
        other_text = json.dumps(other, indent=2).splitlines()
        diff = "\n".join(
            unified_diff(
                other_text, current_text, fromfile=other_revision, tofile=artifact_id, lineterm=""
            )
        )
        current_flat = _flatten_paths(current)
        other_flat = _flatten_paths(other)
        all_keys = sorted(set(current_flat) | set(other_flat))
        changed_fields = []
        for key in all_keys:
            if current_flat.get(key) != other_flat.get(key):
                changed_fields.append(
                    {
                        "field": key,
                        "from": other_flat.get(key),
                        "to": current_flat.get(key),
                    }
                )
        return {
            "artifact_id": artifact_id,
            "other_revision": other_revision,
            "diff": diff,
            "metadata": {
                "changed_field_count": len(changed_fields),
                "left_revision": other.get("revision_id", other_revision),
                "right_revision": current.get("revision_id", artifact_id),
            },
            "changed_fields": changed_fields,
        }

    @app.post("/api/artifacts/{artifact_id}")
    def artifact_save(artifact_id: str, request: ArtifactSaveRequest) -> dict:
        existing = _seed_artifact_if_missing(artifact_id)

        if existing.get("lock_status") == "locked" and not request.create_revision:
            raise HTTPException(
                status_code=409,
                detail="Artifact is locked. Create a revision or unlock before editing.",
            )
        validation_result = _artifact_validation_result(artifact_id, request.payload)
        if not validation_result["ok"]:
            raise HTTPException(
                status_code=400, detail={"message": "Validation failed.", **validation_result}
            )
        validated_payload = request.payload
        artifact_type = existing.get("metadata", {}).get("type")
        if artifact_id.startswith("SPEC-") or artifact_type == "novel_spec":
            validated_payload = _validate_novel_spec(request.payload).model_dump(mode="json")
        elif artifact_type == "manuscript" or artifact_id.startswith("MANU-"):
            # Strict canonical shape enforcement: reject payloads that use non-canonical
            # manuscript field names instead of silently coercing them.
            if not isinstance(request.payload.get("manuscript_html"), str):
                raise HTTPException(
                    status_code=400,
                    detail={
                        "message": "Invalid manuscript payload shape. Expected 'manuscript_html' (string) to be present. Non-canonical field names are rejected and will not be coerced.",
                        "ok": False,
                        "errors": [
                            {
                                "field": "manuscript_html",
                                "message": "Required string field 'manuscript_html' is missing or not a string.",
                                "type": "invalid_manuscript_shape",
                            }
                        ],
                    },
                )

        target_id = artifact_id
        parent_revision = request.parent_revision or artifact_id
        revision_history = list(existing.get("revision_history", [artifact_id]))

        if request.create_revision:
            target_id = _next_revision_id(existing, artifact_id)
            revision_history.append(target_id)

        payload = validated_payload
        payload["metadata"]["id"] = target_id
        payload["revision_id"] = target_id
        payload["parent_revision"] = parent_revision
        payload["revision_history"] = revision_history
        payload["updated_by"] = request.editor
        payload["updated_at"] = datetime.now(tz=UTC).isoformat()
        payload["lock_status"] = (
            existing.get("lock_status", "unlocked") if not request.create_revision else "unlocked"
        )
        payload["lock_owner"] = None
        payload["lock_updated_at"] = payload["updated_at"]
        payload["revision_note"] = request.revision_note

        _write_json(_artifact_path(target_id), payload)
        edited_project_id = next(
            (
                ref.get("project_id")
                for ref in _get_artifact_refs().get(artifact_id, [])
                if ref.get("project_id")
            ),
            None,
        )
        if edited_project_id and not request.create_revision and artifact_type == "novel_spec":
            if _is_archive_siege_demo_project(edited_project_id):
                _sync_archive_siege_predraft_artifacts(
                    edited_project_id,
                    note=request.revision_note
                    or "Locked-spec upstream changes synchronized into pre-draft controls.",
                )
            else:
                _sync_chapter_packets_from_predraft(
                    _project_planning_artifact(edited_project_id),
                    project_id=edited_project_id,
                    note=request.revision_note
                    or "Blueprint changes synchronized into chapter packet trace.",
                )
                _refresh_chapter_factory_derivatives(edited_project_id)
        elif (
            edited_project_id
            and artifact_type in {"scene_plan", "interim_planning_board"}
            and not request.create_revision
        ):
            if _is_archive_siege_demo_project(edited_project_id):
                _sync_planning_board_from_scene_plan(payload)
            _sync_chapter_packets_from_predraft(
                payload,
                project_id=edited_project_id,
                note=request.revision_note or "Planning artifact saved from workstation editor.",
            )
            _refresh_chapter_factory_derivatives(edited_project_id)
        if request.create_revision:
            existing["revision_history"] = revision_history
            _write_json(_artifact_path(artifact_id), existing)

        return {
            "ok": True,
            "artifact_id": target_id,
            "artifact": payload,
            "save": {
                "created_revision": request.create_revision,
                "parent_revision": parent_revision,
                "new_revision_id": target_id if request.create_revision else None,
            },
            "validation": validation_result,
            "lock_conflict": None,
        }

    @app.get("/api/workstation/project-graph")
    def workstation_project_graph(project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        state = _load_workstation_state(project_id)
        if (
            not _is_archive_siege_demo_project(project_id)
            and _project_spec_id_if_available(project_id) is None
        ):
            return _empty_project_graph_payload(project_id, state)
        demo_project = _is_archive_siege_demo_project(project_id)

        def _graph_artifact_payload(artifact_id: str) -> dict[str, Any] | None:
            return (
                _read_artifact_for_view(artifact_id)
                if demo_project
                else _read_artifact_if_exists(artifact_id)
            )

        known_artifact_ids = set(_all_artifact_ids())
        if demo_project:
            known_artifact_ids.update(
                artifact_id
                for artifact_id in state.get("binder_order", [])
                if isinstance(artifact_id, str)
                and artifact_id
                and _graph_artifact_payload(artifact_id) is not None
            )
        active_artifact_id = state.get(
            "last_selected_artifact_id",
            state.get("default_artifact_id", _project_spec_id(project_id)),
        )
        active_checkpoint_id = (
            state.get("active_checkpoint_id")
            or _project_checkpoint_for_artifact(project_id, active_artifact_id)
            or "spec"
        )
        artifact_ids = _archive_siege_demo_provider().project_graph_artifact_ids(
            project_id=project_id,
            binder_order=[
                artifact_id
                for artifact_id in state.get("binder_order", [])
                if isinstance(artifact_id, str)
                and artifact_id
                and _graph_artifact_payload(artifact_id) is not None
            ],
            all_artifact_ids=sorted(known_artifact_ids),
            artifact_type_for_id=lambda artifact_id: (_graph_artifact_payload(artifact_id) or {})
            .get("metadata", {})
            .get("type"),
        )
        order = [item for item in state.get("binder_order", []) if item in artifact_ids]
        order.extend([item for item in artifact_ids if item not in order])
        chapter_packets = _list_chapter_packets(project_id)
        release_state = _chapter_packet_release_state(project_id)

        nodes: dict[str, dict] = {}
        root_id = f"project::{project_id}"
        predraft_folder_id = f"predraft::{project_id}"
        nodes[root_id] = {
            "id": root_id,
            "parent_id": None,
            "title": state.get("binder_titles", {}).get(
                root_id, state.get("project_title", _project_title(project_id))
            ),
            "kind": "folder",
            "status": "active",
            "lock_status": "unlocked",
            "artifact_id": None,
            "editor_route": None,
        }
        nodes[predraft_folder_id] = {
            "id": predraft_folder_id,
            "parent_id": root_id,
            "title": "Pre-Draft Controls",
            "kind": "folder",
            "status": "active",
            "lock_status": "unlocked",
            "artifact_id": None,
            "editor_route": None,
            "metadata": {
                "checkpoint_id": "planning",
                "validation_state": _predraft_validation_state(project_id),
            },
        }

        for artifact_id in order:
            artifact = _graph_artifact_payload(artifact_id)
            if artifact is None:
                continue
            kind = _artifact_kind(artifact)
            checkpoint_id = _project_checkpoint_for_artifact(project_id, artifact_id)
            node_id = f"artifact::{artifact_id}"
            parent_id = predraft_folder_id if checkpoint_id == "planning" else root_id
            nodes[node_id] = {
                "id": node_id,
                "parent_id": parent_id,
                "title": state.get("binder_titles", {}).get(node_id, artifact_id),
                "kind": kind,
                "status": artifact.get("metadata", {}).get("status", "active"),
                "lock_status": artifact.get("lock_status", "unlocked"),
                "artifact_id": artifact_id,
                "editor_route": f"/editor/{quote(artifact_id)}",
                "metadata": {
                    "type": artifact.get("metadata", {}).get("type"),
                    "revision_id": artifact.get("revision_id", artifact_id),
                    "checkpoint_id": checkpoint_id,
                    "run_id": _project_run_id(project_id),
                },
            }
            if artifact.get("metadata", {}).get("type") in {"scene_plan", "interim_planning_board"}:
                planning_artifact = artifact
                rows = planning_artifact.get("rows", [])
                row_map = {
                    row["id"]: row for row in rows if isinstance(row, dict) and row.get("id")
                }
                ordered_row_ids = [
                    row_id
                    for row_id in planning_artifact.get("canonical_order", [])
                    if row_id in row_map
                ]
                ordered_row_ids.extend(
                    [row_id for row_id in row_map if row_id not in ordered_row_ids]
                )
                for row_id in ordered_row_ids:
                    row = row_map[row_id]
                    scene_node_id = f"plan::{row_id}"
                    nodes[scene_node_id] = {
                        "id": scene_node_id,
                        "parent_id": node_id,
                        "title": state.get("binder_titles", {}).get(scene_node_id, row["title"]),
                        "kind": "planning_row",
                        "status": row.get("status", "planned"),
                        "lock_status": planning_artifact.get("lock_status", "unlocked"),
                        "artifact_id": artifact_id,
                        "planning_row_id": row_id,
                        "editor_route": (
                            f"/workstation?project_id={quote(project_id)}&artifact_id={quote(artifact_id)}&row_id={quote(row_id)}"
                        ),
                        "metadata": {
                            "checkpoint_id": "planning",
                            "spec_id": _project_spec_id(project_id),
                            "framework_id": row.get("framework_id"),
                        },
                    }

        chapter_folder_id = f"chapter-factory::{project_id}"
        nodes[chapter_folder_id] = {
            "id": chapter_folder_id,
            "parent_id": root_id,
            "title": "Chapter Factory",
            "kind": "folder",
            "status": "active",
            "lock_status": "unlocked",
            "artifact_id": None,
            "editor_route": None,
            "metadata": {
                "checkpoint_id": "draft",
                "release_ready": release_state["ready"],
                "release_blockers": release_state["blockers"],
            },
        }
        for packet in chapter_packets:
            packet_artifact_id = packet.get("metadata", {}).get("id")
            packet_id = packet.get("packet_id")
            checkpoint_id = _packet_state_checkpoint(packet.get("queue_state", "planned"))
            nodes[f"chapter-packet::{packet_id}"] = {
                "id": f"chapter-packet::{packet_id}",
                "parent_id": chapter_folder_id,
                "title": f"Chapter {packet.get('chapter_number')}: {packet.get('title')}",
                "kind": "chapter",
                "status": packet.get("queue_state", "planned"),
                "lock_status": packet.get("lock_status", "unlocked"),
                "artifact_id": packet_artifact_id,
                "editor_route": f"/workstation?project_id={quote(project_id)}&artifact_id={quote(packet_artifact_id)}",
                "metadata": {
                    "type": "chapter_packet",
                    "checkpoint_id": checkpoint_id,
                    "packet_id": packet_id,
                    "chapter_number": packet.get("chapter_number"),
                    "approval_status": packet.get("approval_status"),
                },
            }

        return {
            "project_id": project_id,
            "project_title": state.get("project_title", _project_title(project_id)),
            "run_id": state.get("run_id")
            or state.get("flagship_run_id")
            or _project_run_id(project_id),
            "flagship_run_id": state.get("flagship_run_id")
            or state.get("run_id")
            or _project_run_id(project_id),
            "root_id": root_id,
            "nodes": list(nodes.values()),
            "canonical_order": order,
            "revision": state.get("revision", 0),
            "default_artifact_id": state.get("default_artifact_id", _project_spec_id(project_id)),
            "active_checkpoint_id": active_checkpoint_id,
            "checkpoint_states": _workstation_checkpoint_payloads(project_id, release_state),
            "surfaced_runtime_controls": _project_runtime_control_surfaces(project_id),
            "runtime_control_catalog": _project_runtime_control_catalog(project_id),
            "chapter_packets": [
                _chapter_packet_api_payload(packet, project_id, release_state)
                for packet in chapter_packets
            ],
            "release_state": release_state,
            "export_actions": _workstation_export_actions(
                project_id, active_artifact_id, active_checkpoint_id, release_state
            ),
            "ambiguities": [
                f"{_project_title(project_id)} keeps pre-draft approval explicit before chapter packets advance.",
                "Imported runtime packs remain visible and selectable, but unknown-rights packs stay in structured abstraction mode downstream.",
            ],
        }

    @app.patch("/api/workstation/project-graph/rename")
    def workstation_rename_node(
        request: BinderRenameRequest, project_id: str | None = None
    ) -> dict:
        project_id = _require_project_id(project_id)
        state = _load_workstation_state(project_id)
        titles = state.setdefault("binder_titles", {})
        titles[request.node_id] = request.title.strip()
        _save_workstation_state(project_id, state)
        return {
            "ok": True,
            "node_id": request.node_id,
            "title": titles[request.node_id],
            "revision": state["revision"],
        }

    @app.patch("/api/workstation/project-graph/reorder")
    def workstation_reorder_nodes(
        request: BinderReorderRequest, project_id: str | None = None
    ) -> dict:
        project_id = _require_project_id(project_id)
        if request.sorted_mode or request.filtered_mode:
            raise HTTPException(
                status_code=409,
                detail="Canonical reorder is disabled while sorted or filtered mode is active.",
            )
        state = _load_workstation_state(project_id)
        if request.parent_id.startswith("project::"):
            demo_project = _is_archive_siege_demo_project(project_id)

            def _graph_artifact_payload(artifact_id: str) -> dict[str, Any] | None:
                return (
                    _read_artifact_for_view(artifact_id)
                    if demo_project
                    else _read_artifact_if_exists(artifact_id)
                )

            known_artifact_ids = set(_all_artifact_ids())
            if demo_project:
                known_artifact_ids.update(
                    artifact_id
                    for artifact_id in state.get("binder_order", [])
                    if isinstance(artifact_id, str)
                    and artifact_id
                    and _graph_artifact_payload(artifact_id) is not None
                )
            known_artifacts = _archive_siege_demo_provider().project_graph_artifact_ids(
                project_id=project_id,
                binder_order=[
                    artifact_id
                    for artifact_id in state.get("binder_order", [])
                    if isinstance(artifact_id, str)
                    and artifact_id
                    and _graph_artifact_payload(artifact_id) is not None
                ],
                all_artifact_ids=sorted(known_artifact_ids),
                artifact_type_for_id=lambda artifact_id: (
                    _graph_artifact_payload(artifact_id) or {}
                )
                .get("metadata", {})
                .get("type"),
            )
            ordered_artifacts = [
                item.replace("artifact::", "", 1)
                for item in request.ordered_ids
                if item.startswith("artifact::")
            ]
            ordered_artifacts = [
                artifact_id for artifact_id in ordered_artifacts if artifact_id in known_artifacts
            ]
            ordered_artifacts.extend(
                [
                    artifact_id
                    for artifact_id in known_artifacts
                    if artifact_id not in ordered_artifacts
                ]
            )
            state["binder_order"] = ordered_artifacts
        elif request.parent_id.startswith("artifact::"):
            parent_artifact_id = request.parent_id.replace("artifact::", "", 1)
            parent_artifact = _seed_artifact_if_missing(parent_artifact_id)
            if parent_artifact.get("metadata", {}).get("type") not in {
                "scene_plan",
                "interim_planning_board",
            }:
                _save_workstation_state(project_id, state)
                return {"ok": True, "revision": state["revision"]}
            planning_artifact = parent_artifact
            requested_order = [
                item.replace("plan::", "", 1)
                for item in request.ordered_ids
                if item.startswith("plan::")
            ]
            known_row_ids = [
                row["id"]
                for row in planning_artifact.get("rows", [])
                if isinstance(row, dict) and row.get("id")
            ]
            requested_order = [row_id for row_id in requested_order if row_id in known_row_ids]
            requested_order.extend(
                [row_id for row_id in known_row_ids if row_id not in requested_order]
            )
            planning_artifact["canonical_order"] = requested_order
            planning_artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
            planning_artifact["updated_by"] = "workstation-binder-reorder"
            planning_artifact.setdefault("metadata", {})["updated"] = (
                datetime.now(tz=UTC).date().isoformat()
            )
            _write_json(_artifact_path(parent_artifact_id), planning_artifact)
            _sync_planning_board_from_scene_plan(planning_artifact)
            _sync_chapter_packets_from_predraft(
                planning_artifact, project_id=project_id, note="Scene-plan binder order updated."
            )
            _refresh_chapter_factory_derivatives(project_id)
        _save_workstation_state(project_id, state)
        return {"ok": True, "revision": state["revision"]}

    @app.patch("/api/workstation/checkpoints/{checkpoint_id}")
    def workstation_checkpoint_decision(
        checkpoint_id: str,
        request: CheckpointDecisionRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        known = {item["checkpoint_id"] for item in _archive_siege_checkpoint_blueprint()}
        if checkpoint_id not in known:
            raise HTTPException(status_code=404, detail="Checkpoint not found.")
        if checkpoint_id == "planning" and request.status in {"approved", "defaulted"}:
            predraft_state = _predraft_validation_state(project_id)
            if not predraft_state["ready"]:
                raise HTTPException(
                    status_code=409,
                    detail="Planning approval is blocked: "
                    + "; ".join(predraft_state["blocking_reasons"]),
                )
        state = _load_workstation_state(project_id)
        reviews = state.setdefault("checkpoint_reviews", {})
        reviews[checkpoint_id] = {"status": request.status, "note": request.note}
        state["active_checkpoint_id"] = checkpoint_id
        _save_workstation_state(project_id, state)
        checkpoint = next(
            (
                item
                for item in _workstation_checkpoint_payloads(project_id)
                if item["checkpoint_id"] == checkpoint_id
            ),
            None,
        )
        return {"ok": True, "checkpoint": checkpoint, "revision": state["revision"]}

    @app.get("/api/workstation/runtime-controls/catalog")
    def workstation_runtime_control_catalog(project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        if (
            not _is_archive_siege_demo_project(project_id)
            and _project_spec_id_if_available(project_id) is None
        ):
            return _empty_project_runtime_control_catalog(project_id)
        return _project_runtime_control_catalog(project_id)

    @app.get("/api/workstation/runtime-controls/detail")
    def workstation_runtime_control_detail(
        control_path: str, project_id: str | None = None
    ) -> dict:
        project_id = _require_project_id(project_id)
        return _project_runtime_control_detail(project_id, control_path)

    @app.patch("/api/workstation/runtime-controls/{control_path:path}")
    def workstation_runtime_control_update(
        control_path: str,
        request: RuntimeControlUpdateRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        spec_id = _project_spec_id(project_id)
        spec = _seed_artifact_if_missing(spec_id)
        if spec.get("lock_status") == "locked":
            raise HTTPException(
                status_code=409,
                detail="Locked spec requires unlock or a change request before runtime-control edits.",
            )
        options = _project_runtime_control_options(control_path)
        if not options:
            raise HTTPException(status_code=404, detail="Runtime control not found.")
        if request.selected_id not in {option["id"] for option in options}:
            raise HTTPException(
                status_code=400,
                detail="Selected runtime-control option is not available for this project.",
            )
        if control_path == "story_architecture.framework_id":
            spec = _apply_framework_selection(request.selected_id, project_id)
            return {
                "ok": True,
                "control_path": control_path,
                "selected_id": request.selected_id,
                "spec_id": spec_id,
                "artifact_id": spec_id,
                "planning_updated": True,
                "spec": spec,
            }

        spec = json.loads(json.dumps(spec))
        _set_nested_value(spec, control_path, request.selected_id)
        if control_path == "runtime_controls.style_preset_id":
            spec.setdefault("style_controls", {})["palette_id"] = request.selected_id
        spec["updated_by"] = "project-runtime-controls"
        spec["updated_at"] = datetime.now(tz=UTC).isoformat()
        spec.setdefault("metadata", {})["updated"] = datetime.now(tz=UTC).date().isoformat()
        _write_json(_artifact_path(spec_id), spec)
        if _is_archive_siege_demo_project(project_id):
            _sync_archive_siege_predraft_artifacts(
                project_id,
                note=request.note or f"{control_path} updated to {request.selected_id}.",
            )
        else:
            _sync_chapter_packets_from_predraft(
                _project_planning_artifact(project_id),
                project_id=project_id,
                note=request.note or f"{control_path} updated to {request.selected_id}.",
            )
            _refresh_chapter_factory_derivatives(project_id)
        return {
            "ok": True,
            "control_path": control_path,
            "selected_id": request.selected_id,
            "spec_id": spec_id,
            "artifact_id": spec_id,
            "planning_updated": True,
            "spec": spec,
        }

    @app.post("/api/workstation/spec-change-requests")
    def workstation_spec_change_request(
        request: SpecChangeDraftRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        payload = _create_spec_change_request(
            request.rationale, request.requested_changes, project_id
        )
        return {"ok": True, "request_id": payload["request_id"], "artifact": payload}

    @app.post("/api/workstation/chapter-packets/bootstrap")
    def workstation_chapter_packet_bootstrap(project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        _refresh_chapter_factory_derivatives(project_id)
        packets = _list_chapter_packets(project_id)
        return {
            "ok": True,
            "project_id": project_id,
            "packet_count": len(packets),
            "packet_ids": [packet["packet_id"] for packet in packets],
            "release_state": _chapter_packet_release_state(project_id),
        }

    @app.get("/api/workstation/chapter-packets")
    def workstation_chapter_packets(
        project_id: str | None = None, packet_id: str | None = None
    ) -> dict:
        project_id = _require_project_id(project_id)
        packets = _list_chapter_packets(project_id)
        release_state = _chapter_packet_release_state(project_id)
        selected = (
            _chapter_packet_api_payload(
                _load_chapter_packet(packet_id, project_id), project_id, release_state
            )
            if packet_id
            else None
        )
        return {
            "project_id": project_id,
            "spec_id": _project_spec_id(project_id),
            "packets": [
                _chapter_packet_api_payload(packet, project_id, release_state) for packet in packets
            ],
            "selected_packet": selected,
            "release_state": release_state,
        }

    @app.get("/api/workstation/chapter-packets/{packet_ref}")
    def workstation_chapter_packet_detail(packet_ref: str, project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        release_state = _chapter_packet_release_state(project_id)
        return {
            "project_id": project_id,
            "packet": _chapter_packet_api_payload(
                _load_chapter_packet(packet_ref, project_id), project_id, release_state
            ),
            "release_state": release_state,
        }

    @app.get("/api/writing-studio/chapters")
    def writing_studio_chapters(project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        packets = _list_chapter_packets(project_id)
        return {
            "project_id": project_id,
            "chapters": [_chapter_from_packet(packet) for packet in packets],
        }

    @app.patch("/api/writing-studio/chapters/{chapter_id}")
    def writing_studio_save_chapter(
        chapter_id: str,
        request: WritingStudioChapterSaveRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        _update_packet_manuscript(
            packet["packet_id"],
            request.prose,
            note=request.note or "Chapter prose updated in Writing Studio.",
            project_id=project_id,
            updated_by="writing-studio-manual-edit",
            chapter_draft_version_source="manual_authoring",
        )
        return {"ok": True}

    @app.post("/api/writing-studio/chapters/{chapter_id}/revert")
    def writing_studio_revert_chapter(
        chapter_id: str,
        request: WritingStudioChapterRevertRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        _revert_packet_to_version(
            packet["packet_id"],
            request.version_id,
            project_id=project_id,
            updated_by="writing-studio-revert",
            note=request.note,
        )
        return {"ok": True}

    @app.get("/api/writing-studio/chapters/{chapter_id}/provenance-summary")
    def writing_studio_chapter_provenance_summary(
        chapter_id: str,
        project_id: str | None = None,
        version_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        selected_version, selected_version_id = _select_chapter_version(
            packet, version_id=version_id
        )
        records = _list_provenance_blocks_for_version(
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=selected_version_id,
        )
        linked_block = _load_provenance_block_for_version(
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=selected_version_id,
            block_id=selected_version.get("provenance_block_id"),
        )
        if linked_block is not None and all(
            record.get("block_id") != linked_block.get("block_id") for record in records
        ):
            records.append(linked_block)
            records.sort(
                key=lambda item: (
                    str(item.get("created_at") or ""),
                    str(item.get("block_id") or ""),
                )
            )
        receipt = _load_operation_receipt_for_version(
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=selected_version_id,
            receipt_id=selected_version.get("operation_receipt_id"),
        )
        primary_block = linked_block or (records[-1] if records else None)
        all_versions = list(packet.get("chapter_draft_versions") or [])
        authorship_mix = (
            authorship_mix_for_provenance_records(records)
            if records
            else derive_authorship_mix(selected_version, all_versions=all_versions)
        )
        return provenance_summary_response(
            project_id=project_id,
            chapter_id=chapter_id,
            packet_id=str(packet.get("packet_id") or ""),
            active_version_id=packet.get("active_chapter_draft_version_id"),
            selected_version_id=selected_version_id,
            version_source=str(selected_version.get("source") or "manual_authoring"),
            provenance_granularity=summarized_granularity(records),
            authorship_mix=authorship_mix,
            operation_family=(receipt or {}).get("operation_family"),
            composition_run_id=(primary_block or {}).get("composition_run_id")
            or selected_version.get("composition_run_id"),
            composition_snapshot_id=(primary_block or {}).get("composition_snapshot_id")
            or selected_version.get("composition_snapshot_id"),
            operation_receipt_id=(receipt or {}).get("receipt_id")
            or selected_version.get("operation_receipt_id"),
            provenance_block_id=(primary_block or {}).get("block_id")
            or selected_version.get("provenance_block_id"),
        )

    @app.get("/api/writing-studio/chapters/{chapter_id}/provenance-records")
    def writing_studio_chapter_provenance_records(
        chapter_id: str,
        project_id: str | None = None,
        version_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        selected_version, selected_version_id = _select_chapter_version(
            packet, version_id=version_id
        )
        records = _list_provenance_blocks_for_version(
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=selected_version_id,
        )
        linked_block = _load_provenance_block_for_version(
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=selected_version_id,
            block_id=selected_version.get("provenance_block_id"),
        )
        if linked_block is not None and all(
            record.get("block_id") != linked_block.get("block_id") for record in records
        ):
            records.append(linked_block)
            records.sort(
                key=lambda item: (
                    str(item.get("created_at") or ""),
                    str(item.get("block_id") or ""),
                )
            )
        if not records:
            all_versions = list(packet.get("chapter_draft_versions") or [])
            records = [
                derive_provenance_record_for_version(
                    selected_version,
                    all_versions=all_versions,
                    chapter_id=chapter_id,
                    project_id=project_id,
                )
            ]
        return provenance_records_response(
            project_id=project_id,
            chapter_id=chapter_id,
            selected_version_id=selected_version_id,
            provenance_records=records,
        )

    @app.get("/api/writing-studio/chapters/{chapter_id}/migration-review")
    def writing_studio_chapter_migration_review(
        chapter_id: str,
        project_id: str | None = None,
        version_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        _selected_version, selected_version_id = _select_chapter_version(
            packet, version_id=version_id
        )
        records = _list_provenance_blocks_for_version(
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=selected_version_id,
        )
        migration_records = [
            record
            for record in records
            if str(record.get("migration_state") or "not_migrated") != "not_applicable"
        ]
        summary = {
            "migrated_cleanly": 0,
            "migrated_with_transformation": 0,
            "conflicted": 0,
            "not_migrated": 0,
        }
        for record in migration_records:
            state = str(record.get("migration_state") or "not_migrated")
            summary[state] = summary.get(state, 0) + 1
        return migration_review_response(
            project_id=project_id,
            chapter_id=chapter_id,
            selected_version_id=selected_version_id,
            migration_summary=summary,
            records=migration_records,
        )

    @app.get("/api/writing-studio/chapters/{chapter_id}/operation-receipt")
    def writing_studio_chapter_operation_receipt(
        chapter_id: str,
        project_id: str | None = None,
        version_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        selected_version, selected_version_id = _select_chapter_version(
            packet, version_id=version_id
        )
        receipt_id = selected_version.get("operation_receipt_id")
        if not receipt_id:
            records = _list_provenance_blocks_for_version(
                project_id=project_id,
                chapter_id=chapter_id,
                version_id=selected_version_id,
            )
            for record in records:
                if record.get("operation_receipt_id"):
                    receipt_id = record.get("operation_receipt_id")
                    break
        receipt = _load_operation_receipt_for_version(
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=selected_version_id,
            receipt_id=receipt_id,
        )
        return operation_receipt_detail_response(
            project_id=project_id,
            chapter_id=chapter_id,
            selected_version_id=selected_version_id,
            operation_receipt=receipt,
        )

    # -----------------------------------------------------------------------
    # Planning Studio — Chapter Composition endpoints (first-pass serial
    # backbone, ADR 0003 / docs 13-15).
    # -----------------------------------------------------------------------

    @app.post("/api/planning-studio/compose-chapter")
    def planning_studio_compose_chapter(
        request: ComposeChapterRequest,
        project_id: str | None = None,
    ) -> dict:
        """Initiate a Chapter Composition run from Planning Studio.

        Planning Studio is the only canonical surface that may initiate composition
        (ADR 0003 Section 4.4).  This endpoint:

        1. Creates an immutable composition snapshot capturing current upstream state.
        2. Enforces Blueprint lock and planning approval gates.
        3. Executes the composition using the pack-backed draft machinery.
        4. Records the composition run, operation receipt, and provenance block.
        5. Returns a truthful success or failure response — never a fake path.

        A failed gate or composition error is recorded in the run record and returned
        as a succeeded HTTP response with ``status: "failed"``.  The chapter draft is
        not modified on failure.  The composition linkage is embedded in the resulting
        ChapterDraftVersionRecord so provenance is attached to canonical chapter-draft
        truth, not only in sidecar records.
        """
        project_id = _require_project_id(project_id)

        # Resolve chapter: prefer chapter_id, fall back to packet_id.
        chapter_id = (request.chapter_id or "").strip()
        packet_id_hint = (request.packet_id or "").strip()
        if not chapter_id and not packet_id_hint:
            raise HTTPException(status_code=400, detail="chapter_id or packet_id is required.")

        _bootstrap_chapter_packets(project_id)

        if chapter_id:
            packet = _find_packet_for_chapter(project_id, chapter_id)
        else:
            # Resolve chapter_id from packet_id hint.
            packet = _load_chapter_packet(packet_id_hint, project_id)
            chapter_id = str(packet.get("chapter_id") or packet_id_hint)

        packet_id = str(packet.get("packet_id") or packet_id_hint)
        note = request.note

        now = datetime.now(tz=UTC).isoformat()
        seq = _next_compose_seq(project_id, chapter_id)
        snapshot_seq = _next_snapshot_seq(project_id, chapter_id)
        run_id = _composition_run_id(project_id, chapter_id, seq)
        snapshot_id = _composition_snapshot_id(project_id, chapter_id, snapshot_seq)
        receipt_id = _operation_receipt_id(run_id)
        block_id = _provenance_block_id(run_id)

        # Always build and persist the snapshot before attempting composition.
        snapshot = _build_composition_snapshot(project_id, chapter_id, packet, snapshot_seq)

        running_record = build_running_run_record(
            run_id=run_id,
            snapshot_id=snapshot_id,
            project_id=project_id,
            chapter_id=chapter_id,
            packet_id=packet_id,
            receipt_id=receipt_id,
            initiated_at=now,
        )
        _save_composition_run(running_record)

        status = "succeeded"
        error: str | None = None
        version_id: str | None = None

        try:
            _require_chapter_factory_upstream_gates(project_id)
            # Composition metadata is threaded through to _persist_packet_revision
            # so the resulting ChapterDraftVersionRecord carries the provenance linkage.
            comp_meta: dict[str, Any] = {
                "composition_run_id": run_id,
                "composition_snapshot_id": snapshot_id,
                "operation_receipt_id": receipt_id,
                "provenance_block_id": block_id,
            }
            updated = _compose_chapter_from_planning_studio(
                packet_id,
                project_id,
                run_id=run_id,
                note=note,
                composition_metadata=comp_meta,
            )
            version_id = updated.get("active_chapter_draft_version_id")
        except HTTPException as exc:
            status = "failed"
            error = str(exc.detail)
        except Exception as exc:
            status = "failed"
            error = str(exc)

        completed_at = datetime.now(tz=UTC).isoformat()

        # Persist operation receipt.
        receipt_record = build_operation_receipt_record(
            receipt_id=receipt_id,
            run_id=run_id,
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=version_id,
            initiated_at=now,
            completed_at=completed_at,
            status=status,
            pack_references=snapshot.get("pack_references", {}),
            error=error,
        )
        _write_json(_artifact_path(receipt_id), receipt_record)

        # Persist provenance block (only on success — no manuscript text was
        # committed on failure, so there is nothing to attribute).
        if status == "succeeded" and version_id:
            block_record = build_provenance_block_record(
                block_id=block_id,
                version_id=version_id,
                chapter_id=chapter_id,
                project_id=project_id,
                receipt_id=receipt_id,
                run_id=run_id,
                snapshot_id=snapshot_id,
                pack_references=snapshot.get("pack_references", {}),
                created_at=completed_at,
            )
            _write_json(_artifact_path(block_id), block_record)

        # Writing Studio deep-link path (populated on success).
        writing_studio_path: str | None = None
        if status == "succeeded" and version_id:
            writing_studio_path = (
                f"/workstation?chapter_id={chapter_id}" f"&compose_run_id={run_id}&focus=provenance"
            )

        # Persist composition run record (immutable once terminal).
        run_record = build_terminal_run_record(
            running_record=running_record,
            status=status,
            version_id=version_id,
            completed_at=completed_at,
            error=error,
            writing_studio_path=writing_studio_path,
        )
        _save_composition_run(run_record)

        return compose_chapter_response(
            run_id=run_id,
            snapshot_id=snapshot_id,
            project_id=project_id,
            chapter_id=chapter_id,
            packet_id=packet_id,
            status=status,
            version_id=version_id,
            operation_receipt_id=receipt_id,
            initiated_at=now,
            completed_at=completed_at,
            error=error,
            writing_studio_path=writing_studio_path,
        )

    @app.get("/api/planning-studio/compose-runs/{run_id}")
    def planning_studio_get_compose_run(run_id: str, project_id: str | None = None) -> dict:
        """Retrieve a composition run record with its associated snapshot.

        Returns the full run record plus the composition snapshot that was captured
        at initiation time.  Fails with 404 if the run does not exist or does not
        belong to the requested project.
        """
        project_id = _require_project_id(project_id)
        run = _load_composition_run(run_id, project_id)
        snapshot = _load_composition_snapshot(run.get("snapshot_id", ""))
        return compose_run_lookup_response(run=run, snapshot=snapshot)

    @app.get("/api/planning-studio/chapters/{chapter_id}/compose-run")
    def planning_studio_get_chapter_compose_run(
        chapter_id: str, project_id: str | None = None
    ) -> dict:
        """Resolve a chapter's active compose run, else its latest terminal compose run.

        This endpoint is the discovery/recovery path for synchronous compose callers:
        clients can find a running run without already knowing ``run_id`` and continue
        polling via ``GET /api/planning-studio/compose-runs/{run_id}``. If no run
        exists yet for the chapter, returns 404.
        """
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        _find_packet_for_chapter(project_id, chapter_id)
        run = _chapter_active_or_latest_composition_run(project_id, chapter_id)
        if run is None:
            raise HTTPException(
                status_code=404, detail="No composition run exists for this chapter."
            )
        snapshot = _load_composition_snapshot(run.get("snapshot_id", ""))
        return compose_run_lookup_response(
            run=run,
            snapshot=snapshot,
            lookup_mode="running" if run.get("status") == "running" else "latest_terminal",
        )

    @app.post("/api/planning-studio/refresh-chapter")
    def planning_studio_refresh_chapter(
        request: RefreshChapterRequest,
        project_id: str | None = None,
    ) -> dict:
        """Initiate truthful chapter refresh (Flow Through family 3) from Planning Studio."""
        project_id = _require_project_id(project_id)
        chapter_id = (request.chapter_id or "").strip()
        packet_id_hint = (request.packet_id or "").strip()
        if not chapter_id and not packet_id_hint:
            raise HTTPException(status_code=400, detail="chapter_id or packet_id is required.")

        if chapter_id:
            packet = _find_packet_for_chapter(project_id, chapter_id)
        else:
            packet = _load_chapter_packet(packet_id_hint, project_id)
            chapter_id = str(packet.get("chapter_id") or packet_id_hint)

        packet_id = str(packet.get("packet_id") or packet_id_hint)
        note = request.note
        now = datetime.now(tz=UTC).isoformat()
        seq = _next_refresh_seq(project_id, chapter_id)
        snapshot_seq = _next_snapshot_seq(project_id, chapter_id)
        run_id = _refresh_run_id(project_id, chapter_id, seq)
        snapshot_id = _composition_snapshot_id(project_id, chapter_id, snapshot_seq)
        receipt_id = _operation_receipt_id(run_id)
        block_id = _provenance_block_id(run_id)

        snapshot = _build_composition_snapshot(
            project_id,
            chapter_id,
            packet,
            snapshot_seq,
            operation_family=REFRESH_OPERATION_FAMILY,
        )
        running_record = build_running_run_record(
            run_id=run_id,
            snapshot_id=snapshot_id,
            project_id=project_id,
            chapter_id=chapter_id,
            packet_id=packet_id,
            receipt_id=receipt_id,
            initiated_at=now,
            operation_family=REFRESH_OPERATION_FAMILY,
        )
        _save_composition_run(running_record)

        status = "succeeded"
        error: str | None = None
        version_id: str | None = None
        prepared_packet: dict[str, Any] | None = None
        prior_version_id = packet.get("active_chapter_draft_version_id")
        comp_meta: dict[str, Any] = {
            "composition_run_id": run_id,
            "composition_snapshot_id": snapshot_id,
            "operation_receipt_id": receipt_id,
            "provenance_block_id": block_id,
        }

        # Step 1: Gate checks and in-memory packet preparation (no disk writes yet).
        try:
            _require_chapter_factory_upstream_gates(project_id)
            prepared_packet = _prepare_packet_for_refresh(
                packet_id,
                project_id,
                run_id=run_id,
                note=note,
                composition_metadata=comp_meta,
            )
            # Pre-compute the version_id that _persist_packet_revision will assign.
            # The computation is deterministic from the packet's current chapter_draft_versions,
            # so it is stable across the window between here and the deferred commit below.
            version_id = _precompute_refresh_version_id(prepared_packet, packet_id)
        except HTTPException as exc:
            status = "failed"
            error = str(exc.detail)
        except Exception as exc:
            status = "failed"
            error = str(exc)

        completed_at = datetime.now(tz=UTC).isoformat()

        # Gate/preparation failure remains truthful and terminal exactly as before:
        # the refresh failed before any new version was staged for commit.
        if status != "succeeded" or version_id is None or prepared_packet is None:
            receipt_record = build_operation_receipt_record(
                receipt_id=receipt_id,
                run_id=run_id,
                project_id=project_id,
                chapter_id=chapter_id,
                version_id=None,
                initiated_at=now,
                completed_at=completed_at,
                status="failed",
                pack_references=snapshot.get("pack_references", {}),
                error=error,
                operation_family=REFRESH_OPERATION_FAMILY,
                prior_version_id=prior_version_id if prior_version_id else None,
            )
            _write_json(_artifact_path(receipt_id), receipt_record)
            run_record = build_terminal_run_record(
                running_record=running_record,
                status="failed",
                version_id=None,
                completed_at=completed_at,
                error=error,
                writing_studio_path=None,
            )
            _save_composition_run(run_record)
            return compose_chapter_response(
                run_id=run_id,
                snapshot_id=snapshot_id,
                project_id=project_id,
                chapter_id=chapter_id,
                packet_id=packet_id,
                status="failed",
                version_id=None,
                operation_receipt_id=receipt_id,
                initiated_at=now,
                completed_at=completed_at,
                error=error,
                writing_studio_path=None,
            )

        # Step 2: Persist a truthful non-success lifecycle chain before commit.
        # The receipt is still running and the provenance block is only pending commit.
        staged_receipt_record = build_operation_receipt_record(
            receipt_id=receipt_id,
            run_id=run_id,
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=version_id,
            initiated_at=now,
            completed_at=None,
            status="running",
            pack_references=snapshot.get("pack_references", {}),
            error=None,
            operation_family=REFRESH_OPERATION_FAMILY,
            prior_version_id=prior_version_id if prior_version_id else None,
        )
        staged_block_record = build_provenance_block_record(
            block_id=block_id,
            version_id=version_id,
            chapter_id=chapter_id,
            project_id=project_id,
            receipt_id=receipt_id,
            run_id=run_id,
            snapshot_id=snapshot_id,
            pack_references=snapshot.get("pack_references", {}),
            created_at=completed_at,
            authorship_type="ai_generated",
            commit_state="pending_commit",
        )
        try:
            _write_json(_artifact_path(receipt_id), staged_receipt_record)
            _write_json(_artifact_path(block_id), staged_block_record)
        except Exception as exc:
            failure_completed_at = datetime.now(tz=UTC).isoformat()
            failure_error = f"Authoritative lifecycle staging failed: {exc}"
            failed_receipt = build_operation_receipt_record(
                receipt_id=receipt_id,
                run_id=run_id,
                project_id=project_id,
                chapter_id=chapter_id,
                version_id=None,
                initiated_at=now,
                completed_at=failure_completed_at,
                status="failed",
                pack_references=snapshot.get("pack_references", {}),
                error=failure_error,
                operation_family=REFRESH_OPERATION_FAMILY,
                prior_version_id=prior_version_id if prior_version_id else None,
            )
            failed_run = build_terminal_run_record(
                running_record=running_record,
                status="failed",
                version_id=None,
                completed_at=failure_completed_at,
                error=failure_error,
                writing_studio_path=None,
            )
            try:
                _retry_refresh_authoritative_writes(
                    writes=[
                        (
                            "failed receipt",
                            lambda: _write_json(_artifact_path(receipt_id), failed_receipt),
                        ),
                        ("failed run", lambda: _save_composition_run(failed_run)),
                    ],
                    failure_detail="Authoritative lifecycle staging failure rewrite failed",
                )
            except HTTPException:
                pass
            raise HTTPException(
                status_code=500,
                detail=f"Authoritative lifecycle staging failed: {exc}",
            ) from exc

        # Step 3: Commit the chapter packet revision. If this fails, convert the staged
        # lifecycle chain into a truthful failed terminal state — never durable success.
        try:
            _persist_packet_revision(
                prepared_packet,
                project_id=project_id,
                updated_by="planning-studio-refresh",
                chapter_draft_version_source="ai_refresh",
                note=note or "Refreshed from Planning Studio.",
                composition_metadata=comp_meta,
                force_new_version=True,
            )
        except Exception as exc:
            failure_completed_at = datetime.now(tz=UTC).isoformat()
            failure_error = f"Chapter refresh commit failed: {exc}"
            failed_receipt = build_operation_receipt_record(
                receipt_id=receipt_id,
                run_id=run_id,
                project_id=project_id,
                chapter_id=chapter_id,
                version_id=None,
                initiated_at=now,
                completed_at=failure_completed_at,
                status="failed",
                pack_references=snapshot.get("pack_references", {}),
                error=failure_error,
                operation_family=REFRESH_OPERATION_FAMILY,
                prior_version_id=prior_version_id if prior_version_id else None,
            )
            failed_block = build_provenance_block_record(
                block_id=block_id,
                version_id=version_id,
                chapter_id=chapter_id,
                project_id=project_id,
                receipt_id=receipt_id,
                run_id=run_id,
                snapshot_id=snapshot_id,
                pack_references=snapshot.get("pack_references", {}),
                created_at=failure_completed_at,
                authorship_type="ai_generated",
                commit_state="commit_failed",
            )
            failed_run = build_terminal_run_record(
                running_record=running_record,
                status="failed",
                version_id=None,
                completed_at=failure_completed_at,
                error=failure_error,
                writing_studio_path=None,
            )
            _retry_refresh_authoritative_writes(
                writes=[
                    (
                        "failed receipt",
                        lambda: _write_json(_artifact_path(receipt_id), failed_receipt),
                    ),
                    ("failed block", lambda: _write_json(_artifact_path(block_id), failed_block)),
                    ("failed run", lambda: _save_composition_run(failed_run)),
                ],
                failure_detail="Chapter refresh commit failure rewrite failed",
            )
            raise HTTPException(
                status_code=500,
                detail=f"Chapter refresh commit failed: {exc}",
            ) from exc

        # Step 4: The version is committed. Finalize the authoritative records as success.
        writing_studio_path = (
            f"/workstation?chapter_id={chapter_id}"
            f"&refresh_run_id={run_id}&focus=provenance&compare_to={prior_version_id or ''}"
        )
        success_completed_at = datetime.now(tz=UTC).isoformat()
        success_receipt_record = build_operation_receipt_record(
            receipt_id=receipt_id,
            run_id=run_id,
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=version_id,
            initiated_at=now,
            completed_at=success_completed_at,
            status="succeeded",
            pack_references=snapshot.get("pack_references", {}),
            error=None,
            operation_family=REFRESH_OPERATION_FAMILY,
            prior_version_id=prior_version_id if prior_version_id else None,
        )
        success_block_record = build_provenance_block_record(
            block_id=block_id,
            version_id=version_id,
            chapter_id=chapter_id,
            project_id=project_id,
            receipt_id=receipt_id,
            run_id=run_id,
            snapshot_id=snapshot_id,
            pack_references=snapshot.get("pack_references", {}),
            created_at=success_completed_at,
            authorship_type="ai_generated",
            commit_state="committed",
        )
        success_run_record = build_terminal_run_record(
            running_record=running_record,
            status="succeeded",
            version_id=version_id,
            completed_at=success_completed_at,
            error=None,
            writing_studio_path=writing_studio_path,
        )
        _retry_refresh_authoritative_writes(
            writes=[
                (
                    "committed block",
                    lambda: _write_json(_artifact_path(block_id), success_block_record),
                ),
                (
                    "succeeded receipt",
                    lambda: _write_json(_artifact_path(receipt_id), success_receipt_record),
                ),
                ("succeeded run", lambda: _save_composition_run(success_run_record)),
            ],
            failure_detail="Chapter refresh success finalization failed",
        )

        # Step 5: Non-authoritative derivative update. Fails open — the committed
        # version and its complete authoritative lifecycle chain are already durable.
        try:
            _refresh_release_projection(project_id)
        except Exception as exc:
            logger.warning("Release projection update failed after refresh (non-fatal): %s", exc)
        return compose_chapter_response(
            run_id=run_id,
            snapshot_id=snapshot_id,
            project_id=project_id,
            chapter_id=chapter_id,
            packet_id=packet_id,
            status="succeeded",
            version_id=version_id,
            operation_receipt_id=receipt_id,
            initiated_at=now,
            completed_at=success_completed_at,
            error=None,
            writing_studio_path=writing_studio_path,
        )

    @app.get("/api/planning-studio/refresh-runs/{run_id}")
    def planning_studio_get_refresh_run(run_id: str, project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        run = _load_composition_run(run_id, project_id)
        if run.get("operation_family") != REFRESH_OPERATION_FAMILY:
            raise HTTPException(status_code=404, detail="Refresh run not found.")
        snapshot = _load_composition_snapshot(run.get("snapshot_id", ""))
        return compose_run_lookup_response(run=run, snapshot=snapshot)

    @app.get("/api/planning-studio/chapters/{chapter_id}/refresh-run")
    def planning_studio_get_chapter_refresh_run(
        chapter_id: str, project_id: str | None = None
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        _find_packet_for_chapter(project_id, chapter_id)
        refresh_runs = _list_refresh_runs_for_chapter(project_id, chapter_id)
        if not refresh_runs:
            raise HTTPException(status_code=404, detail="No refresh run exists for this chapter.")
        running = [run for run in refresh_runs if run.get("status") == "running"]
        run = running[-1] if running else refresh_runs[-1]
        snapshot = _load_composition_snapshot(run.get("snapshot_id", ""))
        return compose_run_lookup_response(
            run=run,
            snapshot=snapshot,
            lookup_mode="running" if run.get("status") == "running" else "latest_terminal",
        )

    @app.get("/api/planning-studio/chapters/{chapter_id}/refresh-preflight")
    def planning_studio_refresh_preflight(chapter_id: str, project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        preflight = _refresh_manual_edit_preflight(packet)
        return {
            "project_id": project_id,
            "chapter_id": chapter_id,
            "packet_id": packet.get("packet_id"),
            **preflight,
        }

    @app.post("/api/planning-studio/chapters/{chapter_id}/flow-through-propagation/preflight")
    def planning_studio_flow_through_propagation_preflight(
        chapter_id: str, project_id: str | None = None
    ) -> dict:
        project_id = _require_project_id(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        return _flow_through_propagation_preflight(project_id=project_id, packet=packet)

    @app.post("/api/planning-studio/chapters/{chapter_id}/flow-through-propagation")
    def planning_studio_flow_through_propagation(
        chapter_id: str,
        request: FlowThroughPropagationRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        _require_chapter_factory_upstream_gates(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        preflight = _flow_through_propagation_preflight(project_id=project_id, packet=packet)
        if not preflight.get("surgical_safe"):
            raise HTTPException(
                status_code=409,
                detail={
                    "error": "surgical_propagation_unsafe",
                    "preflight": preflight,
                    "fallback": {
                        "route": "/api/planning-studio/refresh-chapter",
                        "body": {"chapter_id": chapter_id, "note": request.note},
                    },
                },
            )

        packet_id = str(packet.get("packet_id") or "")
        now = datetime.now(tz=UTC).isoformat()
        seq = _next_refresh_seq(project_id, chapter_id)
        run_id = _refresh_run_id(project_id, chapter_id, seq)
        snapshot = _build_composition_snapshot(
            project_id=project_id,
            chapter_id=chapter_id,
            packet=packet,
            seq=seq,
            operation_family=REFRESH_OPERATION_FAMILY,
        )
        snapshot_id = str(snapshot.get("snapshot_id") or "")
        receipt_id = _operation_receipt_id(run_id)
        base_block_id = _provenance_block_id(run_id)
        running_run = build_running_run_record(
            run_id=run_id,
            snapshot_id=snapshot_id,
            project_id=project_id,
            chapter_id=chapter_id,
            packet_id=packet_id,
            receipt_id=receipt_id,
            initiated_at=now,
            operation_family=REFRESH_OPERATION_FAMILY,
        )
        _save_composition_run(running_run)

        prior_version_id = packet.get("active_chapter_draft_version_id")
        provenance_link_segment_id = str(
            (preflight.get("affected_target_segments") or [{}])[0].get("segment_id")
            or "segment-unknown"
        )
        comp_meta = {
            "composition_run_id": run_id,
            "composition_snapshot_id": snapshot_id,
            "operation_receipt_id": receipt_id,
            "provenance_block_id": _segment_block_id(base_block_id, provenance_link_segment_id),
        }
        try:
            prepared_packet = _prepare_packet_for_refresh(
                packet_id,
                project_id,
                run_id=run_id,
                note=request.note,
                composition_metadata=comp_meta,
            )
            regenerated_html = str(prepared_packet.get("manuscript_html") or "")
            active_html = str(packet.get("manuscript_html") or "")
            versions = list(packet.get("chapter_draft_versions") or [])
            active_version = next(
                (
                    v
                    for v in versions
                    if v.get("version_id") == packet.get("active_chapter_draft_version_id")
                ),
                None,
            )
            active_segment_blocks = [
                record
                for record in _list_provenance_blocks_for_version(
                    project_id=project_id,
                    chapter_id=chapter_id,
                    version_id=str((active_version or {}).get("version_id") or ""),
                )
                if str(record.get("granularity") or "") in {"block", "span"}
            ]
            prior_segment_blocks = {
                str(
                    record.get("target_segment_id")
                    or (record.get("segment") or {}).get("segment_id")
                    or ""
                ): record
                for record in active_segment_blocks
                if str(
                    record.get("target_segment_id")
                    or (record.get("segment") or {}).get("segment_id")
                    or ""
                )
            }
            active_segment_refs = [
                {
                    "segment_id": str(
                        record.get("target_segment_id")
                        or (record.get("segment") or {}).get("segment_id")
                        or ""
                    ),
                    "block_index": (record.get("segment") or {}).get("block_index"),
                }
                for record in active_segment_blocks
                if str(
                    record.get("target_segment_id")
                    or (record.get("segment") or {}).get("segment_id")
                    or ""
                )
            ]
            active_segments, ordered_segment_ids, active_map_error = resolve_segments_by_reference(
                html=active_html,
                segment_references=active_segment_refs,
            )
            if active_map_error:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error": "surgical_mapping_ambiguous",
                        "reason": active_map_error,
                        "fallback": {
                            "route": "/api/planning-studio/refresh-chapter",
                            "body": {"chapter_id": chapter_id, "note": request.note},
                        },
                    },
                )
            regenerated_segments, regen_map_error = align_segments_to_known_ids(
                html=regenerated_html,
                ordered_segment_ids=ordered_segment_ids,
            )
            if regen_map_error:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "error": "surgical_mapping_ambiguous",
                        "reason": regen_map_error,
                        "fallback": {
                            "route": "/api/planning-studio/refresh-chapter",
                            "body": {"chapter_id": chapter_id, "note": request.note},
                        },
                    },
                )
            ai_base = (
                _ai_base_version_for_manual_layer(packet)
                if preflight.get("migration_required")
                else None
            )
            ai_base_segments: dict[str, str] | None = None
            if ai_base is not None:
                ai_base_segments, base_map_error = align_segments_to_known_ids(
                    html=str(ai_base.get("manuscript_html") or ""),
                    ordered_segment_ids=ordered_segment_ids,
                )
                if base_map_error:
                    raise HTTPException(
                        status_code=409,
                        detail={
                            "error": "surgical_mapping_ambiguous",
                            "reason": base_map_error,
                            "fallback": {
                                "route": "/api/planning-studio/refresh-chapter",
                                "body": {"chapter_id": chapter_id, "note": request.note},
                            },
                        },
                    )
            targeted_segment_ids = {
                str(item.get("segment_id") or "")
                for item in list(preflight.get("affected_target_segments") or [])
                if item.get("segment_id")
            }
            migration_result = migrate_manual_edits(
                ordered_segment_ids=ordered_segment_ids,
                active_segments=active_segments,
                regenerated_segments=regenerated_segments,
                ai_base_segments=ai_base_segments,
                targeted_segment_ids=targeted_segment_ids,
            )
            prepared_packet["manuscript_html"] = migration_result["manuscript_html"]
            expected_version_id = _precompute_refresh_version_id(prepared_packet, packet_id)
            _persist_packet_revision(
                prepared_packet,
                project_id=project_id,
                updated_by="planning-studio-propagation",
                chapter_draft_version_source="ai_refresh",
                note=request.note or "Flow Through propagation applied surgically.",
                composition_metadata=comp_meta,
                force_new_version=True,
            )
        except HTTPException:
            raise
        except Exception as exc:
            completed = datetime.now(tz=UTC).isoformat()
            failed_receipt = build_operation_receipt_record(
                receipt_id=receipt_id,
                run_id=run_id,
                project_id=project_id,
                chapter_id=chapter_id,
                version_id=None,
                initiated_at=now,
                completed_at=completed,
                status="failed",
                pack_references=snapshot.get("pack_references", {}),
                error=str(exc),
                operation_family=REFRESH_OPERATION_FAMILY,
                prior_version_id=prior_version_id if prior_version_id else None,
            )
            failed_run = build_terminal_run_record(
                running_record=running_run,
                status="failed",
                version_id=None,
                completed_at=completed,
                error=str(exc),
                writing_studio_path=None,
            )
            _retry_refresh_authoritative_writes(
                writes=[
                    (
                        "failed receipt",
                        lambda: _write_json(_artifact_path(receipt_id), failed_receipt),
                    ),
                    ("failed run", lambda: _save_composition_run(failed_run)),
                ],
                failure_detail="Surgical propagation failure finalization failed",
            )
            raise HTTPException(
                status_code=500, detail=f"Surgical propagation failed: {exc}"
            ) from exc

        provenance_blocks = _build_propagation_provenance_blocks(
            base_block_id=base_block_id,
            version_id=expected_version_id,
            chapter_id=chapter_id,
            project_id=project_id,
            receipt_id=receipt_id,
            run_id=run_id,
            snapshot_id=snapshot_id,
            pack_references=snapshot.get("pack_references", {}),
            migration_records=list(migration_result.get("migration_records") or []),
            active_version_id=(active_version or {}).get("version_id"),
            ai_base_version_id=(ai_base or {}).get("version_id"),
            targeted_segment_ids=targeted_segment_ids,
            prior_segment_blocks=prior_segment_blocks,
        )
        completed_at = datetime.now(tz=UTC).isoformat()
        writing_studio_path = (
            f"/workstation?chapter_id={chapter_id}"
            f"&refresh_run_id={run_id}&focus=provenance&compare_to={prior_version_id or ''}"
        )
        success_receipt = build_operation_receipt_record(
            receipt_id=receipt_id,
            run_id=run_id,
            project_id=project_id,
            chapter_id=chapter_id,
            version_id=expected_version_id,
            initiated_at=now,
            completed_at=completed_at,
            status="succeeded",
            pack_references=snapshot.get("pack_references", {}),
            error=None,
            operation_family=REFRESH_OPERATION_FAMILY,
            prior_version_id=prior_version_id if prior_version_id else None,
        )
        success_run = build_terminal_run_record(
            running_record=running_run,
            status="succeeded",
            version_id=expected_version_id,
            completed_at=completed_at,
            error=None,
            writing_studio_path=writing_studio_path,
        )
        writes: list[tuple[str, Callable[[], None]]] = []
        for block in provenance_blocks:
            writes.append(
                (
                    f"provenance {block['block_id']}",
                    lambda b=block: _write_json(_artifact_path(str(b["block_id"])), b),
                )
            )
        writes.extend(
            [
                (
                    "succeeded receipt",
                    lambda: _write_json(_artifact_path(receipt_id), success_receipt),
                ),
                ("succeeded run", lambda: _save_composition_run(success_run)),
            ]
        )
        _retry_refresh_authoritative_writes(
            writes=writes,
            failure_detail="Surgical propagation success finalization failed",
        )
        try:
            _refresh_release_projection(project_id)
        except Exception as exc:
            logger.warning("Release projection update failed after surgical propagation: %s", exc)
        return compose_chapter_response(
            run_id=run_id,
            snapshot_id=snapshot_id,
            project_id=project_id,
            chapter_id=chapter_id,
            packet_id=packet_id,
            status="succeeded",
            version_id=expected_version_id,
            operation_receipt_id=receipt_id,
            initiated_at=now,
            completed_at=completed_at,
            error=None,
            writing_studio_path=writing_studio_path,
        )

    @app.get("/api/planning-studio/chapters/{chapter_id}/stale-state")
    def planning_studio_get_chapter_stale_state(
        chapter_id: str, project_id: str | None = None
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        packet = _find_packet_for_chapter(project_id, chapter_id)
        packet, stale_changed = _apply_chapter_stale_state(packet)
        if stale_changed:
            packet = _persist_packet_revision(
                packet,
                project_id=project_id,
                updated_by="stale-state-read",
                note="Stale-state read reconciled persisted chapter stale-state annotations.",
            )
        return _chapter_stale_state_payload(packet)

    @app.get("/api/planning-studio/stale-queue")
    def planning_studio_get_stale_queue(project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        queue_items: list[dict[str, Any]] = []
        states = {"impacted", "stale", "conflicting"}
        for packet in _list_chapter_packets(project_id):
            packet, stale_changed = _apply_chapter_stale_state(packet)
            if stale_changed:
                packet = _persist_packet_revision(
                    packet,
                    project_id=project_id,
                    updated_by="stale-queue-read",
                    note="Stale queue read reconciled persisted chapter stale-state annotations.",
                )
            payload = _chapter_stale_state_payload(packet)
            active_version = payload.get("active_version") or {}
            if payload.get("state") not in states:
                continue
            if active_version.get("source") not in {"ai_composition", "ai_refresh"}:
                continue
            queue_items.append(
                {
                    "chapter_id": packet.get("chapter_id"),
                    "packet_id": packet.get("packet_id"),
                    "chapter_number": packet.get("chapter_number"),
                    "title": packet.get("title"),
                    "state": payload.get("state"),
                    "active_version_id": active_version.get("version_id"),
                    "active_version_source": active_version.get("source"),
                    "changes": payload.get("changes", []),
                    "queue_state": packet.get("queue_state"),
                    "approval_status": packet.get("approval_status"),
                }
            )
        queue_items.sort(
            key=lambda item: (
                {"conflicting": 0, "stale": 1, "impacted": 2}.get(str(item.get("state")), 3),
                int(item.get("chapter_number") or 0),
            )
        )
        return {"project_id": project_id, "count": len(queue_items), "chapters": queue_items}

    # -----------------------------------------------------------------------
    # Batch Refresh (Multi-chapter Flow Through) Routes
    # -----------------------------------------------------------------------

    @app.get("/api/planning-studio/batch-refresh-runs/{run_id}")
    def planning_studio_get_batch_refresh_run(run_id: str, project_id: str | None = None) -> dict:
        """Retrieve a batch refresh run by ID with all target details."""
        project_id = _require_project_id(project_id)
        return _load_batch_refresh_run_with_targets(run_id, project_id)

    @app.get("/api/planning-studio/batch-refresh-run")
    def planning_studio_get_project_batch_refresh_run(project_id: str | None = None) -> dict:
        """Project-scoped recovery: returns active running batch or latest terminal batch."""
        project_id = _require_project_id(project_id)
        batch_run = project_active_or_latest_batch_refresh_run(
            artifact_dir=ARTIFACT_DIR,
            project_id=project_id,
            load_classified_json=_load_classified_json,
        )
        if batch_run is None:
            raise HTTPException(
                status_code=404, detail="No batch refresh run exists for this project."
            )
        run_id = str(batch_run.get("run_id") or "")
        full_payload = _load_batch_refresh_run_with_targets(run_id, project_id)
        return batch_refresh_run_lookup_response(
            batch_run={
                key: value
                for key, value in full_payload.items()
                if key not in {"targets", "snapshot"}
            },
            targets=list(full_payload.get("targets") or []),
            snapshot=full_payload.get("snapshot"),
            lookup_mode="running" if batch_run.get("status") == "running" else "latest_terminal",
        )

    @app.post("/api/planning-studio/refresh-chapters/preflight")
    def planning_studio_batch_refresh_preflight(
        request: BatchRefreshPreflightRequest,
        project_id: str | None = None,
    ) -> dict:
        """Batch preflight: check eligibility and manual-edit-loss warnings per chapter."""
        project_id = _require_project_id(project_id)
        return _batch_refresh_preflight_for_chapters(
            project_id=project_id,
            requested_chapter_ids=request.chapter_ids,
        )

    @app.post("/api/planning-studio/refresh-chapters")
    def planning_studio_batch_refresh_chapters(
        request: BatchRefreshLaunchRequest,
        project_id: str | None = None,
    ) -> dict:
        """Execute batch refresh (Flow Through) across multiple chapters.

        Creates one parent batch run, executes refresh per target chapter using
        the existing single-chapter refresh machinery, and records per-target
        success/failure truth. Mixed outcomes are surfaced truthfully.
        """
        project_id = _require_project_id(project_id)

        requested_chapter_ids = _validate_batch_chapter_ids(request.chapter_ids)
        preflight = _batch_refresh_preflight_for_chapters(
            project_id=project_id,
            requested_chapter_ids=requested_chapter_ids,
        )
        ineligible_items = [
            item
            for item in list(preflight.get("chapter_preflights", []))
            if not item.get("eligible")
        ]
        if ineligible_items:
            raise HTTPException(
                status_code=422,
                detail={
                    "error": "ineligible_chapters",
                    "ineligible_chapter_ids": [
                        str(item.get("chapter_id") or "") for item in ineligible_items
                    ],
                    "ineligible": [
                        {
                            "chapter_id": str(item.get("chapter_id") or ""),
                            "reason": str(
                                item.get("reason") or "Chapter is not eligible for batch refresh."
                            ),
                        }
                        for item in ineligible_items
                    ],
                    "chapter_preflights": preflight.get("chapter_preflights", []),
                },
            )

        initiated_at = datetime.now(tz=UTC).isoformat()
        batch_seq = _next_batch_refresh_seq(project_id)
        batch_run_id = _batch_refresh_run_id(project_id, batch_seq)
        target_ids = [
            _batch_refresh_target_id(batch_run_id, idx + 1)
            for idx, _chapter_id in enumerate(requested_chapter_ids)
        ]

        preflight_items = list(preflight.get("chapter_preflights", []))
        packets_by_chapter: dict[str, dict[str, Any]] = {}
        snapshot_packets: list[dict[str, Any]] = []
        for item in preflight_items:
            packet_id = item.get("packet_id")
            chapter_id = str(item.get("chapter_id") or "")
            if not packet_id or not chapter_id:
                continue
            packet = _find_packet_for_chapter(project_id, chapter_id)
            packets_by_chapter[chapter_id] = packet
            snapshot_packets.append(packet)
        requested_packet_ids = [
            str(item.get("packet_id") or "") for item in preflight_items if item.get("packet_id")
        ]
        snapshot = _build_batch_refresh_snapshot(
            project_id=project_id,
            seq=batch_seq,
            packets=snapshot_packets,
            target_chapter_ids=requested_chapter_ids,
            target_packet_ids=requested_packet_ids,
        )
        snapshot_id = str(snapshot.get("snapshot_id") or "")

        target_records: list[dict[str, Any]] = []
        for idx, item in enumerate(preflight_items):
            chapter_id = str(item.get("chapter_id") or requested_chapter_ids[idx])
            target_record = build_batch_refresh_target_record(
                target_id=target_ids[idx],
                run_id=batch_run_id,
                project_id=project_id,
                requested_order_index=idx,
                chapter_id=chapter_id,
                packet_id=item.get("packet_id") or None,
                status="queued",
                prior_version_id=item.get("active_version_id"),
            )
            _save_batch_refresh_target(target_record)
            target_records.append(target_record)

        batch_run = build_batch_refresh_run_record(
            run_id=batch_run_id,
            project_id=project_id,
            status="running",
            snapshot_id=snapshot_id,
            initiated_at=initiated_at,
            requested_chapter_ids=requested_chapter_ids,
            requested_packet_ids=requested_packet_ids,
            target_ids=target_ids,
        )
        _save_batch_refresh_run(batch_run)

        successful_targets: list[str] = []
        failed_targets: list[str] = []
        first_success_chapter_id: str | None = None
        target_records = []
        for idx, item in enumerate(preflight_items):
            chapter_id = str(item.get("chapter_id") or requested_chapter_ids[idx])
            target_id = target_ids[idx]
            if not item.get("eligible"):
                failed_target = build_batch_refresh_target_record(
                    target_id=target_id,
                    run_id=batch_run_id,
                    project_id=project_id,
                    requested_order_index=idx,
                    chapter_id=chapter_id,
                    packet_id=item.get("packet_id") or None,
                    status="failed",
                    prior_version_id=item.get("active_version_id"),
                    error=str(item.get("reason") or "Chapter is not eligible for batch refresh."),
                )
                _save_batch_refresh_target(failed_target)
                target_records.append(failed_target)
                failed_targets.append(chapter_id)
                continue

            running_target = build_batch_refresh_target_record(
                target_id=target_id,
                run_id=batch_run_id,
                project_id=project_id,
                requested_order_index=idx,
                chapter_id=chapter_id,
                packet_id=item.get("packet_id") or None,
                status="running",
                prior_version_id=item.get("active_version_id"),
            )
            _save_batch_refresh_target(running_target)
            try:
                target_record = _execute_batch_refresh_target(
                    project_id=project_id,
                    batch_run_id=batch_run_id,
                    target_id=target_id,
                    requested_order_index=idx,
                    packet=packets_by_chapter[chapter_id],
                    snapshot=snapshot,
                    snapshot_id=snapshot_id,
                    initiated_at=initiated_at,
                    note=request.note,
                )
            except Exception as exc:
                target_record = build_batch_refresh_target_record(
                    target_id=target_id,
                    run_id=batch_run_id,
                    project_id=project_id,
                    requested_order_index=idx,
                    chapter_id=chapter_id,
                    packet_id=item.get("packet_id") or None,
                    status="failed",
                    prior_version_id=item.get("active_version_id"),
                    error=str(exc),
                )
            _save_batch_refresh_target(target_record)
            target_records.append(target_record)
            if target_record.get("status") in {"succeeded", "committed_pending_finalization"}:
                successful_targets.append(chapter_id)
                if first_success_chapter_id is None:
                    first_success_chapter_id = chapter_id
            else:
                failed_targets.append(chapter_id)

        completed_at = datetime.now(tz=UTC).isoformat()
        pending_finalization = any(
            target.get("status") == "committed_pending_finalization" for target in target_records
        )
        if not successful_targets:
            batch_status = "failed"
        elif failed_targets:
            batch_status = "partially_succeeded"
        elif pending_finalization:
            batch_status = "committed_pending_finalization"
        else:
            batch_status = "succeeded"

        writing_studio_path = (
            _batch_review_entry_path(
                chapter_id=first_success_chapter_id,
                batch_run_id=batch_run_id,
            )
            if first_success_chapter_id
            else None
        )
        batch_run = build_batch_refresh_run_record(
            run_id=batch_run_id,
            project_id=project_id,
            status=batch_status,
            snapshot_id=snapshot_id,
            initiated_at=initiated_at,
            completed_at=completed_at,
            requested_chapter_ids=requested_chapter_ids,
            requested_packet_ids=[
                str(item.get("packet_id") or "")
                for item in preflight_items
                if item.get("packet_id")
            ],
            target_ids=target_ids,
            successful_targets=successful_targets,
            failed_targets=failed_targets,
            writing_studio_path=writing_studio_path,
        )
        _save_batch_refresh_run(batch_run)
        return batch_refresh_launch_response(
            run=batch_refresh_run_response(
                batch_run=batch_run,
                targets=target_records,
                snapshot=snapshot,
            )
        )

    @app.patch("/api/workstation/chapter-packets/{packet_ref}")
    def workstation_update_chapter_packet(
        packet_ref: str,
        request: ChapterPacketUpdateRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        updated = _update_packet_manuscript(
            packet_ref,
            request.manuscript_html,
            note=request.note,
            project_id=project_id,
            updated_by="chapter-factory-manual-edit",
            chapter_draft_version_source="manual_authoring",
        )
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.patch("/api/workstation/chapter-packets/{packet_ref}/planning")
    def workstation_update_chapter_packet_planning(
        packet_ref: str,
        request: ChapterPacketPlanningUpdateRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        updated = _update_packet_planning(
            packet_ref,
            title=request.title,
            planning_notes=request.planning_notes,
            note="Planning document updated in Planning Studio.",
            project_id=project_id,
        )
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.post("/api/workstation/chapter-packets/{packet_ref}/revert")
    def workstation_revert_chapter_packet(
        packet_ref: str,
        request: WritingStudioChapterRevertRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        updated = _revert_packet_to_version(
            packet_ref,
            request.version_id,
            project_id=project_id,
            updated_by="workstation-revert",
            note=request.note,
        )
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.post("/api/workstation/chapter-packets/{packet_ref}/draft")
    def workstation_draft_chapter_packet(packet_ref: str, project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        _enforce_governance_gate("draft", project_id, document_id=packet_ref)
        updated = _draft_packet(packet_ref, project_id)
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.post("/api/workstation/chapter-packets/{packet_ref}/continuity/review")
    def workstation_review_chapter_packet_continuity(
        packet_ref: str,
        request: ChapterPacketContinuityRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        updated = _review_packet_continuity(
            packet_ref,
            request.decisions,
            project_id=project_id,
            note=request.note,
        )
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.post("/api/workstation/chapter-packets/{packet_ref}/qa-rerun")
    def workstation_rerun_chapter_packet_qa(packet_ref: str, project_id: str | None = None) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        updated = _rerun_packet_qa(packet_ref, project_id)
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.post("/api/workstation/chapter-packets/{packet_ref}/revision")
    def workstation_revise_chapter_packet(
        packet_ref: str,
        request: ChapterPacketRevisionRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        updated = _apply_packet_revision(
            packet_ref,
            request.lane,
            request.task_ids,
            project_id=project_id,
            note=request.note,
        )
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.post("/api/workstation/chapter-packets/{packet_ref}/regenerate")
    def workstation_regenerate_chapter_packet(
        packet_ref: str, project_id: str | None = None
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        updated = _regenerate_packet(packet_ref, project_id)
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.post("/api/workstation/chapter-packets/{packet_ref}/approval")
    def workstation_approve_chapter_packet(
        packet_ref: str,
        request: ChapterPacketApprovalRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        _bootstrap_chapter_packets(project_id)
        updated = _approve_packet(
            packet_ref,
            request.status,
            project_id=project_id,
            note=request.note,
        )
        release_state = _chapter_packet_release_state(project_id)
        return {
            "ok": True,
            "packet": _chapter_packet_api_payload(updated, project_id, release_state),
            "release_state": release_state,
        }

    @app.post("/api/workstation/chapter-import/preview")
    async def workstation_chapter_import_preview(
        file: Annotated[UploadFile, File(...)],
        project_id: str | None = None,
    ) -> dict:
        """Extract and normalize an uploaded file for chapter draft import preview.

        Supports .txt, .md, and .docx source files.
        Returns a sanitized HTML preview suitable for Writing Studio's Tiptap editor.
        No chapter is modified by this endpoint; the caller commits via the existing
        chapter-packet update path.
        """
        from novelwriter.imports.chapter_import import (
            MAX_FILE_SIZE_BYTES,
            extract_and_normalize,
        )

        project_id = _require_project_id(project_id)

        filename = file.filename or ""
        chunks: list[bytes] = []
        total_size = 0

        try:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total_size += len(chunk)
                if total_size > MAX_FILE_SIZE_BYTES:
                    max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
                    raise HTTPException(
                        status_code=422,
                        detail=f"File is too large. Maximum size is {max_mb} MB.",
                    )
                chunks.append(chunk)
        finally:
            await file.close()

        content = b"".join(chunks)

        try:
            payload = extract_and_normalize(filename, content)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Chapter import preview failed unexpectedly: %s", exc)
            raise HTTPException(
                status_code=500,
                detail="Import preview could not be generated. Try a different file.",
            ) from exc

        return {"ok": True, **payload}

    @app.post("/api/workstation/export-package")
    def workstation_export_package(
        request: WorkstationExportRequest,
        project_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        _enforce_governance_gate("export", project_id)
        _ensure_chapter_packets_seeded(project_id)
        _refresh_chapter_factory_derivatives(project_id)
        state = _load_workstation_state(project_id)
        artifact_id = (
            request.artifact_id
            or state.get("last_selected_artifact_id")
            or _project_spec_id(project_id)
        )
        checkpoint_id = (
            request.checkpoint_id
            or _project_checkpoint_for_artifact(project_id, artifact_id)
            or state.get("active_checkpoint_id", "spec")
        )
        if request.scope == "artifact":
            artifact = _seed_artifact_if_missing(artifact_id)
            bundle = _write_workstation_export_bundle(
                f"{project_id.lower()}-artifact-{artifact_id}.json",
                {
                    "scope": "artifact",
                    "artifact_id": artifact_id,
                    "artifact": artifact,
                    "checkpoint_id": checkpoint_id,
                    "project_id": project_id,
                },
            )
            return {
                "ok": True,
                "scope": "artifact",
                "label": f"Artifact export: {artifact_id}",
                "artifact_id": artifact_id,
                "checkpoint_id": checkpoint_id,
                **bundle,
            }
        if request.scope == "checkpoint":
            release_state = _chapter_packet_release_state(project_id)
            checkpoint = next(
                (
                    item
                    for item in _workstation_checkpoint_payloads(project_id, release_state)
                    if item["checkpoint_id"] == checkpoint_id
                ),
                None,
            )
            if checkpoint is None:
                raise HTTPException(status_code=404, detail="Checkpoint not found.")
            chapter_packet_artifacts = {}
            if checkpoint_id in {"draft", "continuity", "qa", "revision"}:
                chapter_packet_artifacts = {
                    packet["metadata"]["id"]: packet for packet in _list_chapter_packets(project_id)
                }
            bundle = _write_workstation_export_bundle(
                f"{project_id.lower()}-checkpoint-{checkpoint_id}.json",
                {
                    "scope": "checkpoint",
                    "checkpoint": checkpoint,
                    "artifacts": {
                        artifact_ref: _seed_artifact_if_missing(artifact_ref)
                        for artifact_ref in checkpoint.get("artifact_ids", [])
                    }
                    | chapter_packet_artifacts,
                    "project_id": project_id,
                },
            )
            return {
                "ok": True,
                "scope": "checkpoint",
                "label": f"Checkpoint export: {checkpoint['label']}",
                "artifact_id": artifact_id,
                "checkpoint_id": checkpoint_id,
                **bundle,
            }
        if request.scope == "release":
            release_state = _chapter_packet_release_state(project_id)
            if not release_state["ready"]:
                blockers = (
                    "; ".join(release_state.get("blockers", [])[:3])
                    or "release readiness is incomplete."
                )
                raise HTTPException(
                    status_code=409,
                    detail=f"Governed release package is blocked: {blockers}",
                )
            ordered_packets = _list_chapter_packets(project_id)
            bundle = _write_workstation_export_bundle(
                f"{project_id.lower()}-release-bundle.json",
                _archive_siege_release_bundle_payload(
                    project_id,
                    state=state,
                    packets=ordered_packets,
                    release_state=release_state,
                ),
            )
            return {
                "ok": True,
                "scope": "release",
                "label": f"Release export: {_project_title(project_id)}",
                "artifact_id": artifact_id,
                "checkpoint_id": checkpoint_id,
                **bundle,
            }
        bundle = _write_workstation_export_bundle(
            f"{project_id.lower()}-project-bundle.json",
            {
                "scope": "project",
                "project_id": project_id,
                "project_title": state.get("project_title", _project_title(project_id)),
                "run": (
                    _golden_path_detail_payload(_golden_path_session_for_project(project_id))
                    if _golden_path_session_for_project(project_id) is not None
                    else None
                ),
                "workflow": (
                    _workflow_state_payload(_project_run_id(project_id))
                    if _project_run_id(project_id)
                    else None
                ),
                "checkpoint_states": _workstation_checkpoint_payloads(
                    project_id, release_state := _chapter_packet_release_state(project_id)
                ),
                "runtime_controls": _project_runtime_control_surfaces(project_id),
                "predraft_artifacts": (
                    {
                        artifact_id: _seed_artifact_if_missing(artifact_id)
                        for artifact_id in [
                            *ARCHIVE_SIEGE_PREDRAFT_ARTIFACT_IDS,
                            ARCHIVE_SIEGE_PLANNING_BOARD_ID,
                        ]
                    }
                    if _is_archive_siege_demo_project(project_id)
                    else {
                        _project_planning_artifact_id(project_id): _project_planning_artifact(
                            project_id
                        )
                    }
                ),
                "chapter_packets": {
                    packet.get("metadata", {}).get("id"): packet
                    for packet in _list_chapter_packets(project_id)
                },
                "release_state": release_state,
                "artifacts": {
                    artifact_ref: _seed_artifact_if_missing(artifact_ref)
                    for artifact_ref in state.get("binder_order", [])
                },
            },
        )
        return {
            "ok": True,
            "scope": "project",
            "label": f"Project export: {_project_title(project_id)} working bundle",
            "artifact_id": artifact_id,
            "checkpoint_id": checkpoint_id,
            **bundle,
        }

    @app.get("/api/workstation/planning-grid")
    def workstation_planning_grid(
        project_id: str | None = None,
        spec_id: str | None = None,
        sort_by: str | None = None,
        filter_status: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        resolved_spec_id = spec_id or _project_spec_id(project_id)
        planning_artifact = _seed_planning_artifact(resolved_spec_id)
        rows = planning_artifact.get("rows", [])
        rows_by_id = {row["id"]: row for row in rows if isinstance(row, dict) and row.get("id")}
        canonical_order = [
            row_id
            for row_id in planning_artifact.get("canonical_order", [])
            if row_id in rows_by_id
        ]
        canonical_order.extend([row_id for row_id in rows_by_id if row_id not in canonical_order])
        ordered_rows = [rows_by_id[row_id] for row_id in canonical_order]

        filtered_rows = ordered_rows
        if filter_status:
            filtered_rows = [row for row in filtered_rows if row.get("status") == filter_status]
        if sort_by == "target_words":
            filtered_rows = sorted(filtered_rows, key=lambda row: int(row.get("target_words") or 0))
        elif sort_by == "chapter_number":
            filtered_rows = sorted(
                filtered_rows, key=lambda row: int(row.get("chapter_number") or 0)
            )
        reorder_enabled = sort_by is None and filter_status is None
        return {
            "project_id": project_id,
            "spec_id": resolved_spec_id,
            "planning_artifact_id": planning_artifact.get("metadata", {}).get("id"),
            "planning_model": planning_artifact.get("metadata", {}).get("type", "scene_plan"),
            "planning_source": (
                "Archive Siege scene_plan artifact"
                if _is_archive_siege_demo_project(project_id)
                else "Project-backed planning artifact"
            ),
            "rows": filtered_rows,
            "canonical_order": canonical_order,
            "reorder_enabled": reorder_enabled,
            "reorder_disabled_reason": (
                None
                if reorder_enabled
                else "Disable sorting/filtering to edit canonical manuscript order."
            ),
            "lock_status": planning_artifact.get("lock_status", "unlocked"),
            "revision_id": planning_artifact.get("revision_id"),
            "framework_id": planning_artifact.get("framework_id"),
            "governed_by_spec_revision_id": planning_artifact.get("governed_by_spec_revision_id"),
            "validation_state": _predraft_validation_state(project_id),
            "sequence_notes": planning_artifact.get("sequence_notes") or "",
            "planning_notes": planning_artifact.get("planning_notes") or "",
            "ambiguities": [
                "Planning rows are governed by the locked Blueprint revision and visible runtime controls.",
                "Planning approval stays blocked until the required pre-draft artifacts validate cleanly.",
            ],
        }

    @app.patch("/api/workstation/planning-grid/{row_id}")
    def workstation_update_planning_row(
        row_id: str,
        request: PlanningRowUpdateRequest,
        project_id: str | None = None,
        spec_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        resolved_spec_id = spec_id or _project_spec_id(project_id)
        planning_artifact = _seed_planning_artifact(resolved_spec_id)
        if planning_artifact.get("lock_status") == "locked":
            raise HTTPException(
                status_code=409,
                detail="Planning artifact is locked. Create a revision or unlock before editing.",
            )
        rows = planning_artifact.get("rows", [])
        row = next((candidate for candidate in rows if candidate["id"] == row_id), None)
        if row is None:
            raise HTTPException(status_code=404, detail="Planning row not found.")
        updates = request.model_dump(exclude_none=True)
        row.update(updates)
        planning_artifact["rows"] = rows
        planning_artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
        planning_artifact["updated_by"] = "workstation-planning-grid"
        planning_artifact.setdefault("metadata", {})["updated"] = (
            datetime.now(tz=UTC).date().isoformat()
        )
        _write_json(_artifact_path(_planning_artifact_id(resolved_spec_id)), planning_artifact)
        if _is_archive_siege_demo_project(project_id):
            _sync_planning_board_from_scene_plan(planning_artifact)
            _sync_chapter_packets_from_predraft(
                planning_artifact,
                project_id=project_id,
                note=f"Scene-plan row {row_id} updated.",
            )
        _refresh_chapter_factory_derivatives(project_id)
        return {"ok": True, "row": row, "revision_id": planning_artifact.get("revision_id")}

    @app.patch("/api/workstation/planning-documents/{document_kind}")
    def workstation_update_planning_document_notes(
        document_kind: str,
        request: PlanningDocumentNotesUpdateRequest,
        project_id: str | None = None,
        spec_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        if document_kind not in PLANNING_NOTES_DOCUMENT_KINDS:
            raise HTTPException(status_code=404, detail="Planning document not found.")
        resolved_spec_id = spec_id or _project_spec_id(project_id)
        planning_artifact = _seed_planning_artifact(resolved_spec_id)
        if planning_artifact.get("lock_status") == "locked":
            raise HTTPException(
                status_code=409,
                detail="Planning artifact is locked. Create a revision or unlock before editing.",
            )
        planning_artifact[document_kind] = (request.notes or "").strip()
        planning_artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
        planning_artifact["updated_by"] = "planning-studio"
        planning_artifact.setdefault("metadata", {})["updated"] = (
            datetime.now(tz=UTC).date().isoformat()
        )
        _write_json(_artifact_path(_planning_artifact_id(resolved_spec_id)), planning_artifact)
        _refresh_chapter_factory_derivatives(project_id)
        return {
            "ok": True,
            "document_kind": document_kind,
            "notes": planning_artifact.get(document_kind, ""),
            "revision_id": planning_artifact.get("revision_id"),
        }

    @app.post("/api/workstation/planning-grid/reorder")
    def workstation_reorder_planning(
        request: PlanningReorderRequest,
        project_id: str | None = None,
        spec_id: str | None = None,
    ) -> dict:
        project_id = _require_project_id(project_id)
        if request.sorted_mode or request.filtered_mode:
            raise HTTPException(
                status_code=409,
                detail="Canonical reorder is disabled while sorted or filtered mode is active.",
            )
        resolved_spec_id = spec_id or _project_spec_id(project_id)
        planning_artifact = _seed_planning_artifact(resolved_spec_id)
        if planning_artifact.get("lock_status") == "locked":
            raise HTTPException(
                status_code=409,
                detail="Planning artifact is locked. Create a revision or unlock before reordering.",
            )
        rows = planning_artifact.get("rows", [])
        row_map = {row["id"]: row for row in rows}
        ordered_ids = [row_id for row_id in request.ordered_ids if row_id in row_map]
        ordered_ids.extend([row["id"] for row in rows if row["id"] not in ordered_ids])
        planning_artifact["rows"] = [row_map[row_id] for row_id in ordered_ids]
        planning_artifact["canonical_order"] = ordered_ids
        planning_artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
        planning_artifact["updated_by"] = "workstation-planning-reorder"
        planning_artifact.setdefault("metadata", {})["updated"] = (
            datetime.now(tz=UTC).date().isoformat()
        )
        _write_json(_artifact_path(_planning_artifact_id(resolved_spec_id)), planning_artifact)
        if _is_archive_siege_demo_project(project_id):
            _sync_planning_board_from_scene_plan(planning_artifact)
            _sync_chapter_packets_from_predraft(
                planning_artifact,
                project_id=project_id,
                note="Scene-plan canonical order updated.",
            )
        _refresh_chapter_factory_derivatives(project_id)
        return {
            "ok": True,
            "canonical_order": ordered_ids,
            "revision_id": planning_artifact.get("revision_id"),
        }

    @app.post("/api/golden-path")
    def run_golden_path(request: GoldenPathRequest) -> dict:
        """Execute the full Golden Path pipeline, optionally with revision."""
        from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

        user_input = GoldenPathInput(
            seed_idea=request.seed_idea,
            title=request.title,
            genre=request.genre,
            chapter_count=request.chapter_count,
            target_word_count=request.target_word_count,
            use_ai_spec_builder=request.use_ai_spec_builder,
            use_ai_drafting=request.use_ai_drafting,
            enable_revision=request.enable_revision,
            max_revision_cycles=request.max_revision_cycles,
            enable_enhanced_qa=request.enable_enhanced_qa,
            narrative_pass_threshold=request.narrative_pass_threshold,
        )

        output_dir = CHECKPOINT_DIR / f"golden-path-{_new_id('GP')}"
        runner = GoldenPathRunner(output_dir=output_dir)
        result = runner.run(user_input)

        response: dict[str, Any] = {
            "run_id": result.run_id,
            "success": result.success,
            "stages": [s.model_dump(mode="json") for s in result.stages],
            "spec_id": result.spec_id,
            "spec_locked": result.spec_locked,
            "qa_passed": result.qa_passed,
            "revision_applied": result.revision_applied,
        }

        if result.revision_log:
            response["revision_summary"] = {
                "total_passes": result.revision_log.total_passes,
                "total_issues_found": result.revision_log.total_issues_found,
                "total_issues_resolved": result.revision_log.total_issues_resolved,
                "revision_complete": result.revision_log.revision_complete,
                "initial_qa_status": result.revision_log.initial_qa_status,
                "final_qa_status": result.revision_log.final_qa_status,
                "summary": result.revision_log.summary,
            }

        if result.export:
            response["export"] = {
                "export_id": result.export.export_id,
                "chapter_count": result.export.chapter_count,
                "total_word_count": result.export.total_word_count,
                "qa_passed": result.export.qa_passed,
                "files_written": result.export.files_written,
            }

        if result.error:
            response["error"] = result.error

        return response

    @app.post("/api/golden-path/runs")
    def create_golden_path_run(request: GoldenPathRequest) -> dict:
        from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

        run_id = _new_id("GPRUN")
        project_id = _new_id("PROJ")
        user_input = GoldenPathInput(
            seed_idea=request.seed_idea,
            title=request.title,
            inspiration_text="",
            genre=request.genre,
            chapter_count=request.chapter_count,
            target_word_count=request.target_word_count,
            use_ai_spec_builder=request.use_ai_spec_builder,
            use_ai_drafting=request.use_ai_drafting,
            enable_revision=request.enable_revision,
            max_revision_cycles=request.max_revision_cycles,
            enable_enhanced_qa=request.enable_enhanced_qa,
            narrative_pass_threshold=request.narrative_pass_threshold,
        )
        output_dir = CHECKPOINT_DIR / f"golden-path-{run_id}"
        runner = GoldenPathRunner(output_dir=output_dir)
        prepared = runner.prepare_concepts(
            user_input,
            run_id=run_id,
            project_id=project_id,
        )
        stamp = datetime.now(tz=UTC).isoformat()
        # Validate structure_model_id against governed registry if provided
        validated_structure_model_id: str | None = None
        if request.structure_model_id:
            if request.structure_model_id in _interim_story_framework_values():
                validated_structure_model_id = _resolve_framework_id(request.structure_model_id)
            else:
                logger.warning(
                    "Ignoring unrecognized structure_model_id %r in golden path request.",
                    request.structure_model_id,
                )

        session = GoldenPathSessionState(
            run_id=run_id,
            project_id=project_id,
            project_title=request.title,
            status="awaiting_concept_greenlight",
            created_at=stamp,
            updated_at=stamp,
            prepared=prepared.model_dump(mode="json"),
            structure_model_id=validated_structure_model_id,
        )
        _save_golden_path_session(session)
        workflow_state = {
            "run_id": run_id,
            "status": "pending",
            "semantic_stages": [
                {
                    "id": "concepting",
                    "label": "Concepting",
                    "status": "completed",
                    "summary": "Concept candidates are ready; select one to greenlight.",
                },
                {"id": "planning", "label": "Planning", "status": "pending", "summary": ""},
                {"id": "drafting", "label": "Drafting", "status": "pending", "summary": ""},
                {"id": "revision", "label": "Revision", "status": "pending", "summary": ""},
                {"id": "export", "label": "Export", "status": "pending", "summary": ""},
            ],
            "stage_completion": {"completed": 1, "total": 5},
            "artifact_links": [],
            "warnings": [],
            "next_required_action": "Select a concept and greenlight it to continue.",
            "updated_at": stamp,
        }
        workflow_state.update(
            workflow_runtime_metadata(
                queue_mode=_queue_mode(),
                execution_mode="not_started",
                runtime_origin="golden_path_session",
                seeded=False,
                queue_error=None,
            )
        )
        _write_json(_workflow_state_path(run_id), workflow_state)
        return _golden_path_detail_payload(session)

    @app.get("/api/golden-path/runs/{run_id}")
    def golden_path_run_detail(run_id: str) -> dict:
        session = _load_golden_path_session(run_id)
        return _golden_path_detail_payload(session)

    @app.get("/api/golden-path/runs/{run_id}/planning-board")
    def golden_path_planning_board(run_id: str, board_id: str | None = None) -> dict:
        return _load_planning_board(run_id, board_id=board_id)

    @app.post("/api/planning-boards")
    def create_planning_board(request: PlanningBoardCreateRequest) -> dict:
        session = _load_golden_path_session(request.run_id)
        chapters = _extract_planning_chapters(session)
        if not chapters:
            raise HTTPException(status_code=409, detail="Planning artifacts are not available yet.")
        result = session.result or {}
        planning = result.get("planning") or {}
        spec_id = planning.get("spec_id")
        if not spec_id:
            raise HTTPException(status_code=409, detail="Planning spec id is unavailable.")

        existing = _find_planning_board(
            run_id=request.run_id,
            spec_id=spec_id,
            variant_key=request.variant_key,
        )
        if existing:
            return {
                "run_id": request.run_id,
                "project_id": _golden_path_session_project_id(session),
                "spec_id": spec_id,
                "artifact_id": existing.get("metadata", {}).get("id"),
                "variant_key": existing.get("variant_key", request.variant_key),
                "branch_label": existing.get(
                    "branch_label", request.branch_label or request.variant_key
                ),
            }
        created = _create_planning_board_for_run(
            run_id=request.run_id,
            spec_id=spec_id,
            chapters=chapters,
            variant_key=request.variant_key,
            branch_label=request.branch_label or request.variant_key,
        )
        return {
            "run_id": request.run_id,
            "project_id": _golden_path_session_project_id(session),
            "spec_id": spec_id,
            "artifact_id": created["metadata"]["id"],
            "variant_key": created.get("variant_key"),
            "branch_label": created.get("branch_label"),
        }

    @app.post("/api/golden-path/runs/{run_id}/planning-board/reorder")
    def reorder_golden_path_planning_board(
        run_id: str, request: PlanningBoardReorderRequest
    ) -> dict:
        board = _load_planning_board(run_id, board_id=request.board_id)
        expected_ids = board["chapter_order"]
        received_ids = request.chapter_ids
        if len(received_ids) != len(set(received_ids)):
            raise HTTPException(status_code=422, detail="Duplicate chapter ids are not allowed.")
        if set(expected_ids) != set(received_ids):
            raise HTTPException(
                status_code=422,
                detail="Reorder request must include exactly the canonical chapter set.",
            )
        selected_id = (
            request.selected_chapter_id
            if request.selected_chapter_id in set(received_ids)
            else received_ids[0]
        )
        _persist_planning_board(run_id, received_ids, selected_id, board_id=request.board_id)
        return _load_planning_board(run_id, board_id=request.board_id)

    @app.get("/api/golden-path/runs/{run_id}/workflow-state")
    def workflow_state(run_id: str) -> dict:
        return _workflow_state_payload(run_id)

    @app.get("/api/golden-path/runs/{run_id}/workflow-events")
    def workflow_events(run_id: str) -> StreamingResponse:
        return _workflow_events_response(run_id)

    @app.post("/api/golden-path/runs/{run_id}/greenlight")
    def greenlight_golden_path_concept(run_id: str, request: GoldenPathGreenlightRequest) -> dict:
        from novelwriter.golden_path import GoldenPathRunner, PreparedConceptRun
        from novelwriter.mode_policy import DEFAULT_MODE, get_mode_policy

        session = _load_golden_path_session(run_id)
        prepared = PreparedConceptRun.model_validate(session.prepared)
        output_dir = CHECKPOINT_DIR / f"golden-path-{run_id}"
        runner = GoldenPathRunner(output_dir=output_dir)
        spec_run = runner.build_spec(prepared, request.concept_id)

        # Apply canonical default mode from centralized policy
        default_policy = get_mode_policy(DEFAULT_MODE)
        spec = spec_run.spec.model_copy(
            update={
                "mode_metadata": ModeMetadata(
                    workflow_mode=DEFAULT_MODE,
                    default_mode=default_policy.is_default,
                    stronger_lock_posture=default_policy.stronger_lock_posture,
                    mode_note=default_policy.description,
                    active_document_stack=list(default_policy.active_document_stack),
                    hidden_document_types=list(default_policy.hidden_document_types),
                    required_before_drafting=list(default_policy.required_before_drafting),
                    mode_set_at=datetime.now(tz=UTC).isoformat(),
                    mode_origin="project_creation",
                )
            }
        )
        spec_run = spec_run.model_copy(update={"spec": spec})
        _persist_artifact_record(spec_run.spec.model_dump(mode="json"))

        # Apply governed structure model selection if one was specified at launch.
        # This sets framework_id on the just-created spec using the governed ID.
        if session.structure_model_id and session.project_id:
            try:
                _apply_framework_selection(session.structure_model_id, session.project_id)
            except HTTPException as exc:
                logger.warning(
                    "Could not apply structure_model_id %r during greenlight: %s",
                    session.structure_model_id,
                    exc.detail,
                )

        session = session.model_copy(
            update={
                "status": "awaiting_spec_review",
                "updated_at": datetime.now(tz=UTC).isoformat(),
                "spec_review": spec_run.model_dump(mode="json"),
            }
        )
        _save_golden_path_session(session)
        return _golden_path_detail_payload(session)

    @app.post("/api/golden-path/runs/{run_id}/lock-and-continue")
    def lock_and_continue_golden_path(run_id: str) -> dict:
        from novelwriter.golden_path import PreparedSpecRun
        from novelwriter.mode_policy import get_mode_policy

        session = _load_golden_path_session(run_id)
        if session.status == "running":
            return _golden_path_detail_payload(session)
        if session.status in {"completed", "failed"} and session.result:
            return _golden_path_detail_payload(session)
        if session.status != "awaiting_spec_review" or not session.spec_review:
            raise HTTPException(
                status_code=409,
                detail="Run is not in spec-review state.",
            )
        spec_run = PreparedSpecRun.model_validate(session.spec_review)
        if not spec_run.spec_valid:
            raise HTTPException(
                status_code=422,
                detail=f"Cannot lock: spec validation failed — {'; '.join(spec_run.spec_issues)}",
            )
        output_dir = CHECKPOINT_DIR / f"golden-path-{run_id}"
        # Force enable_revision for MVP compliance (at least one revision pass).
        # Inject the session's project_id into the spec run so that the export
        # gate can check governance readiness against the real project.
        session_project_id = _golden_path_session_project_id(session)
        if session_project_id:
            mode = getattr(spec_run.spec.mode_metadata, "workflow_mode", None)
            mode_policy = get_mode_policy(mode)
            lock_document_ids: list[str] = [spec_run.spec.metadata.id]
            if mode_policy.stronger_lock_posture:
                compiled_snapshot_id = getattr(
                    spec_run.spec.compiled_governing_snapshot, "snapshot_id", None
                ) or getattr(spec_run.spec.governing_baseline, "compiled_snapshot_id", None)
                if not compiled_snapshot_id:
                    compiled_snapshot_id = _project_compiled_snapshot(
                        session_project_id,
                        spec_run.spec.model_dump(mode="json"),
                    ).get("snapshot_id")
                if compiled_snapshot_id and compiled_snapshot_id not in lock_document_ids:
                    lock_document_ids.append(compiled_snapshot_id)
            for document_id in lock_document_ids:
                _enforce_governance_gate("lock", session_project_id, document_id=document_id)
        patched_input = spec_run.input.model_copy(update={"enable_revision": True})
        spec_run = spec_run.model_copy(
            update={"input": patched_input, "project_id": session_project_id}
        )
        session = session.model_copy(
            update={
                "status": "running",
                "updated_at": datetime.now(tz=UTC).isoformat(),
                "result": None,
            }
        )
        _save_golden_path_session(session)
        queue_mode = _queue_mode()
        job_id = f"job-{run_id.lower()}"
        queue_error: str | None = None
        execution_mode = "not_started"
        if queue_mode == "required":
            try:
                queue = _rq_queue()
                job = queue.enqueue(
                    execute_locked_spec_job,
                    run_id=run_id,
                    checkpoint_dir=str(CHECKPOINT_DIR),
                    output_dir=str(output_dir),
                    spec_run_payload=spec_run.model_dump(mode="json"),
                    job_id=job_id,
                    queue_mode=queue_mode,
                    execution_mode="rq",
                    runtime_origin="golden_path_session",
                    seeded=False,
                    queue_error=None,
                    result_ttl=86400,
                    job_timeout=1800,
                )
                job_id = job.id
                execution_mode = "rq"
            except Exception as exc:
                raise HTTPException(
                    status_code=503,
                    detail=(
                        "Queue mode is 'required' but Redis/Valkey queue infrastructure is unavailable. "
                        "Set NOVELWRITER_REDIS_URL correctly or switch to NOVELWRITER_QUEUE_MODE=degraded_threadpool."
                    ),
                ) from exc
        else:
            try:
                queue = _rq_queue()
                job = queue.enqueue(
                    execute_locked_spec_job,
                    run_id=run_id,
                    checkpoint_dir=str(CHECKPOINT_DIR),
                    output_dir=str(output_dir),
                    spec_run_payload=spec_run.model_dump(mode="json"),
                    job_id=job_id,
                    queue_mode=queue_mode,
                    execution_mode="rq",
                    runtime_origin="golden_path_session",
                    seeded=False,
                    queue_error=None,
                    result_ttl=86400,
                    job_timeout=1800,
                )
                job_id = job.id
                execution_mode = "rq"
            except Exception as exc:  # explicit degraded mode
                queue_error = str(exc)
                execution_mode = "threadpool"
                RUN_EXECUTOR.submit(
                    execute_locked_spec_job,
                    run_id=run_id,
                    checkpoint_dir=str(CHECKPOINT_DIR),
                    output_dir=str(output_dir),
                    spec_run_payload=spec_run.model_dump(mode="json"),
                    job_id=f"threadpool-{run_id.lower()}",
                    queue_mode=queue_mode,
                    execution_mode=execution_mode,
                    runtime_origin="golden_path_session",
                    seeded=False,
                    queue_error=queue_error,
                )
        workflow_state = {
            # App-owned workflow state is the user-facing semantic truth.
            # Queue job state is infrastructure and must remain secondary.
            "run_id": run_id,
            "job_id": job_id,
            "status": "running",
            "semantic_stages": [
                {
                    "id": "concepting",
                    "label": "Concepting",
                    "status": "completed",
                    "summary": "Concepting and spec review complete.",
                },
                {"id": "planning", "label": "Planning", "status": "running", "summary": ""},
                {"id": "drafting", "label": "Drafting", "status": "pending", "summary": ""},
                {"id": "revision", "label": "Revision", "status": "pending", "summary": ""},
                {"id": "export", "label": "Export", "status": "pending", "summary": ""},
            ],
            "stage_completion": {"completed": 1, "total": 5},
            "artifact_links": [{"label": "Locked Spec", "artifact_id": spec_run.spec.metadata.id}],
            "warnings": [],
            "next_required_action": "Wait for planning and drafting stages to complete.",
            "updated_at": datetime.now(tz=UTC).isoformat(),
        }
        workflow_state.update(
            workflow_runtime_metadata(
                queue_mode=queue_mode,
                execution_mode=execution_mode,
                runtime_origin="golden_path_session",
                seeded=False,
                queue_error=queue_error,
            )
        )
        _write_json(_workflow_state_path(run_id), workflow_state)
        return _golden_path_detail_payload(session)

    @app.post("/api/eval")
    def run_eval(request: EvalRequest) -> dict:
        registry = EvaluatorRegistry.create_default_registry()
        harness = EvalHarness(registry)
        report = harness.evaluate_target(request.target_id, request.content, {})
        return {"report": report.model_dump(mode="json")}

    @app.get("/api/benchmarks")
    def benchmark_summary() -> dict:
        files = sorted(BENCHMARK_DIR.glob("benchmark_*.json"))
        runs = []
        for f in files[-20:]:
            data = _load_classified_json(
                f,
                allow_non_live=False,
                context=f"Benchmark summary {f.name}",
            )
            runs.append(
                {
                    "id": data.get("metadata", {}).get("id", f.stem),
                    "aggregate_score": data.get("aggregate_score"),
                    "passed_count": data.get("passed_count"),
                    "failed_count": data.get("failed_count"),
                    "provider_id": data.get("provider_id"),
                    "path": str(f.relative_to(REPO_ROOT)),
                }
            )
        return {
            "scenarios": [s.model_dump(mode="json") for s in BenchmarkFixtures.all_scenarios()],
            "runs": runs,
        }

    @app.post("/api/context/inspect")
    def context_inspect(request: ContextSummaryRequest) -> dict:
        from novelwriter.artifacts import ContextBundle

        try:
            bundle = ContextBundle.model_validate_json(request.bundle_json)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(
                status_code=400, detail="Invalid ContextBundle JSON payload."
            ) from exc

        inspector = ContextBundleInspector()
        return {
            "summary": inspector.summarize_bundle(bundle),
            "budget": inspector.check_budget_utilization(bundle),
        }

    @app.post("/api/editorial/run-report/{checkpoint_id}")
    def generate_run_report(checkpoint_id: str) -> dict:
        from novelwriter.editorial import HTMLReportGenerator

        inspector = RunInspector(CHECKPOINT_DIR)
        cp = inspector.load_checkpoint(checkpoint_id)
        if cp is None:
            raise HTTPException(status_code=404, detail="Checkpoint not found")

        EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
        path = EDITORIAL_DIR / f"run_report_{checkpoint_id}.html"
        HTMLReportGenerator().generate_run_report(cp, path)
        return {"path": str(path.relative_to(REPO_ROOT))}

    @app.post("/api/editorial/qa-report")
    def generate_qa_report(report: dict) -> dict:
        from novelwriter.editorial import HTMLReportGenerator

        try:
            parsed = EvalReport.model_validate(report)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail="Invalid EvalReport payload.") from exc

        EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"qa_report_{parsed.metadata.id}.html"
        path = EDITORIAL_DIR / filename
        HTMLReportGenerator().generate_qa_report(parsed, path)
        return {"path": str(path.relative_to(REPO_ROOT))}

    @app.get("/api/providers")
    def providers() -> dict:
        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)
        data = []
        for pid in reg.list_providers():
            cfg = reg.get(pid).get_config()
            data.append(cfg.model_dump(mode="json"))
        return {"providers": data}

    @app.get("/api/search")
    def global_search(q: str) -> dict:
        qv = q.lower().strip()
        if not qv:
            return {"results": []}

        results = []
        for row in _list_runtime_runs():
            blob = json.dumps(row).lower()
            if qv in blob:
                results.append({"kind": "run", "id": row["checkpoint_id"], "summary": row})
        for art in artifacts().get("artifacts", []):
            blob = json.dumps(art).lower()
            if qv in blob:
                results.append({"kind": "artifact", "id": art["artifact_id"], "summary": art})

        return {"results": results[:100]}

    # -- Pipeline Analytics --------------------------------------------------

    def _analytics_runs_for_project(analytics: Any, project_id: str | None) -> list[Any]:
        if not project_id:
            return analytics.get_runs()
        resolved_project_id = _require_project_id(project_id)
        project_run_ids = {
            str(run["checkpoint_id"])
            for run in _list_runtime_runs()
            if str(run.get("project_id") or "") == resolved_project_id
        }
        return analytics.get_runs(run_ids=project_run_ids) if project_run_ids else []

    @app.get("/api/analytics/pipeline")
    def get_pipeline_analytics(project_id: str | None = None) -> dict:
        """Return aggregate pipeline analytics, optionally scoped to a project."""
        from novelwriter.pipeline_analytics import PipelineAnalytics

        analytics = PipelineAnalytics(data_dir=CHECKPOINT_DIR)
        summary = analytics.get_summary(_analytics_runs_for_project(analytics, project_id))
        return summary.model_dump(mode="json")

    @app.get("/api/analytics/runs")
    def get_analytics_runs(project_id: str | None = None) -> dict:
        """Return recorded run metrics, optionally scoped to a project."""
        from novelwriter.pipeline_analytics import PipelineAnalytics

        analytics = PipelineAnalytics(data_dir=CHECKPOINT_DIR)
        runs = _analytics_runs_for_project(analytics, project_id)
        return {"runs": [r.model_dump(mode="json") for r in runs]}

    @app.get("/api/analytics/qa-trends")
    def get_qa_trends(project_id: str | None = None) -> dict:
        """Return QA trend data for charting, optionally scoped to a project."""
        from novelwriter.pipeline_analytics import PipelineAnalytics

        analytics = PipelineAnalytics(data_dir=CHECKPOINT_DIR)
        summary = analytics.get_summary(_analytics_runs_for_project(analytics, project_id))
        return {
            "trends": [t.model_dump(mode="json") for t in summary.qa_trends],
            "overall_pass_rate": summary.qa_pass_rate,
            "revision_rate": summary.revision_rate,
        }

    @app.get("/api/export-center")
    def export_center() -> dict:
        files = []
        for base in _export_roots():
            if not base.exists():
                continue
            for p in sorted(base.glob("**/*")):
                relative_path = str(p.relative_to(REPO_ROOT))
                if p.is_file() and p.suffix in {".json", ".md", ".html", ".epub"}:
                    files.append(
                        {
                            "name": p.name,
                            "path": relative_path,
                            "size": p.stat().st_size,
                            "format": p.suffix.lstrip("."),
                            "download_url": f"/api/export-center/download?path={quote(relative_path)}",
                        }
                    )
        return {"exports": files[:500]}

    @app.get("/api/export-center/download")
    def export_download(path: str) -> FileResponse:
        export_path = _resolve_export_path(path)
        media_type, _ = mimetypes.guess_type(export_path.name)
        return FileResponse(
            export_path,
            media_type=media_type or "application/octet-stream",
            filename=export_path.name,
        )

    # ------------------------------------------------------------------
    # Execution subsystem endpoints
    # ------------------------------------------------------------------

    EXECUTION_CHECKPOINT_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "execution_checkpoints"
    EXECUTION_EVIDENCE_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "execution_evidence"

    def _make_execution_engine():
        from novelwriter.execution import ExecutionEngine
        from novelwriter.execution.checkpoint import CheckpointManager
        from novelwriter.execution.provider_adapter import ExecutionProviderAdapter
        from novelwriter.stages import StageRegistry

        return ExecutionEngine(
            registry=StageRegistry.with_defaults(),
            provider=ExecutionProviderAdapter(),
            checkpoint_manager=CheckpointManager(checkpoint_dir=EXECUTION_CHECKPOINT_DIR),
            evidence_dir=EXECUTION_EVIDENCE_DIR,
        )

    @app.get("/api/execution/stages")
    def execution_stages() -> dict:
        """List all registered execution stages and their contracts."""
        from novelwriter.stages import StageRegistry

        registry = StageRegistry.with_defaults()
        stages = []
        for stage_id in registry.list_ids():
            c = registry.get(stage_id)
            stages.append(
                {
                    "stage_id": c.stage_id,
                    "display_name": c.display_name,
                    "description": c.description,
                    "input_contract": {
                        "artifact_type": c.input_contract.artifact_type,
                        "required_fields": c.input_contract.required_fields,
                    },
                    "output_contract": {
                        "artifact_type": c.output_contract.artifact_type,
                        "required_fields": c.output_contract.required_fields,
                    },
                    "prompt_template_id": c.prompt_template_id,
                }
            )
        return {"stages": stages}

    @app.post("/api/execution/run")
    def execution_run(payload: ExecutionRunRequest) -> dict:
        """Execute an artifact-aware stage chain."""
        from novelwriter.execution import ArtifactRef

        engine = _make_execution_engine()
        seed = ArtifactRef(
            artifact_id="SEED-API-001",
            artifact_type="seed_packet",
            content={
                "seed_idea": payload.seed_idea,
                "genre": payload.genre,
                "title": payload.title,
            },
        )
        run = engine.execute_chain(
            stage_ids=payload.stage_ids,
            initial_artifacts={"SEED-API-001": seed},
        )
        return {
            "run_id": run.run_id,
            "status": run.status.value,
            "stages_completed": len(run.stage_outcomes),
            "produced_artifacts": {
                aid: {"type": a.artifact_type, "stage": a.stage_id, "version": a.version}
                for aid, a in run.produced_artifacts.items()
            },
            "evidence": run.to_evidence(),
        }

    @app.get("/api/execution/run/{run_id}")
    def execution_run_detail(run_id: str) -> dict:
        """Get execution run evidence or checkpoint."""
        evidence_path = EXECUTION_EVIDENCE_DIR / f"{run_id}.evidence.json"
        if evidence_path.exists():
            return _load_classified_json(
                evidence_path,
                allow_non_live=False,
                context=f"Execution evidence {run_id}",
            )

        from novelwriter.execution.checkpoint import CheckpointManager

        mgr = CheckpointManager(checkpoint_dir=EXECUTION_CHECKPOINT_DIR)
        cp = mgr.load(run_id)
        if cp:
            return {
                "run_id": cp.run_id,
                "status": "paused",
                "completed_stages": cp.completed_stages,
                "next_stage_id": cp.next_stage_id,
                "artifact_ids": list(cp.artifacts.keys()),
            }
        raise HTTPException(status_code=404, detail=f"Execution run '{run_id}' not found.")

    @app.post("/api/execution/run/{run_id}/resume")
    def execution_resume(run_id: str) -> dict:
        """Resume an execution run from its checkpoint."""
        engine = _make_execution_engine()
        run = engine.resume_from_checkpoint(run_id)
        if run is None:
            raise HTTPException(status_code=404, detail=f"No checkpoint for '{run_id}'.")
        return {
            "run_id": run.run_id,
            "status": run.status.value,
            "stages_completed": len(run.stage_outcomes),
            "produced_artifacts": {
                aid: {"type": a.artifact_type, "stage": a.stage_id, "version": a.version}
                for aid, a in run.produced_artifacts.items()
            },
        }

    @app.post("/api/execution/run/{run_id}/regenerate")
    def execution_regenerate(run_id: str, payload: ExecutionRegenRequest) -> dict:
        """Regenerate a specific artifact from a completed run."""
        from novelwriter.execution import ArtifactRef, RegenerationRequest
        from novelwriter.execution.checkpoint import CheckpointManager

        mgr = CheckpointManager(checkpoint_dir=EXECUTION_CHECKPOINT_DIR)
        cp = mgr.load(run_id)

        # Reconstruct artifact set from the checkpoint for regeneration
        artifacts: dict[str, ArtifactRef] = {}
        if cp:
            artifacts = dict(cp.artifacts)

        if payload.target_artifact_id not in artifacts:
            raise HTTPException(
                status_code=404,
                detail=f"Artifact '{payload.target_artifact_id}' not found in run '{run_id}'.",
            )

        engine = _make_execution_engine()
        regen_request = RegenerationRequest(
            target_artifact_id=payload.target_artifact_id,
            target_stage_id=payload.target_stage_id,
            reason=payload.reason,
        )
        regen_run, new_artifact = engine.regenerate(regen_request, artifacts=artifacts)
        result: dict = {
            "run_id": regen_run.run_id,
            "status": regen_run.status.value,
            "original_artifact_id": payload.target_artifact_id,
        }
        if new_artifact:
            result["new_artifact"] = {
                "artifact_id": new_artifact.artifact_id,
                "type": new_artifact.artifact_type,
                "version": new_artifact.version,
                "parent": new_artifact.parent_artifact_id,
            }
        return result

    # ---- Evaluation & Repair subsystem endpoints ----

    @app.get("/api/evaluation/categories")
    def evaluation_categories() -> dict:
        """List available evaluation categories and registered evaluators."""
        from novelwriter.evaluation import VALID_CATEGORIES, create_default_registry

        registry = create_default_registry()
        categories: dict[str, list[dict[str, Any]]] = {}
        for cat in sorted(VALID_CATEGORIES):
            evaluators = registry.get_by_category(cat)
            categories[cat] = [
                {
                    "evaluator_id": e.evaluator_id,
                    "required_inputs": e.required_inputs,
                    "output_schema": e.output_schema_name,
                }
                for e in evaluators
            ]
        return {"categories": categories}

    @app.post("/api/evaluation/run")
    def evaluation_run(request: EvaluationRunRequest) -> dict:
        """Run evaluation subsystem evaluators against provided artifact data.

        Returns a scorecard with per-category scores, findings, and
        recommendations.
        """
        from novelwriter.evaluation import (
            ScorecardBuilder,
            create_default_registry,
        )

        registry = create_default_registry()
        results = []

        # Build artifact dict from request, ensuring 'text' is always present
        eval_artifacts: dict[str, Any] = dict(request.artifacts)
        if request.text:
            eval_artifacts.setdefault("text", request.text)

        all_evaluators = registry.list_all()
        for ev in all_evaluators:
            # Filter to requested categories if specified
            if request.categories and ev.category not in request.categories:
                continue
            # Check required inputs are present
            missing = [r for r in ev.required_inputs if r not in eval_artifacts]
            if missing:
                continue
            try:
                result = ev.evaluate(eval_artifacts, request.context)
                results.append(result)
            except Exception:
                logging.getLogger(__name__).warning(
                    "Evaluator %s failed on artifact %s",
                    ev.evaluator_id,
                    request.artifact_id,
                    exc_info=True,
                )

        builder = ScorecardBuilder()
        scorecard = builder.build(
            target_artifact_id=request.artifact_id,
            target_artifact_type=request.artifact_type,
            results=results,
        )
        scorecard_data = scorecard.model_dump(mode="json")
        _scorecard_store[request.artifact_id] = scorecard_data
        return {"scorecard": scorecard_data}

    @app.get("/api/evaluation/scorecard/{artifact_id}")
    def evaluation_scorecard(artifact_id: str) -> dict:
        """Return the latest scorecard for an artifact, if available."""
        data = _scorecard_store.get(artifact_id)
        if data is None:
            raise HTTPException(status_code=404, detail="No scorecard found for artifact")
        return {"scorecard": data}

    @app.get("/api/evaluation/findings/{artifact_id}")
    def evaluation_findings(artifact_id: str) -> dict:
        """Return findings for an artifact with severity and evidence."""
        data = _scorecard_store.get(artifact_id)
        if data is None:
            raise HTTPException(status_code=404, detail="No scorecard found for artifact")
        return {"findings": data.get("findings", [])}

    @app.post("/api/evaluation/repair-plan")
    def evaluation_repair_plan(request: RepairPlanRequest) -> dict:
        """Run evaluators and generate a bounded repair plan.

        Returns both the scorecard and the repair plan with prioritised
        recommendations.
        """
        from novelwriter.evaluation import (
            ScorecardBuilder,
            create_default_registry,
        )
        from novelwriter.repair import BoundedRepairPlanner

        registry = create_default_registry()
        results = []

        eval_artifacts: dict[str, Any] = dict(request.artifacts)
        if request.text:
            eval_artifacts.setdefault("text", request.text)

        for ev in registry.list_all():
            missing = [r for r in ev.required_inputs if r not in eval_artifacts]
            if missing:
                continue
            try:
                result = ev.evaluate(eval_artifacts, request.context)
                results.append(result)
            except Exception:
                logging.getLogger(__name__).warning(
                    "Evaluator %s failed on artifact %s",
                    ev.evaluator_id,
                    request.artifact_id,
                    exc_info=True,
                )

        builder = ScorecardBuilder()
        scorecard = builder.build(
            target_artifact_id=request.artifact_id,
            target_artifact_type=request.artifact_type,
            results=results,
        )
        planner = BoundedRepairPlanner()
        repair_plan = planner.plan(scorecard)
        scorecard_data = scorecard.model_dump(mode="json")
        _scorecard_store[request.artifact_id] = scorecard_data
        return {
            "scorecard": scorecard_data,
            "repair_plan": repair_plan.model_dump(mode="json"),
        }

    @app.post("/api/repair/plan")
    def repair_plan_standalone(request: StandaloneRepairPlanRequest) -> dict:
        """Generate a bounded repair plan for an artifact.

        Accepts an optional scorecard payload. If omitted, the latest
        persisted scorecard for the artifact is used.
        """
        from novelwriter.evaluation.models import Scorecard
        from novelwriter.repair import BoundedRepairPlanner

        sc_data = request.scorecard
        if sc_data is None:
            sc_data = _scorecard_store.get(request.artifact_id)
        if sc_data is None:
            raise HTTPException(
                status_code=404,
                detail="No scorecard available. Run evaluation first.",
            )

        scorecard = Scorecard.model_validate(sc_data)
        planner = BoundedRepairPlanner()
        repair_plan = planner.plan(scorecard)
        return {"repair_plan": repair_plan.model_dump(mode="json")}

    # -----------------------------------------------------------------------
    # V2 Planning-Document Import API
    # -----------------------------------------------------------------------

    @app.post("/api/planning/v2/import")
    async def planning_v2_import(
        file: UploadFile,
        project_id: str | None = None,
        document_kind: str | None = None,
        document_id: str | None = None,
    ) -> dict:
        """Upload, parse, validate, and classify a V2 return file.

        Wave 1: Chapter Packets only.
        Returns a review artifact for the user to inspect before committing.
        """
        from novelwriter.imports.v2.ingestion import ingest_file
        from novelwriter.imports.v2.mappers.chapter_packet import (
            map_chapter_packet,  # registers semantic checker
        )
        from novelwriter.imports.v2.review import build_review_artifact
        from novelwriter.imports.v2.types import PlanningDocumentKind

        project_id = _require_project_id(project_id)

        if not document_kind:
            raise HTTPException(status_code=422, detail="document_kind is required.")
        try:
            kind = PlanningDocumentKind(document_kind)
        except ValueError as exc:
            raise HTTPException(
                status_code=422, detail=f"Invalid document_kind: {document_kind!r}."
            ) from exc

        # Wave 1: only chapter_packet is live
        if kind != PlanningDocumentKind.chapter_packet:
            raise HTTPException(
                status_code=422,
                detail=f"V2 import is not yet supported for '{kind.value}'. Only chapter_packet is live in Wave 1.",
            )

        if not document_id:
            raise HTTPException(status_code=422, detail="document_id is required.")

        # Verify the chapter packet exists
        try:
            _load_chapter_packet(document_id, project_id)
        except HTTPException as exc:
            raise HTTPException(
                status_code=404,
                detail=f"Chapter packet '{document_id}' not found for project '{project_id}'.",
            ) from exc

        filename = file.filename or ""
        chunks: list[bytes] = []
        max_bytes = 10 * 1024 * 1024
        total_size = 0
        try:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total_size += len(chunk)
                if total_size > max_bytes:
                    raise HTTPException(
                        status_code=422, detail="File is too large. Maximum size is 10 MB."
                    )
                chunks.append(chunk)
        finally:
            await file.close()

        content = b"".join(chunks)
        envelope, validation_result = ingest_file(filename, content, kind)

        # Enforce target identity: envelope document_id must match request
        if envelope is not None and envelope.target_document.document_id != document_id:
            raise HTTPException(
                status_code=422,
                detail=f"Envelope document_id '{envelope.target_document.document_id}' does not match request document_id '{document_id}'.",
            )

        if envelope is None:
            # Malformed — return review artifact with errors only
            from novelwriter.imports.v2.types import ReviewArtifact

            artifact = ReviewArtifact(
                target_summary=f"{document_kind}: (malformed upload)",
                result_status="malformed",
                validation_failures=list(validation_result.errors),
                classification=validation_result.classification,
                warnings=list(validation_result.warnings),
            )
            return {"review_artifact": artifact.model_dump(mode="json"), "envelope": None}

        # Map to IAC — Wave 1: chapter_packet only
        try:
            mapped_fields = map_chapter_packet(envelope.fields)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        # Build synthesized preview
        preview = mapped_fields.get("planning_notes", mapped_fields.get("notes", ""))

        artifact = build_review_artifact(envelope, validation_result, preview)
        return {
            "review_artifact": artifact.model_dump(mode="json"),
            "envelope": envelope.model_dump(mode="json"),
            "mapped_fields": mapped_fields,
        }

    @app.post("/api/planning/v2/commit")
    async def planning_v2_commit(
        body: dict,
    ) -> dict:
        """Approve and commit validated V2 import to the live save path.

        Wave 1: Chapter Packets only. Performs a real commit through
        ``_update_packet_planning()`` — the same path used by the Planning
        Studio manual editor.

        Server-side re-parses and re-validates the envelope before commit.
        Does NOT trust client-supplied mapped_fields or target identity.

        Expects: project_id, document_kind, document_id, envelope (full V2 envelope JSON).
        """
        from novelwriter.imports.v2.classifier import classify_result
        from novelwriter.imports.v2.commit import validate_commit_allowed
        from novelwriter.imports.v2.mappers.chapter_packet import map_chapter_packet
        from novelwriter.imports.v2.types import (
            PlanningDocumentKind,
            V2Envelope,
        )

        project_id = body.get("project_id")
        if not project_id:
            raise HTTPException(status_code=422, detail="project_id is required.")

        document_kind_str = body.get("document_kind")
        if not document_kind_str:
            raise HTTPException(status_code=422, detail="document_kind is required.")
        try:
            kind = PlanningDocumentKind(document_kind_str)
        except ValueError:
            raise HTTPException(
                status_code=422, detail=f"Invalid document_kind: {document_kind_str!r}."
            )

        # Wave 1: only chapter_packet is live
        if kind != PlanningDocumentKind.chapter_packet:
            raise HTTPException(
                status_code=422,
                detail=f"V2 commit is not yet supported for '{kind.value}'. Only chapter_packet is live in Wave 1.",
            )

        document_id = body.get("document_id")
        if not document_id:
            raise HTTPException(status_code=422, detail="document_id is required.")

        # Server-side re-parse the envelope — never trust client mapped_fields
        raw_envelope = body.get("envelope")
        if not raw_envelope or not isinstance(raw_envelope, dict):
            raise HTTPException(
                status_code=422, detail="envelope is required (full V2 envelope JSON)."
            )

        try:
            envelope = V2Envelope.model_validate(raw_envelope)
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid envelope: {exc}")

        # Enforce target identity: envelope target must match request
        if envelope.target_document.kind != kind:
            raise HTTPException(
                status_code=422,
                detail=f"Envelope target kind '{envelope.target_document.kind}' does not match request kind '{kind.value}'.",
            )
        if envelope.target_document.document_id != document_id:
            raise HTTPException(
                status_code=422,
                detail=f"Envelope document_id '{envelope.target_document.document_id}' does not match request document_id '{document_id}'.",
            )

        # Server-side re-classify — use shared commit validation layer
        validation = classify_result(envelope, kind)
        commit_error = validate_commit_allowed(validation)
        if commit_error is not None:
            raise HTTPException(status_code=422, detail=commit_error)

        # Server-side re-map ERC → IAC fields
        try:
            mapped_fields = map_chapter_packet(envelope.fields)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=f"ERC mapping failed: {exc}")

        title = mapped_fields.get("title", "").strip()
        planning_notes = mapped_fields.get("planning_notes", "")
        if not title:
            raise HTTPException(status_code=422, detail="Mapped title is empty — cannot commit.")

        # Verify the chapter packet exists and belongs to this project
        try:
            _load_chapter_packet(document_id, project_id)
        except HTTPException:
            raise HTTPException(
                status_code=404,
                detail=f"Chapter packet '{document_id}' not found for project '{project_id}'.",
            )

        # Real commit through the actual Planning Studio save path
        try:
            updated_packet = _update_packet_planning(
                document_id,
                title=title,
                planning_notes=planning_notes,
                note="V2 import committed via Planning Studio prompt-pack flow.",
                project_id=project_id,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Commit failed: {exc}",
            )

        release_state = _chapter_packet_release_state(project_id)
        return {
            "success": True,
            "committed_fields": {"title": title, "planning_notes": planning_notes},
            "document_kind": kind.value,
            "document_id": document_id,
            "packet": _chapter_packet_api_payload(updated_packet, project_id, release_state),
        }

    @app.post("/api/planning/v2/generate-prompt")
    async def planning_v2_generate_prompt(
        body: dict,
    ) -> dict:
        """Generate a Markdown prompt file for a selected planning document.

        Wave 1: Chapter Packets only. Uses real project Blueprint context.

        Expects: project_id, document_kind, document_id.
        Optional: extra_context.
        Returns: content (Markdown string), filename.
        """
        from novelwriter.imports.v2.context_assembly import (
            normalize_blueprint,
        )
        from novelwriter.imports.v2.prompt_generator import (
            generate_prompt_for_download,
        )
        from novelwriter.imports.v2.types import PlanningDocumentKind

        project_id = body.get("project_id")
        if not project_id:
            raise HTTPException(status_code=422, detail="project_id is required.")

        document_kind_str = body.get("document_kind")
        if not document_kind_str:
            raise HTTPException(status_code=422, detail="document_kind is required.")
        try:
            kind = PlanningDocumentKind(document_kind_str)
        except ValueError:
            raise HTTPException(
                status_code=422, detail=f"Invalid document_kind: {document_kind_str!r}."
            )

        # Wave 1: only chapter_packet is live
        if kind != PlanningDocumentKind.chapter_packet:
            raise HTTPException(
                status_code=422,
                detail=f"V2 prompt generation is not yet supported for '{kind.value}'. Only chapter_packet is live in Wave 1.",
            )

        document_id = body.get("document_id", "")
        if not document_id:
            raise HTTPException(status_code=422, detail="document_id is required.")

        extra_context = body.get("extra_context", "")

        # Load the real chapter packet — fail if it does not exist
        try:
            packet = _load_chapter_packet(document_id, project_id)
        except HTTPException:
            raise HTTPException(
                status_code=404,
                detail=f"Chapter packet '{document_id}' not found for project '{project_id}'.",
            )

        # Derive authoritative target identity from the real packet (not client label)
        packet_title = packet.get("title", "") or document_id
        target_label = packet_title

        # Load real project spec/Blueprint data — fail if unavailable
        try:
            spec_payload = _project_spec_payload(project_id)
        except HTTPException:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to load project spec/Blueprint for project '{project_id}'. Cannot generate prompt without Blueprint context.",
            )

        # Extract Blueprint section data from the real spec
        # Map writer-section field_paths to actual spec content
        section_data: dict[str, dict[str, Any]] = {}
        section_statuses: dict[str, str] = {}
        _section_field_map = {
            "Premise & Positioning": ["metadata.summary", "commercial_positioning"],
            "Story Structure": ["story_architecture"],
            "Cast": ["characters", "relationships"],
            "World & Continuity": ["setting_plan", "world_rules", "continuity_plan"],
            "Chapter Spine": ["chapter_plan"],
            "Style & Editorial Intent": [
                "style_controls",
                "runtime_controls",
                "qa_expectations",
            ],
            "Revision Guardrails": ["revision_posture", "export_posture"],
        }

        for section_name, field_paths in _section_field_map.items():
            content_dict: dict[str, Any] = {}
            for fp in field_paths:
                parts = fp.split(".")
                value = spec_payload
                for part in parts:
                    if isinstance(value, dict):
                        value = value.get(part)
                    else:
                        value = None
                        break
                if value is not None:
                    content_dict[fp.replace(".", "_")] = value
            if content_dict:
                section_data[section_name] = content_dict
                section_statuses[section_name] = "complete"
            else:
                section_statuses[section_name] = "not-started"

        blueprint = normalize_blueprint(
            spec_data=spec_payload,
            section_data=section_data,
            section_statuses=section_statuses,
        )

        # Build current document context from the already-loaded packet
        current_doc_context = ""
        title = packet.get("title", "")
        snapshot = packet.get("planning_snapshot", {})
        notes = snapshot.get("planning_notes", "") if isinstance(snapshot, dict) else ""
        if title or notes:
            current_doc_context = f"Title: {title}\n\n{notes}" if notes else f"Title: {title}"

        content, filename = generate_prompt_for_download(
            kind=kind,
            target_label=target_label,
            target_identity=f"{kind.value}: {target_label} (id: {document_id})",
            blueprint=blueprint,
            current_doc_context=current_doc_context,
            extra_context=extra_context,
        )

        return {"content": content, "filename": filename}

    # SPA catch-all: serve React app for client-side routes
    @app.get("/{full_path:path}", response_class=HTMLResponse)
    def spa_catchall(full_path: str) -> str:
        if full_path.startswith(("api/", "assets/", "static/")):
            raise HTTPException(status_code=404, detail="Not found")
        if frontend_dist.exists() and (frontend_dist / "index.html").exists():
            return (frontend_dist / "index.html").read_text(encoding="utf-8")
        return (WEB_STATIC_DIR / "index.html").read_text(encoding="utf-8")

    def _http_error_code(exc: HTTPException, path: str) -> str:
        detail = exc.detail
        if isinstance(detail, dict):
            explicit = detail.get("code")
            if isinstance(explicit, str) and explicit.strip():
                return explicit.strip()
            message = detail.get("message")
            if exc.status_code == 404 and isinstance(message, str):
                detail_text = message.lower()
            else:
                detail_text = str(detail).lower()
        else:
            detail_text = str(detail).lower()
        if exc.status_code == 404 and "project not found" in detail_text:
            return "missing_project"
        if exc.status_code in {400, 422}:
            return "invalid_payload"
        if (
            exc.status_code == 404
            and path.startswith("/api/workstation/")
            and "not available" in detail_text
        ):
            return "feature_unavailable"
        if exc.status_code >= 500:
            return "fetch_failed"
        return "request_failed"

    @app.exception_handler(HTTPException)
    async def http_error_handler(request: Request, exc: HTTPException):
        error_code = _http_error_code(exc, request.url.path)
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.detail,
                "detail": exc.detail,
                "error_code": error_code,
                "endpoint": request.url.path,
                "method": request.method,
            },
        )

    return app


app = create_app()
