from __future__ import annotations

import json
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from .diction_validator import validate_diction_pack
from .models import (
    DictionDomainRecord,
    FamilyValidationReport,
    LibraryRecord,
    PhrasePatternRecord,
    PromotionManifest,
    RepairPrecedentRecord,
    RichnessScore,
    RuntimeOptionEntry,
    RuntimeOptionFamilyRegistry,
    RuntimeOptionRecord,
    SceneLexiconRecord,
    VoiceArchetypeRecord,
)
from .phrase_pattern_validator import validate_phrase_pattern_pack
from .repair_precedent_validator import validate_repair_precedents
from .scene_lexicon_validator import validate_scene_lexicon_pack
from .voice_pack_validator import validate_voice_pack

REPO_ROOT = Path(__file__).resolve().parents[3]
CONTENT_ROOT = REPO_ROOT / "content"

DESIGN_SOURCE_REFS = [
    "workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md",
    "workstreams/content_system_expansion/02_RICHNESS_BENCHMARK.md",
    "workstreams/content_system_expansion/03_COVERAGE_MATRICES.md",
    "workstreams/content_system_expansion/04_BUILD_ORDER_AND_ACCEPTANCE_CRITERIA.md",
    "docs/content_pipeline.md",
]

TARGET_FAMILIES = (
    "scene_lexicon_pack",
    "diction_pack",
    "voice_pack",
    "phrase_pattern_pack",
    "repair_precedents",
)

FAMILY_MINIMUMS = {
    "scene_lexicon_pack": 100,
    "diction_pack": 12,
    "voice_pack": 24,
    "phrase_pattern_pack": 80,
    "repair_precedents": 50,
}

PREFERRED_DEFAULT_RECORD_IDS = {
    "scene_lexicon_pack": "SLX-INDH-URGENT-INSTRUCTION-V1",
    "diction_pack": "DP-MILITARY-COMMAND-BRIEF-V1",
    "voice_pack": "VP-CMD-SIEGE-CAPTAIN-V1",
    "phrase_pattern_pack": "PPP-INSTRUCT-CLOCK-PRESSURE-V1",
    "repair_precedents": "PREC-CONT-HIGH-PUBLIC-V1",
}

EDITORIAL_ROOT = REPO_ROOT / "libraries" / "editorial_packs"
REPAIR_ROOT = REPO_ROOT / "libraries" / "repair_precedents"
PROMOTED_EDITORIAL_ROOT = EDITORIAL_ROOT / "promoted_runtime"
PROMOTED_REPAIR_ROOT = REPAIR_ROOT / "promoted_runtime"
PROMOTION_MANIFEST_PATH = EDITORIAL_ROOT / "promotion_manifest.json"
RUNTIME_OPTION_CATALOG_PATH = PROMOTED_EDITORIAL_ROOT / "runtime_option_catalog.json"
RUNTIME_REPAIR_CATALOG_PATH = PROMOTED_REPAIR_ROOT / "runtime_option_catalog.json"


class LibraryContentError(RuntimeError):
    """Unrecoverable exception for repo-authored substantive library validation,
    promotion, and promoted-runtime coherence failures.

    Raised when the library content pipeline encounters integrity failures such as:
    - Empty families or failed richness validation during repo library build
    - Missing promotion manifest family reports or non-passed/non-promoted families
    - Stale default record IDs, validation metrics, output paths, or promoted file sets
    - Missing or incoherent promoted output files relative to source records
    - Stale/incomplete promoted asset IDs or overly generic runtime records
    """
    pass


@dataclass(frozen=True)
class LoadedRecord:
    family: str
    source_path: Path
    record: LibraryRecord


FamilyModel = (
    SceneLexiconRecord
    | DictionDomainRecord
    | VoiceArchetypeRecord
    | PhrasePatternRecord
    | RepairPrecedentRecord
)

FAMILY_MODELS: dict[str, type[FamilyModel]] = {
    "scene_lexicon_pack": SceneLexiconRecord,
    "diction_pack": DictionDomainRecord,
    "voice_pack": VoiceArchetypeRecord,
    "phrase_pattern_pack": PhrasePatternRecord,
    "repair_precedents": RepairPrecedentRecord,
}


def _family_source_root(repo_root: Path, family: str) -> Path:
    if family == "repair_precedents":
        return repo_root / "libraries" / "repair_precedents"
    return repo_root / "libraries" / "editorial_packs" / family


def _promoted_root(repo_root: Path, family: str) -> Path:
    if family == "repair_precedents":
        return repo_root / "libraries" / "repair_precedents" / "promoted_runtime" / family
    return repo_root / "libraries" / "editorial_packs" / "promoted_runtime" / family


def _promotion_manifest_path(repo_root: Path) -> Path:
    return repo_root / "libraries" / "editorial_packs" / "promotion_manifest.json"


def _runtime_catalog_path(repo_root: Path, family: str) -> Path:
    if family == "repair_precedents":
        return (
            repo_root
            / "libraries"
            / "repair_precedents"
            / "promoted_runtime"
            / "runtime_option_catalog.json"
        )
    return (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "promoted_runtime"
        / "runtime_option_catalog.json"
    )


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _iter_source_files(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.glob("**/*.json")
        if "promoted_runtime" not in path.parts and path.name != "promotion_manifest.json"
    )


def _load_family_records(repo_root: Path, family: str) -> list[LoadedRecord]:
    root = _family_source_root(repo_root, family)
    model = FAMILY_MODELS[family]
    records: list[LoadedRecord] = []
    for path in _iter_source_files(root):
        payload = _read_json(path)
        record = model.model_validate(payload)
        records.append(LoadedRecord(family=family, source_path=path, record=record))
    return records


def _load_all_family_records(repo_root: Path) -> dict[str, list[LoadedRecord]]:
    return {family: _load_family_records(repo_root, family) for family in TARGET_FAMILIES}


def _build_record_index(
    family_records: dict[str, list[LoadedRecord]],
) -> tuple[dict[str, LoadedRecord], dict[str, list[str]]]:
    index: dict[str, LoadedRecord] = {}
    failures_by_family: dict[str, list[str]] = defaultdict(list)
    for family, records in family_records.items():
        for loaded in records:
            existing = index.get(loaded.record.record_id)
            if existing is not None:
                message = (
                    f"Duplicate record_id {loaded.record.record_id} appears in both "
                    f"{existing.family} and {family}."
                )
                failures_by_family[existing.family].append(message)
                failures_by_family[family].append(message)
                continue
            index[loaded.record.record_id] = loaded
    return index, failures_by_family


def _validate_graph_integrity(
    family_records: dict[str, list[LoadedRecord]],
) -> dict[str, list[str]]:
    record_index, failures_by_family = _build_record_index(family_records)
    for family, records in family_records.items():
        for loaded in records:
            for link in loaded.record.linked_constructs:
                target = record_index.get(link.record_id)
                if target is None:
                    failures_by_family[family].append(
                        f"{loaded.record.record_id} links to missing "
                        f"{link.family}:{link.record_id}."
                    )
                    continue
                if target.family != link.family:
                    failures_by_family[family].append(
                        f"{loaded.record.record_id} links to {link.record_id} as {link.family}, "
                        f"but the real family is {target.family}."
                    )
    return failures_by_family


def _score_count(record_count: int, required_minimum: int) -> tuple[int, list[str]]:
    if record_count < required_minimum:
        return 0, [f"record count {record_count} is below required minimum {required_minimum}."]
    return 5, []


def _score_thickness(records: list[LoadedRecord]) -> tuple[int, list[str]]:
    failures: list[str] = []
    for loaded in records:
        record = loaded.record
        if len(record.linked_constructs) < 2:
            failures.append(f"{record.record_id} lacks required linked constructs.")
        if len(record.downstream_uses) < 2:
            failures.append(f"{record.record_id} lacks downstream uses.")

    if records and records[0].family == "phrase_pattern_pack":
        phrase_records = [
            loaded.record for loaded in records if isinstance(loaded.record, PhrasePatternRecord)
        ]
        phrase_report = validate_phrase_pattern_pack(phrase_records)
        failures.extend(phrase_report.failure_reasons)
    if records and records[0].family == "diction_pack":
        diction_records = [
            loaded.record for loaded in records if isinstance(loaded.record, DictionDomainRecord)
        ]
        diction_report = validate_diction_pack(diction_records)
        failures.extend(diction_report.failure_reasons)
    if records and records[0].family == "repair_precedents":
        repair_records = [
            loaded.record for loaded in records if isinstance(loaded.record, RepairPrecedentRecord)
        ]
        repair_report = validate_repair_precedents(repair_records)
        failures.extend(repair_report.failure_reasons)
    if records and records[0].family == "voice_pack":
        voice_records = [
            loaded.record for loaded in records if isinstance(loaded.record, VoiceArchetypeRecord)
        ]
        voice_report = validate_voice_pack(voice_records)
        failures.extend(voice_report.failure_reasons)
    if records and records[0].family == "scene_lexicon_pack":
        scene_records = [
            loaded.record for loaded in records if isinstance(loaded.record, SceneLexiconRecord)
        ]
        scene_report = validate_scene_lexicon_pack(scene_records)
        failures.extend(scene_report.failure_reasons)

    return (5, []) if not failures else (0, failures)


def _score_machine_usability(records: list[LoadedRecord]) -> tuple[int, list[str]]:
    failures = []
    seen_ids: set[str] = set()
    for loaded in records:
        record = loaded.record
        if record.record_id in seen_ids:
            failures.append(f"Duplicate record_id {record.record_id}.")
        seen_ids.add(record.record_id)
    return (5, []) if not failures else (0, failures)


def _score_downstream_impact(records: list[LoadedRecord]) -> tuple[int, list[str]]:
    failures = []
    for loaded in records:
        use_cases = {use.use_case for use in loaded.record.downstream_uses}
        if len(use_cases) < 2:
            failures.append(f"{loaded.record.record_id} does not vary downstream use cases.")
    return (5, []) if not failures else (0, failures)


def _scene_variety(records: list[LoadedRecord]) -> tuple[int, dict[str, int], list[str]]:
    counts = Counter(loaded.record.scene_family for loaded in records)
    failures = []
    if len(counts) < 10:
        failures.append("scene_lexicon_pack must cover 10 scene families.")
    total = len(records) or 1
    dominant_limit = total * 0.2
    for family, count in counts.items():
        if count > dominant_limit:
            failures.append(f"scene family {family} exceeds 20% dominance with {count} records.")
    return (5, dict(counts), []) if not failures else (0, dict(counts), failures)


def _diction_variety(records: list[LoadedRecord]) -> tuple[int, dict[str, int], list[str]]:
    counts = Counter(f"{loaded.record.domain}:{loaded.record.subdomain}" for loaded in records)
    failures = []
    if len(counts) < 12:
        failures.append("diction_pack must cover 12 domain/subdomain buckets.")
    missing = [
        loaded.record.record_id
        for loaded in records
        if len(loaded.record.core_terms) < 5 or len(loaded.record.dialogue_usage_pattern) < 3
    ]
    if missing:
        failures.append(f"diction records missing depth requirements: {', '.join(missing[:5])}.")
    return (5, dict(counts), []) if not failures else (0, dict(counts), failures)


def _voice_variety(records: list[LoadedRecord]) -> tuple[int, dict[str, int], list[str]]:
    counts = Counter(loaded.record.archetype_label.split(" — ", 1)[0] for loaded in records)
    failures = []
    if len(counts) < 12:
        failures.append("voice_pack must cover 12 archetype families.")
    if any(count < 2 for count in counts.values()):
        failures.append("Each voice archetype family must have at least two variants.")
    return (5, dict(counts), []) if not failures else (0, dict(counts), failures)


def _pattern_variety(records: list[LoadedRecord]) -> tuple[int, dict[str, int], list[str]]:
    counts = Counter(loaded.record.pattern_family for loaded in records)
    failures = []
    total = len(records) or 1
    if len(counts) < 10:
        failures.append("phrase_pattern_pack must cover 10 pattern families.")
    dominant_limit = total * 0.2
    for family, count in counts.items():
        if count > dominant_limit:
            failures.append(f"pattern family {family} exceeds 20% dominance with {count} records.")
    return (5, dict(counts), []) if not failures else (0, dict(counts), failures)


def _repair_variety(records: list[LoadedRecord]) -> tuple[int, dict[str, int], list[str]]:
    counts = Counter(loaded.record.defect_category for loaded in records)
    failures = []
    severities_by_category: dict[str, set[str]] = {}
    for loaded in records:
        severities_by_category.setdefault(loaded.record.defect_category, set()).add(
            loaded.record.severity.value
        )
    if len(counts) < 10:
        failures.append("repair_precedents must cover 10 defect categories.")
    for category, severities in severities_by_category.items():
        if len(severities) < 4:
            failures.append(f"repair category {category} lacks severity breadth.")
    return (5, dict(counts), []) if not failures else (0, dict(counts), failures)


VARIETY_SCORERS: dict[
    str, Callable[[list[LoadedRecord]], tuple[int, dict[str, int], list[str]]]
] = {
    "scene_lexicon_pack": _scene_variety,
    "diction_pack": _diction_variety,
    "voice_pack": _voice_variety,
    "phrase_pattern_pack": _pattern_variety,
    "repair_precedents": _repair_variety,
}


def _default_record_id(records: list[LoadedRecord]) -> str:
    if not records:
        raise LibraryContentError("Cannot determine a default record for an empty family.")
    family = records[0].family
    preferred = PREFERRED_DEFAULT_RECORD_IDS.get(family)
    available = {record.record.record_id for record in records}
    if preferred in available:
        return preferred
    return sorted(available)[0]


def _runtime_label(loaded: LoadedRecord) -> str:
    record = loaded.record
    if isinstance(record, SceneLexiconRecord):
        scene_family = record.scene_family.replace("_", " ").title()
        subtype = record.subtype.replace("_", " ")
        return f"{scene_family} — {subtype}"
    if isinstance(record, DictionDomainRecord):
        return f"{record.domain.title()} — {record.subdomain.replace('_', ' ')}"
    if isinstance(record, VoiceArchetypeRecord):
        return record.archetype_label
    if isinstance(record, PhrasePatternRecord):
        return f"{record.pattern_family.replace('_', ' ').title()} — {record.scene_use_case}"
    if isinstance(record, RepairPrecedentRecord):
        defect_category = record.defect_category.replace("_", " ").title()
        severity = record.severity.value.title()
        return f"{defect_category} — {severity}"
    raise TypeError(f"Unsupported record type: {type(record)!r}")


def _runtime_summary(loaded: LoadedRecord) -> str:
    record = loaded.record
    if isinstance(record, SceneLexiconRecord):
        return record.definition
    if isinstance(record, DictionDomainRecord):
        return record.reader_facing_goal
    if isinstance(record, VoiceArchetypeRecord):
        return record.stress_shift
    if isinstance(record, PhrasePatternRecord):
        return record.abstract_shape
    if isinstance(record, RepairPrecedentRecord):
        return record.repair_implication.downstream_use
    raise TypeError(f"Unsupported record type: {type(record)!r}")


def _runtime_selection_cues(loaded: LoadedRecord) -> list[str]:
    record = loaded.record
    if isinstance(record, SceneLexiconRecord):
        return [
            *record.sensory_channels[:2],
            *record.action_affordances[:1],
            *record.interaction_affordances[:1],
        ]
    if isinstance(record, DictionDomainRecord):
        return [
            *record.core_terms[:2],
            *record.false_note_signals[:1],
            record.density_guidance.value,
        ]
    if isinstance(record, VoiceArchetypeRecord):
        return [
            *record.dialogue_markers[:2],
            *record.interiority_markers[:1],
            record.directness_profile,
        ]
    if isinstance(record, PhrasePatternRecord):
        return [record.relational_dynamic, record.pressure_vector, *record.allowed_variations[:1]]
    if isinstance(record, RepairPrecedentRecord):
        return [record.repair_strategy, *record.validation_checks[:2]]
    raise TypeError(f"Unsupported record type: {type(record)!r}")


def _coverage_bucket(loaded: LoadedRecord) -> str:
    record = loaded.record
    if isinstance(record, SceneLexiconRecord):
        return record.scene_family
    if isinstance(record, DictionDomainRecord):
        return record.domain
    if isinstance(record, VoiceArchetypeRecord):
        return record.archetype_label.split(" — ", 1)[0].lower().replace(" ", "_")
    if isinstance(record, PhrasePatternRecord):
        return record.pattern_family
    if isinstance(record, RepairPrecedentRecord):
        return record.defect_category
    raise TypeError(f"Unsupported record type: {type(record)!r}")


def _runtime_record_payload(loaded: LoadedRecord, repo_root: Path) -> RuntimeOptionRecord:
    record = loaded.record
    return RuntimeOptionRecord(
        schema_version="library.runtime-option-record.v1",
        family=loaded.family,
        record_id=record.record_id,
        label=_runtime_label(loaded),
        summary=_runtime_summary(loaded),
        selection_cues=_runtime_selection_cues(loaded),
        coverage_bucket=_coverage_bucket(loaded),
        support_strength=record.support_strength,
        provenance=record.provenance,
        downstream_uses=[use.use_case for use in record.downstream_uses],
        source_record_path=str(loaded.source_path.relative_to(repo_root)),
    )


def _expected_family_runtime_state(
    repo_root: Path,
    family: str,
    records: list[LoadedRecord],
) -> dict[str, Any]:
    default_record_id = _default_record_id(records)
    ordered_records = sorted(
        records,
        key=lambda item: (item.record.record_id != default_record_id, item.record.record_id),
    )
    runtime_files: dict[str, dict[str, Any]] = {}
    option_entries: list[dict[str, Any]] = []
    for loaded in ordered_records:
        runtime_record = _runtime_record_payload(loaded, repo_root)
        runtime_path = _promoted_root(repo_root, family) / f"{loaded.record.record_id}.json"
        runtime_payload = runtime_record.model_dump()
        promoted_relative_path = str(runtime_path.relative_to(repo_root))
        runtime_files[loaded.record.record_id] = {
            "path": promoted_relative_path,
            "payload": runtime_payload,
        }
        option_entries.append(
            RuntimeOptionEntry(
                id=runtime_record.record_id,
                label=runtime_record.label,
                summary=runtime_record.summary,
                provenance={
                    "source": runtime_record.provenance.source,
                    "rights": runtime_record.provenance.rights,
                    "notes": runtime_record.provenance.notes,
                },
                gating_status="validated-promoted",
                source_path=promoted_relative_path,
            ).model_dump()
        )
    return {
        "family": family,
        "default_record_id": default_record_id,
        "runtime_files": runtime_files,
        "catalog_entry": RuntimeOptionFamilyRegistry(
            family=family,
            promoted=True,
            default_record_id=default_record_id,
            records=[RuntimeOptionEntry.model_validate(item) for item in option_entries],
        ).model_dump(),
    }


def _write_family_runtime_outputs(
    repo_root: Path,
    family_state: dict[str, Any],
) -> list[str]:
    promoted_root = _promoted_root(repo_root, str(family_state["family"]))
    if promoted_root.exists():
        for existing in promoted_root.glob("**/*.json"):
            existing.unlink()
    promoted_root.mkdir(parents=True, exist_ok=True)
    output_paths: list[str] = []
    for runtime_file in family_state["runtime_files"].values():
        relative_path = str(runtime_file["path"])
        _write_json(repo_root / relative_path, runtime_file["payload"])
        output_paths.append(relative_path)
    return sorted(output_paths)


def validate_repo_library_content(repo_root: Path | None = None) -> dict[str, Any]:
    repo_root = repo_root or REPO_ROOT
    family_records = _load_all_family_records(repo_root)
    graph_failures = _validate_graph_integrity(family_records)
    family_reports: list[FamilyValidationReport] = []
    for family in TARGET_FAMILIES:
        records = family_records[family]
        required_minimum = FAMILY_MINIMUMS[family]
        count_score, count_failures = _score_count(len(records), required_minimum)
        thickness_score, thickness_failures = _score_thickness(records)
        variety_score, coverage, variety_failures = VARIETY_SCORERS[family](records)
        machine_score, machine_failures = _score_machine_usability(records)
        impact_score, impact_failures = _score_downstream_impact(records)
        failure_reasons = [
            *count_failures,
            *thickness_failures,
            *variety_failures,
            *machine_failures,
            *impact_failures,
            *graph_failures.get(family, []),
        ]
        score = RichnessScore(
            record_count=count_score,
            record_thickness=thickness_score,
            variety=variety_score,
            machine_usability=machine_score,
            downstream_impact=impact_score,
            total=(count_score + thickness_score + variety_score + machine_score + impact_score),
        )
        passed = not failure_reasons and score.total >= 18
        family_reports.append(
            FamilyValidationReport(
                family=family,
                required_minimum=required_minimum,
                record_count=len(records),
                passed=passed,
                promoted=False,
                default_record_id=_default_record_id(records) if records else None,
                coverage=coverage,
                score=score,
                failure_reasons=failure_reasons,
            )
        )
    return {
        "schema_version": "library.validation-report.v1",
        "families": [report.model_dump() for report in family_reports],
    }


def build_repo_library_content(
    repo_root: Path | None = None,
    *,
    governance_root: Path | None = None,
) -> dict[str, Any]:
    repo_root = repo_root or REPO_ROOT
    clear_library_content_caches()
    validation = validate_repo_library_content(repo_root)
    reports_by_family = {
        report["family"]: FamilyValidationReport.model_validate(report)
        for report in validation["families"]
    }
    family_records = _load_all_family_records(repo_root)
    family_states: dict[str, dict[str, Any]] = {}
    report_models: list[FamilyValidationReport] = []
    promoted_family_ids: dict[str, list[str]] = {}
    for family in TARGET_FAMILIES:
        records = family_records[family]
        report = reports_by_family[family]
        if not report.passed:
            raise LibraryContentError(
                f"Family {family} failed richness validation: {'; '.join(report.failure_reasons)}"
            )
        family_states[family] = _expected_family_runtime_state(repo_root, family, records)
        promoted_family_ids[family] = [record.record.record_id for record in records]
    editorial_families = [family for family in TARGET_FAMILIES if family != "repair_precedents"]
    editorial_catalog_payload = {
        "schema_version": "library.runtime-option-catalog.v1",
        "families": {
            family: family_states[family]["catalog_entry"] for family in editorial_families
        },
    }
    repair_catalog_payload = {
        "schema_version": "library.runtime-option-catalog.v1",
        "families": {
            "repair_precedents": family_states["repair_precedents"]["catalog_entry"],
        },
    }
    editorial_catalog_path = str(
        _runtime_catalog_path(repo_root, "scene_lexicon_pack").relative_to(repo_root)
    )
    repair_catalog_path = str(
        _runtime_catalog_path(repo_root, "repair_precedents").relative_to(repo_root)
    )
    for family in TARGET_FAMILIES:
        output_paths = _write_family_runtime_outputs(repo_root, family_states[family])
        output_paths.append(
            repair_catalog_path if family == "repair_precedents" else editorial_catalog_path
        )
        report_models.append(
            reports_by_family[family].model_copy(
                update={"promoted": True, "output_paths": sorted(output_paths)}
            )
        )
    _write_json(repo_root / editorial_catalog_path, editorial_catalog_payload)
    _write_json(repo_root / repair_catalog_path, repair_catalog_payload)
    manifest = PromotionManifest(
        version="v2",
        generated_by="library_content_pipeline.v1",
        families=[
            "voice_pack",
            "diction_pack",
            "scene_lexicon_pack",
            "phrase_pattern_pack",
            "editorial_rule_pack",
            "narrative_graph",
            "repair_precedents",
        ],
        family_reports=report_models,
        runtime_option_ingestion={
            "processed_on": "2026-04-19",
            "source": "repo_authored_substantive_library_records",
            "families": list(TARGET_FAMILIES),
            "promoted_asset_ids": [
                record_id
                for family in TARGET_FAMILIES
                if family != "repair_precedents"
                for record_id in promoted_family_ids[family]
            ],
            "report": "content/00_governance/repo_library_content_report.json",
        },
    )
    _write_json(_promotion_manifest_path(repo_root), manifest.model_dump())
    report_payload = {
        "schema_version": "library.validation-report.v1",
        "families": [report.model_dump() for report in report_models],
    }
    if governance_root is not None:
        _write_json(governance_root / "repo_library_content_report.json", report_payload)
    else:
        _write_json(
            CONTENT_ROOT / "00_governance" / "repo_library_content_report.json",
            report_payload,
        )
    clear_library_content_caches()
    return report_payload


def validate_promoted_library_outputs(repo_root: Path | None = None) -> dict[str, Any]:
    repo_root = repo_root or REPO_ROOT
    current_validation = validate_repo_library_content(repo_root)
    current_reports = {
        item["family"]: FamilyValidationReport.model_validate(item)
        for item in current_validation["families"]
    }
    family_records = _load_all_family_records(repo_root)
    family_states = {
        family: _expected_family_runtime_state(repo_root, family, family_records[family])
        for family in TARGET_FAMILIES
    }
    manifest = load_promotion_manifest(repo_root)
    reports = {
        item["family"]: FamilyValidationReport.model_validate(item)
        for item in manifest.get("family_reports", [])
    }
    missing_reports = [family for family in TARGET_FAMILIES if family not in reports]
    if missing_reports:
        raise LibraryContentError(
            f"Promotion manifest is missing family reports for: {', '.join(missing_reports)}"
        )
    for family in TARGET_FAMILIES:
        report = reports[family]
        current_report = current_reports[family]
        if not report.passed or not report.promoted:
            raise LibraryContentError(
                f"Family {family} is not marked as passed/promoted in the manifest."
            )
        if current_report.failure_reasons:
            raise LibraryContentError(
                f"Family {family} no longer validates cleanly: "
                f"{'; '.join(current_report.failure_reasons)}"
            )
        expected_state = family_states[family]
        if report.default_record_id != expected_state["default_record_id"]:
            raise LibraryContentError(
                f"Manifest default for {family} is stale: {report.default_record_id!r} "
                f"!= {expected_state['default_record_id']!r}."
            )
        if report.record_count != current_report.record_count:
            raise LibraryContentError(
                f"Manifest record count for {family} is stale: "
                f"{report.record_count} != {current_report.record_count}."
            )
        if report.coverage != current_report.coverage or report.score != current_report.score:
            raise LibraryContentError(f"Manifest validation metrics for {family} are stale.")
        expected_output_paths = sorted(
            [
                *(item["path"] for item in expected_state["runtime_files"].values()),
                str(_runtime_catalog_path(repo_root, family).relative_to(repo_root)),
            ]
        )
        if sorted(report.output_paths) != expected_output_paths:
            raise LibraryContentError(
                f"Manifest output paths for {family} do not match current output."
            )
        promoted_root = _promoted_root(repo_root, family)
        actual_files = sorted(
            str(path.relative_to(repo_root)) for path in promoted_root.glob("*.json")
        )
        expected_files = sorted(item["path"] for item in expected_state["runtime_files"].values())
        if actual_files != expected_files:
            raise LibraryContentError(
                f"Promoted file set for {family} is stale: {actual_files!r} != {expected_files!r}."
            )
        for record_id, runtime_file in expected_state["runtime_files"].items():
            actual_path = repo_root / str(runtime_file["path"])
            if not actual_path.exists():
                raise LibraryContentError(
                    f"Promoted output for {family}:{record_id} "
                    f"is missing at {runtime_file['path']}."
                )
            actual_payload = _read_json(actual_path)
            if actual_payload != runtime_file["payload"]:
                raise LibraryContentError(
                    f"Promoted output for {family}:{record_id} is stale or incoherent with source."
                )
        if family == "diction_pack":
            diction_records = [
                loaded.record
                for loaded in family_records[family]
                if isinstance(loaded.record, DictionDomainRecord)
            ]
            runtime_records = [
                RuntimeOptionRecord.model_validate(runtime_file["payload"])
                for runtime_file in expected_state["runtime_files"].values()
            ]
            diction_report = validate_diction_pack(diction_records, runtime_records=runtime_records)
            if diction_report.failure_reasons:
                raise LibraryContentError(
                    "Diction runtime records are too generic or incoherent: "
                    + "; ".join(diction_report.failure_reasons)
                )
        if family == "repair_precedents":
            repair_records = [
                loaded.record
                for loaded in family_records[family]
                if isinstance(loaded.record, RepairPrecedentRecord)
            ]
            runtime_records = [
                RuntimeOptionRecord.model_validate(runtime_file["payload"])
                for runtime_file in expected_state["runtime_files"].values()
            ]
            repair_report = validate_repair_precedents(
                repair_records,
                runtime_records=runtime_records,
            )
            if repair_report.failure_reasons:
                raise LibraryContentError(
                    "Repair precedent runtime records are too generic or incoherent: "
                    + "; ".join(repair_report.failure_reasons)
                )
        if family == "voice_pack":
            voice_records = [
                loaded.record
                for loaded in family_records[family]
                if isinstance(loaded.record, VoiceArchetypeRecord)
            ]
            runtime_records = [
                RuntimeOptionRecord.model_validate(runtime_file["payload"])
                for runtime_file in expected_state["runtime_files"].values()
            ]
            voice_report = validate_voice_pack(
                voice_records,
                runtime_records=runtime_records,
            )
            if voice_report.failure_reasons:
                raise LibraryContentError(
                    "Voice runtime records are too generic or incoherent: "
                    + "; ".join(voice_report.failure_reasons)
                )
        if family == "scene_lexicon_pack":
            scene_records = [
                loaded.record
                for loaded in family_records[family]
                if isinstance(loaded.record, SceneLexiconRecord)
            ]
            runtime_records = [
                RuntimeOptionRecord.model_validate(runtime_file["payload"])
                for runtime_file in expected_state["runtime_files"].values()
            ]
            scene_report = validate_scene_lexicon_pack(
                scene_records,
                runtime_records=runtime_records,
            )
            if scene_report.failure_reasons:
                raise LibraryContentError(
                    "Scene lexicon runtime records are too generic or incoherent: "
                    + "; ".join(scene_report.failure_reasons)
                )
    expected_editorial_catalog = {
        "schema_version": "library.runtime-option-catalog.v1",
        "families": {
            family: family_states[family]["catalog_entry"]
            for family in TARGET_FAMILIES
            if family != "repair_precedents"
        },
    }
    expected_repair_catalog = {
        "schema_version": "library.runtime-option-catalog.v1",
        "families": {
            "repair_precedents": family_states["repair_precedents"]["catalog_entry"],
        },
    }
    editorial_catalog = load_runtime_option_catalog(repo_root)
    repair_catalog = load_repair_runtime_option_catalog(repo_root)
    if editorial_catalog != expected_editorial_catalog:
        raise LibraryContentError("Editorial promoted runtime catalog is stale or inconsistent.")
    if repair_catalog != expected_repair_catalog:
        raise LibraryContentError("Repair promoted runtime catalog is stale or inconsistent.")
    expected_promoted_asset_ids = sorted(
        record.record.record_id
        for family, records in family_records.items()
        if family != "repair_precedents"
        for record in records
    )
    actual_promoted_asset_ids = sorted(
        str(record_id)
        for record_id in manifest.get("runtime_option_ingestion", {}).get("promoted_asset_ids", [])
    )
    if actual_promoted_asset_ids != expected_promoted_asset_ids:
        raise LibraryContentError("Promotion manifest promoted_asset_ids are stale or incomplete.")
    return {
        "promoted_family_count": len(TARGET_FAMILIES),
        "manifest_path": str(_promotion_manifest_path(repo_root).relative_to(repo_root)),
    }


@lru_cache(maxsize=4)
def load_runtime_option_catalog(repo_root: Path | None = None) -> dict[str, Any]:
    repo_root = repo_root or REPO_ROOT
    path = (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "promoted_runtime"
        / "runtime_option_catalog.json"
    )
    if not path.exists():
        return {"families": {}}
    return _read_json(path)


@lru_cache(maxsize=4)
def load_repair_runtime_option_catalog(repo_root: Path | None = None) -> dict[str, Any]:
    repo_root = repo_root or REPO_ROOT
    path = (
        repo_root
        / "libraries"
        / "repair_precedents"
        / "promoted_runtime"
        / "runtime_option_catalog.json"
    )
    if not path.exists():
        return {"families": {}}
    return _read_json(path)


@lru_cache(maxsize=4)
def load_promotion_manifest(repo_root: Path | None = None) -> dict[str, Any]:
    repo_root = repo_root or REPO_ROOT
    path = _promotion_manifest_path(repo_root)
    if not path.exists():
        return {"family_reports": []}
    return _read_json(path)


@lru_cache(maxsize=64)
def load_runtime_option_payload(
    source_path: str,
    repo_root: Path | None = None,
) -> dict[str, Any] | None:
    repo_root = repo_root or REPO_ROOT
    absolute = repo_root / source_path
    if not absolute.exists():
        return None
    return _read_json(absolute)


def load_runtime_options_for_family(
    family: str,
    repo_root: Path | None = None,
) -> list[dict[str, Any]]:
    repo_root = repo_root or REPO_ROOT
    catalog = (
        load_repair_runtime_option_catalog(repo_root)
        if family == "repair_precedents"
        else load_runtime_option_catalog(repo_root)
    )
    families = catalog.get("families", {}) if isinstance(catalog, dict) else {}
    family_entry = families.get(family, {})
    records = family_entry.get("records", []) if isinstance(family_entry, dict) else []
    return records if isinstance(records, list) else []


def load_promoted_runtime_record(
    family: str,
    record_id: str | None = None,
    repo_root: Path | None = None,
) -> dict[str, Any] | None:
    repo_root = repo_root or REPO_ROOT
    options = load_runtime_options_for_family(family, repo_root)
    if not options:
        return None
    selected = next((item for item in options if item.get("id") == record_id), None)
    if selected is None:
        selected = options[0]
    source_path = selected.get("source_path")
    if not isinstance(source_path, str):
        return None
    return load_runtime_option_payload(source_path, repo_root)


def load_source_library_record(
    family: str,
    record_id: str | None = None,
    repo_root: Path | None = None,
) -> dict[str, Any] | None:
    runtime_record = load_promoted_runtime_record(family, record_id, repo_root)
    if runtime_record is None:
        return None
    source_record_path = runtime_record.get("source_record_path")
    if not isinstance(source_record_path, str):
        return None
    absolute_path = (repo_root or REPO_ROOT) / source_record_path
    if not absolute_path.exists():
        return None
    return _read_json(absolute_path)


def clear_library_content_caches() -> None:
    load_runtime_option_catalog.cache_clear()
    load_repair_runtime_option_catalog.cache_clear()
    load_promotion_manifest.cache_clear()
    load_runtime_option_payload.cache_clear()
