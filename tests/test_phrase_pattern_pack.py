from __future__ import annotations

import json
from pathlib import Path

from novelwriter.library_content import validate_repo_library_content
from novelwriter.library_content.models import PhrasePatternRecord
from novelwriter.library_content.phrase_pattern_validator import validate_phrase_pattern_pack

REPO_ROOT = Path(__file__).resolve().parents[1]
PACK_ROOT = REPO_ROOT / "libraries" / "editorial_packs" / "phrase_pattern_pack"
TRIAGE_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "phrase_pattern_pack"
    / "seed_triage.json"
)
RECOVERY_AUDIT_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "phrase_pattern_pack"
    / "recovered_failed_agent_pass"
    / "salvage_audit.json"
)


def _load_records() -> list[PhrasePatternRecord]:
    records: list[PhrasePatternRecord] = []
    for path in sorted(PACK_ROOT.glob("**/*.json")):
        records.append(PhrasePatternRecord.model_validate(json.loads(path.read_text(encoding="utf-8"))))
    return records


def test_phrase_pattern_pack_validator_passes_live_pack() -> None:
    report = validate_phrase_pattern_pack(_load_records())
    assert report.passed is True
    assert report.failure_reasons == []


def test_phrase_pattern_validator_rejects_family_slot_fill_templates() -> None:
    records = _load_records()
    family = [r for r in records if r.pattern_family == "question_trap"]
    for idx, r in enumerate(family):
        r.turn_structure.setup_move = "Open with neutral setup and claim this is routine."
        r.turn_structure.pressure_move = "Apply pressure with the same narrowing sequence each time."
        r.turn_structure.response_move = "Responder gives a thin variation of the same stall."
        r.turn_structure.follow_through_move = "Close with a generic leverage shift statement."
        r.allowed_variations = [
            "Change setting only.",
            "Change speaker labels only.",
            f"Change one noun only {idx}.",
        ]
        r.negative_indicators = [
            "Pattern feels generic and repetitive.",
            "Turns repeat without real change.",
        ]
    report = validate_phrase_pattern_pack(records)
    assert report.passed is False
    assert any("repeats the same underlying move sequence" in r for r in report.failure_reasons)


def test_phrase_pattern_seed_triage_and_recovery_audit_integrity() -> None:
    triage = json.loads(TRIAGE_PATH.read_text(encoding="utf-8"))
    audit = json.loads(RECOVERY_AUDIT_PATH.read_text(encoding="utf-8"))

    assert triage["summary"]["final_phrase_pattern_records"] == 80
    assert triage["summary"]["recovered_records_reviewed"] == 40
    assert len(audit["entries"]) == 80

    seed_ids = {
        item["record_id"]
        for item in json.loads(
            (
                REPO_ROOT
                / "workstreams"
                / "content_substantive_expansion"
                / "starter_wave_candidate_records"
                / "phrase_pattern_pack"
                / "candidate_records.json"
            ).read_text(encoding="utf-8")
        )
    }
    triaged_seed_ids = {item["original_seed_id"] for item in triage["entries"]}
    assert triaged_seed_ids == seed_ids


def test_repo_library_validation_includes_phrase_specific_checks() -> None:
    report = validate_repo_library_content(REPO_ROOT)
    family = next(item for item in report["families"] if item["family"] == "phrase_pattern_pack")
    assert family["passed"] is True
    assert family["record_count"] == 80
