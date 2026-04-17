from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
CONTENT_ROOT = REPO_ROOT / "content"
GOVERNANCE_ROOT = CONTENT_ROOT / "00_governance"
PROVENANCE_ROOT = CONTENT_ROOT / "10_provenance"
CANONICAL_ROOT = CONTENT_ROOT / "20_canonical_assets"
CORPUS_ROOT = CONTENT_ROOT / "30_corpus"
RUNTIME_ROOT = CONTENT_ROOT / "40_runtime"
RAW_SOURCE_ROOT = REPO_ROOT / "Source Material" / "Working" / "raw"


TRUNK_DIRS = (
    GOVERNANCE_ROOT,
    PROVENANCE_ROOT,
    CANONICAL_ROOT,
    CORPUS_ROOT,
    RUNTIME_ROOT,
)
