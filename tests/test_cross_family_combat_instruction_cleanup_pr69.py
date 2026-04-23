"""Branch-local regression coverage for PR-69 combat-instruction cross-family cleanup."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

SCENE_PATH = REPO_ROOT / "libraries" / "editorial_packs" / "scene_lexicon_pack" / "combat_zone" / "SLX-CMBT-URGENT-INSTRUCTION-V1.json"
DICTION_PATH = REPO_ROOT / "libraries" / "editorial_packs" / "diction_pack" / "military" / "DP-MILITARY-COMMAND-BRIEF-V1.json"
VOICE_PATH = REPO_ROOT / "libraries" / "editorial_packs" / "voice_pack" / "commanding" / "VP-CMD-FIELD-LEADER-V1.json"
PHRASE_PATH = REPO_ROOT / "libraries" / "editorial_packs" / "phrase_pattern_pack" / "instruction_under_urgency" / "PPP-INSTRUCT-CLOCK-PRESSURE-V1.json"
REPAIR_PATH = REPO_ROOT / "libraries" / "repair_precedents" / "scene_pressure_failure" / "PREC-SCENE-HIGH-PUBLIC-V1.json"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _record_index() -> dict[str, Path]:
    roots = [
        REPO_ROOT / "libraries" / "editorial_packs" / "scene_lexicon_pack",
        REPO_ROOT / "libraries" / "editorial_packs" / "diction_pack",
        REPO_ROOT / "libraries" / "editorial_packs" / "voice_pack",
        REPO_ROOT / "libraries" / "editorial_packs" / "phrase_pattern_pack",
        REPO_ROOT / "libraries" / "repair_precedents",
    ]
    out: dict[str, Path] = {}
    for root in roots:
        for path in root.glob("**/*.json"):
            if "promoted_runtime" in path.parts:
                continue
            payload = _load(path)
            out[payload["record_id"]] = path
    return out


def test_pr69_repaired_cross_family_links_exist_and_resolve() -> None:
    scene = _load(SCENE_PATH)
    diction = _load(DICTION_PATH)
    voice = _load(VOICE_PATH)
    phrase = _load(PHRASE_PATH)
    repair = _load(REPAIR_PATH)

    index = _record_index()

    expected_links = [
        (scene, "voice_pack", "VP-CMD-FIELD-LEADER-V1"),
        (diction, "scene_lexicon_pack", "SLX-CMBT-URGENT-INSTRUCTION-V1"),
        (voice, "scene_lexicon_pack", "SLX-CMBT-URGENT-INSTRUCTION-V1"),
        (phrase, "repair_precedents", "PREC-SCENE-HIGH-PUBLIC-V1"),
        (repair, "phrase_pattern_pack", "PPP-INSTRUCT-CLOCK-PRESSURE-V1"),
    ]

    for payload, family, record_id in expected_links:
        assert any(
            link.get("family") == family and link.get("record_id") == record_id
            for link in payload.get("linked_constructs", [])
        ), f"missing link {family}:{record_id} in {payload.get('record_id')}"

    for payload, _, _ in expected_links:
        for link in payload.get("linked_constructs", []):
            target_id = link.get("record_id")
            if target_id:
                assert target_id in index, f"unresolved target {target_id} in {payload.get('record_id')}"
