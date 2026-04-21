from __future__ import annotations

import json
from pathlib import Path

from novelwriter.library_content.models import RepairPrecedentRecord
from novelwriter.library_content.repair_precedent_validator import validate_repair_precedents

REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "repair_precedents"
    / "test_regression_cases.json"
)
MANIFEST_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "repair_precedents"
    / "implementation_manifest.json"
)


def _load_live_records() -> list[RepairPrecedentRecord]:
    records: list[RepairPrecedentRecord] = []
    for path in sorted((REPO_ROOT / "libraries" / "repair_precedents").glob("*/*.json")):
        if "promoted_runtime" in path.parts:
            continue
        records.append(RepairPrecedentRecord.model_validate_json(path.read_text(encoding="utf-8")))
    return records


def test_live_repair_precedent_pack_passes_validator() -> None:
    report = validate_repair_precedents(_load_live_records())
    assert report.passed is True, report.failure_reasons


def test_repair_precedent_regression_fixtures_fail_as_expected() -> None:
    fixtures = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    for case in fixtures["cases"]:
        records = [RepairPrecedentRecord.model_validate(item) for item in case["records"]]
        report = validate_repair_precedents(records)
        assert report.passed is False, case["name"]
        joined = "\n".join(report.failure_reasons)
        for expected in case["expected_failure_substrings"]:
            assert expected in joined, (case["name"], report.failure_reasons)


def test_repair_precedent_manifest_reports_low_remaining_overlap() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    summary = manifest["post_fix_collision_summary"]
    assert summary["same_category_flagged_pairs"] == 0
    assert summary["same_severity_flagged_pairs"] == 0
    assert summary["top_same_category_pair"]["same_category_score"] < 0.31
    assert summary["top_same_severity_pair"]["same_severity_score"] < 0.50
