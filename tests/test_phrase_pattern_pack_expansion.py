"""Additive tests for phrase_pattern_pack expansion records.

This test file validates new records added in the content expansion pass
without conflicting with sibling branch count assertions.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from novelwriter.library_content.models import PhrasePatternRecord
from novelwriter.library_content.phrase_pattern_validator import validate_phrase_pattern_pack

REPO_ROOT = Path(__file__).resolve().parents[1]
PACK_ROOT = REPO_ROOT / "libraries" / "editorial_packs" / "phrase_pattern_pack"

# New pattern families added in this expansion
NEW_PATTERN_FAMILIES = {
    "concession_under_threat",
    "strategic_hesitation",
    "nested_authority_appeal",
}

# Expected subtypes for each pattern family
EXPECTED_SUBTYPES = {
    "AFTERMATH-LEDGER",
    "CHECKBACK",
    "CLOCK-PRESSURE",
    "HIDDEN-RESISTANCE",
    "MISREAD-SIGNAL",
    "PRIVATE-LOCK",
    "PUBLIC-REVEAL",
    "STATUS-ASYMMETRY",
}


def _load_family_records(pattern_family: str) -> list[PhrasePatternRecord]:
    """Load records for a specific pattern family."""
    records: list[PhrasePatternRecord] = []
    family_dir = PACK_ROOT / pattern_family
    if family_dir.exists():
        for path in sorted(family_dir.glob("*.json")):
            records.append(PhrasePatternRecord.model_validate(json.loads(path.read_text(encoding="utf-8"))))
    return records


def _extract_subtype(record_id: str) -> str | None:
    """Extract subtype from record_id like PPP-CONCEDE-AFTERMATH-LEDGER-V1."""
    parts = record_id.split("-")
    if len(parts) >= 4:
        return "-".join(parts[2:-1])  # Get middle part between family abbreviation and V1
    return None


class TestPhrasePatternPackExpansion:
    """Tests for new phrase pattern pack records added in expansion."""

    def test_new_families_have_all_expected_subtypes(self) -> None:
        """Verify each new family has all 8 expected subtype records."""
        for family_name in NEW_PATTERN_FAMILIES:
            records = _load_family_records(family_name)
            found_subtypes = {_extract_subtype(r.record_id) for r in records}
            
            assert len(records) == 8, f"{family_name} should have 8 records, found {len(records)}"
            assert found_subtypes == EXPECTED_SUBTYPES, f"{family_name} missing subtypes: {EXPECTED_SUBTYPES - found_subtypes}"

    def test_new_family_records_validate_successfully(self) -> None:
        """Verify all new family records pass schema and pack validation."""
        for family_name in NEW_PATTERN_FAMILIES:
            records = _load_family_records(family_name)
            assert len(records) > 0, f"{family_name} should have records"
            
            # Validate individually through Pydantic (already done in _load)
            for record in records:
                assert record.pattern_family == family_name
                assert record.family == "phrase_pattern_pack"
                assert record.schema_version == "library.phrase-pattern-record.v1"
            
            # Validate as a pack
            report = validate_phrase_pattern_pack(records)
            assert report.passed is True, f"{family_name} failed validation: {report.failure_reasons}"

    def test_new_record_ids_are_unique(self) -> None:
        """Verify new record IDs do not duplicate existing or each other."""
        all_records = []
        for family_name in NEW_PATTERN_FAMILIES:
            records = _load_family_records(family_name)
            all_records.extend(records)
        
        record_ids = [r.record_id for r in all_records]
        assert len(record_ids) == len(set(record_ids)), "All record IDs should be unique"
        
        # Verify no overlap with known existing IDs
        known_existing_prefixes = {"PPP-CONFESS-", "PPP-DISCLOSE-", "PPP-ALIGN-", 
                                   "PPP-HOSTILE-", "PPP-INSTRUCT-", "PPP-INTERRUPT-",
                                   "PPP-QUESTION-", "PPP-REASSURE-", "PPP-REFUSE-", "PPP-REPAIR-"}
        for record_id in record_ids:
            for prefix in known_existing_prefixes:
                assert not record_id.startswith(prefix), f"{record_id} overlaps with existing family"

    def test_new_records_have_required_linked_constructs(self) -> None:
        """Verify new records have minimum linked constructs and valid references."""
        for family_name in NEW_PATTERN_FAMILIES:
            records = _load_family_records(family_name)
            for record in records:
                assert len(record.linked_constructs) >= 2, f"{record.record_id} should have at least 2 linked constructs"
                
                # Verify linked construct families are valid
                for construct in record.linked_constructs:
                    assert construct.family in {"scene_lexicon_pack", "voice_pack", "repair_precedents"}
                    assert construct.record_id  # Should not be empty
                    assert construct.relation  # Should not be empty
                    assert construct.rationale  # Should not be empty

    def test_new_records_have_meaningful_downstream_uses(self) -> None:
        """Verify new records have substantive downstream use cases."""
        for family_name in NEW_PATTERN_FAMILIES:
            records = _load_family_records(family_name)
            for record in records:
                assert len(record.downstream_uses) >= 2, f"{record.record_id} should have at least 2 downstream uses"
                
                use_cases = {use.use_case for use in record.downstream_uses}
                assert "controlled_generation" in use_cases, f"{record.record_id} should have controlled_generation use"
                assert "diagnostics" in use_cases or "repair" in use_cases, f"{record.record_id} should have diagnostics or repair use"

    def test_taxonomy_labels_are_consistent(self) -> None:
        """Verify pattern_family and record_id prefixes are consistent."""
        family_prefix_map = {
            "concession_under_threat": "PPP-CONCEDE-",
            "strategic_hesitation": "PPP-HESITATE-",
            "nested_authority_appeal": "PPP-NESTED-",
        }
        
        for family_name, expected_prefix in family_prefix_map.items():
            records = _load_family_records(family_name)
            for record in records:
                assert record.record_id.startswith(expected_prefix), \
                    f"{record.record_id} should start with {expected_prefix}"
                assert record.pattern_family == family_name, \
                    f"{record.record_id} pattern_family should be {family_name}"

    def test_new_records_have_substantive_content(self) -> None:
        """Verify new records have non-trivial content in key fields."""
        for family_name in NEW_PATTERN_FAMILIES:
            records = _load_family_records(family_name)
            for record in records:
                # Abstract shape should be substantive
                assert len(record.abstract_shape) > 100, f"{record.record_id} abstract_shape too short"
                
                # Definition should be substantive
                assert len(record.definition) > 40, f"{record.record_id} definition too short"
                
                # Turn structure should have all moves
                assert record.turn_structure.setup_move
                assert record.turn_structure.pressure_move
                assert record.turn_structure.response_move
                assert record.turn_structure.follow_through_move
                
                # Should have variations and forbidden forms
                assert len(record.allowed_variations) >= 3
                assert len(record.forbidden_forms) >= 2
                assert len(record.negative_indicators) >= 2
                assert len(record.originality_rules) >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
