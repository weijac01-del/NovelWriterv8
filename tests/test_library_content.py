from __future__ import annotations

import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from novelwriter.library_content import (
    build_repo_library_content,
    load_promotion_manifest,
    load_runtime_option_payload,
    load_runtime_options_for_family,
    load_source_library_record,
    validate_promoted_library_outputs,
    validate_repo_library_content,
)
from novelwriter.library_content.diction_validator import validate_diction_pack
from novelwriter.library_content.models import DictionDomainRecord, RuntimeOptionRecord, SceneLexiconRecord
from novelwriter.scene_engine import SceneDrafter, load_scene_lexicon

REPO_ROOT = Path(__file__).resolve().parents[1]


def _copy_library_repo(tmp_path: Path) -> Path:
    repo_root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "libraries", repo_root / "libraries")
    (repo_root / "content" / "00_governance").mkdir(parents=True, exist_ok=True)
    return repo_root


def _load_live_diction_records() -> list[DictionDomainRecord]:
    records: list[DictionDomainRecord] = []
    for path in sorted((REPO_ROOT / "libraries" / "editorial_packs" / "diction_pack").glob("*/*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        records.append(DictionDomainRecord.model_validate(payload))
    assert records, (
        "Expected at least one diction record in "
        f"{REPO_ROOT / 'libraries' / 'editorial_packs' / 'diction_pack'}, "
        "but none were loaded."
    )
    return records


def test_scene_lexicon_contract_rejects_thin_records() -> None:
    with pytest.raises(ValidationError):
        SceneLexiconRecord.model_validate(
            {
                "schema_version": "library.scene-lexicon-record.v1",
                "family": "scene_lexicon_pack",
                "record_id": "SLX-THIN-V1",
                "definition": "too thin to count",
                "scene_family": "domestic_private",
                "subtype": "thin_stub",
                "environment_type": "room",
                "narrative_function": "exist",
                "emotional_pressure_profile": {
                    "baseline": "low",
                    "escalation_triggers": ["a"],
                    "release_valves": ["b"],
                },
                "sensory_channels": ["visual"],
                "action_affordances": ["stand"],
                "interaction_affordances": ["talk"],
                "continuity_risks": ["none"],
                "cliche_or_taboo_signals": ["generic"],
                "linked_constructs": [],
                "repair_implication": {
                    "downstream_use": "none",
                    "failure_if_ignored": "none",
                    "repair_guidance": "none",
                },
                "downstream_uses": [{"use_case": "prompt", "guidance": "none"}],
                "support_strength": "high",
                "provenance": {
                    "source": "repo_authored",
                    "rights": "owned",
                    "method": "manual",
                    "source_refs": ["a", "b"],
                    "notes": "thin",
                },
            }
        )


def test_repo_library_validation_reports_all_target_families() -> None:
    report = validate_repo_library_content(REPO_ROOT)
    families = {item["family"]: item for item in report["families"]}
    assert set(families) == {
        "scene_lexicon_pack",
        "diction_pack",
        "voice_pack",
        "phrase_pattern_pack",
        "repair_precedents",
    }
    assert families["scene_lexicon_pack"]["record_count"] == 130
    assert families["diction_pack"]["record_count"] == 22
    assert families["voice_pack"]["record_count"] == 36
    assert families["phrase_pattern_pack"]["record_count"] == 104
    assert families["repair_precedents"]["record_count"] == 60
    assert all(item["passed"] for item in families.values())
    assert all(item["score"]["total"] == 25 for item in families.values())


def test_repo_library_graph_links_resolve_across_all_families() -> None:
    source_roots = [
        REPO_ROOT / "libraries" / "editorial_packs" / "scene_lexicon_pack",
        REPO_ROOT / "libraries" / "editorial_packs" / "diction_pack",
        REPO_ROOT / "libraries" / "editorial_packs" / "voice_pack",
        REPO_ROOT / "libraries" / "editorial_packs" / "phrase_pattern_pack",
        REPO_ROOT / "libraries" / "repair_precedents",
    ]
    record_index: dict[str, str] = {}
    source_files: list[Path] = []
    for root in source_roots:
        for path in root.glob("**/*.json"):
            if "promoted_runtime" in path.parts:
                continue
            payload = json.loads(path.read_text(encoding="utf-8"))
            record_index[payload["record_id"]] = payload["family"]
            source_files.append(path)
    for path in source_files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        for link in payload.get("linked_constructs", []):
            assert link["record_id"] in record_index
            assert record_index[link["record_id"]] == link["family"]


def test_repo_library_validation_fails_on_broken_link(tmp_path: Path) -> None:
    repo_root = _copy_library_repo(tmp_path)
    scene_record = (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "scene_lexicon_pack"
        / "industrial_hazardous"
        / "SLX-INDH-URGENT-INSTRUCTION-V1.json"
    )
    payload = json.loads(scene_record.read_text(encoding="utf-8"))
    payload["linked_constructs"][0]["record_id"] = "PPP-MISSING-LINK-V1"
    scene_record.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    report = validate_repo_library_content(repo_root)
    families = {item["family"]: item for item in report["families"]}
    assert families["scene_lexicon_pack"]["passed"] is False
    assert any(
        "PPP-MISSING-LINK-V1" in reason
        for reason in families["scene_lexicon_pack"]["failure_reasons"]
    )


def test_repo_library_build_emits_manifest_and_runtime_catalog() -> None:
    build_repo_library_content(REPO_ROOT)
    manifest = load_promotion_manifest(REPO_ROOT)
    family_reports = {item["family"]: item for item in manifest["family_reports"]}
    assert family_reports["voice_pack"]["default_record_id"] == "VP-CMD-SIEGE-CAPTAIN-V1"
    assert family_reports["diction_pack"]["default_record_id"] == "DP-MILITARY-COMMAND-BRIEF-V1"
    assert (
        family_reports["scene_lexicon_pack"]["default_record_id"]
        == "SLX-INDH-URGENT-INSTRUCTION-V1"
    )
    assert (
        family_reports["phrase_pattern_pack"]["default_record_id"]
        == "PPP-INSTRUCT-CLOCK-PRESSURE-V1"
    )
    assert family_reports["repair_precedents"]["default_record_id"] == "PREC-CONT-HIGH-PUBLIC-V1"
    assert all(item["promoted"] for item in family_reports.values())

    voice_options = load_runtime_options_for_family("voice_pack", REPO_ROOT)
    assert voice_options
    assert voice_options[0]["id"] == "VP-CMD-SIEGE-CAPTAIN-V1"
    assert voice_options[0]["source_path"].startswith(
        "libraries/editorial_packs/promoted_runtime/voice_pack/"
    )

    scene_payload_path = REPO_ROOT / voice_options[0]["source_path"]
    payload = json.loads(scene_payload_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "library.runtime-option-record.v1"
    assert payload["record_id"] == "VP-CMD-SIEGE-CAPTAIN-V1"


def test_promoted_validation_detects_stale_runtime_outputs_and_catalogs(tmp_path: Path) -> None:
    repo_root = _copy_library_repo(tmp_path)
    build_repo_library_content(repo_root, governance_root=repo_root / "content" / "00_governance")

    promoted_scene = (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "promoted_runtime"
        / "scene_lexicon_pack"
        / "SLX-INDH-URGENT-INSTRUCTION-V1.json"
    )
    promoted_payload = json.loads(promoted_scene.read_text(encoding="utf-8"))
    promoted_payload["summary"] = "stale summary"
    promoted_scene.write_text(
        json.dumps(promoted_payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError, match="stale or incoherent"):
        validate_promoted_library_outputs(repo_root)

    build_repo_library_content(repo_root, governance_root=repo_root / "content" / "00_governance")
    catalog_path = (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "promoted_runtime"
        / "runtime_option_catalog.json"
    )
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    catalog["families"]["voice_pack"]["records"].pop()
    catalog_path.write_text(json.dumps(catalog, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="catalog is stale or inconsistent"):
        validate_promoted_library_outputs(repo_root)


def test_scene_engine_uses_selected_promoted_scene_record() -> None:
    lexicon = load_scene_lexicon("SLX-INDH-URGENT-INSTRUCTION-V1")
    source_record = load_source_library_record(
        "scene_lexicon_pack",
        "SLX-INDH-URGENT-INSTRUCTION-V1",
    )
    assert lexicon["record_id"] == "SLX-INDH-URGENT-INSTRUCTION-V1"
    assert source_record is not None
    assert lexicon["record"]["record_id"] == source_record["record_id"]

    scene = SimpleNamespace(
        word_count_target=900,
        pov_character="Mara",
        setting_snapshot="A furnace catwalk above the sorting line.",
        emotional_state_in="contained",
        emotional_state_out="decisive",
        conflict_type="urgent command conflict",
        scene_objectives=[SimpleNamespace(type="goal", description="stabilize the failing line")],
        pacing_notes="fast, clipped, escalating",
        information_revealed=["the backup valves were sabotaged"],
    )
    prompt = SceneDrafter._build_prompt(scene, {"chapter": "7"}, lexicon)
    assert "Scene lexicon control:" in prompt
    assert "Prioritize sensory channels:" in prompt
    assert "Use action affordances such as:" in prompt
    assert "Continuity risks to preserve:" in prompt


def test_runtime_and_source_record_loaders_normalize_windows_separators(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    runtime_path = (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "promoted_runtime"
        / "voice_pack"
        / "VP-WINDOWS-PATH-V1.json"
    )
    source_path = (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "voice_pack"
        / "commanding"
        / "VP-WINDOWS-PATH-V1.json"
    )
    # Runtime record whose source_record_path uses Windows seps but points to a non-existent source file.
    runtime_path_broken_src = (
        repo_root
        / "libraries"
        / "editorial_packs"
        / "promoted_runtime"
        / "voice_pack"
        / "VP-BROKEN-SRC-V1.json"
    )
    runtime_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_path = repo_root / "libraries" / "editorial_packs" / "promoted_runtime" / "runtime_option_catalog.json"
    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.write_text(
        json.dumps({"record_id": "VP-WINDOWS-PATH-V1"}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    runtime_path.write_text(
        json.dumps(
            {
                "source_record_path": "libraries\\editorial_packs\\voice_pack\\commanding\\VP-WINDOWS-PATH-V1.json"
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    # Windows-sep source_record_path points to a file that does not exist.
    runtime_path_broken_src.write_text(
        json.dumps(
            {
                "source_record_path": "libraries\\editorial_packs\\voice_pack\\commanding\\DOES-NOT-EXIST.json"
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    catalog_path.write_text(
        json.dumps(
            {
                "families": {
                    "voice_pack": {
                        "records": [
                            {
                                "id": "VP-WINDOWS-PATH-V1",
                                "source_path": "libraries\\editorial_packs\\promoted_runtime\\voice_pack\\VP-WINDOWS-PATH-V1.json",
                            },
                            {
                                "id": "VP-BROKEN-SRC-V1",
                                "source_path": "libraries/editorial_packs/promoted_runtime/voice_pack/VP-BROKEN-SRC-V1.json",
                            },
                        ]
                    }
                }
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )

    # Happy path: Windows-sep source_path in the catalog resolves correctly.
    loaded_runtime = load_runtime_option_payload(
        "libraries\\editorial_packs\\promoted_runtime\\voice_pack\\VP-WINDOWS-PATH-V1.json",
        repo_root=repo_root,
    )
    assert loaded_runtime is not None

    # Missing-file contract: Windows-sep path that resolves to nothing still returns None.
    missing_runtime = load_runtime_option_payload(
        "libraries\\editorial_packs\\promoted_runtime\\voice_pack\\DOES-NOT-EXIST.json",
        repo_root=repo_root,
    )
    assert missing_runtime is None

    # Happy path: source-record loader follows Windows-sep source_record_path through real seam.
    loaded_source = load_source_library_record("voice_pack", "VP-WINDOWS-PATH-V1", repo_root=repo_root)
    assert loaded_source == {"record_id": "VP-WINDOWS-PATH-V1"}

    # Missing-file contract: Windows-sep source_record_path pointing to a missing file still returns None.
    missing_source = load_source_library_record("voice_pack", "VP-BROKEN-SRC-V1", repo_root=repo_root)
    assert missing_source is None


def test_repair_precedent_loader_normalizes_windows_separators(tmp_path: Path) -> None:
    """Windows-sep normalization works through the repair_precedents catalog branch."""
    repo_root = tmp_path / "repo"
    runtime_path = (
        repo_root
        / "libraries"
        / "repair_precedents"
        / "promoted_runtime"
        / "repair_precedents"
        / "PREC-WINDOWS-V1.json"
    )
    source_path = (
        repo_root / "libraries" / "repair_precedents" / "high_stakes" / "PREC-WINDOWS-V1.json"
    )
    catalog_path = (
        repo_root
        / "libraries"
        / "repair_precedents"
        / "promoted_runtime"
        / "runtime_option_catalog.json"
    )
    runtime_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_path.parent.mkdir(parents=True, exist_ok=True)

    source_path.write_text(
        json.dumps({"record_id": "PREC-WINDOWS-V1"}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    runtime_path.write_text(
        json.dumps(
            {
                "source_record_path": "libraries\\repair_precedents\\high_stakes\\PREC-WINDOWS-V1.json"
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    catalog_path.write_text(
        json.dumps(
            {
                "families": {
                    "repair_precedents": {
                        "records": [
                            {
                                "id": "PREC-WINDOWS-V1",
                                "source_path": "libraries\\repair_precedents\\promoted_runtime\\repair_precedents\\PREC-WINDOWS-V1.json",
                            }
                        ]
                    }
                }
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )

    loaded_source = load_source_library_record(
        "repair_precedents", "PREC-WINDOWS-V1", repo_root=repo_root
    )
    assert loaded_source == {"record_id": "PREC-WINDOWS-V1"}


def test_diction_validator_rejects_word_list_only_record() -> None:
    base = _load_live_diction_records()[0].model_copy(deep=True)
    base.insider_usage_pattern = ["Use domain terms.", "Use right words.", "Keep it authentic."]
    base.narrator_usage_pattern = ["Use domain terms.", "Use right words.", "Keep it authentic."]
    base.dialogue_usage_pattern = ["Use domain terms.", "Use right words.", "Keep it authentic."]
    base.authenticity_rules = ["Be accurate.", "Sound authentic."]
    report = validate_diction_pack([base])
    assert report.passed is False
    assert any("weak usage-pattern" in reason or "generic authenticity rule" in reason for reason in report.failure_reasons)


def test_diction_validator_rejects_interchangeable_usage_patterns() -> None:
    base = _load_live_diction_records()[0].model_copy(deep=True)
    shared = [
        "Anchor lines to risk and consequence in clear language.",
        "Use one technical term per beat and then translate it.",
        "Avoid empty flourish and keep tone grounded.",
    ]
    base.insider_usage_pattern = list(shared)
    base.narrator_usage_pattern = list(shared)
    base.dialogue_usage_pattern = list(shared)
    report = validate_diction_pack([base])
    assert report.passed is False
    assert any("interchangeable" in reason for reason in report.failure_reasons)


def test_diction_validator_rejects_repair_scaffold_reuse() -> None:
    first, second = _load_live_diction_records()[:2]
    second = second.model_copy(deep=True)
    second.repair_implication = first.repair_implication
    report = validate_diction_pack([first, second])
    assert report.passed is False
    assert any("Repair scaffold reused" in reason for reason in report.failure_reasons)


def test_diction_validator_rejects_downstream_scaffold_reuse() -> None:
    first, second = _load_live_diction_records()[:2]
    second = second.model_copy(deep=True)
    second.downstream_uses = first.downstream_uses
    report = validate_diction_pack([first, second])
    assert report.passed is False
    assert any("Downstream-use guidance scaffold repeated" in reason for reason in report.failure_reasons)


def test_diction_validator_rejects_linked_construct_boilerplate() -> None:
    records = _load_live_diction_records()[:5]
    template_links = records[0].linked_constructs
    mutated: list[DictionDomainRecord] = []
    for record in records:
        cloned = record.model_copy(deep=True)
        cloned.linked_constructs = template_links
        mutated.append(cloned)
    report = validate_diction_pack(mutated)
    assert report.passed is False
    assert any("Linked-construct rationale scaffold reused" in reason for reason in report.failure_reasons)


@pytest.mark.parametrize(
    "record_ids,expected",
    [
        (["DP-LEGAL-TRIAL-PREP-V1", "DP-BUREAUCRATIC-CASEWORK-V1", "DP-ACADEMIC-THEORETICAL-V1"], "legal/bureaucratic/academic"),
        (["DP-MEDICAL-TRIAGE-V1", "DP-MILITARY-COMMAND-BRIEF-V1", "DP-SPECULATIVE-TECHNICAL-V1"], "medical/military/speculative"),
        (["DP-OCCULT-RITUAL-INSTRUCTION-V1", "DP-RELIGIOUS-DEVOTIONAL-V1"], "occult/religious"),
        (["DP-CRIMINAL-STREET-DEAL-V1", "DP-STREET-INFORMAL-POWER-V1"], "criminal/street"),
    ],
)
def test_diction_validator_rejects_overlap_boundary_collapses(record_ids: list[str], expected: str) -> None:
    by_id = {record.record_id: record for record in _load_live_diction_records()}
    selected = [by_id[record_id].model_copy(deep=True) for record_id in record_ids]
    template = selected[0]
    for candidate in selected[1:]:
        candidate.core_terms = list(template.core_terms)
        candidate.support_terms = list(template.support_terms)
        candidate.confusable_terms = list(template.confusable_terms)
        candidate.insider_usage_pattern = list(template.insider_usage_pattern)
        candidate.narrator_usage_pattern = list(template.narrator_usage_pattern)
        candidate.dialogue_usage_pattern = list(template.dialogue_usage_pattern)
    report = validate_diction_pack(selected)
    assert report.passed is False
    assert any(expected in reason for reason in report.failure_reasons)


def test_diction_validator_rejects_generic_runtime_summaries() -> None:
    records = _load_live_diction_records()[:2]
    runtime_records = [
        RuntimeOptionRecord(
            schema_version="library.runtime-option-record.v1",
            family="diction_pack",
            record_id=record.record_id,
            label=record.record_id,
            summary="Keep domain language clear and authentic under pressure.",
            selection_cues=["risk", "jargon", "balanced"],
            coverage_bucket=record.domain,
            support_strength=record.support_strength,
            provenance=record.provenance,
            downstream_uses=["prompt_shaping", "repair"],
            source_record_path="x.json",
        )
        for record in records
    ]
    report = validate_diction_pack(records, runtime_records=runtime_records)
    assert report.passed is False
    assert any("Runtime summary/selection cues are too generic" in reason for reason in report.failure_reasons)
