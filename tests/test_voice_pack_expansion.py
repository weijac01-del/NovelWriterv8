"""Additive pack-specific tests for voice_pack expansion (PR-59 wave).

Validates the 12 new VoiceArchetypeRecord source files added in this branch
(one new variant per archetype family) against schema and quality contracts.
Does not touch shared validator tests or impose global-count assertions.
"""

from __future__ import annotations

import json
from pathlib import Path

from novelwriter.library_content.models import VoiceArchetypeRecord

REPO_ROOT = Path(__file__).resolve().parents[1]
VOICE_PACK_PATH = REPO_ROOT / "libraries" / "editorial_packs" / "voice_pack"

# New voice records added in this expansion pass: archetype_dir -> record filename
NEW_VOICE_RECORDS: dict[str, str] = {
    "brittle_intellectual": "VP-BRT-FORENSIC-V1.json",
    "charismatic_performer": "VP-CHR-EVANGELIST-V1.json",
    "clipped_procedural": "VP-CLP-MEDIC-V1.json",
    "commanding": "VP-CMD-SHIP-V1.json",
    "evasive": "VP-EVS-DIPLOMAT-V1.json",
    "exhausted_caretaker": "VP-EXH-TEACHER-V1.json",
    "guarded_loyalist": "VP-GRD-BODYGUARD-V1.json",
    "idealistic_formalist": "VP-IDF-ARCHIVIST-V1.json",
    "manipulative_soft_control": "VP-MSC-THERAPIST-V1.json",
    "spiritually_restrained": "VP-SPR-MONASTIC-V1.json",
    "volatile_dominance_seeker": "VP-VOL-STARTUP-V1.json",
    "warm_pragmatist": "VP-WRM-MEDIATOR-V1.json",
}


def _load_new_voice_records() -> list[tuple[str, Path, VoiceArchetypeRecord]]:
    records = []
    for archetype, filename in NEW_VOICE_RECORDS.items():
        path = VOICE_PACK_PATH / archetype / filename
        record = VoiceArchetypeRecord.model_validate_json(path.read_text(encoding="utf-8"))
        records.append((archetype, path, record))
    return records


def test_new_voice_records_exist() -> None:
    """Verify each new voice record file is present."""
    for archetype, filename in NEW_VOICE_RECORDS.items():
        path = VOICE_PACK_PATH / archetype / filename
        assert path.exists(), f"Missing voice record: {archetype}/{filename}"
        assert path.is_file(), f"Not a file: {archetype}/{filename}"


def test_new_voice_records_validate_against_schema() -> None:
    """Verify each new voice record parses cleanly against VoiceArchetypeRecord schema."""
    records = _load_new_voice_records()
    assert len(records) == len(NEW_VOICE_RECORDS), "Not all new voice records loaded"


def test_new_voice_records_have_correct_family() -> None:
    """Verify new voice records carry family='voice_pack'."""
    for _, path, record in _load_new_voice_records():
        assert record.family == "voice_pack", f"{path.name}: wrong family {record.family!r}"


def test_new_voice_records_have_unique_record_ids() -> None:
    """Verify new voice records have unique record_ids."""
    ids = [record.record_id for _, _, record in _load_new_voice_records()]
    assert len(ids) == len(set(ids)), f"Duplicate record_ids in new voice records: {ids}"


def test_new_voice_records_have_downstream_uses() -> None:
    """Verify each new voice record has at least 2 downstream_uses with distinct use_case values."""
    for _, path, record in _load_new_voice_records():
        uses = record.downstream_uses
        assert len(uses) >= 2, f"{path.name}: fewer than 2 downstream_uses"
        use_cases = {u.use_case for u in uses}
        assert len(use_cases) >= 2, f"{path.name}: downstream_uses must have >= 2 distinct use_case types"


def test_new_voice_records_have_linked_constructs() -> None:
    """Verify each new voice record has at least 1 linked_construct."""
    for _, path, record in _load_new_voice_records():
        assert len(record.linked_constructs) >= 1, f"{path.name}: missing linked_constructs"


def test_new_voice_records_have_populated_cadence_profile() -> None:
    """Verify each new voice record has a cadence_profile with sentence_shape and turn_length_bias."""
    for _, path, record in _load_new_voice_records():
        cp = record.cadence_profile
        assert cp.sentence_shape, f"{path.name}: cadence_profile.sentence_shape is empty"
        assert cp.turn_length_bias, f"{path.name}: cadence_profile.turn_length_bias is empty"


def test_new_voice_records_have_required_schema_version() -> None:
    """Verify new voice records carry the expected schema_version."""
    for _, path, record in _load_new_voice_records():
        assert record.schema_version == "library.voice-archetype-record.v1", (
            f"{path.name}: wrong schema_version {record.schema_version!r}"
        )
