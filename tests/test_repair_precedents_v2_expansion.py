"""Tests for repair_precedents V2 expansion records.

These tests validate the 10 new V2 records added in the expansion pass,
ensuring they conform to the RepairPrecedentRecord schema and meet
quality requirements without affecting the workstream staging tests.
"""

from __future__ import annotations

import json
from pathlib import Path

from novelwriter.library_content.models import RepairPrecedentRecord

REPO_ROOT = Path(__file__).resolve().parents[1]
REPAIR_PRECEDENTS_ROOT = REPO_ROOT / "libraries" / "repair_precedents"

# Expected V2 records from the expansion pass
EXPECTED_V2_RECORDS = {
    "continuity_drift/PREC-CONT-MEDIUM2-THREAD-V2.json",
    "contradiction/PREC-CONTR-HIGH3-EPISTEMIC-V2.json",
    "diction_false_note/PREC-DICT-MEDIUM2-CADENCE-V2.json",
    "exposition_overload/PREC-EXPO-LOW2-INFERENCE-V2.json",
    "pacing_distortion/PREC-PACE-HIGH3-RHYTHM-V2.json",
    "relational_incoherence/PREC-RELN-LOW2-DYNAMIC-V2.json",
    "scene_pressure_failure/PREC-SCENE-LOW2-STAKES-V2.json",
    "structure_beat_mismatch/PREC-STRUCT-MEDIUM2-PROMISE-V2.json",
    "voice_collapse/PREC-VOICE-MEDIUM2-REGENERATION-V2.json",
    "world_rule_breach/PREC-WORLD-HIGH3-CONSISTENCY-V2.json",
}


def _load_v2_records() -> list[tuple[Path, RepairPrecedentRecord]]:
    """Load all V2 records with their paths."""
    records: list[tuple[Path, RepairPrecedentRecord]] = []
    for category_dir in REPAIR_PRECEDENTS_ROOT.iterdir():
        if not category_dir.is_dir() or category_dir.name == "promoted_runtime":
            continue
        for json_file in category_dir.glob("*V2.json"):
            relative_path = json_file.relative_to(REPAIR_PRECEDENTS_ROOT)
            record = RepairPrecedentRecord.model_validate_json(
                json_file.read_text(encoding="utf-8")
            )
            records.append((relative_path, record))
    return records


def _load_expected_v2_records() -> list[tuple[Path, RepairPrecedentRecord]]:
    """Load only the expected expansion-pass V2 records."""
    records: list[tuple[Path, RepairPrecedentRecord]] = []
    for relative in EXPECTED_V2_RECORDS:
        json_file = REPAIR_PRECEDENTS_ROOT / relative
        record = RepairPrecedentRecord.model_validate_json(
            json_file.read_text(encoding="utf-8")
        )
        records.append((Path(relative), record))
    return records


def test_all_expected_v2_records_exist() -> None:
    """Verify all 10 expected V2 records from this expansion pass are present."""
    v2_records = _load_v2_records()
    found_paths = {path.as_posix() for path, _ in v2_records}

    missing = EXPECTED_V2_RECORDS - found_paths
    assert not missing, f"Missing V2 records: {missing}"


def test_all_v2_records_have_unique_ids() -> None:
    """Verify all V2 records have unique record_ids."""
    v2_records = _load_v2_records()
    record_ids = [record.record_id for _, record in v2_records]

    assert len(record_ids) == len(set(record_ids)), "Duplicate record_ids found in V2 records"


def test_v2_records_have_correct_family() -> None:
    """Verify expected V2 expansion records have family='repair_precedents'."""
    v2_records = _load_expected_v2_records()

    for path, record in v2_records:
        assert record.family == "repair_precedents", f"{path}: wrong family {record.family}"


def test_v2_records_have_linked_constructs() -> None:
    """Verify expected V2 expansion records have linked_constructs populated."""
    v2_records = _load_expected_v2_records()

    for path, record in v2_records:
        assert len(record.linked_constructs) >= 1, f"{path}: missing linked_constructs"


def test_v2_records_have_downstream_uses() -> None:
    """Verify expected V2 expansion records have downstream_uses populated."""
    v2_records = _load_expected_v2_records()

    for path, record in v2_records:
        assert len(record.downstream_uses) >= 2, f"{path}: insufficient downstream_uses"


def test_v2_records_cover_all_defect_categories() -> None:
    """Verify expected V2 expansion records cover all 10 defect categories from this pass."""
    v2_records = _load_expected_v2_records()
    categories = {record.defect_category for _, record in v2_records}

    expected_categories = {
        "continuity_drift",
        "contradiction",
        "diction_false_note",
        "exposition_overload",
        "pacing_distortion",
        "relational_incoherence",
        "scene_pressure_failure",
        "structure_beat_mismatch",
        "voice_collapse",
        "world_rule_breach",
    }

    missing = expected_categories - categories
    assert not missing, f"Expected V2 expansion records missing defect categories: {missing}"


def test_v2_records_have_healthy_severity_distribution() -> None:
    """Verify expected V2 expansion records have balanced severity distribution."""
    v2_records = _load_expected_v2_records()
    severity_counts: dict[str, int] = {}

    for _, record in v2_records:
        sev = record.severity
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    # Distribution: high=3 (epistemic, rhythm, consistency), medium=4 (thread, cadence, promise, regeneration), low=3 (inference, dynamic, stakes)
    assert severity_counts.get("high", 0) == 3, f"Expected 3 high, got {severity_counts.get('high', 0)}"
    assert severity_counts.get("medium", 0) == 4, f"Expected 4 medium, got {severity_counts.get('medium', 0)}"
    assert severity_counts.get("low", 0) == 3, f"Expected 3 low, got {severity_counts.get('low', 0)}"
    assert severity_counts.get("critical", 0) == 0, "V2 expansion should not add critical (already well covered)"


def test_v2_records_have_required_schema_version() -> None:
    """Verify expected V2 expansion records have correct schema_version."""
    v2_records = _load_expected_v2_records()

    for path, record in v2_records:
        assert record.schema_version == "library.repair-precedent-record.v1", \
            f"{path}: wrong schema_version {record.schema_version}"
