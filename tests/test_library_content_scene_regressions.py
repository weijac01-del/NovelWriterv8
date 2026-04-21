from __future__ import annotations

import json
import shutil
from pathlib import Path

from novelwriter.library_content import validate_repo_library_content

REPO_ROOT = Path(__file__).resolve().parents[1]
SCENE_REGRESSIONS_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "scene_lexicon_pack"
    / "test_regression_cases.json"
)


def _copy_library_repo(tmp_path: Path) -> Path:
    repo_root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "libraries", repo_root / "libraries")
    (repo_root / "content" / "00_governance").mkdir(parents=True, exist_ok=True)
    return repo_root


def _scene_record_path(repo_root: Path, record_id: str) -> Path:
    matches = list(
        (repo_root / "libraries" / "editorial_packs" / "scene_lexicon_pack").glob(
            f"**/{record_id}.json"
        )
    )
    assert len(matches) == 1, f"Expected one scene source file for {record_id}, found {len(matches)}"
    return matches[0]


def test_scene_pack_regression_downstream_shell_reuse_fails_pipeline_validation(tmp_path: Path) -> None:
    repo_root = _copy_library_repo(tmp_path)
    regressions = json.loads(SCENE_REGRESSIONS_PATH.read_text(encoding="utf-8"))
    case = next(item for item in regressions["cases"] if item["id"] == "SLX-REG-006")

    # Historical failure mode: downstream guidance shell reused between a pair.
    # Pipeline-level assertion uses central validation and ensures failure once
    # downstream uses no longer vary by use-case.
    for record_id in case["record_pair"]:
        path = _scene_record_path(repo_root, record_id)
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["downstream_uses"] = [
            {
                "use_case": "controlled_generation",
                "guidance": f"{case['failing_mutation']} ({record_id})",
            },
            {
                "use_case": "controlled_generation",
                "guidance": f"{case['failing_mutation']} verification pass",
            },
        ]
        path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    report = validate_repo_library_content(repo_root)
    families = {item["family"]: item for item in report["families"]}

    assert families["scene_lexicon_pack"]["passed"] is False
    assert any(
        "does not vary downstream use cases" in reason
        for reason in families["scene_lexicon_pack"]["failure_reasons"]
    )
