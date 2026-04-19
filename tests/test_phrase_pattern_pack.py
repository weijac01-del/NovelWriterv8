from __future__ import annotations

import copy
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


def test_phrase_pattern_validator_rejects_variation_a_failure_1_markers() -> None:
    records = _load_records()
    mutated = copy.deepcopy(records)
    target = mutated[0]
    target.allowed_variations = ["variation A", "variation B", "variation C"]
    target.negative_indicators = ["failure 1", "failure 2", "failure 3"]
    report = validate_phrase_pattern_pack(mutated)
    assert report.passed is False
    reasons = "\n".join(report.failure_reasons)
    assert "matrix-template marker" in reasons


def test_phrase_pattern_validator_rejects_family_prefixed_turn_boilerplate() -> None:
    records = _load_records()
    mutated = copy.deepcopy(records)
    target = mutated[1]
    target.turn_structure.setup_move = "confess-clock-pressure Frame the exchange around X"
    target.turn_structure.pressure_move = "align-checkback Inject a concrete constraint linked to Y"
    target.turn_structure.follow_through_move = "repair-public-reveal Close by recording a durable state change"
    report = validate_phrase_pattern_pack(mutated)
    assert report.passed is False
    reasons = "\n".join(report.failure_reasons)
    assert "banned scaffold stem" in reasons or "matrix-template marker" in reasons


def test_phrase_pattern_validator_rejects_repeated_matrix_scaffold_across_families() -> None:
    records = _load_records()
    mutated = copy.deepcopy(records)
    for r in mutated[:12]:
        r.turn_structure.setup_move = "Frame the exchange around the same generic setup"
        r.turn_structure.pressure_move = "Inject a concrete constraint linked to the same token"
        r.turn_structure.follow_through_move = "Close by recording a durable state change"
    report = validate_phrase_pattern_pack(mutated)
    assert report.passed is False
    assert any("Scaffold stem over-reused" in reason for reason in report.failure_reasons)


def test_phrase_pattern_validator_regression_rejects_old_pr23_defect_pattern() -> None:
    records = _load_records()
    mutated = copy.deepcopy(records)
    target = next(r for r in mutated if r.record_id == "PPP-CONFESS-CLOCK-PRESSURE-V1")
    target.allowed_variations = [
        "confess-clock-pressure variation A: Shift domain context",
        "confess-clock-pressure variation B: Permit a soft-emotion beat",
        "confess-clock-pressure variation C: Replace spoken response",
    ]
    target.negative_indicators = [
        "confess-clock-pressure failure 1: generic quarrel",
        "confess-clock-pressure failure 2: paraphrase pressure",
        "confess-clock-pressure failure 3: no ledger",
    ]
    target.turn_structure.setup_move = (
        "confess-clock-pressure Frame the exchange around scene_use_case with incompatible definitions"
    )
    report = validate_phrase_pattern_pack(mutated)
    assert report.passed is False
    reasons = "\n".join(report.failure_reasons)
    assert "PPP-CONFESS-CLOCK-PRESSURE-V1" in reasons


def test_phrase_pattern_seed_triage_and_recovery_audit_integrity() -> None:
    triage = json.loads(TRIAGE_PATH.read_text(encoding="utf-8"))
    audit = json.loads(RECOVERY_AUDIT_PATH.read_text(encoding="utf-8"))

    assert triage["summary"]["final_phrase_pattern_records"] == 80
    assert triage["summary"]["recovered_records_reviewed"] == 40
    assert len(audit["entries"]) == 80


def test_repo_library_validation_includes_phrase_specific_checks() -> None:
    report = validate_repo_library_content(REPO_ROOT)
    family = next(item for item in report["families"] if item["family"] == "phrase_pattern_pack")
    assert family["passed"] is True
    assert family["record_count"] == 80


def test_phrase_pattern_validator_rejects_cross_family_public_reveal_scaffold_reuse() -> None:
    records = _load_records()
    mutated = copy.deepcopy(records)
    target_ids = {
        "PPP-CONFESS-PUBLIC-REVEAL-V1",
        "PPP-REPAIR-PUBLIC-REVEAL-V1",
        "PPP-INTERRUPT-PUBLIC-REVEAL-V1",
    }
    template_abstract = (
        "A hidden matter is disclosed before witnesses and private leverage turns into reputational exposure."
    )
    template_pressure = "Public witness exposure becomes the only active pressure source."
    template_response = "Actors pick denial, controlled admission, or procedural shutdown under public scrutiny."
    template_follow = "Close once public record is fixed and future options narrow."
    template_repair = "Rebuild by restoring witness exposure mechanics and a verifiable public consequence."

    for r in mutated:
        if r.record_id in target_ids:
            r.abstract_shape = template_abstract
            r.turn_structure.pressure_move = template_pressure
            r.turn_structure.response_move = template_response
            r.turn_structure.follow_through_move = template_follow
            r.repair_implication.repair_guidance = template_repair

    report = validate_phrase_pattern_pack(mutated)
    assert report.passed is False
    reasons = "\n".join(report.failure_reasons)
    assert "Variant lane public-reveal" in reasons or "cross-family scaffold reuse" in reasons
