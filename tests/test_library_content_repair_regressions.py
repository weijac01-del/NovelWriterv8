from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from novelwriter.library_content import (
    build_repo_library_content,
    validate_promoted_library_outputs,
    validate_repo_library_content,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
REPAIR_REGRESSIONS_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "repair_precedents"
    / "test_regression_cases.json"
)


def _copy_library_repo(tmp_path: Path) -> Path:
    repo_root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "libraries", repo_root / "libraries")
    (repo_root / "content" / "00_governance").mkdir(parents=True, exist_ok=True)
    return repo_root


def _repair_record_path(repo_root: Path, record_id: str) -> Path:
    matches = [
        path
        for path in (repo_root / "libraries" / "repair_precedents").glob(f"**/{record_id}.json")
        if "promoted_runtime" not in path.parts
    ]
    assert len(matches) == 1, f"Expected one repair source file for {record_id}, found {len(matches)}"
    return matches[0]


def test_repair_precedent_staging_regression_case_fails_pipeline_validation(tmp_path: Path) -> None:
    repo_root = _copy_library_repo(tmp_path)
    regressions = json.loads(REPAIR_REGRESSIONS_PATH.read_text(encoding="utf-8"))
    case = regressions["cases"][0]

    for mutated_record in case["records"]:
        path = _repair_record_path(repo_root, mutated_record["record_id"])
        path.write_text(json.dumps(mutated_record, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    report = validate_repo_library_content(repo_root)
    families = {item["family"]: item for item in report["families"]}

    assert families["repair_precedents"]["passed"] is False
    joined = "\n".join(families["repair_precedents"]["failure_reasons"])
    for expected in case["expected_failure_substrings"]:
        assert expected in joined


def test_repair_runtime_regression_case_fails_promoted_validation(tmp_path: Path) -> None:
    repo_root = _copy_library_repo(tmp_path)
    regressions = json.loads(REPAIR_REGRESSIONS_PATH.read_text(encoding="utf-8"))
    runtime_case = regressions["runtime_cases"][0]

    build_repo_library_content(repo_root, governance_root=repo_root / "content" / "00_governance")

    for runtime_record in runtime_case["runtime_records"]:
        runtime_path = (
            repo_root
            / "libraries"
            / "repair_precedents"
            / "promoted_runtime"
            / "repair_precedents"
            / f"{runtime_record['record_id']}.json"
        )
        runtime_path.write_text(
            json.dumps(runtime_record, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    with pytest.raises(RuntimeError, match="stale or incoherent"):
        validate_promoted_library_outputs(repo_root)
