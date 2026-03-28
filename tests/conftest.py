from __future__ import annotations

import re
from pathlib import Path
from uuid import uuid4

import pytest


_TMP_ROOT = Path(__file__).resolve().parents[1] / ".pytest-fixture-tmp"
_TMP_ROOT.mkdir(parents=True, exist_ok=True)


def _slugify(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")
    return slug or "tmp"


@pytest.fixture
def tmp_path(request: pytest.FixtureRequest) -> Path:
    path = _TMP_ROOT / f"{_slugify(request.node.name)}-{uuid4().hex[:8]}"
    path.mkdir(parents=True, exist_ok=False)
    return path
