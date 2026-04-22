from __future__ import annotations

import json
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from novelwriter.library_content import (
    build_repo_library_content,
    validate_promoted_library_outputs,
    validate_repo_library_content,
)

from .models import (
    AssetDisplay,
    AssetEnvelope,
    AssetFamily,
    AssetGovernance,
    AssetProvenance,
    AssetTargets,
    AssetVisibility,
    CorpusMetadata,
    CorpusRecord,
    RegistryEntry,
    ReviewState,
    RuntimeBundle,
    RuntimeBundleItem,
    SearchIndexEntry,
)
from .paths import (
    CONTENT_ROOT,
    RAW_SOURCE_ROOT,
    REPO_ROOT,
)

SCHEMA_VERSION = "content.asset-envelope.v1"
CORPUS_SCHEMA_VERSION = "content.corpus-record.v1"
RUNTIME_SCHEMA_VERSION = "content.runtime-bundle.v1"

BASE_PRODUCT_ZIP = RAW_SOURCE_ROOT / "novelwriter_product_assets_completed.zip"
OVERLAY_PRODUCT_ZIP = RAW_SOURCE_ROOT / "product_assets_final_micro_pass_files.zip"
PREPROCESSING_ZIP = RAW_SOURCE_ROOT / "novelwriter_preprocessing_bundle_v2.zip"
EDITORIAL_ZIP = RAW_SOURCE_ROOT / "fiction_editorial_pack_bundle_v2.zip"
LITBANK_ZIP = RAW_SOURCE_ROOT / "litbank_entity_extraction_bundle.zip"
INGESTION_MANIFEST = RAW_SOURCE_ROOT / "fiction_editorial_ingestion_manifest.yaml"

SOURCE_MAP_ID = "source_map"


class ContentPipelineError(RuntimeError):
    """Unrecoverable exception for governed content-tree build and validation invariant violations.

    Raised when the content pipeline encounters integrity failures such as:
    - Overlay bundle path mismatches or asset ID changes across base/overlay
    - Unknown product asset buckets or broken source references
    - Cross-family asset ID collisions or forbidden runtime bundle leakage
    - Canonical asset tree empty, runtime bundle tree empty, or invalid
      provenance-only asset frontend shipping configurations
    """
    pass


@dataclass(slots=True)
class WrittenAsset:
    asset_id: str
    family: str
    subfamily: str
    path: Path
    payload: dict[str, Any]
    visibility: str
    surface_targets: list[str]
    runtime_roles: list[str]
    label: str
    summary: str


@dataclass(slots=True, frozen=True)
class BuildRoots:
    """All canonical directory roots derived from a single governed content root.

    Pass this through every helper that writes files so that a non-default
    ``content_root`` is honored end-to-end without any helper silently falling
    back to the module-level path constants.
    """

    content_root: Path
    governance_root: Path
    provenance_root: Path
    canonical_root: Path
    corpus_root: Path
    runtime_root: Path
    repo_root: Path

    @classmethod
    def from_content_root(cls, content_root: Path, *, repo_root: Path | None = None) -> BuildRoots:
        """Derive all sub-roots from a single *content_root*.

        *repo_root* is used to generate relative paths stored in the asset
        registry and bundle registry (e.g. ``"content/20_canonical_assets/…"``).
        It defaults to ``content_root.parent`` which is correct for the
        standard layout (``CONTENT_ROOT = REPO_ROOT / "content"``), and also
        for isolated test builds where the temp content tree sits directly
        inside a temporary parent directory.

        Pass an explicit *repo_root* only if you need the registry paths to
        be relative to a specific ancestor other than ``content_root.parent``.
        """
        return cls(
            content_root=content_root,
            governance_root=content_root / "00_governance",
            provenance_root=content_root / "10_provenance",
            canonical_root=content_root / "20_canonical_assets",
            corpus_root=content_root / "30_corpus",
            runtime_root=content_root / "40_runtime",
            repo_root=repo_root if repo_root is not None else content_root.parent,
        )


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _copy_file(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)


def _ensure_clean_content_root(content_root: Path) -> None:
    if content_root.exists():
        shutil.rmtree(content_root)
    content_root.mkdir(parents=True, exist_ok=True)


def _extract_zip(zip_path: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(dest)


def _load_zip_json_map(zip_path: Path, prefix: str) -> dict[str, dict[str, Any]]:
    payloads: dict[str, dict[str, Any]] = {}
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.namelist():
            if not member.startswith(prefix) or not member.endswith(".json"):
                continue
            payloads[member] = json.loads(archive.read(member).decode("utf-8"))
    return payloads


def _overlay_product_assets() -> dict[str, dict[str, Any]]:
    base_payloads = _load_zip_json_map(BASE_PRODUCT_ZIP, "product_assets/")
    overlay_payloads = _load_zip_json_map(OVERLAY_PRODUCT_ZIP, "product_assets/")
    for path, overlay_payload in overlay_payloads.items():
        if path not in base_payloads:
            raise ContentPipelineError(
                f"Overlay path {path!r} does not match any base canonical asset."
            )
        base_id = str(base_payloads[path].get("id") or "").strip()
        overlay_id = str(overlay_payload.get("id") or "").strip()
        if base_id and overlay_id and base_id != overlay_id:
            raise ContentPipelineError(
                f"Overlay path {path!r} changes asset id from {base_id!r} to {overlay_id!r}."
            )
        base_payloads[path] = overlay_payload
    return base_payloads


def _compact_summary(text: str, limit: int = 160) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 1].rstrip() + "…"


def _summary_from_payload(payload: dict[str, Any]) -> str:
    for key in ("description", "purpose", "goal", "definition", "summary"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    heuristics = payload.get("heuristics")
    if isinstance(heuristics, list) and heuristics:
        first = heuristics[0]
        if isinstance(first, dict):
            description = first.get("description")
            if isinstance(description, str) and description.strip():
                return description.strip()
    return "Structured content asset."


def _surface_targets_for_product_asset(
    payload: dict[str, Any], family: AssetFamily, subfamily: str
) -> list[str]:
    if family == AssetFamily.templates:
        surface = payload.get("surface")
        if surface == "blueprint":
            return ["blueprint"]
        if surface == "planning_studio":
            return ["planning_studio"]
    if family == AssetFamily.structure_models:
        return ["blueprint", "guided_workflow", "reference_panels"]
    if family == AssetFamily.heuristics:
        return ["planning_studio", "writing_studio", "reference_panels"]
    if family == AssetFamily.resources:
        return ["reference_panels"]
    if family == AssetFamily.source_index:
        return []
    return ["reference_panels"]


def _targets_for_product_asset(
    payload: dict[str, Any], family: AssetFamily, subfamily: str
) -> AssetTargets:
    surface_targets = _surface_targets_for_product_asset(payload, family, subfamily)
    if family == AssetFamily.templates:
        visibility = AssetVisibility.user_visible
        runtime_roles = ["scaffold", "template"]
    elif family == AssetFamily.structure_models:
        visibility = AssetVisibility.support_visible
        runtime_roles = ["selection_summary", "structure_model"]
    elif family == AssetFamily.heuristics:
        visibility = AssetVisibility.hidden_runtime_support
        runtime_roles = ["suggestion_engine", "diagnostics", "validation"]
    elif family == AssetFamily.source_index:
        visibility = AssetVisibility.provenance_only
        runtime_roles = ["traceability"]
    else:
        visibility = AssetVisibility.support_visible
        runtime_roles = ["reference_summary"]
    return AssetTargets(
        surface_targets=surface_targets,
        visibility=visibility,
        runtime_roles=runtime_roles,
    )


def _asset_destination_for_product_asset(relative_path: str) -> tuple[AssetFamily, str]:
    parts = Path(relative_path).parts
    asset_bucket = parts[1]
    if asset_bucket == "blueprint_sections":
        return AssetFamily.templates, "blueprint_sections"
    if asset_bucket == "planning_templates":
        return AssetFamily.templates, "planning_templates"
    if asset_bucket == "structure_models":
        return AssetFamily.structure_models, "core"
    if asset_bucket == "writing_heuristics":
        return AssetFamily.heuristics, "writing"
    if asset_bucket == "craft_ontology":
        return AssetFamily.resources, "craft_ontology"
    if asset_bucket == "source_index":
        return AssetFamily.source_index, "core"
    raise ContentPipelineError(f"Unknown product asset bucket {asset_bucket!r}.")


def _read_zip_json(archive: zipfile.ZipFile, member: str) -> Any:
    return json.loads(archive.read(member).decode("utf-8"))


def _editorial_review_state(status: str) -> ReviewState:
    if status == "provisional_pending_corroboration":
        return ReviewState.provisional
    if status in {"canonical_first_wave", "canonical_framework"}:
        return ReviewState.canonical
    return ReviewState.imported


def _editorial_runtime_roles(pack_id: str) -> list[str]:
    if "scene_qc" in pack_id or "structure" in pack_id:
        return ["diagnostics", "validation", "suggestion_engine"]
    if "speech" in pack_id or "interaction" in pack_id:
        return ["prompt_shaping", "suggestion_engine"]
    return ["prompt_shaping", "diagnostics"]


def _build_fiction_editorial_assets() -> tuple[list[AssetEnvelope], dict[str, Any]]:
    assets: list[AssetEnvelope] = []
    with zipfile.ZipFile(EDITORIAL_ZIP) as archive:
        manifest = _read_zip_json(archive, "manifest.json")
        sources = _read_zip_json(archive, "sources.json")
        for member in sorted(archive.namelist()):
            if not member.endswith(".seed.json"):
                continue
            entries = _read_zip_json(archive, member)
            if not isinstance(entries, list) or not entries:
                continue
            pack_id = str(entries[0].get("pack_id") or Path(member).stem.replace(".seed", ""))
            pack_status = str(
                manifest.get("pack_statuses", {}).get(pack_id)
                or entries[0].get("pack_status")
                or "canonical_framework"
            )
            summary = str(manifest.get("notes", ["Governed fiction editorial pack."])[0])
            label = pack_id.replace("_", " ").title()
            schema_member = member.replace(".seed.json", ".schema.json")
            payload = {
                "pack_id": pack_id,
                "pack_status": pack_status,
                "entry_count": len(entries),
                "entries": entries,
                "schema": (
                    _read_zip_json(archive, schema_member)
                    if schema_member in archive.namelist()
                    else None
                ),
                "bundle_manifest_id": str(
                    manifest.get("bundle_id") or "fiction_editorial_pack_bundle_v2"
                ),
            }
            assets.append(
                AssetEnvelope(
                    asset_id=pack_id,
                    asset_family=AssetFamily.editorial_packs,
                    asset_subfamily="fiction_bundle",
                    status="active",
                    display=AssetDisplay(
                        label=label,
                        summary=summary,
                        compact_summary=_compact_summary(summary),
                    ),
                    targets=AssetTargets(
                        surface_targets=["reference_panels"],
                        visibility=AssetVisibility.hidden_runtime_support,
                        runtime_roles=_editorial_runtime_roles(pack_id),
                    ),
                    governance=AssetGovernance(
                        source_bundle="fiction_editorial_pack_bundle_v2",
                        overlay_applied=False,
                        review_state=_editorial_review_state(pack_status),
                        provisional=pack_status == "provisional_pending_corroboration",
                        ship_to_frontend=False,
                        source_traces=[
                            {
                                "seed_path": member,
                                "schema_path": (
                                    schema_member if schema_member in archive.namelist() else None
                                ),
                            }
                        ],
                    ),
                    provenance=AssetProvenance(
                        source_path=f"content/10_provenance/editorial_bundle/{member}",
                        source_manifest_id=str(
                            manifest.get("bundle_id") or "fiction_editorial_pack_bundle_v2"
                        ),
                        source_layer="editorial_seed_bundle",
                        rights="mixed",
                        notes=f"Bundle status: {pack_status}",
                    ),
                    payload=payload,
                )
            )
    return assets, {"manifest": manifest, "sources": sources}


def _build_product_assets() -> list[AssetEnvelope]:
    final_assets = _overlay_product_assets()
    envelopes: list[AssetEnvelope] = []
    for relative_path, payload in sorted(final_assets.items()):
        family, subfamily = _asset_destination_for_product_asset(relative_path)
        label = str(payload.get("label") or payload.get("id") or Path(relative_path).stem)
        summary = _summary_from_payload(payload)
        overlay_applied = relative_path in _load_zip_json_map(
            OVERLAY_PRODUCT_ZIP, "product_assets/"
        )
        envelope = AssetEnvelope(
            asset_id=str(payload.get("id") or Path(relative_path).stem),
            asset_family=family,
            asset_subfamily=subfamily,
            status="active",
            display=AssetDisplay(
                label=label, summary=summary, compact_summary=_compact_summary(summary)
            ),
            targets=_targets_for_product_asset(payload, family, subfamily),
            governance=AssetGovernance(
                source_bundle="novelwriter_product_assets_completed",
                overlay_applied=overlay_applied,
                review_state=ReviewState.canonical,
                provisional=False,
                ship_to_frontend=family != AssetFamily.source_index,
                source_traces=[
                    {
                        "base_asset_path": relative_path,
                        "overlay_asset_path": relative_path if overlay_applied else None,
                    }
                ],
            ),
            provenance=AssetProvenance(
                source_path=relative_path,
                source_manifest_id=SOURCE_MAP_ID if family != AssetFamily.source_index else None,
                source_layer="product_asset_bundle",
                source_refs=(
                    list(payload.get("source_refs", []))
                    if isinstance(payload.get("source_refs"), list)
                    else []
                ),
                rights="owned",
            ),
            payload=payload,
        )
        envelopes.append(envelope)
    return envelopes


def _build_litbank_corpus_records() -> list[CorpusRecord]:
    manifest_path = RAW_SOURCE_ROOT / "litbank_entities_manifest_100works.json"
    works_payload = _read_json(manifest_path)
    rows = works_payload.get("rows", []) if isinstance(works_payload, dict) else []
    records: list[CorpusRecord] = []
    for row in rows:
        work_id = str(row.get("gutenberg_id") or "").strip()
        if not work_id:
            continue
        records.append(
            CorpusRecord(
                asset_id=f"litbank_work_{work_id}",
                corpus_namespace="litbank",
                record_type="manifest_row",
                status="active",
                targets=AssetTargets(
                    surface_targets=[],
                    visibility=AssetVisibility.hidden_runtime_support,
                    runtime_roles=["future_derived_signals"],
                ),
                governance=AssetGovernance(
                    source_bundle="litbank_entity_extraction_bundle",
                    overlay_applied=False,
                    review_state=ReviewState.imported,
                    provisional=False,
                    ship_to_frontend=False,
                    source_traces=[{"manifest_row": work_id}],
                ),
                provenance=AssetProvenance(
                    source_path=str(manifest_path.relative_to(REPO_ROOT)),
                    source_manifest_id="litbank_entities_manifest_100works",
                    source_layer="entities_manifest",
                    rights="cc_by_4_0",
                    notes=str(row.get("notes") or ""),
                ),
                corpus=CorpusMetadata(
                    derivation_method="manifest_row_extraction",
                    source_manifest_id="litbank_entities_manifest_100works",
                    source_layer="entities/brat manifest",
                    confidence_level="manifest-derived",
                ),
                payload=row,
            )
        )
    for filename, record_type in (
        ("litbank_pilot_entity_extract_1023_bleak_house_sample.json", "pilot_entity_extract"),
        ("litbank_pilot_entity_mentions_1023_bleak_house_sample.json", "pilot_entity_mentions"),
    ):
        path = RAW_SOURCE_ROOT / filename
        records.append(
            CorpusRecord(
                asset_id=filename.removesuffix(".json").replace("-", "_"),
                corpus_namespace="litbank",
                record_type=record_type,
                status="active",
                targets=AssetTargets(
                    surface_targets=[],
                    visibility=AssetVisibility.hidden_runtime_support,
                    runtime_roles=["future_entity_signals"],
                ),
                governance=AssetGovernance(
                    source_bundle="litbank_entity_extraction_bundle",
                    overlay_applied=False,
                    review_state=ReviewState.imported,
                    provisional=False,
                    ship_to_frontend=False,
                    source_traces=[{"sample_file": filename}],
                ),
                provenance=AssetProvenance(
                    source_path=str(path.relative_to(REPO_ROOT)),
                    source_manifest_id="litbank_entities_manifest_100works",
                    source_layer="pilot_entity_sample",
                    rights="cc_by_4_0",
                ),
                corpus=CorpusMetadata(
                    derivation_method="pilot_bundle_normalization",
                    source_manifest_id="litbank_entities_manifest_100works",
                    source_layer="entity_sample",
                    confidence_level="pilot_sample",
                ),
                payload=_read_json(path),
            )
        )
    return records


def _canonical_asset_path(envelope: AssetEnvelope, roots: BuildRoots) -> Path:
    return (
        roots.canonical_root
        / envelope.asset_family.value
        / envelope.asset_subfamily
        / f"{envelope.asset_id}.json"
    )


def _corpus_record_path(record: CorpusRecord, roots: BuildRoots) -> Path:
    if record.record_type == "manifest_row":
        return (
            roots.corpus_root
            / "normalized"
            / "litbank"
            / "work_manifest_rows"
            / f"{record.asset_id}.json"
        )
    return (
        roots.corpus_root / "normalized" / "litbank" / "pilot_samples" / f"{record.asset_id}.json"
    )


def _write_asset_envelope(envelope: AssetEnvelope, roots: BuildRoots) -> WrittenAsset:
    path = _canonical_asset_path(envelope, roots)
    _write_json(path, envelope.model_dump())
    return WrittenAsset(
        asset_id=envelope.asset_id,
        family=envelope.asset_family.value,
        subfamily=envelope.asset_subfamily,
        path=path,
        payload=envelope.model_dump(),
        visibility=envelope.targets.visibility.value,
        surface_targets=envelope.targets.surface_targets,
        runtime_roles=envelope.targets.runtime_roles,
        label=envelope.display.label,
        summary=envelope.display.summary,
    )


def _write_corpus_record(record: CorpusRecord, roots: BuildRoots) -> WrittenAsset:
    path = _corpus_record_path(record, roots)
    _write_json(path, record.model_dump())
    return WrittenAsset(
        asset_id=record.asset_id,
        family="corpus",
        subfamily=record.record_type,
        path=path,
        payload=record.model_dump(),
        visibility=record.targets.visibility.value,
        surface_targets=record.targets.surface_targets,
        runtime_roles=record.targets.runtime_roles,
        label=record.asset_id,
        summary=record.record_type,
    )


def _copy_governance_files(roots: BuildRoots) -> None:
    _copy_file(INGESTION_MANIFEST, roots.governance_root / INGESTION_MANIFEST.name)
    policy = {
        "content_model": "five_trunk",
        "phase_one_rules": {
            "no_visible_pack_browser": True,
            "no_raw_upload_runtime_consumption": True,
            "no_raw_corpus_ui": True,
            "no_heavy_editorial_pack_panels": True,
        },
        "overlay_policy": {
            "base_bundle": BASE_PRODUCT_ZIP.name,
            "overlay_bundle": OVERLAY_PRODUCT_ZIP.name,
            "mode": "exact_relative_path_replace",
            "unknown_target": "error",
            "id_mismatch": "error",
        },
        "visibility_classes": [visibility.value for visibility in AssetVisibility],
        "taxonomy": [family.value for family in AssetFamily],
    }
    _write_json(roots.governance_root / "content_policy.json", policy)


def _write_content_root_readme(roots: BuildRoots) -> None:
    runtime_rel = roots.runtime_root.relative_to(roots.content_root)
    _write_text(
        roots.content_root / "README.md",
        "# Content Tree\n\n"
        "This directory is the governed content root for NovelWriter.\n\n"
        "Rebuild it with `novelwriter build-content`.\n"
        f"Runtime consumers should read `{runtime_rel}`, not raw uploads in "
        "`Source Material/Working/raw`.\n",
    )


def _copy_provenance_files(roots: BuildRoots) -> None:
    raw_uploads = roots.provenance_root / "raw_uploads"
    raw_uploads.mkdir(parents=True, exist_ok=True)
    for path in sorted(RAW_SOURCE_ROOT.iterdir()):
        if path.is_file():
            _copy_file(path, raw_uploads / path.name)
    _extract_zip(PREPROCESSING_ZIP, roots.provenance_root / "preprocessing_bundle")
    _extract_zip(EDITORIAL_ZIP, roots.provenance_root / "editorial_bundle")
    _extract_zip(LITBANK_ZIP, roots.provenance_root / "litbank_bundle")
    _extract_zip(BASE_PRODUCT_ZIP, roots.provenance_root / "product_assets_base")
    _extract_zip(OVERLAY_PRODUCT_ZIP, roots.provenance_root / "product_assets_overlay")


def _validate_source_refs(envelopes: list[AssetEnvelope]) -> None:
    source_map_assets = [asset for asset in envelopes if asset.asset_id == SOURCE_MAP_ID]
    source_ids: set[str] = set()
    if source_map_assets:
        sources = (
            source_map_assets[0].payload.get("sources", [])
            if isinstance(source_map_assets[0].payload, dict)
            else []
        )
        source_ids = {
            str(source.get("id"))
            for source in sources
            if isinstance(source, dict) and source.get("id")
        }
    for envelope in envelopes:
        if envelope.asset_family == AssetFamily.editorial_packs:
            continue
        for source_ref in envelope.provenance.source_refs:
            if source_ids and source_ref not in source_ids:
                raise ContentPipelineError(
                    f"Broken required source reference {source_ref!r} in asset {envelope.asset_id!r}."
                )


def _validate_unique_ids(envelopes: list[AssetEnvelope]) -> None:
    seen: dict[str, tuple[str, str]] = {}
    for envelope in envelopes:
        current = (envelope.asset_family.value, envelope.asset_subfamily)
        if envelope.asset_id in seen and seen[envelope.asset_id] != current:
            raise ContentPipelineError(
                f"Cross-family asset id collision for {envelope.asset_id!r}: {seen[envelope.asset_id]} vs {current}."
            )
        seen[envelope.asset_id] = current


def _bundle_item(
    asset: WrittenAsset, *, kind: str, data: dict[str, Any], roots: BuildRoots
) -> RuntimeBundleItem:
    return RuntimeBundleItem(
        asset_id=asset.asset_id,
        family=asset.family,
        subfamily=asset.subfamily,
        kind=kind,
        label=asset.label,
        summary=_compact_summary(asset.summary),
        visibility=asset.visibility,
        runtime_roles=asset.runtime_roles,
        source_asset_path=str(asset.path.relative_to(roots.repo_root)),
        data=data,
    )


def _build_runtime_bundles(
    written_assets: list[WrittenAsset], roots: BuildRoots
) -> list[RuntimeBundle]:
    canonical_assets = [asset for asset in written_assets if asset.family != "corpus"]
    by_id = {asset.asset_id: asset for asset in canonical_assets}
    bundles: list[RuntimeBundle] = []

    blueprint_items: list[RuntimeBundleItem] = []
    for asset in canonical_assets:
        payload = asset.payload.get("payload", {})
        if asset.family == "templates" and asset.subfamily == "blueprint_sections":
            blueprint_items.append(
                _bundle_item(
                    asset,
                    kind="section_scaffold",
                    data={
                        "purpose": payload.get("purpose"),
                        "field_group_labels": [
                            group.get("label") for group in payload.get("field_groups", [])[:4]
                        ],
                    },
                    roots=roots,
                )
            )
        if asset.family == "structure_models":
            blueprint_items.append(
                _bundle_item(
                    asset,
                    kind="structure_model_summary",
                    data={
                        "stage_labels": [
                            stage.get("label") for stage in payload.get("stages", [])[:5]
                        ],
                        "blueprint_targets": payload.get("blueprint_targets", []),
                    },
                    roots=roots,
                )
            )
    bundles.append(
        RuntimeBundle(
            bundle_id="blueprint_bundle",
            surface="blueprint",
            schema_version=RUNTIME_SCHEMA_VERSION,
            description="Blueprint scaffolds, structure-model summaries, and light support only.",
            compactness_model={
                "max_summary_words": 35,
                "no_raw_editorial_pack_bodies": True,
                "no_corpus_payloads": True,
            },
            items=sorted(blueprint_items, key=lambda item: (item.kind, item.label)),
        )
    )

    guided_items: list[RuntimeBundleItem] = []
    for asset in canonical_assets:
        payload = asset.payload.get("payload", {})
        if asset.family == "structure_models":
            guided_items.append(
                _bundle_item(
                    asset,
                    kind="light_model_choice",
                    data={
                        "stage_labels": [
                            stage.get("label") for stage in payload.get("stages", [])[:3]
                        ],
                    },
                    roots=roots,
                )
            )
        if asset.family == "templates" and asset.subfamily == "blueprint_sections":
            guided_items.append(
                _bundle_item(
                    asset,
                    kind="compact_scaffold_summary",
                    data={
                        "field_count": sum(
                            len(group.get("fields", []))
                            for group in payload.get("field_groups", [])
                        ),
                    },
                    roots=roots,
                )
            )
    bundles.append(
        RuntimeBundle(
            bundle_id="guided_workflow_bundle",
            surface="guided_workflow",
            schema_version=RUNTIME_SCHEMA_VERSION,
            description="Very light choices and compact summaries for Workflow.",
            compactness_model={
                "max_summary_words": 25,
                "low_clutter": True,
                "no_deep_reference_libraries": True,
            },
            items=sorted(guided_items, key=lambda item: (item.kind, item.label)),
        )
    )

    planning_items: list[RuntimeBundleItem] = []
    for asset in canonical_assets:
        payload = asset.payload.get("payload", {})
        if asset.family == "templates" and asset.subfamily == "planning_templates":
            planning_items.append(
                _bundle_item(
                    asset,
                    kind="planning_template",
                    data={
                        "field_group_labels": [
                            group.get("label") for group in payload.get("field_groups", [])[:5]
                        ],
                        "read_only_surfaces": payload.get("read_only_surfaces", []),
                    },
                    roots=roots,
                )
            )
        if asset.asset_id in {"scene_health", "emotion_rendering", "show_dont_tell"}:
            heuristics = payload.get("heuristics", [])[:3]
            planning_items.append(
                _bundle_item(
                    asset,
                    kind="applied_heuristic_summary",
                    data={
                        "signals": [item.get("description") for item in heuristics],
                    },
                    roots=roots,
                )
            )
    bundles.append(
        RuntimeBundle(
            bundle_id="planning_studio_bundle",
            surface="planning_studio",
            schema_version=RUNTIME_SCHEMA_VERSION,
            description="Planning templates and compact applied heuristics.",
            compactness_model={
                "primary_visible_home_for_templates": True,
                "no_pack_browser": True,
                "max_summary_words": 35,
            },
            items=sorted(planning_items, key=lambda item: (item.kind, item.label)),
        )
    )

    writing_items: list[RuntimeBundleItem] = []
    for asset_id in ("scene_health", "show_dont_tell", "style_revision", "emotion_rendering"):
        asset = by_id.get(asset_id)
        if not asset:
            continue
        payload = asset.payload.get("payload", {})
        heuristics = payload.get("heuristics", [])[:2]
        writing_items.append(
            _bundle_item(
                asset,
                kind="compact_reference",
                data={
                    "reminders": [item.get("feedback_template") for item in heuristics],
                },
                roots=roots,
            )
        )
    bundles.append(
        RuntimeBundle(
            bundle_id="writing_studio_bundle",
            surface="writing_studio",
            schema_version=RUNTIME_SCHEMA_VERSION,
            description="Compact prose-first read-only support only.",
            compactness_model={
                "prose_first": True,
                "no_large_template_library": True,
                "no_heavy_editorial_panels": True,
            },
            items=sorted(writing_items, key=lambda item: item.label),
        )
    )

    reference_items: list[RuntimeBundleItem] = []
    for asset in canonical_assets:
        payload = asset.payload.get("payload", {})
        if asset.family == "editorial_packs":
            reference_items.append(
                _bundle_item(
                    asset,
                    kind="pack_metadata",
                    data={
                        "pack_status": payload.get("pack_status"),
                        "entry_count": payload.get("entry_count"),
                        "review_state": asset.payload.get("governance", {}).get("review_state"),
                    },
                    roots=roots,
                )
            )
        elif asset.family in {"resources", "structure_models"}:
            reference_items.append(
                _bundle_item(
                    asset,
                    kind="deep_reference_summary",
                    data={
                        "surface_targets": asset.surface_targets,
                    },
                    roots=roots,
                )
            )
    bundles.append(
        RuntimeBundle(
            bundle_id="reference_panels_bundle",
            surface="reference_panels",
            schema_version=RUNTIME_SCHEMA_VERSION,
            description="Deeper read-only summaries and metadata only.",
            compactness_model={
                "deep_inspection_only": True,
                "not_primary_browsing_home": True,
                "no_raw_pack_dump": True,
            },
            items=sorted(reference_items, key=lambda item: (item.kind, item.label)),
        )
    )
    return bundles


def _validate_runtime_bundles(bundles: list[RuntimeBundle]) -> None:
    forbidden_families = {"source_index", "corpus"}
    for bundle in bundles:
        for item in bundle.items:
            if item.family in forbidden_families:
                raise ContentPipelineError(
                    f"Runtime bundle {bundle.bundle_id} leaks forbidden family {item.family} via {item.asset_id}."
                )
            if "payload" in item.data:
                raise ContentPipelineError(
                    f"Runtime bundle {bundle.bundle_id} includes raw payload field for {item.asset_id}."
                )
            if bundle.surface != "reference_panels" and item.family == "editorial_packs":
                raise ContentPipelineError(
                    f"Runtime bundle {bundle.bundle_id} must not expose editorial packs directly."
                )


def _write_runtime_bundles(bundles: list[RuntimeBundle], roots: BuildRoots) -> None:
    for bundle in bundles:
        path = roots.runtime_root / "surface_bundles" / bundle.surface / "bundle.json"
        _write_json(path, bundle.model_dump())


def _build_search_index(bundles: list[RuntimeBundle]) -> list[SearchIndexEntry]:
    entries: list[SearchIndexEntry] = []
    for bundle in bundles:
        for item in bundle.items:
            entries.append(
                SearchIndexEntry(
                    asset_id=item.asset_id,
                    label=item.label,
                    summary=item.summary,
                    family=item.family,
                    subfamily=item.subfamily,
                    surfaces=[bundle.surface],
                    visibility=item.visibility,
                    keywords=[item.kind, *item.runtime_roles],
                )
            )
    return entries


def validate_content_tree(content_root: Path | None = None) -> dict[str, Any]:
    root = content_root or CONTENT_ROOT
    canonical_files = sorted((root / "20_canonical_assets").glob("**/*.json"))
    corpus_files = sorted((root / "30_corpus" / "normalized").glob("**/*.json"))
    runtime_bundle_files = sorted((root / "40_runtime" / "surface_bundles").glob("**/bundle.json"))
    if not canonical_files:
        raise ContentPipelineError("Canonical asset tree is empty.")
    if not runtime_bundle_files:
        raise ContentPipelineError("Runtime bundle tree is empty.")

    envelopes = [AssetEnvelope.model_validate(_read_json(path)) for path in canonical_files]
    corpus_records = [CorpusRecord.model_validate(_read_json(path)) for path in corpus_files]
    bundles = [RuntimeBundle.model_validate(_read_json(path)) for path in runtime_bundle_files]

    _validate_unique_ids(envelopes)
    _validate_source_refs(envelopes)
    _validate_runtime_bundles(bundles)

    for envelope in envelopes:
        if (
            envelope.targets.visibility == AssetVisibility.provenance_only
            and envelope.governance.ship_to_frontend
        ):
            raise ContentPipelineError(
                f"Provenance-only asset {envelope.asset_id!r} is incorrectly marked for frontend shipping."
            )
    summary = {
        "canonical_asset_count": len(envelopes),
        "corpus_record_count": len(corpus_records),
        "runtime_bundle_count": len(bundles),
    }
    if root.resolve() == CONTENT_ROOT.resolve():
        library_report = validate_repo_library_content(REPO_ROOT)
        summary["repo_library_family_count"] = len(library_report.get("families", []))
        promoted_summary = validate_promoted_library_outputs(REPO_ROOT)
        summary["repo_library_promoted_family_count"] = promoted_summary["promoted_family_count"]
    return summary


def build_content_tree(content_root: Path | None = None) -> dict[str, Any]:
    root = content_root or CONTENT_ROOT
    # repo_root defaults to content_root.parent, which equals REPO_ROOT for the
    # default CONTENT_ROOT (= REPO_ROOT / "content") and equals the parent of
    # any custom temp root for isolated test builds.
    roots = BuildRoots.from_content_root(root)
    _ensure_clean_content_root(root)
    _write_content_root_readme(roots)
    _copy_governance_files(roots)
    _copy_provenance_files(roots)

    product_assets = _build_product_assets()
    fiction_editorial_assets, editorial_bundle_meta = _build_fiction_editorial_assets()
    canonical_envelopes = [*product_assets, *fiction_editorial_assets]

    _validate_unique_ids(canonical_envelopes)
    _validate_source_refs(canonical_envelopes)

    written_assets = [_write_asset_envelope(envelope, roots) for envelope in canonical_envelopes]

    litbank_records = _build_litbank_corpus_records()
    written_corpus = [_write_corpus_record(record, roots) for record in litbank_records]

    manifests_root = roots.corpus_root / "manifests"
    manifests_root.mkdir(parents=True, exist_ok=True)
    _copy_file(
        RAW_SOURCE_ROOT / "litbank_entities_manifest_100works.json",
        manifests_root / "litbank_entities_manifest_100works.json",
    )
    _copy_file(
        RAW_SOURCE_ROOT / "litbank_entities_manifest_notes.md",
        manifests_root / "litbank_entities_manifest_notes.md",
    )
    with zipfile.ZipFile(LITBANK_ZIP) as archive:
        csv_member = "litbank_entities_manifest_100works.csv"
        (manifests_root / csv_member).write_text(
            archive.read(csv_member).decode("utf-8"), encoding="utf-8"
        )

    work_index = {
        "schema_version": "content.litbank-work-index.v1",
        "manifest_row_ids": [
            record.asset_id for record in litbank_records if record.record_type == "manifest_row"
        ],
        "pilot_sample_ids": [
            record.asset_id for record in litbank_records if record.record_type != "manifest_row"
        ],
    }
    _write_json(roots.corpus_root / "work_indexes" / "litbank_work_index.json", work_index)
    _write_json(
        roots.corpus_root / "derived_signals" / "litbank_signal_registry.json",
        {
            "schema_version": "content.litbank-derived-signals.v1",
            "status": "deferred_phase_one",
            "signals": [],
            "note": "LitBank is staged as corpus manifest rows and pilot entity samples only in phase one. Normalized entity output is deferred.",
        },
    )
    _write_json(
        roots.corpus_root / "audit" / "litbank_ingest_report.json",
        {
            "schema_version": "content.litbank-audit.v1",
            "manifest_row_count": len(
                [record for record in litbank_records if record.record_type == "manifest_row"]
            ),
            "pilot_sample_count": len(
                [record for record in litbank_records if record.record_type != "manifest_row"]
            ),
            "phase_one_visibility": "hidden_runtime_support",
            "note": "These are manifest rows and pilot samples, not normalized entity output.",
        },
    )

    registry_entries = [
        RegistryEntry(
            asset_id=asset.asset_id,
            family=asset.family,
            subfamily=asset.subfamily,
            visibility=asset.visibility,
            label=asset.label,
            summary=asset.summary,
            path=str(asset.path.relative_to(roots.repo_root)),
            surface_targets=asset.surface_targets,
            runtime_roles=asset.runtime_roles,
        )
        for asset in [*written_assets, *written_corpus]
    ]
    _write_json(
        roots.runtime_root / "registries" / "asset_registry.json",
        {
            "schema_version": "content.asset-registry.v1",
            "entries": [entry.model_dump() for entry in registry_entries],
        },
    )

    bundle_registry = {
        "schema_version": "content.runtime-bundle-registry.v1",
        "bundles": [
            {
                "surface": surface,
                "path": str(
                    (roots.runtime_root / "surface_bundles" / surface / "bundle.json").relative_to(
                        roots.repo_root
                    )
                ),
            }
            for surface in (
                "blueprint",
                "guided_workflow",
                "planning_studio",
                "writing_studio",
                "reference_panels",
            )
        ],
    }
    _write_json(roots.runtime_root / "registries" / "runtime_bundle_registry.json", bundle_registry)

    bundles = _build_runtime_bundles(written_assets, roots)
    _validate_runtime_bundles(bundles)
    _write_runtime_bundles(bundles, roots)

    search_index = _build_search_index(bundles)
    _write_json(
        roots.runtime_root / "search_indexes" / "surface_search_index.json",
        {
            "schema_version": "content.surface-search-index.v1",
            "entries": [entry.model_dump() for entry in search_index],
        },
    )

    _write_json(
        roots.governance_root / "overlay_report.json",
        {
            "schema_version": "content.overlay-report.v1",
            "base_bundle": BASE_PRODUCT_ZIP.name,
            "overlay_bundle": OVERLAY_PRODUCT_ZIP.name,
            "overlaid_paths": sorted(
                _load_zip_json_map(OVERLAY_PRODUCT_ZIP, "product_assets/").keys()
            ),
            "mode": "exact_relative_path_replace",
        },
    )
    _write_json(
        roots.governance_root / "editorial_bundle_report.json",
        {
            "schema_version": "content.editorial-bundle-report.v1",
            "bundle_id": editorial_bundle_meta["manifest"].get("bundle_id"),
            "pack_statuses": editorial_bundle_meta["manifest"].get("pack_statuses", {}),
            "source_count": len(editorial_bundle_meta["sources"]),
        },
    )

    if root.resolve() == CONTENT_ROOT.resolve():
        library_report = build_repo_library_content(
            REPO_ROOT, governance_root=roots.governance_root
        )
    else:
        library_report = None

    summary = validate_content_tree(root)
    summary.update(
        {
            "canonical_asset_count": len(written_assets),
            "corpus_record_count": len(written_corpus),
            "runtime_bundle_count": len(bundles),
        }
    )
    if library_report is not None:
        summary["repo_library_family_count"] = len(library_report.get("families", []))
        summary["repo_library_promoted_family_count"] = len(library_report.get("families", []))
    _write_json(roots.governance_root / "build_summary.json", summary)
    return summary
