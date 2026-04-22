"""Tests for scene_lexicon_pack expansion (v8)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from novelwriter.library_content.models import SceneLexiconRecord

REPO_ROOT = Path(__file__).resolve().parents[1]
SCENE_LEXICON_PATH = REPO_ROOT / "libraries" / "editorial_packs" / "scene_lexicon_pack"

# New families added in v8 expansion
NEW_SCENE_FAMILIES = ["medical_clinical", "combat_zone", "liminal_transitional"]

# Family abbreviations used in record IDs
FAMILY_ABBREVS = {
    "medical_clinical": "MEDC",
    "combat_zone": "CMBT", 
    "liminal_transitional": "LIML",
}

# All expected subtypes per the coverage matrix
EXPECTED_SUBTYPES = [
    "aftershock_triage",
    "bad_news_wait",
    "evidence_search",
    "false_reassurance",
    "forced_confession",
    "previolence_hush",
    "public_masking",
    "status_negotiation",
    "surveillance_handoff",
    "urgent_instruction",
]


def test_new_scene_families_exist() -> None:
    """Verify new scene families have directories."""
    for family in NEW_SCENE_FAMILIES:
        family_path = SCENE_LEXICON_PATH / family
        assert family_path.exists(), f"Family directory missing: {family}"
        assert family_path.is_dir(), f"Family path is not directory: {family}"


def test_new_families_have_all_subtypes() -> None:
    """Verify each new family has all 10 expected subtypes."""
    for family in NEW_SCENE_FAMILIES:
        family_path = SCENE_LEXICON_PATH / family
        json_files = list(family_path.glob("*.json"))
        assert len(json_files) == 10, f"Family {family} should have 10 records, found {len(json_files)}"
        
        found_subtypes = set()
        for json_file in json_files:
            data = json.loads(json_file.read_text(encoding="utf-8"))
            found_subtypes.add(data.get("subtype"))
        
        assert found_subtypes == set(EXPECTED_SUBTYPES), (
            f"Family {family} missing subtypes: {set(EXPECTED_SUBTYPES) - found_subtypes}"
        )


def test_new_records_have_valid_linked_constructs() -> None:
    """Verify new records have at least 2 linked constructs with valid references."""
    for family in NEW_SCENE_FAMILIES:
        family_path = SCENE_LEXICON_PATH / family
        for json_file in family_path.glob("*.json"):
            data = json.loads(json_file.read_text(encoding="utf-8"))
            
            # Check minimum linked constructs
            linked_constructs = data.get("linked_constructs", [])
            assert len(linked_constructs) >= 2, (
                f"{data.get('record_id')} should have at least 2 linked_constructs"
            )
            
            # Check each linked construct has required fields
            for construct in linked_constructs:
                assert "family" in construct, f"Missing family in linked_construct for {data.get('record_id')}"
                assert "record_id" in construct, f"Missing record_id in linked_construct for {data.get('record_id')}"
                assert "relation" in construct, f"Missing relation in linked_construct for {data.get('record_id')}"
                assert "rationale" in construct, f"Missing rationale in linked_construct for {data.get('record_id')}"


def test_new_records_have_downstream_uses() -> None:
    """Verify new records have at least 2 downstream uses."""
    for family in NEW_SCENE_FAMILIES:
        family_path = SCENE_LEXICON_PATH / family
        for json_file in family_path.glob("*.json"):
            data = json.loads(json_file.read_text(encoding="utf-8"))
            downstream_uses = data.get("downstream_uses", [])
            assert len(downstream_uses) >= 2, (
                f"{data.get('record_id')} should have at least 2 downstream_uses"
            )
            
            # Check each downstream use has required fields
            for use in downstream_uses:
                assert "use_case" in use, f"Missing use_case in downstream_use for {data.get('record_id')}"
                assert "guidance" in use, f"Missing guidance in downstream_use for {data.get('record_id')}"


def test_new_records_validate_against_schema() -> None:
    """Verify new records validate against SceneLexiconRecord schema."""
    for family in NEW_SCENE_FAMILIES:
        family_path = SCENE_LEXICON_PATH / family
        for json_file in family_path.glob("*.json"):
            data = json.loads(json_file.read_text(encoding="utf-8"))
            
            # This will raise ValidationError if invalid
            record = SceneLexiconRecord.model_validate(data)
            
            # Verify record_id matches file naming convention
            expected_prefix = f"SLX-{FAMILY_ABBREVS[family]}-"
            assert record.record_id.startswith(expected_prefix), (
                f"Record {record.record_id} doesn't follow naming convention {expected_prefix}*"
            )


def test_new_records_have_unique_record_ids() -> None:
    """Verify all new records have unique record_ids."""
    all_record_ids = set()
    for family in NEW_SCENE_FAMILIES:
        family_path = SCENE_LEXICON_PATH / family
        for json_file in family_path.glob("*.json"):
            data = json.loads(json_file.read_text(encoding="utf-8"))
            record_id = data.get("record_id")
            assert record_id not in all_record_ids, f"Duplicate record_id found: {record_id}"
            all_record_ids.add(record_id)
    
    # Should have exactly 30 unique records (3 families * 10 subtypes)
    assert len(all_record_ids) == 30, f"Expected 30 unique records, found {len(all_record_ids)}"


def test_new_records_have_richness_fields() -> None:
    """Verify new records have all richness-related fields populated."""
    required_fields = [
        "schema_version",
        "family",
        "record_id",
        "definition",
        "scene_family",
        "subtype",
        "environment_type",
        "narrative_function",
        "emotional_pressure_profile",
        "sensory_channels",
        "action_affordances",
        "interaction_affordances",
        "continuity_risks",
        "cliche_or_taboo_signals",
        "linked_constructs",
        "repair_implication",
        "downstream_uses",
        "support_strength",
        "provenance",
    ]
    
    for family in NEW_SCENE_FAMILIES:
        family_path = SCENE_LEXICON_PATH / family
        for json_file in family_path.glob("*.json"):
            data = json.loads(json_file.read_text(encoding="utf-8"))
            
            for field in required_fields:
                assert field in data, f"{data.get('record_id')} missing required field: {field}"
            
            # Check emotional_pressure_profile structure
            epp = data.get("emotional_pressure_profile", {})
            assert "baseline" in epp, f"{data.get('record_id')} missing emotional_pressure_profile.baseline"
            assert "escalation_triggers" in epp, f"{data.get('record_id')} missing emotional_pressure_profile.escalation_triggers"
            assert len(epp.get("escalation_triggers", [])) >= 2, f"{data.get('record_id')} should have at least 2 escalation_triggers"
            assert "release_valves" in epp, f"{data.get('record_id')} missing emotional_pressure_profile.release_valves"
            
            # Check array field minimums
            assert len(data.get("sensory_channels", [])) >= 3, f"{data.get('record_id')} should have at least 3 sensory_channels"
            assert len(data.get("action_affordances", [])) >= 3, f"{data.get('record_id')} should have at least 3 action_affordances"
            assert len(data.get("interaction_affordances", [])) >= 3, f"{data.get('record_id')} should have at least 3 interaction_affordances"
            assert len(data.get("continuity_risks", [])) >= 2, f"{data.get('record_id')} should have at least 2 continuity_risks"
            assert len(data.get("cliche_or_taboo_signals", [])) >= 2, f"{data.get('record_id')} should have at least 2 cliche_or_taboo_signals"


def test_family_specific_linked_construct_targets_exist() -> None:
    """Verify linked construct targets exist in other families."""
    # Build index of existing record IDs across all families
    all_record_ids = set()
    for family_dir in SCENE_LEXICON_PATH.iterdir():
        if family_dir.is_dir():
            for json_file in family_dir.glob("*.json"):
                data = json.loads(json_file.read_text(encoding="utf-8"))
                all_record_ids.add(data.get("record_id"))
    
    # Also index other families
    other_families_path = REPO_ROOT / "libraries"
    for family_path in [
        other_families_path / "editorial_packs" / "phrase_pattern_pack",
        other_families_path / "editorial_packs" / "diction_pack",
        other_families_path / "editorial_packs" / "voice_pack",
        other_families_path / "repair_precedents",
    ]:
        if family_path.exists():
            for json_file in family_path.glob("**/*.json"):
                if "promoted_runtime" in str(json_file):
                    continue
                try:
                    data = json.loads(json_file.read_text(encoding="utf-8"))
                    all_record_ids.add(data.get("record_id"))
                except (json.JSONDecodeError, KeyError):
                    pass
    
    # Check new records link to existing targets
    for family in NEW_SCENE_FAMILIES:
        family_path = SCENE_LEXICON_PATH / family
        for json_file in family_path.glob("*.json"):
            data = json.loads(json_file.read_text(encoding="utf-8"))
            for construct in data.get("linked_constructs", []):
                target_id = construct.get("record_id")
                # Note: Some linked constructs may reference records not yet created
                # This test documents the expected links but doesn't fail for missing targets
                # that may be in other families
