from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from novelwriter.web import app as web_app_module

REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE" / "schemas" / "examples"
TRACKER_PATH = REPO_ROOT / "docs" / "status" / "GUARDRAIL_XFAIL_TRACKER.json"


def _tracker() -> dict[str, dict[str, str]]:
    payload = json.loads(TRACKER_PATH.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise RuntimeError("Guardrail tracker file must be a mapping.")
    return payload


def guardrail_xfail(*, file_ref: str, tracker_id: str, reason: str):
    tracker = _tracker()
    if tracker_id not in tracker:
        raise RuntimeError(f"Unknown guardrail tracker_id: {tracker_id}")
    removal_condition = tracker[tracker_id].get("removal_condition", "remove when fixed")
    return pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason=(
            f"Guardrail violation ({tracker_id}) at {file_ref}: {reason}. "
            f"Removal condition: {removal_condition}"
        ),
    )


@pytest.fixture
def web_client(tmp_path: Path) -> TestClient:
    os.environ["NOVELWRITER_QUEUE_MODE"] = "degraded_threadpool"
    web_app_module.CHECKPOINT_DIR = tmp_path / "checkpoints"
    web_app_module.EDITORIAL_DIR = tmp_path / "editorial"
    web_app_module.BENCHMARK_DIR = tmp_path / "benchmarks"
    web_app_module.ARTIFACT_DIR = tmp_path / "artifacts"
    web_app_module.REPO_ROOT = tmp_path
    web_app_module.EXAMPLE_DIR = EXAMPLE_DIR

    web_app_module.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.BENCHMARK_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    return TestClient(web_app_module.create_app())


@pytest.fixture
def corrupt_json_file(tmp_path: Path):
    def _make(path: Path, content: str = "{not-json") -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    return _make
