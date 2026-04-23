"""Additive pack-specific tests for diction_pack expansion (PR-59 wave).

Validates the 10 new DictionDomainRecord source files added in this branch
(new domain entries not previously in the live pack) against schema and
quality contracts.  Does not impose global-count assertions that would
collide with sibling or follow-on domain expansion branches.
"""

from __future__ import annotations

from pathlib import Path

from novelwriter.library_content.models import DictionDomainRecord

REPO_ROOT = Path(__file__).resolve().parents[1]
DICTION_PACK_PATH = REPO_ROOT / "libraries" / "editorial_packs" / "diction_pack"

# New diction records added in this expansion pass: domain_dir -> record filename
NEW_DICTION_RECORDS: dict[str, str] = {
    "athletic": "DP-ATHLETIC-COACHING-PERFORMANCE-V1.json",
    "culinary": "DP-CULINARY-KITCHEN-BRIGADE-V1.json",
    "diplomatic": "DP-DIPLOMATIC-BACKCHANNEL-V1.json",
    "financial": "DP-FINANCIAL-TRADING-FLOOR-V1.json",
    "forensic": "DP-FORENSIC-CRIME-SCENE-V1.json",
    "immigration": "DP-IMMIGRATION-PORT-ENTRY-V1.json",
    "journalistic": "DP-JOURNALISTIC-SOURCE-CULTIVATION-V1.json",
    "maritime": "DP-MARITIME-BRIDGE-WATCH-V1.json",
    "parenting": "DP-PARENTING-EARLY-CHILDHOOD-V1.json",
    "therapeutic": "DP-THERAPEUTIC-CLINICAL-SESSION-V1.json",
}


def _load_new_diction_records() -> list[tuple[str, Path, DictionDomainRecord]]:
    records = []
    for domain, filename in NEW_DICTION_RECORDS.items():
        path = DICTION_PACK_PATH / domain / filename
        record = DictionDomainRecord.model_validate_json(path.read_text(encoding="utf-8"))
        records.append((domain, path, record))
    return records


def test_new_diction_records_exist() -> None:
    """Verify each new diction record file is present."""
    for domain, filename in NEW_DICTION_RECORDS.items():
        path = DICTION_PACK_PATH / domain / filename
        assert path.exists(), f"Missing diction record: {domain}/{filename}"
        assert path.is_file(), f"Not a file: {domain}/{filename}"


def test_new_diction_records_validate_against_schema() -> None:
    """Verify each new diction record parses cleanly against DictionDomainRecord schema."""
    records = _load_new_diction_records()
    assert len(records) == len(NEW_DICTION_RECORDS), "Not all new diction records loaded"


def test_new_diction_records_have_correct_family() -> None:
    """Verify new diction records carry family='diction_pack'."""
    for _, path, record in _load_new_diction_records():
        assert record.family == "diction_pack", f"{path.name}: wrong family {record.family!r}"


def test_new_diction_records_have_correct_domain() -> None:
    """Verify each new diction record's domain field matches its directory."""
    for domain, path, record in _load_new_diction_records():
        assert record.domain == domain, (
            f"{path.name}: record.domain={record.domain!r} does not match directory {domain!r}"
        )


def test_new_diction_records_have_unique_record_ids() -> None:
    """Verify new diction records have unique record_ids."""
    ids = [record.record_id for _, _, record in _load_new_diction_records()]
    assert len(ids) == len(set(ids)), f"Duplicate record_ids in new diction records: {ids}"


def test_new_diction_records_have_downstream_uses() -> None:
    """Verify each new diction record has at least 2 downstream_uses."""
    for _, path, record in _load_new_diction_records():
        assert len(record.downstream_uses) >= 2, f"{path.name}: fewer than 2 downstream_uses"


def test_new_diction_records_have_core_terms() -> None:
    """Verify each new diction record has at least 3 core_terms."""
    for _, path, record in _load_new_diction_records():
        assert len(record.core_terms) >= 3, (
            f"{path.name}: fewer than 3 core_terms (found {len(record.core_terms)})"
        )


def test_new_diction_records_have_required_schema_version() -> None:
    """Verify new diction records carry the expected schema_version."""
    for _, path, record in _load_new_diction_records():
        assert record.schema_version == "library.diction-domain-record.v1", (
            f"{path.name}: wrong schema_version {record.schema_version!r}"
        )
