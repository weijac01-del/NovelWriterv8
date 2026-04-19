from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError

from novelwriter.library_content import validate_repo_library_content
from novelwriter.library_content.models import PhrasePatternRecord
from novelwriter.library_content.phrase_pattern_validator import (
    load_and_validate_phrase_pattern_pack,
    validate_phrase_pattern_pack,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
PACK_ROOT = REPO_ROOT / "libraries" / "editorial_packs" / "phrase_pattern_pack"
SEED_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "phrase_pattern_pack"
    / "candidate_records.json"
)
TRIAGE_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "phrase_pattern_pack"
    / "seed_triage.json"
)


def _copy_library_repo(tmp_path: Path) -> Path:
    repo_root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "libraries", repo_root / "libraries")
    return repo_root


def _load_phrase_payloads() -> list[dict[str, object]]:
    return [
        json.loads(path.read_text(encoding="utf-8")) for path in sorted(PACK_ROOT.glob("*/*.json"))
    ]


def test_phrase_pattern_record_contract_rejects_thin_record() -> None:
    payload = _load_phrase_payloads()[0]
    payload["abstract_shape"] = "setup -> answer"
    payload["pressure_vector"] = "thin pressure"
    with pytest.raises(ValidationError):
        PhrasePatternRecord.model_validate(payload)


def test_phrase_pattern_pack_validator_passes_live_pack() -> None:
    report = load_and_validate_phrase_pattern_pack(REPO_ROOT)
    assert report["passed"] is True
    assert report["record_count"] == 80
    assert len(report["coverage"]) == 10
    assert set(report["coverage"].values()) == {8}


def test_phrase_pattern_seed_triage_artifact_covers_all_starter_wave_records() -> None:
    seeds = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    triage = json.loads(TRIAGE_PATH.read_text(encoding="utf-8"))

    seed_ids = {item["record_id"] for item in seeds}
    triaged_ids = {item["original_seed_id"] for item in triage["entries"]}
    assert triaged_ids == seed_ids
    assert triage["summary"] == {
        "seed_count": 8,
        "keep": 0,
        "rewrite": 4,
        "split": 2,
        "merge": 0,
        "drop": 2,
    }

    final_ids = {
        json.loads(path.read_text(encoding="utf-8"))["record_id"]
        for path in PACK_ROOT.glob("*/*.json")
    }
    for entry in triage["entries"]:
        for record_id in entry["final_record_ids"]:
            assert record_id in final_ids


def test_phrase_pattern_validator_detects_duplicate_template_shapes() -> None:
    records = [PhrasePatternRecord.model_validate(payload) for payload in _load_phrase_payloads()]
    source = records[0]
    duplicate = records[1].model_copy(
        update={
            "allowed_variations": source.allowed_variations,
            "negative_indicators": source.negative_indicators,
            "pressure_vector": source.pressure_vector,
        }
    )
    mutated = [duplicate if item.record_id == duplicate.record_id else item for item in records]
    report = validate_phrase_pattern_pack(mutated)
    assert report["passed"] is False
    assert any("identical allowed_variations content" in failure for failure in report["failures"])
    assert any("same pressure_vector" in failure for failure in report["failures"])


def test_repo_library_validation_uses_phrase_pattern_specific_validator(tmp_path: Path) -> None:
    repo_root = _copy_library_repo(tmp_path)
    phrase_record = (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "phrase_pattern_pack"
        / "question_trap"
        / "PPP-QUESTION-CLOCK-PRESSURE-V1.json"
    )
    payload = json.loads(phrase_record.read_text(encoding="utf-8"))
    payload["allowed_variations"] = [
        "swap who controls the opening turn without changing the underlying pressure logic",
        "shift the scene from spoken line to interrupted action at the pressure peak",
        "use silence or gesture as one response beat while preserving the abstract move-shape",
    ]
    phrase_record.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    report = validate_repo_library_content(repo_root)
    families = {item["family"]: item for item in report["families"]}
    assert families["phrase_pattern_pack"]["passed"] is False
    assert any(
        "known boilerplate phrase" in reason or "identical allowed_variations content" in reason
        for reason in families["phrase_pattern_pack"]["failure_reasons"]
    )
