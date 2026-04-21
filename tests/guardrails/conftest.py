"""Shared fixtures for guardrail tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def temp_data_dir(tmp_path: Path) -> Path:
    """Temporary directory for test data files."""
    # Use tmp_path directly to avoid permission issues on Windows
    return tmp_path


@pytest.fixture
def corrupt_json_file(temp_data_dir: Path) -> Path:
    """Create a file with corrupt JSON content."""
    corrupt_file = temp_data_dir / "corrupt.json"
    corrupt_file.write_text("{invalid json content", encoding="utf-8")
    return corrupt_file


@pytest.fixture
def valid_json_file(temp_data_dir: Path) -> Path:
    """Create a file with valid JSON content."""
    valid_file = temp_data_dir / "valid.json"
    valid_file.write_text('{"key": "value"}', encoding="utf-8")
    return valid_file


@pytest.fixture
def missing_file(temp_data_dir: Path) -> Path:
    """Return a path to a non-existent file."""
    return temp_data_dir / "missing.json"


@pytest.fixture
def partial_corrupt_json_file(temp_data_dir: Path) -> Path:
    """Create a file with partially corrupt JSON (some valid items, some invalid)."""
    partial_file = temp_data_dir / "partial_corrupt.json"
    partial_file.write_text(
        '[{"valid": true}, {"invalid": }]', encoding="utf-8"
    )
    return partial_file


@pytest.fixture
def governance_state_corrupt(temp_data_dir: Path) -> Path:
    """Create a corrupt governance state file."""
    state_file = temp_data_dir / "governance_state.json"
    state_file.write_text('{"dependency_edges": [{"invalid": }]}', encoding="utf-8")
    return state_file


@pytest.fixture
def governance_state_valid(temp_data_dir: Path) -> Path:
    """Create a valid governance state file."""
    state_file = temp_data_dir / "governance_state.json"
    state_file.write_text(
        json.dumps({
            "project_id": "test-project",
            "dependency_edges": [],
            "impact_reports": {},
            "reconcile_records": {},
            "record_meta": {},
        }),
        encoding="utf-8",
    )
    return state_file


@pytest.fixture
def analytics_corrupt(temp_data_dir: Path) -> Path:
    """Create a corrupt analytics file."""
    analytics_file = temp_data_dir / "pipeline_analytics.json"
    analytics_file.write_text('[{"invalid": }]', encoding="utf-8")
    return analytics_file


@pytest.fixture
def analytics_valid(temp_data_dir: Path) -> Path:
    """Create a valid analytics file."""
    analytics_file = temp_data_dir / "pipeline_analytics.json"
    analytics_file.write_text(
        json.dumps([
            {
                "run_id": "test-run",
                "project_id": "test-project",
                "recorded_at": "2024-01-01T00:00:00Z",
                "success": True,
                "total_stages": 1,
                "stages_passed": 1,
                "stages_failed": 0,
                "stage_metrics": [],
            }
        ]),
        encoding="utf-8",
    )
    return analytics_file


@pytest.fixture
def workflow_state_corrupt(temp_data_dir: Path) -> Path:
    """Create a corrupt workflow state file."""
    state_file = temp_data_dir / "workflow-state-test.json"
    state_file.write_text('{"invalid": }', encoding="utf-8")
    return state_file


@pytest.fixture
def workflow_state_valid(temp_data_dir: Path) -> Path:
    """Create a valid workflow state file."""
    state_file = temp_data_dir / "workflow-state-test.json"
    state_file.write_text(
        json.dumps({
            "run_id": "test-run",
            "status": "running",
            "updated_at": "2024-01-01T00:00:00Z",
        }),
        encoding="utf-8",
    )
    return state_file
