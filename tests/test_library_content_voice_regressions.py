from __future__ import annotations

import json
import shutil
from pathlib import Path

from novelwriter.library_content import validate_repo_library_content

REPO_ROOT = Path(__file__).resolve().parents[1]
VOICE_REGRESSIONS_PATH = (
    REPO_ROOT
    / "workstreams"
    / "content_substantive_expansion"
    / "starter_wave_candidate_records"
    / "voice_pack"
    / "test_regression_cases.json"
)


def _copy_library_repo(tmp_path: Path) -> Path:
    repo_root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "libraries", repo_root / "libraries")
    (repo_root / "content" / "00_governance").mkdir(parents=True, exist_ok=True)
    return repo_root


def _voice_record_path(repo_root: Path, record_id: str) -> Path:
    matches = list(
        (repo_root / "libraries" / "editorial_packs" / "voice_pack").glob(f"**/{record_id}.json")
    )
    assert len(matches) == 1, f"Expected one voice source file for {record_id}, found {len(matches)}"
    return matches[0]


def test_voice_pack_regression_generation_shell_reuse_fails_pipeline_validation(tmp_path: Path) -> None:
    repo_root = _copy_library_repo(tmp_path)
    regressions = json.loads(VOICE_REGRESSIONS_PATH.read_text(encoding="utf-8"))
    case = regressions["bad_packwide_generation_shell_example"]

    # Historical failure mode: generation guidance shell was reused pack-wide.
    # Pipeline-level assertion here ensures central validation fails when those
    # records also collapse to a single downstream use-case class.
    for record_id in [
        "VP-CMD-FIELD-LEADER-V1",
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "VP-MSC-CULT-V1",
        "VP-MSC-PATRON-V1",
    ]:
        path = _voice_record_path(repo_root, record_id)
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["downstream_uses"] = [
            {"use_case": "controlled_generation", "guidance": case["shell"]},
            {
                "use_case": "controlled_generation",
                "guidance": f"{case['shell']} Mirror-check for {record_id}.",
            },
        ]
        path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    report = validate_repo_library_content(repo_root)
    families = {item["family"]: item for item in report["families"]}

    assert families["voice_pack"]["passed"] is False
    assert any(
        "does not vary downstream use cases" in reason
        for reason in families["voice_pack"]["failure_reasons"]
    )
