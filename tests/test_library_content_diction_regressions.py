from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from novelwriter.library_content import validate_promoted_library_outputs

REPO_ROOT = Path(__file__).resolve().parents[1]
DICTION_REGRESSIONS_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "diction_pack"
    / "test_regression_cases.json"
)


def _copy_library_repo(tmp_path: Path) -> Path:
    repo_root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "libraries", repo_root / "libraries")
    (repo_root / "content" / "00_governance").mkdir(parents=True, exist_ok=True)
    return repo_root


def _diction_record_path(repo_root: Path, record_id: str) -> Path:
    matches = list(
        (repo_root / "libraries" / "editorial_packs" / "diction_pack").glob(f"**/{record_id}.json")
    )
    assert len(matches) == 1, f"Expected one diction source file for {record_id}, found {len(matches)}"
    return matches[0]


def test_diction_pack_staging_regression_mutation_fails_promoted_validation(tmp_path: Path) -> None:
    repo_root = _copy_library_repo(tmp_path)
    regressions = json.loads(DICTION_REGRESSIONS_PATH.read_text(encoding="utf-8"))
    case = regressions["bad_domain_swapped_downstream_use"]

    # Apply the historical downstream-use shell mutation across governed IDs.
    for record_id in case["records"]:
        path = _diction_record_path(repo_root, record_id)
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["downstream_uses"] = [
            {
                "use_case": "controlled_generation",
                "guidance": case["shell"].replace("DOMAIN", record_id.split("-")[1].lower()),
            },
            {
                "use_case": "controlled_generation",
                "guidance": f"{case['shell']} ({record_id})",
            },
        ]
        path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # Central promoted-output validation must catch this as stale/incoherent.
    with pytest.raises(RuntimeError, match="no longer validates cleanly|stale or incoherent"):
        validate_promoted_library_outputs(repo_root)
