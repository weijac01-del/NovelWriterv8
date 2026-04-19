from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from novelwriter.library_content import (
    build_repo_library_content,
    load_promotion_manifest,
    load_runtime_options_for_family,
    validate_repo_library_content,
)
from novelwriter.library_content.models import SceneLexiconRecord

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_scene_lexicon_contract_rejects_thin_records() -> None:
    with pytest.raises(ValidationError):
        SceneLexiconRecord.model_validate(
            {
                "schema_version": "library.scene-lexicon-record.v1",
                "family": "scene_lexicon_pack",
                "record_id": "SLX-THIN-V1",
                "definition": "too thin to count",
                "scene_family": "domestic_private",
                "subtype": "thin_stub",
                "environment_type": "room",
                "narrative_function": "exist",
                "emotional_pressure_profile": {
                    "baseline": "low",
                    "escalation_triggers": ["a"],
                    "release_valves": ["b"],
                },
                "sensory_channels": ["visual"],
                "action_affordances": ["stand"],
                "interaction_affordances": ["talk"],
                "continuity_risks": ["none"],
                "cliche_or_taboo_signals": ["generic"],
                "linked_constructs": [],
                "repair_implication": {
                    "downstream_use": "none",
                    "failure_if_ignored": "none",
                    "repair_guidance": "none",
                },
                "downstream_uses": [{"use_case": "prompt", "guidance": "none"}],
                "support_strength": "high",
                "provenance": {
                    "source": "repo_authored",
                    "rights": "owned",
                    "method": "manual",
                    "source_refs": ["a", "b"],
                    "notes": "thin",
                },
            }
        )


def test_repo_library_validation_reports_all_target_families() -> None:
    report = validate_repo_library_content(REPO_ROOT)
    families = {item["family"]: item for item in report["families"]}
    assert set(families) == {
        "scene_lexicon_pack",
        "diction_pack",
        "voice_pack",
        "phrase_pattern_pack",
        "repair_precedents",
    }
    assert families["scene_lexicon_pack"]["record_count"] == 100
    assert families["diction_pack"]["record_count"] == 12
    assert families["voice_pack"]["record_count"] == 24
    assert families["phrase_pattern_pack"]["record_count"] == 80
    assert families["repair_precedents"]["record_count"] == 50
    assert all(item["passed"] for item in families.values())
    assert all(item["score"]["total"] == 25 for item in families.values())


def test_repo_library_build_emits_manifest_and_runtime_catalog() -> None:
    build_repo_library_content(REPO_ROOT)
    manifest = load_promotion_manifest(REPO_ROOT)
    family_reports = {item["family"]: item for item in manifest["family_reports"]}
    assert family_reports["voice_pack"]["default_record_id"] == "VP-CMD-SIEGE-CAPTAIN-V1"
    assert family_reports["diction_pack"]["default_record_id"] == "DP-MILITARY-COMMAND-BRIEF-V1"
    assert (
        family_reports["scene_lexicon_pack"]["default_record_id"]
        == "SLX-INDH-URGENT-INSTRUCTION-V1"
    )
    assert (
        family_reports["phrase_pattern_pack"]["default_record_id"]
        == "PPP-INSTRUCT-CLOCK-PRESSURE-V1"
    )
    assert family_reports["repair_precedents"]["default_record_id"] == "PREC-CONT-HIGH-PUBLIC-V1"
    assert all(item["promoted"] for item in family_reports.values())

    voice_options = load_runtime_options_for_family("voice_pack", REPO_ROOT)
    assert voice_options
    assert voice_options[0]["id"] == "VP-CMD-SIEGE-CAPTAIN-V1"
    assert voice_options[0]["source_path"].startswith(
        "libraries/editorial_packs/promoted_runtime/voice_pack/"
    )

    scene_payload_path = REPO_ROOT / voice_options[0]["source_path"]
    payload = json.loads(scene_payload_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "library.runtime-option-record.v1"
    assert payload["record_id"] == "VP-CMD-SIEGE-CAPTAIN-V1"
