import json
import shutil
import pytest
from pathlib import Path
from novelwriter.library_content.diction_validator import (
    validate_diction_pack,
    validate_diction_staging_package,
    _GOVERNED_DICTION_IDS,
    _REQUIRED_STAGING_ARTIFACTS,
    _PREPARED_SOURCE_SUBPATH,
    DictionStagingPackageReport,
)
from novelwriter.library_content.models import DictionDomainRecord

STAGING_PATH = Path("workstreams/content_substantive_expansion/starter_wave_candidate_records/diction_pack")
PREPARED_SOURCE_ROOT = STAGING_PATH / "prepared_source_tree/libraries/editorial_packs/diction_pack"

_GOVERNED_ID_SET = {record_id for record_id, _ in _GOVERNED_DICTION_IDS}


def load_staged_records():
    records = []
    for path in PREPARED_SOURCE_ROOT.rglob("*.json"):
        with open(path, "r") as f:
            data = json.load(f)
            records.append(DictionDomainRecord(**data))
    return records


def test_prepared_source_tree_passes_validation():
    records = load_staged_records()
    assert len(records) == 12
    report = validate_diction_pack(records)
    assert report.passed, f"Staged records failed validation: {report.failure_reasons}"


# ---------------------------------------------------------------------------
# PART 2 – Artifact-level staging-package tests
# ---------------------------------------------------------------------------

def test_required_staging_artifacts_present():
    """All required staging artifacts must exist in the staging directory."""
    report = validate_diction_staging_package(STAGING_PATH)
    missing = [r for r in report.failure_reasons if "[missing-artifact]" in r]
    assert report.passed, (
        f"Staging package validation failed.\n"
        f"Failures:\n" + "\n".join(report.failure_reasons)
    )


def test_staged_source_tree_has_exactly_governed_ids():
    """The prepared source tree must contain exactly the 12 governed IDs — no more, no fewer."""
    found_ids = set()
    for path in PREPARED_SOURCE_ROOT.rglob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        found_ids.add(data["record_id"])

    missing = _GOVERNED_ID_SET - found_ids
    extra = found_ids - _GOVERNED_ID_SET

    assert not missing, f"Governed IDs missing from prepared source tree: {sorted(missing)}"
    assert not extra, f"Ungoverned IDs found in prepared source tree: {sorted(extra)}"
    assert len(found_ids) == 12, f"Expected 12 governed IDs, found {len(found_ids)}"


def test_each_governed_id_appears_exactly_once():
    """Each governed ID must appear in exactly one file in the prepared source tree."""
    id_paths: dict[str, list[Path]] = {}
    for path in PREPARED_SOURCE_ROOT.rglob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        record_id = data["record_id"]
        id_paths.setdefault(record_id, []).append(path)

    duplicated = {k: v for k, v in id_paths.items() if k in _GOVERNED_ID_SET and len(v) > 1}
    assert not duplicated, (
        "Governed IDs appear in more than one file:\n"
        + "\n".join(f"  {k}: {[str(p) for p in v]}" for k, v in duplicated.items())
    )


def test_staged_file_paths_mirror_live_pack_structure():
    """Each staged file must be at <prepared_root>/<subdir>/<record_id>.json,
    exactly mirroring the live diction pack path structure."""
    wrong_paths = []
    for record_id, expected_subdir in _GOVERNED_DICTION_IDS:
        expected = PREPARED_SOURCE_ROOT / expected_subdir / f"{record_id}.json"
        if not expected.exists():
            wrong_paths.append(str(expected))

    assert not wrong_paths, (
        "The following expected live-mirror paths are missing from the prepared source tree:\n"
        + "\n".join(f"  {p}" for p in wrong_paths)
    )


# ---------------------------------------------------------------------------
# Failure-case tests: validate_diction_staging_package must trip on defects
# ---------------------------------------------------------------------------

def test_missing_artifact_fails_package_validation(tmp_path):
    """Removing a required staging artifact must cause package validation to fail."""
    # Copy staging tree to a temp location so we can mutate it safely.
    tmp_staging = tmp_path / "diction_pack"
    shutil.copytree(STAGING_PATH, tmp_staging)

    # Remove one required artifact.
    (tmp_staging / "README.md").unlink()

    report = validate_diction_staging_package(tmp_staging)
    assert not report.passed
    assert any("README.md" in r and "[missing-artifact]" in r for r in report.failure_reasons), (
        f"Expected missing-artifact failure for README.md; got: {report.failure_reasons}"
    )


def test_misplaced_file_fails_path_mirror_check(tmp_path):
    """A governed JSON file placed in the wrong subdirectory must fail path-mirror validation."""
    tmp_staging = tmp_path / "diction_pack"
    shutil.copytree(STAGING_PATH, tmp_staging)

    prepared_root = tmp_staging / _PREPARED_SOURCE_SUBPATH
    # Move academic record into a wrong directory.
    correct_path = prepared_root / "academic" / "DP-ACADEMIC-THEORETICAL-V1.json"
    wrong_dir = prepared_root / "legal"
    wrong_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(correct_path, wrong_dir / "DP-ACADEMIC-THEORETICAL-V1.json")
    correct_path.unlink()

    report = validate_diction_staging_package(tmp_staging)
    assert not report.passed, (
        "Expected validation failure because DP-ACADEMIC-THEORETICAL-V1 is in the wrong directory."
    )
    assert any(
        "DP-ACADEMIC-THEORETICAL-V1" in r and "[path-mirror-violation]" in r
        for r in report.failure_reasons
    ), (
        f"Expected [path-mirror-violation] for DP-ACADEMIC-THEORETICAL-V1; got: {report.failure_reasons}"
    )


def test_absent_governed_id_fails_package_validation(tmp_path):
    """Deleting a governed record from the prepared source tree must fail package validation."""
    tmp_staging = tmp_path / "diction_pack"
    shutil.copytree(STAGING_PATH, tmp_staging)

    prepared_root = tmp_staging / _PREPARED_SOURCE_SUBPATH
    (prepared_root / "rural" / "DP-RURAL-MANUAL-LABOR-V1.json").unlink()

    report = validate_diction_staging_package(tmp_staging)
    assert not report.passed
    assert any(
        "DP-RURAL-MANUAL-LABOR-V1" in r and "[missing-artifact]" in r
        for r in report.failure_reasons
    ), (
        f"Expected [missing-artifact] for DP-RURAL-MANUAL-LABOR-V1; got: {report.failure_reasons}"
    )


def test_duplicate_governed_id_fails_package_validation(tmp_path):
    """Placing a second copy of a governed record in the source tree must fail package validation."""
    tmp_staging = tmp_path / "diction_pack"
    shutil.copytree(STAGING_PATH, tmp_staging)

    prepared_root = tmp_staging / _PREPARED_SOURCE_SUBPATH
    original = prepared_root / "military" / "DP-MILITARY-COMMAND-BRIEF-V1.json"
    duplicate_dir = prepared_root / "academic"
    shutil.copy(original, duplicate_dir / "DP-MILITARY-COMMAND-BRIEF-V1.json")

    report = validate_diction_staging_package(tmp_staging)
    assert not report.passed
    assert any(
        "DP-MILITARY-COMMAND-BRIEF-V1" in r and "[duplicate-id]" in r
        for r in report.failure_reasons
    ), (
        f"Expected [duplicate-id] for DP-MILITARY-COMMAND-BRIEF-V1; got: {report.failure_reasons}"
    )


# ---------------------------------------------------------------------------
# Existing regression tests (unchanged)
# ---------------------------------------------------------------------------

def test_reject_word_list_only_diction_records():
    with open(STAGING_PATH / "test_regression_cases.json", "r") as f:
        regressions = json.load(f)

    bad_payload = regressions["bad_word_list_only_record"]["payload"]
    # We need a valid DictionDomainRecord shell to test the validator rules
    # and not just schema validation.
    records = load_staged_records()
    base_record = records[0].model_dump()

    base_record.update(bad_payload)
    bad_record = DictionDomainRecord(**base_record)

    report = validate_diction_pack([bad_record])
    # The current validator logic for Rule 4/5/6 handles word-list-only detection.
    # DP-FAKE-WORDLIST-V1 has weak patterns and lacks control depth.
    assert not report.passed
    assert any("lacks confusable/translate/avoid control depth" in r for r in report.failure_reasons) or \
           any("has weak usage-pattern content" in r for r in report.failure_reasons)


def test_candidate_residue_rejection():
    records = load_staged_records()
    base_record = records[0].model_dump()

    base_record["definition"] = "This is a bakery romcom record that is intentionally long enough to pass schema validation but should be rejected by Rule 18."
    bad_record = DictionDomainRecord(**base_record)

    report = validate_diction_pack([bad_record])
    assert not report.passed
    assert any("bakery-romcom banter residue" in r for r in report.failure_reasons)


def test_overlap_boundary_failure():
    records = load_staged_records()
    # Find two records in the same group and make them identical
    academic = next(r for r in records if r.record_id == "DP-ACADEMIC-THEORETICAL-V1")
    legal = next(r for r in records if r.record_id == "DP-LEGAL-TRIAL-PREP-V1")

    # Make legal record identical to academic record (except ID and domain/subdomain)
    legal_data = academic.model_dump()
    legal_data["record_id"] = "DP-LEGAL-TRIAL-PREP-V1"
    legal_data["domain"] = "legal"
    legal_data["subdomain"] = "trial_prep"

    bad_legal = DictionDomainRecord(**legal_data)

    # Replace the real legal record with the bad one
    bad_records = [r if r.record_id != "DP-LEGAL-TRIAL-PREP-V1" else bad_legal for r in records]

    report = validate_diction_pack(bad_records)
    assert not report.passed
    assert any("Overlap boundary failure in legal/bureaucratic/academic" in r for r in report.failure_reasons)

