import gzip
import importlib.util
import json
import re
import sys
from pathlib import Path

ABSTRACTION_ONLY = "abstraction_only"

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = (
    REPO_ROOT
    / "Source Material"
    / "Working"
    / "agent_character_dialogue_batch"
    / "normalize_character_dialogue_batch.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("character_dialogue_batch", SCRIPT_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_json(path: Path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_normalizer_generates_expected_outputs_for_small_fixture(tmp_path):
    module = load_module()
    batch_dir = tmp_path / "agent_character_dialogue_batch"
    raw_dir = batch_dir / "inputs" / "raw"
    raw_dir.mkdir(parents=True)

    write_json(
        raw_dir / "character_codex.json",
        [
            {
                "media_type": "Novel",
                "genre": "Fantasy",
                "character_name": "Captain Mira",
                "media_source": "Skybound",
                "description": "Captain Mira is a strategic leader who protects her crew.",
                "scenario": "Mira guides a frightened recruit through a crisis.",
            }
        ],
    )
    write_json(
        raw_dir / "test_set.json",
        [
            {
                "scenario": "A father quietly confronts his daughter about a rumor.",
                "topic": "family rumor",
                "key_characters": [{"name": "Ada", "motivation": "Protect her secret."}],
                "dialogues": [
                    {"character": "Father", "message": "Please tell me the truth."},
                    {
                        "character": "Ada",
                        "message": "[nervous] I am trying, but it is complicated.",
                    },
                ],
                "speaking_characters_w_env": ["Father", "Ada"],
                "major_characters": ["Father", "Ada"],
                "weight": 1.0,
                "plot": "Father requests honesty; Ada stalls.",
                "character_profiles": {
                    "Father": "A calm but authoritative parent.",
                    "Ada": "An anxious but witty daughter.",
                },
                "book": "Example Book",
                "i_p": 0,
                "i_c": 0,
                "tag": "id",
            }
        ],
    )
    (raw_dir / "train 2.csv").write_text(
        "id,dialogue,summary,topic\n"
        'train_0,"#Person1#: Please sit down.\\n#Person2#: '
        'I think I should explain first.","A meeting begins.","meeting"\n',
        encoding="utf-8",
    )
    (raw_dir / "test 2.csv").write_text(
        "id,dialogue,summary,topic\n"
        'test_0,"#Person1#: We need to move now.\\n#Person2#: '
        'Maybe.","A quick decision.","escape"\n',
        encoding="utf-8",
    )
    (raw_dir / "ood_books_for_coser_models.txt").write_text("Example Book\n", encoding="utf-8")

    original_base = module.BASE_DIR
    original_input = module.INPUT_DIR
    original_normalized = module.NORMALIZED_DIR
    original_evidence = module.EVIDENCE_DIR
    original_bundles = module.BUNDLES_DIR
    module.BASE_DIR = batch_dir
    module.INPUT_DIR = raw_dir
    module.NORMALIZED_DIR = batch_dir / "normalized"
    module.EVIDENCE_DIR = batch_dir / "evidence"
    module.BUNDLES_DIR = batch_dir / "bundles"
    try:
        result = module.normalize_batch(batch_dir)
    finally:
        module.BASE_DIR = original_base
        module.INPUT_DIR = original_input
        module.NORMALIZED_DIR = original_normalized
        module.EVIDENCE_DIR = original_evidence
        module.BUNDLES_DIR = original_bundles

    assert result["validation_errors"] == []
    assert result["raw_counts"]["raw_character_record"] >= 2
    assert result["evidence_counts"]["character_voice_candidate"] >= 2
    assert result["production_manifest_path"] == "production_manifest.json"

    raw_turn_path = batch_dir / "normalized" / "raw_dialogue_turn.jsonl.gz"
    with gzip.open(raw_turn_path, "rt", encoding="utf-8") as handle:
        first_turn = json.loads(next(handle))
    assert first_turn["record_type"] == "raw_dialogue_turn"
    assert "message_hash" in first_turn["raw_payload"]

    voice_candidate_path = batch_dir / "evidence" / "character_voice_candidate.jsonl.gz"
    with gzip.open(voice_candidate_path, "rt", encoding="utf-8") as handle:
        first_voice_candidate = json.loads(next(handle))
    assert first_voice_candidate["allowed_downstream_use"] == ABSTRACTION_ONLY
    assert first_voice_candidate["source_mode"] in {
        "persona_dataset",
        "structured_dialogue_dataset",
        "speaker_tagged_dialogue",
    }
    assert first_voice_candidate["candidate_payload"] == first_voice_candidate["payload"]
    assert first_voice_candidate["notes"]

    voice_bundle_path = batch_dir / "bundles" / "voice_pack_precursor_bundles.json.gz"
    with gzip.open(voice_bundle_path, "rt", encoding="utf-8") as handle:
        voice_bundles = json.load(handle)
    assert voice_bundles
    assert "idiolect_summary" in voice_bundles[0]
    assert "candidate_voice_label" in voice_bundles[0]
    assert voice_bundles[0]["allowed_downstream_use"] == ABSTRACTION_ONLY
    assert voice_bundles[0]["target_later_wave_family"] == "voice_pack"
    assert re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)+", voice_bundles[0]["target_character_id"])

    manifest = json.loads((batch_dir / "batch_manifest.json").read_text(encoding="utf-8"))
    assert manifest["safe_use_posture"]["default_allowed_downstream_use"] == ABSTRACTION_ONLY
    assert set(manifest["outputs_created"].keys()) == {
        "raw_normalized",
        "evidence_candidates",
        "synthesis_bundles",
    }
    assert (
        manifest["outputs_created"]["synthesis_bundles"]["voice_pack_precursor_bundles.json.gz"][
            "target_later_wave_family"
        ]
        == "voice_pack"
    )

    production_manifest = json.loads(
        (batch_dir / "production_manifest.json").read_text(encoding="utf-8")
    )
    assert production_manifest["production_status"] == "canonical_production_ready"
    assert production_manifest["downstream_mappings"]["voice_pack"]["bundle_file"] == (
        "voice_pack_precursor_bundles.json.gz"
    )
    assert production_manifest["intentionally_excluded"]["copied_raw_inputs"]["paths"]

    validation_report = json.loads(
        (batch_dir / "validation_report.json").read_text(encoding="utf-8")
    )
    assert "voice_pack_precursor_bundle" in validation_report["checked_bundle_types"]
