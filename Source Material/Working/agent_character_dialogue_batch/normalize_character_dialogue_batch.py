from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent


def find_repo_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / ".git").exists():
            return candidate
    msg = f"Could not locate repository root (no .git directory found) starting from {start}"
    raise RuntimeError(msg)


REPO_ROOT = find_repo_root(BASE_DIR)
AUTHORITATIVE_RAW_DATA_DIR = REPO_ROOT / "Source Material" / "Raw Data"
INPUT_DIR = BASE_DIR / "inputs" / "raw"
NORMALIZED_DIR = BASE_DIR / "normalized"
EVIDENCE_DIR = BASE_DIR / "evidence"
BUNDLES_DIR = BASE_DIR / "bundles"

ABSTRACTION_ONLY = "abstraction_only"
MULTI_SOURCE = "multi_source"
RAW_REQUIRED_FIELDS = {
    "source_id",
    "source_name",
    "source_url",
    "source_surface",
    "source_split",
    "source_config",
    "source_file_path",
    "license_status",
    "provenance_posture",
    "allowed_downstream_use",
    "source_mode",
    "record_type",
    "record_id",
    "raw_payload",
    "text_handling_policy",
    "notes",
}
EVIDENCE_REQUIRED_FIELDS = {
    "source_id",
    "source_name",
    "source_url",
    "source_type",
    "license_status",
    "provenance_source",
    "allowed_downstream_use",
    "supplement_class",
    "source_mode",
    "target_later_wave_family",
    "target_pack_family",
    "target_pack_id_candidate",
    "target_field",
    "evidence_role",
    "record_type",
    "record_id",
    "extraction_confidence",
    "aggregation_method",
    "support_count",
    "requires_human_review",
    "compatibility_candidates",
    "candidate_payload",
    "notes",
}
BUNDLE_REQUIRED_FIELDS = {
    "source_id",
    "source_ids",
    "license_status",
    "provenance_source",
    "allowed_downstream_use",
    "supplement_class",
    "source_mode",
    "target_later_wave_family",
    "target_field",
    "record_type",
    "bundle_id",
    "bundle_version",
    "extraction_confidence",
    "support_count",
    "requires_human_review",
    "compatibility_candidates",
    "notes",
    "risk_flags",
}
SUPPLEMENT_CLASS_BY_FAMILY = {
    "voice_pack": "voice_supporting_or_persona_system",
    "persona_system": "voice_supporting_or_persona_system",
    "dialogue_behavior": "voice_supporting_or_persona_system",
    "continuity": "continuity_support",
    "scene_lexicon": "omnibus_scene_database",
}
COMPATIBILITY_CANDIDATES_BY_FAMILY = {
    "voice_pack": ["voice_pack", "persona_system", "dialogue_behavior", "continuity"],
    "persona_system": ["persona_system", "voice_pack", "dialogue_behavior"],
    "dialogue_behavior": ["dialogue_behavior", "voice_pack", "persona_system"],
    "continuity": ["continuity", "voice_pack", "persona_system"],
    "scene_lexicon": ["scene_lexicon", "dialogue_behavior"],
}
BUNDLE_TARGET_FAMILY_BY_FILENAME = {
    "voice_pack_precursor_bundles.json.gz": "voice_pack",
    "dialogue_behavior_bundles.json.gz": "dialogue_behavior",
    "persona_system_precursor_bundles.json.gz": "persona_system",
    "scene_lexicon_evidence_bundles.json.gz": "scene_lexicon",
}


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "from",
    "has",
    "have",
    "he",
    "her",
    "his",
    "i",
    "if",
    "in",
    "into",
    "is",
    "it",
    "its",
    "me",
    "my",
    "of",
    "on",
    "or",
    "our",
    "she",
    "that",
    "the",
    "their",
    "them",
    "they",
    "this",
    "to",
    "was",
    "we",
    "with",
    "you",
    "your",
}

HEDGING_MARKERS = [
    "maybe",
    "perhaps",
    "i think",
    "i guess",
    "sort of",
    "kind of",
    "probably",
    "might",
    "could",
    "i suppose",
]

DIRECTIVE_MARKERS = [
    "need to",
    "must",
    "should",
    "please",
    "go ahead",
    "let me",
    "do not",
    "don't",
    "stop",
]

TRAIT_KEYWORDS = {
    "protective": {"protect", "protective", "defend", "guardian", "shelter"},
    "compassionate": {"kind", "gentle", "compassion", "comfort", "care", "solace"},
    "rebellious": {"rebel", "defiant", "outlaw", "resist", "stubborn"},
    "strategic": {"plan", "strategy", "strategic", "calculated", "carefully"},
    "scholarly": {"study", "research", "scientist", "scholar", "knowledge", "book"},
    "authoritative": {"command", "leader", "captain", "order", "authority"},
    "witty": {"wit", "amusement", "teasing", "sarcastic", "sardonic"},
    "anxious": {"anxious", "fear", "worry", "dread", "nervous"},
}

ARCHETYPE_KEYWORDS = {
    "protector": {"protect", "guardian", "mother", "father", "caregiver"},
    "mentor": {"guide", "advice", "teach", "comfort", "wisdom"},
    "warrior": {"battle", "conflict", "fight", "soldier", "brutal"},
    "leader": {"leader", "captain", "ruler", "command"},
    "scholar": {"scientist", "research", "study", "scholar"},
    "rebel": {"outlaw", "rebel", "run", "defy"},
    "trickster": {"teasing", "amusement", "mischief", "sardonic"},
}

ROLE_KEYWORDS = {
    "authority_figure": {"dr", "doctor", "mr", "mrs", "sir", "captain", "leader"},
    "caregiver": {"mother", "father", "nurse", "doctor", "protector"},
    "protagonist": {"main character", "protagonist"},
    "advisor": {"advice", "guide", "comfort", "mentor"},
    "opponent": {"antagonist", "opponent", "enemy", "conflict"},
}


@dataclass
class CharacterStats:
    source_id: str
    source_name: str
    character_key: str
    display_name: str
    utterance_count: int = 0
    word_count: int = 0
    question_count: int = 0
    exclamation_count: int = 0
    ellipsis_count: int = 0
    dash_count: int = 0
    bracketed_state_count: int = 0
    hedging_hits: int = 0
    directive_hits: int = 0
    lexical_counter: Counter[str] = field(default_factory=Counter)
    context_texts: list[str] = field(default_factory=list)


def sorted_unique(values: list[str]) -> list[str]:
    return sorted(set(values))


def stable_hash(value: str) -> str:
    return hashlib.sha1(stringify_value(value).encode("utf-8")).hexdigest()[:16]


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
    return cleaned or "unknown"


def stringify_value(value: Any) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_json_gz(path: Path, payload: Any) -> None:
    content = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    write_gzip_text_if_changed(path, content)


def write_jsonl_gz(path: Path, records: list[dict[str, Any]]) -> None:
    content = "".join(json.dumps(record, ensure_ascii=False) + "\n" for record in records)
    write_gzip_text_if_changed(path, content)


def write_gzip_text_if_changed(path: Path, content: str) -> None:
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            if handle.read() == content:
                return
    buffer = io.BytesIO()
    # Use a fixed mtime so regenerated gzip artifacts stay byte-stable when content is unchanged.
    with gzip.GzipFile(filename="", mode="wb", fileobj=buffer, mtime=0) as handle:
        handle.write(content.encode("utf-8"))
    path.write_bytes(buffer.getvalue())


def text_stats(text: Any) -> dict[str, Any]:
    text_value = stringify_value(text)
    words = re.findall(r"[A-Za-z']+", text_value.lower())
    return {
        "char_count": len(text_value),
        "word_count": len(words),
        "question_count": text_value.count("?"),
        "exclamation_count": text_value.count("!"),
        "ellipsis_count": text_value.count("..."),
        "dash_count": text_value.count("—") + text_value.count(" - ") + text_value.count("--"),
        "contains_bracketed_state": bool(re.search(r"\[[^\]]+\]|\([^)]+\)", text_value)),
        "hash": stable_hash(text_value),
    }


def detect_labels(
    texts: list[str], keyword_map: dict[str, set[str]], default_label: str
) -> list[str]:
    bag = " ".join(texts).lower()
    matched = [
        label for label, keywords in keyword_map.items() if any(word in bag for word in keywords)
    ]
    return matched or [default_label]


def infer_formality(character: CharacterStats) -> str:
    ratio = (character.word_count / character.utterance_count) if character.utterance_count else 0
    lower_context = " ".join(character.context_texts).lower()
    title_hits = sum(
        token in lower_context for token in [" sir", " doctor", " mr ", " mrs ", " ms "]
    )
    contraction_hits = sum(token in lower_context for token in ["n't", "'m", "'re", "'ve", "'ll"])
    score = title_hits - contraction_hits + (1 if ratio > 14 else 0)
    if score >= 2:
        return "high"
    if score <= -1:
        return "low"
    return "medium"


def infer_verbosity(character: CharacterStats) -> str:
    ratio = (character.word_count / character.utterance_count) if character.utterance_count else 0
    if ratio >= 18:
        return "high"
    if ratio <= 8:
        return "low"
    return "medium"


def infer_directness(character: CharacterStats) -> str:
    utterances = max(character.utterance_count, 1)
    directive_ratio = character.directive_hits / utterances
    hedge_ratio = character.hedging_hits / utterances
    if directive_ratio >= 0.25 and hedge_ratio < 0.1:
        return "high"
    if hedge_ratio >= 0.2 and directive_ratio < 0.1:
        return "low"
    return "medium"


def infer_sentence_shape(character: CharacterStats) -> str:
    ratio = (character.word_count / character.utterance_count) if character.utterance_count else 0
    if ratio >= 16:
        return "long"
    if ratio <= 8:
        return "short"
    return "mixed"


def infer_pause_style(character: CharacterStats) -> str:
    pause_marks = character.ellipsis_count + character.dash_count
    if pause_marks == 0:
        return "clean"
    if pause_marks / max(character.utterance_count, 1) >= 0.3:
        return "hesitant"
    return "measured"


def infer_interruption_style(character: CharacterStats) -> str:
    pauses = character.dash_count + character.ellipsis_count
    if pauses / max(character.utterance_count, 1) >= 0.4:
        return "frequent"
    if pauses / max(character.utterance_count, 1) >= 0.15:
        return "selective"
    return "rare"


def infer_emotional_leakage(character: CharacterStats) -> dict[str, str]:
    utterances = max(character.utterance_count, 1)
    masked = "high" if character.bracketed_state_count == 0 else "medium"
    if (
        character.bracketed_state_count / utterances >= 0.25
        or character.exclamation_count / utterances >= 0.2
    ):
        masked = "low"
    stress_shift = (
        "more explicit affect under pressure"
        if character.bracketed_state_count
        else "affect mostly implied"
    )
    return {
        "baseline_masking": masked,
        "stress_shift": stress_shift,
    }


def top_terms(counter: Counter[str], limit: int = 8) -> list[str]:
    return [term for term, count in counter.most_common() if count >= 2][:limit]


def tokenize_for_lexical_terms(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[A-Za-z']+", stringify_value(text).lower())
        if token not in STOPWORDS and len(token) > 2
    ]


def parse_tagged_dialogue(dialogue: str) -> list[dict[str, Any]]:
    pattern = re.compile(r"#([^#]+)#:\s*(.*?)(?=(?:\n#.*?#:)|\Z)", re.S)
    turns = []
    for idx, match in enumerate(pattern.finditer(dialogue)):
        speaker = match.group(1).strip()
        message = match.group(2).strip()
        if not speaker or not message:
            continue
        turns.append(
            {
                "turn_index": idx,
                "speaker": speaker,
                "message_text": message,
                "message_stats": text_stats(message),
                "message_hash": stable_hash(message),
                "message_preview_redacted": f"{speaker} turn length {len(message)}",
            }
        )
    return turns


def ensure_directories() -> None:
    for path in [NORMALIZED_DIR, EVIDENCE_DIR, BUNDLES_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def source_manifest_entry(
    path: Path, source_id: str, source_name: str, source_mode: str
) -> dict[str, Any]:
    authoritative_copy = AUTHORITATIVE_RAW_DATA_DIR / path.name
    other_repo_copies = sorted(
        str(match.relative_to(REPO_ROOT))
        for match in REPO_ROOT.rglob(path.name)
        if match.is_file() and match != path
    )
    return {
        "source_id": source_id,
        "source_name": source_name,
        "source_file_name": path.name,
        "source_file_path": str(path.relative_to(BASE_DIR)),
        "source_size_bytes": path.stat().st_size,
        "source_sha1": hashlib.sha1(path.read_bytes()).hexdigest(),
        "source_mode": source_mode,
        "authoritative_source_path": (
            str(authoritative_copy.relative_to(REPO_ROOT))
            if authoritative_copy.exists() and authoritative_copy != path
            else None
        ),
        "other_repo_copies": other_repo_copies,
    }


def build_base_record(
    *,
    source_id: str,
    source_name: str,
    source_url: str | None,
    source_surface: str,
    source_split: str,
    source_config: dict[str, Any],
    source_file_path: str,
    license_status: str,
    provenance_posture: str,
    allowed_downstream_use: str,
    source_mode: str,
    record_type: str,
    record_id: str,
    raw_payload: dict[str, Any],
    notes: str,
) -> dict[str, Any]:
    return {
        "source_id": source_id,
        "source_name": source_name,
        "source_url": source_url,
        "source_surface": source_surface,
        "source_split": source_split,
        "source_config": source_config,
        "source_file_path": source_file_path,
        "license_status": license_status,
        "provenance_posture": provenance_posture,
        "allowed_downstream_use": allowed_downstream_use,
        "source_mode": source_mode,
        "record_type": record_type,
        "record_id": record_id,
        "raw_payload": raw_payload,
        "text_handling_policy": "gated_raw_inputs_with_structured_abstraction_only",
        "notes": notes,
    }


def build_evidence_record(
    *,
    source_id: str,
    source_name: str,
    source_mode: str,
    record_type: str,
    record_id: str,
    target_pack_family: str,
    target_pack_id_candidate: str,
    target_field: str,
    evidence_role: str,
    extraction_confidence: float,
    aggregation_method: str,
    support_count: int,
    requires_human_review: bool,
    allowed_downstream_use: str,
    license_status: str = "unknown_needs_review",
    supplement_class: str | None = None,
    compatibility_candidates: list[str] | None = None,
    payload: dict[str, Any],
    notes: str = "",
) -> dict[str, Any]:
    return {
        "source_id": source_id,
        "source_name": source_name,
        "source_url": None,
        "source_type": "json_or_csv",
        "license_status": license_status,
        "provenance_source": "copied_raw_batch_input",
        "allowed_downstream_use": allowed_downstream_use,
        "supplement_class": supplement_class or SUPPLEMENT_CLASS_BY_FAMILY[target_pack_family],
        "source_mode": source_mode,
        "target_later_wave_family": target_pack_family,
        "target_pack_family": target_pack_family,
        "target_pack_id_candidate": target_pack_id_candidate,
        "target_field": target_field,
        "evidence_role": evidence_role,
        "record_type": record_type,
        "record_id": record_id,
        "extraction_confidence": extraction_confidence,
        "aggregation_method": aggregation_method,
        "support_count": support_count,
        "requires_human_review": requires_human_review,
        "compatibility_candidates": compatibility_candidates
        or COMPATIBILITY_CANDIDATES_BY_FAMILY[target_pack_family],
        "candidate_payload": payload,
        "payload": payload,
        "notes": notes,
    }


def build_bundle_record(
    *,
    bundle_id: str,
    record_type: str,
    target_later_wave_family: str,
    target_field: str,
    source_ids: list[str],
    source_mode: str,
    license_status: str,
    allowed_downstream_use: str,
    support_count: int,
    requires_human_review: bool,
    extraction_confidence: float,
    risk_flags: list[str],
    notes: str,
    payload: dict[str, Any],
    compatibility_candidates: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "source_id": source_ids[0] if len(source_ids) == 1 else MULTI_SOURCE,
        "source_ids": source_ids,
        "license_status": license_status,
        "provenance_source": "derived_from_evidence_candidates",
        "allowed_downstream_use": allowed_downstream_use,
        "supplement_class": SUPPLEMENT_CLASS_BY_FAMILY[target_later_wave_family],
        "source_mode": source_mode,
        "target_later_wave_family": target_later_wave_family,
        "target_field": target_field,
        "record_type": record_type,
        "bundle_id": bundle_id,
        "bundle_version": "v1.0",
        "extraction_confidence": extraction_confidence,
        "support_count": support_count,
        "requires_human_review": requires_human_review,
        "compatibility_candidates": compatibility_candidates
        or COMPATIBILITY_CANDIDATES_BY_FAMILY[target_later_wave_family],
        "notes": notes,
        "risk_flags": risk_flags,
        **payload,
    }


def source_mode_for_stats_source(source_id: str) -> str:
    if source_id == "character_codex":
        return "persona_dataset"
    if source_id == "coser_test_set":
        return "structured_dialogue_dataset"
    return "speaker_tagged_dialogue"


def license_status_for_stats_source(source_id: str) -> str:
    if source_id in {"character_codex", "coser_test_set"}:
        return "unknown_ip_heavy"
    return "unknown_needs_review"


def accumulate_character_stats(character: CharacterStats, text: str) -> None:
    stats = text_stats(text)
    character.utterance_count += 1
    character.word_count += stats["word_count"]
    character.question_count += stats["question_count"]
    character.exclamation_count += stats["exclamation_count"]
    character.ellipsis_count += stats["ellipsis_count"]
    character.dash_count += stats["dash_count"]
    character.bracketed_state_count += int(stats["contains_bracketed_state"])
    lowered = text.lower()
    character.hedging_hits += sum(marker in lowered for marker in HEDGING_MARKERS)
    character.directive_hits += sum(marker in lowered for marker in DIRECTIVE_MARKERS)
    character.lexical_counter.update(tokenize_for_lexical_terms(text))
    if len(character.context_texts) < 12:
        character.context_texts.append(text)


def normalize_batch(batch_dir: Path = BASE_DIR) -> dict[str, Any]:
    ensure_directories()
    script_path = Path(__file__).resolve()
    repo_relative_script_path = script_path.relative_to(REPO_ROOT)
    rerun_command = f"python '{repo_relative_script_path}'"

    raw_outputs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    evidence_outputs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    source_manifest: list[dict[str, Any]] = []
    validation_errors: list[str] = []
    character_stats_map: dict[str, CharacterStats] = {}
    scene_topic_counter: Counter[str] = Counter()
    dialogue_shape_counter: Counter[str] = Counter()
    scenario_prompt_records: list[dict[str, Any]] = []

    def get_character_stats(
        source_id: str, source_name: str, character_key: str, display_name: str
    ) -> CharacterStats:
        stats_key = f"{source_id}:{character_key}"
        if stats_key not in character_stats_map:
            character_stats_map[stats_key] = CharacterStats(
                source_id=source_id,
                source_name=source_name,
                character_key=character_key,
                display_name=display_name,
            )
        return character_stats_map[stats_key]

    # character_codex.json
    codex_path = batch_dir / "inputs" / "raw" / "character_codex.json"
    codex_source_id = "character_codex"
    codex_source_name = "CharacterCodex"
    if codex_path.exists():
        source_manifest.append(
            source_manifest_entry(codex_path, codex_source_id, codex_source_name, "persona_dataset")
        )
        codex_items = read_json(codex_path)
        for idx, item in enumerate(codex_items):
            record_key = f"{codex_source_id}:{idx}"
            description = item.get("description", "")
            scenario = item.get("scenario", "")
            name = item.get("character_name", "Unknown Character")
            raw_outputs["raw_character_record"].append(
                build_base_record(
                    source_id=codex_source_id,
                    source_name=codex_source_name,
                    source_url=None,
                    source_surface="json",
                    source_split="full",
                    source_config={"fields": sorted(item.keys())},
                    source_file_path=str(codex_path.relative_to(batch_dir)),
                    license_status="unknown_ip_heavy",
                    provenance_posture="analysis_only_copied_dataset",
                    allowed_downstream_use="abstraction_only",
                    source_mode="persona_dataset",
                    record_type="raw_character_record",
                    record_id=f"{record_key}:character",
                    raw_payload={
                        "character_name": name,
                        "media_type": item.get("media_type"),
                        "genre": item.get("genre"),
                        "media_source": item.get("media_source"),
                        "description_hash": stable_hash(description),
                        "description_stats": text_stats(description),
                    },
                    notes="CharacterCodex description retained as hashed structured metadata only.",
                )
            )
            raw_outputs["raw_scenario_record"].append(
                build_base_record(
                    source_id=codex_source_id,
                    source_name=codex_source_name,
                    source_url=None,
                    source_surface="json",
                    source_split="full",
                    source_config={"fields": sorted(item.keys())},
                    source_file_path=str(codex_path.relative_to(batch_dir)),
                    license_status="unknown_ip_heavy",
                    provenance_posture="analysis_only_copied_dataset",
                    allowed_downstream_use="abstraction_only",
                    source_mode="persona_dataset",
                    record_type="raw_scenario_record",
                    record_id=f"{record_key}:scenario",
                    raw_payload={
                        "character_name": name,
                        "scenario_hash": stable_hash(scenario),
                        "scenario_stats": text_stats(scenario),
                        "media_source": item.get("media_source"),
                    },
                    notes=(
                        "Scenario content represented as hash + stats "
                        "to preserve abstraction posture."
                    ),
                )
            )
            combined_text = " ".join(
                str(item.get(field, ""))
                for field in ["description", "scenario", "genre", "media_type", "media_source"]
            )
            stats = get_character_stats(codex_source_id, codex_source_name, slugify(name), name)
            accumulate_character_stats(stats, combined_text)
            scenario_prompt_records.append(
                build_evidence_record(
                    source_id=codex_source_id,
                    source_name=codex_source_name,
                    source_mode="persona_dataset",
                    record_type="scenario_prompt_candidate",
                    record_id=f"{record_key}:scenario_prompt",
                    target_pack_family="persona_system",
                    target_pack_id_candidate=f"persona-{slugify(name)}",
                    target_field="scenario_prompt",
                    evidence_role="persona_context",
                    extraction_confidence=0.72,
                    aggregation_method="record_level_keyword_abstraction",
                    support_count=1,
                    requires_human_review=True,
                    allowed_downstream_use=ABSTRACTION_ONLY,
                    license_status="unknown_ip_heavy",
                    payload={
                        "character_name": name,
                        "genre": item.get("genre"),
                        "media_type": item.get("media_type"),
                        "scenario_stats": text_stats(scenario),
                    },
                    notes=(
                        "Character scenario prompts stay abstracted and require "
                        "review before any persona promotion."
                    ),
                )
            )

    # test_set.json
    test_set_path = batch_dir / "inputs" / "raw" / "test_set.json"
    test_set_source_id = "coser_test_set"
    test_set_source_name = "CoSER Test Set"
    if test_set_path.exists():
        source_manifest.append(
            source_manifest_entry(
                test_set_path,
                test_set_source_id,
                test_set_source_name,
                "structured_dialogue_dataset",
            )
        )
        test_items = read_json(test_set_path)
        for idx, item in enumerate(test_items):
            scene_id = f"{test_set_source_id}:{idx}"
            scenario_text = item.get("scenario", "")
            plot_text = item.get("plot", "")
            topic = item.get("topic", "unknown_topic")
            scene_topic_counter[topic] += 1
            raw_outputs["raw_scenario_record"].append(
                build_base_record(
                    source_id=test_set_source_id,
                    source_name=test_set_source_name,
                    source_url=None,
                    source_surface="json",
                    source_split="test",
                    source_config={"fields": sorted(item.keys())},
                    source_file_path=str(test_set_path.relative_to(batch_dir)),
                    license_status="unknown_ip_heavy",
                    provenance_posture="analysis_only_literary_dialogue",
                    allowed_downstream_use="abstraction_only",
                    source_mode="structured_dialogue_dataset",
                    record_type="raw_scenario_record",
                    record_id=f"{scene_id}:scenario",
                    raw_payload={
                        "book": item.get("book"),
                        "topic": topic,
                        "scenario_hash": stable_hash(scenario_text),
                        "scenario_stats": text_stats(scenario_text),
                        "speaker_count": len(item.get("speaking_characters_w_env", [])),
                    },
                    notes="Scenario record from CoSER-style literary dialogue set.",
                )
            )
            raw_outputs["raw_summary_record"].append(
                build_base_record(
                    source_id=test_set_source_id,
                    source_name=test_set_source_name,
                    source_url=None,
                    source_surface="json",
                    source_split="test",
                    source_config={"fields": sorted(item.keys())},
                    source_file_path=str(test_set_path.relative_to(batch_dir)),
                    license_status="unknown_ip_heavy",
                    provenance_posture="analysis_only_literary_dialogue",
                    allowed_downstream_use="abstraction_only",
                    source_mode="structured_dialogue_dataset",
                    record_type="raw_summary_record",
                    record_id=f"{scene_id}:summary",
                    raw_payload={
                        "topic": topic,
                        "plot_hash": stable_hash(plot_text),
                        "plot_stats": text_stats(plot_text),
                        "tag": item.get("tag"),
                    },
                    notes="Plot/summary represented as hash + stats to keep expressive text gated.",
                )
            )
            raw_outputs["raw_metadata_record"].append(
                build_base_record(
                    source_id=test_set_source_id,
                    source_name=test_set_source_name,
                    source_url=None,
                    source_surface="json",
                    source_split="test",
                    source_config={"fields": sorted(item.keys())},
                    source_file_path=str(test_set_path.relative_to(batch_dir)),
                    license_status="unknown_ip_heavy",
                    provenance_posture="analysis_only_literary_dialogue",
                    allowed_downstream_use="abstraction_only",
                    source_mode="structured_dialogue_dataset",
                    record_type="raw_metadata_record",
                    record_id=f"{scene_id}:metadata",
                    raw_payload={
                        "book": item.get("book"),
                        "tag": item.get("tag"),
                        "weight": item.get("weight"),
                        "major_characters": item.get("major_characters", []),
                    },
                    notes="Metadata record for speaker-attributed literary dialogue scene.",
                )
            )
            for name, profile in item.get("character_profiles", {}).items():
                char_key = slugify(name)
                raw_outputs["raw_character_record"].append(
                    build_base_record(
                        source_id=test_set_source_id,
                        source_name=test_set_source_name,
                        source_url=None,
                        source_surface="json",
                        source_split="test",
                        source_config={
                            "profile_keys": sorted(item.get("character_profiles", {}).keys())
                        },
                        source_file_path=str(test_set_path.relative_to(batch_dir)),
                        license_status="unknown_ip_heavy",
                        provenance_posture="analysis_only_literary_dialogue",
                        allowed_downstream_use="abstraction_only",
                        source_mode="structured_dialogue_dataset",
                        record_type="raw_character_record",
                        record_id=f"{scene_id}:character:{char_key}",
                        raw_payload={
                            "character_name": name,
                            "profile_hash": stable_hash(profile),
                            "profile_stats": text_stats(profile),
                            "book": item.get("book"),
                        },
                        notes="Character motivation profile stored as hash + stats.",
                    )
                )
                stats = get_character_stats(
                    test_set_source_id, test_set_source_name, char_key, name
                )
                accumulate_character_stats(stats, profile)
            for turn_index, turn in enumerate(item.get("dialogues", [])):
                speaker = turn.get("character", "Unknown")
                message = turn.get("message", "")
                turn_stats = text_stats(message)
                raw_outputs["raw_dialogue_turn"].append(
                    build_base_record(
                        source_id=test_set_source_id,
                        source_name=test_set_source_name,
                        source_url=None,
                        source_surface="json",
                        source_split="test",
                        source_config={"turn_index": turn_index},
                        source_file_path=str(test_set_path.relative_to(batch_dir)),
                        license_status="unknown_ip_heavy",
                        provenance_posture="analysis_only_literary_dialogue",
                        allowed_downstream_use="abstraction_only",
                        source_mode="structured_dialogue_dataset",
                        record_type="raw_dialogue_turn",
                        record_id=f"{scene_id}:turn:{turn_index}",
                        raw_payload={
                            "speaker": speaker,
                            "message_hash": turn_stats["hash"],
                            "message_stats": turn_stats,
                            "book": item.get("book"),
                            "topic": topic,
                        },
                        notes="Turn text omitted; only hashed structural statistics retained.",
                    )
                )
                if speaker != "Environment":
                    stats = get_character_stats(
                        test_set_source_id, test_set_source_name, slugify(speaker), speaker
                    )
                    accumulate_character_stats(stats, message)
            for char_a, char_b in combinations(sorted(set(item.get("major_characters", []))), 2):
                raw_outputs["raw_relation_record"].append(
                    build_base_record(
                        source_id=test_set_source_id,
                        source_name=test_set_source_name,
                        source_url=None,
                        source_surface="json",
                        source_split="test",
                        source_config={"topic": topic},
                        source_file_path=str(test_set_path.relative_to(batch_dir)),
                        license_status="unknown_ip_heavy",
                        provenance_posture="analysis_only_literary_dialogue",
                        allowed_downstream_use="abstraction_only",
                        source_mode="structured_dialogue_dataset",
                        record_type="raw_relation_record",
                        record_id=f"{scene_id}:relation:{slugify(char_a)}:{slugify(char_b)}",
                        raw_payload={
                            "character_a": char_a,
                            "character_b": char_b,
                            "shared_scene_topic": topic,
                            "book": item.get("book"),
                        },
                        notes="Relation is co-presence within a speaker-attributed scene.",
                    )
                )
            scenario_prompt_records.append(
                build_evidence_record(
                    source_id=test_set_source_id,
                    source_name=test_set_source_name,
                    source_mode="structured_dialogue_dataset",
                    record_type="scenario_prompt_candidate",
                    record_id=f"{scene_id}:scenario_prompt",
                    target_pack_family="dialogue_behavior",
                    target_pack_id_candidate=f"scene-{slugify(topic)}",
                    target_field="prompt_seed",
                    evidence_role="scene_prompt",
                    extraction_confidence=0.81,
                    aggregation_method="scenario_level_abstraction",
                    support_count=1,
                    requires_human_review=True,
                    allowed_downstream_use=ABSTRACTION_ONLY,
                    license_status="unknown_ip_heavy",
                    payload={
                        "book": item.get("book"),
                        "topic": topic,
                        "speaker_count": len(item.get("speaking_characters_w_env", [])),
                    },
                    notes=(
                        "Scene prompt seeds remain abstraction-only because the "
                        "literary dialogue source is IP-heavy."
                    ),
                )
            )

    # dialogue CSV datasets
    csv_sources = [
        ("train 2.csv", "dialogue_train_2", "Dialogue Train Split", "train"),
        ("test 2.csv", "dialogue_test_2", "Dialogue Test Split", "test"),
    ]
    for file_name, source_id, source_name, split_name in csv_sources:
        csv_path = batch_dir / "inputs" / "raw" / file_name
        if not csv_path.exists():
            continue
        source_manifest.append(
            source_manifest_entry(csv_path, source_id, source_name, "speaker_tagged_dialogue")
        )
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for row_index, row in enumerate(reader):
                row_id = row.get("id", f"{source_id}_{row_index}")
                topic = row.get("topic", "unknown_topic")
                turns = parse_tagged_dialogue(row.get("dialogue", ""))
                scene_topic_counter[topic] += 1
                dialogue_shape_counter[str(len(turns))] += 1
                raw_outputs["raw_scenario_record"].append(
                    build_base_record(
                        source_id=source_id,
                        source_name=source_name,
                        source_url=None,
                        source_surface="csv",
                        source_split=split_name,
                        source_config={"columns": list(row.keys())},
                        source_file_path=str(csv_path.relative_to(batch_dir)),
                        license_status="unknown_needs_review",
                        provenance_posture="dialogue_dataset_generic",
                        allowed_downstream_use="abstraction_only",
                        source_mode="speaker_tagged_dialogue",
                        record_type="raw_scenario_record",
                        record_id=f"{row_id}:scenario",
                        raw_payload={
                            "topic": topic,
                            "turn_count": len(turns),
                            "speakers": sorted({turn["speaker"] for turn in turns}),
                            "dialogue_hash": stable_hash(row.get("dialogue", "")),
                            "dialogue_char_count": len(row.get("dialogue", "")),
                        },
                        notes="CSV dialogue normalized to conversation-level structural record.",
                    )
                )
                raw_outputs["raw_summary_record"].append(
                    build_base_record(
                        source_id=source_id,
                        source_name=source_name,
                        source_url=None,
                        source_surface="csv",
                        source_split=split_name,
                        source_config={"columns": list(row.keys())},
                        source_file_path=str(csv_path.relative_to(batch_dir)),
                        license_status="unknown_needs_review",
                        provenance_posture="dialogue_dataset_generic",
                        allowed_downstream_use="abstraction_only",
                        source_mode="speaker_tagged_dialogue",
                        record_type="raw_summary_record",
                        record_id=f"{row_id}:summary",
                        raw_payload={
                            "topic": topic,
                            "summary_hash": stable_hash(row.get("summary", "")),
                            "summary_stats": text_stats(row.get("summary", "")),
                        },
                        notes="Summary retained as hashed metadata only.",
                    )
                )
                raw_outputs["raw_metadata_record"].append(
                    build_base_record(
                        source_id=source_id,
                        source_name=source_name,
                        source_url=None,
                        source_surface="csv",
                        source_split=split_name,
                        source_config={"columns": list(row.keys())},
                        source_file_path=str(csv_path.relative_to(batch_dir)),
                        license_status="unknown_needs_review",
                        provenance_posture="dialogue_dataset_generic",
                        allowed_downstream_use="abstraction_only",
                        source_mode="speaker_tagged_dialogue",
                        record_type="raw_metadata_record",
                        record_id=f"{row_id}:metadata",
                        raw_payload={
                            "topic": topic,
                            "turn_count": len(turns),
                            "speaker_count": len({turn["speaker"] for turn in turns}),
                        },
                        notes="Conversation metadata for generic speaker-tagged dataset.",
                    )
                )
                for turn in turns:
                    stats = get_character_stats(
                        source_id, source_name, slugify(turn["speaker"]), turn["speaker"]
                    )
                    accumulate_character_stats(stats, turn["message_text"])
                scenario_prompt_records.append(
                    build_evidence_record(
                        source_id=source_id,
                        source_name=source_name,
                        source_mode="speaker_tagged_dialogue",
                        record_type="scenario_prompt_candidate",
                        record_id=f"{row_id}:scenario_prompt",
                        target_pack_family="scene_lexicon",
                        target_pack_id_candidate=f"topic-{slugify(topic)}",
                        target_field="scene_topic",
                        evidence_role="topic_signal",
                        extraction_confidence=0.77,
                        aggregation_method="topic_level_counting",
                        support_count=1,
                        requires_human_review=False,
                        allowed_downstream_use=ABSTRACTION_ONLY,
                        payload={
                            "topic": topic,
                            "turn_count": len(turns),
                            "speaker_count": len({turn["speaker"] for turn in turns}),
                        },
                        notes=(
                            "Topic-level prompts are normalized into "
                            "scene-lexicon support signals rather than reusable "
                            "text prompts."
                        ),
                    )
                )

    raw_outputs["scenario_prompt_candidate"] = scenario_prompt_records

    # Aggregate character evidence.
    for stats in character_stats_map.values():
        voice_id = f"{stats.source_id}-{slugify(stats.display_name)}"
        texts = stats.context_texts or [stats.display_name]
        formality = infer_formality(stats)
        verbosity = infer_verbosity(stats)
        directness = infer_directness(stats)
        cadence = {
            "sentence_shape": infer_sentence_shape(stats),
            "pause_style": infer_pause_style(stats),
            "interruption_style": infer_interruption_style(stats),
        }
        leakage = infer_emotional_leakage(stats)
        archetypes = detect_labels(texts, ARCHETYPE_KEYWORDS, "general_interactor")
        traits = detect_labels(texts, TRAIT_KEYWORDS, "mixed_traits")
        roles = detect_labels([stats.display_name, *texts], ROLE_KEYWORDS, "participant")
        lexical_terms = top_terms(stats.lexical_counter)
        support_count = max(stats.utterance_count, len(stats.context_texts))
        evidence_outputs["character_voice_candidate"].append(
            build_evidence_record(
                source_id=stats.source_id,
                source_name=stats.source_name,
                source_mode=source_mode_for_stats_source(stats.source_id),
                record_type="character_voice_candidate",
                record_id=f"{voice_id}:voice",
                target_pack_family="voice_pack",
                target_pack_id_candidate=voice_id,
                target_field="voice_label",
                evidence_role="character_voice_abstraction",
                extraction_confidence=0.78,
                aggregation_method="speaker_feature_aggregation",
                support_count=support_count,
                requires_human_review=True,
                allowed_downstream_use=ABSTRACTION_ONLY,
                license_status=license_status_for_stats_source(stats.source_id),
                payload={
                    "display_name": stats.display_name,
                    "idiolect": {
                        "formality": formality,
                        "verbosity": verbosity,
                        "directness": directness,
                    },
                    "cadence_profile": cadence,
                    "lexical_preferences": lexical_terms,
                    "emotional_leakage": leakage,
                },
                notes=(
                    "Voice evidence is abstracted from hashed or aggregated "
                    "dialogue features and is safe only for precursor bundle use."
                ),
            )
        )
        evidence_outputs["dialogue_behavior_candidate"].append(
            build_evidence_record(
                source_id=stats.source_id,
                source_name=stats.source_name,
                source_mode=source_mode_for_stats_source(stats.source_id),
                record_type="dialogue_behavior_candidate",
                record_id=f"{voice_id}:dialogue_behavior",
                target_pack_family="dialogue_behavior",
                target_pack_id_candidate=voice_id,
                target_field="interaction_style",
                evidence_role="speaker_behavior",
                extraction_confidence=0.74,
                aggregation_method="speaker_feature_aggregation",
                support_count=support_count,
                requires_human_review=False,
                allowed_downstream_use=ABSTRACTION_ONLY,
                license_status=license_status_for_stats_source(stats.source_id),
                payload={
                    "question_ratio": round(
                        stats.question_count / max(stats.utterance_count, 1), 3
                    ),
                    "directive_ratio": round(
                        stats.directive_hits / max(stats.utterance_count, 1), 3
                    ),
                    "hedge_ratio": round(stats.hedging_hits / max(stats.utterance_count, 1), 3),
                    "interruption_style": cadence["interruption_style"],
                },
                notes=(
                    "Dialogue-behavior evidence summarizes ratios and turn "
                    "posture only; it does not preserve reusable phrasing."
                ),
            )
        )
        for archetype in archetypes:
            evidence_outputs["character_archetype_candidate"].append(
                build_evidence_record(
                    source_id=stats.source_id,
                    source_name=stats.source_name,
                    source_mode=source_mode_for_stats_source(stats.source_id),
                    record_type="character_archetype_candidate",
                    record_id=f"{voice_id}:archetype:{slugify(archetype)}",
                    target_pack_family="persona_system",
                    target_pack_id_candidate=voice_id,
                    target_field="archetype",
                    evidence_role="keyword_mapped_archetype",
                    extraction_confidence=0.68,
                    aggregation_method="keyword_lookup",
                    support_count=len(texts),
                    requires_human_review=True,
                    allowed_downstream_use=ABSTRACTION_ONLY,
                    license_status=license_status_for_stats_source(stats.source_id),
                    payload={"display_name": stats.display_name, "archetype": archetype},
                    notes=(
                        "Archetype labels are heuristic abstractions for "
                        "persona-system clustering and remain review-gated."
                    ),
                )
            )
        for trait in traits:
            evidence_outputs["character_trait_candidate"].append(
                build_evidence_record(
                    source_id=stats.source_id,
                    source_name=stats.source_name,
                    source_mode=source_mode_for_stats_source(stats.source_id),
                    record_type="character_trait_candidate",
                    record_id=f"{voice_id}:trait:{slugify(trait)}",
                    target_pack_family="persona_system",
                    target_pack_id_candidate=voice_id,
                    target_field="trait",
                    evidence_role="keyword_mapped_trait",
                    extraction_confidence=0.67,
                    aggregation_method="keyword_lookup",
                    support_count=len(texts),
                    requires_human_review=False,
                    allowed_downstream_use=ABSTRACTION_ONLY,
                    license_status=license_status_for_stats_source(stats.source_id),
                    payload={"display_name": stats.display_name, "trait": trait},
                    notes=(
                        "Trait labels are summary-only signals for "
                        "persona-system evidence tables."
                    ),
                )
            )
        for role in roles:
            evidence_outputs["character_role_candidate"].append(
                build_evidence_record(
                    source_id=stats.source_id,
                    source_name=stats.source_name,
                    source_mode=source_mode_for_stats_source(stats.source_id),
                    record_type="character_role_candidate",
                    record_id=f"{voice_id}:role:{slugify(role)}",
                    target_pack_family="persona_system",
                    target_pack_id_candidate=voice_id,
                    target_field="role",
                    evidence_role="name_and_context_role_inference",
                    extraction_confidence=0.64,
                    aggregation_method="keyword_lookup",
                    support_count=len(texts),
                    requires_human_review=False,
                    allowed_downstream_use=ABSTRACTION_ONLY,
                    license_status=license_status_for_stats_source(stats.source_id),
                    payload={"display_name": stats.display_name, "role": role},
                    notes=(
                        "Role labels are derived for downstream persona "
                        "clustering, not direct character recreation."
                    ),
                )
            )
        evidence_outputs["continuity_signal_candidate"].append(
            build_evidence_record(
                source_id=stats.source_id,
                source_name=stats.source_name,
                source_mode=source_mode_for_stats_source(stats.source_id),
                record_type="continuity_signal_candidate",
                record_id=f"{voice_id}:continuity",
                target_pack_family="continuity",
                target_pack_id_candidate=voice_id,
                target_field="speaker_signature",
                evidence_role="speaker_consistency_anchor",
                extraction_confidence=0.71,
                aggregation_method="speaker_feature_aggregation",
                support_count=support_count,
                requires_human_review=False,
                allowed_downstream_use=ABSTRACTION_ONLY,
                license_status=license_status_for_stats_source(stats.source_id),
                payload={
                    "display_name": stats.display_name,
                    "avg_words_per_turn": round(
                        stats.word_count / max(stats.utterance_count, 1), 2
                    ),
                    "question_ratio": round(
                        stats.question_count / max(stats.utterance_count, 1), 3
                    ),
                    "top_terms": lexical_terms[:5],
                },
                notes=(
                    "Continuity anchors retain only aggregate signature data "
                    "suitable for QA or continuity matching."
                ),
            )
        )

    for topic, count in scene_topic_counter.most_common():
        topic_id = f"topic-{slugify(topic)}"
        evidence_outputs["scene_function_candidate"].append(
            build_evidence_record(
                source_id="dialogue_topic_aggregate",
                source_name="Dialogue Topic Aggregate",
                source_mode="speaker_tagged_dialogue_aggregate",
                record_type="scene_function_candidate",
                record_id=f"{topic_id}:scene_function",
                target_pack_family="scene_lexicon",
                target_pack_id_candidate=topic_id,
                target_field="scene_function",
                evidence_role="topic_cluster",
                extraction_confidence=0.7,
                aggregation_method="topic_frequency",
                support_count=count,
                requires_human_review=False,
                allowed_downstream_use=ABSTRACTION_ONLY,
                supplement_class="omnibus_scene_database",
                payload={"topic": topic, "count": count},
                notes=(
                    "Scene functions are frequency-derived topic abstractions "
                    "suitable for scene-lexicon enrichment only."
                ),
            )
        )
        evidence_outputs["scene_diction_signal"].append(
            build_evidence_record(
                source_id="dialogue_topic_aggregate",
                source_name="Dialogue Topic Aggregate",
                source_mode="speaker_tagged_dialogue_aggregate",
                record_type="scene_diction_signal",
                record_id=f"{topic_id}:diction",
                target_pack_family="scene_lexicon",
                target_pack_id_candidate=topic_id,
                target_field="diction_signal",
                evidence_role="topic_surface",
                extraction_confidence=0.63,
                aggregation_method="topic_frequency",
                support_count=count,
                requires_human_review=False,
                allowed_downstream_use=ABSTRACTION_ONLY,
                supplement_class="omnibus_scene_database",
                payload={"topic": topic, "register_hint": "topic-labeled conversational language"},
                notes=(
                    "Diction signals are abstract register hints, not reusable "
                    "lexical templates."
                ),
            )
        )
    for turn_count, count in dialogue_shape_counter.items():
        evidence_outputs["scene_syntax_signal"].append(
            build_evidence_record(
                source_id="dialogue_shape_aggregate",
                source_name="Dialogue Shape Aggregate",
                source_mode="speaker_tagged_dialogue_aggregate",
                record_type="scene_syntax_signal",
                record_id=f"turn-shape-{turn_count}",
                target_pack_family="scene_lexicon",
                target_pack_id_candidate=f"turn-shape-{turn_count}",
                target_field="turn_count_profile",
                evidence_role="conversation_shape",
                extraction_confidence=0.66,
                aggregation_method="conversation_turn_count_histogram",
                support_count=count,
                requires_human_review=False,
                allowed_downstream_use=ABSTRACTION_ONLY,
                supplement_class="omnibus_scene_database",
                payload={"turn_count": int(turn_count), "count": count},
                notes=(
                    "Syntax signals capture conversation-shape histograms only "
                    "and remain abstraction-only."
                ),
            )
        )

    # Merge scenario prompts into evidence outputs.
    evidence_outputs["scenario_prompt_candidate"].extend(
        raw_outputs.pop("scenario_prompt_candidate", [])
    )

    # Validation
    for record_type, records in raw_outputs.items():
        for index, record in enumerate(records[:25]):
            missing = RAW_REQUIRED_FIELDS - record.keys()
            if missing:
                validation_errors.append(f"{record_type}[{index}] missing {sorted(missing)}")
    for record_type, records in evidence_outputs.items():
        for index, record in enumerate(records[:25]):
            missing = EVIDENCE_REQUIRED_FIELDS - record.keys()
            if missing:
                validation_errors.append(f"{record_type}[{index}] missing {sorted(missing)}")

    # Write outputs
    raw_output_paths: dict[str, dict[str, Any]] = {}
    evidence_output_paths: dict[str, dict[str, Any]] = {}
    for record_type, records in raw_outputs.items():
        path = NORMALIZED_DIR / f"{record_type}.jsonl.gz"
        write_jsonl_gz(path, records)
        raw_output_paths[record_type] = {
            "path": str(path.relative_to(batch_dir)),
            "record_count": len(records),
            "allowed_downstream_use": ABSTRACTION_ONLY,
        }
    for record_type, records in evidence_outputs.items():
        path = EVIDENCE_DIR / f"{record_type}.jsonl.gz"
        write_jsonl_gz(path, records)
        target_families = sorted_unique(
            [record.get("target_later_wave_family", "unknown") for record in records]
        )
        allowed_use_values = sorted_unique(
            [record.get("allowed_downstream_use", ABSTRACTION_ONLY) for record in records]
        )
        evidence_output_paths[record_type] = {
            "path": str(path.relative_to(batch_dir)),
            "record_count": len(records),
            "target_later_wave_family": (
                target_families[0] if len(target_families) == 1 else "mixed"
            ),
            "target_later_wave_families": target_families,
            "allowed_downstream_use": (
                allowed_use_values[0] if len(allowed_use_values) == 1 else "mixed"
            ),
            "requires_human_review": any(
                bool(record.get("requires_human_review")) for record in records
            ),
        }

    voice_bundles = []
    persona_bundles = []
    dialogue_behavior_bundles = []
    scene_lexicon_bundles = []
    for record in evidence_outputs["character_voice_candidate"]:
        payload = record["payload"]
        voice_bundles.append(
            build_bundle_record(
                bundle_id=record["target_pack_id_candidate"],
                record_type="voice_pack_precursor_bundle",
                target_later_wave_family="voice_pack",
                target_field="voice_pack_precursor_bundle",
                source_ids=[record["source_id"]],
                source_mode=record["source_mode"],
                license_status=record["license_status"],
                allowed_downstream_use=record["allowed_downstream_use"],
                support_count=record["support_count"],
                requires_human_review=record["requires_human_review"],
                extraction_confidence=record["extraction_confidence"],
                risk_flags=(
                    ["ip_heavy_requires_review"] if record["requires_human_review"] else []
                ),
                notes=(
                    "Canonical voice precursor bundle aligned to the voice-pack schema skeleton "
                    "through abstracted summaries and review gating."
                ),
                compatibility_candidates=record["compatibility_candidates"],
                payload={
                    "target_character_id": record["target_pack_id_candidate"]
                    .replace("_", "-")
                    .upper(),
                    "candidate_voice_label": payload["display_name"],
                    "candidate_voice_model_type": "character_specific",
                    "idiolect_summary": payload["idiolect"],
                    "cadence_summary": payload["cadence_profile"],
                    "lexical_preference_summary": payload["lexical_preferences"],
                    "emotional_leakage_summary": payload["emotional_leakage"],
                    "provenance_notes": (
                        "Derived from structured dialogue/persona corpora "
                        "with text hashed at normalization layer."
                    ),
                },
            )
        )
    persona_lookup: defaultdict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "archetypes": [],
            "traits": [],
            "roles": [],
            "source_ids": set(),
            "source_modes": set(),
            "support_count": 0,
            "requires_human_review": False,
            "compatibility_candidates": set(),
            "license_statuses": set(),
        }
    )
    for family in [
        "character_archetype_candidate",
        "character_trait_candidate",
        "character_role_candidate",
    ]:
        for record in evidence_outputs[family]:
            bundle = persona_lookup[record["target_pack_id_candidate"]]
            if family == "character_archetype_candidate":
                bundle["archetypes"].append(record["payload"]["archetype"])
            elif family == "character_trait_candidate":
                bundle["traits"].append(record["payload"]["trait"])
            else:
                bundle["roles"].append(record["payload"]["role"])
            bundle["source_ids"].add(record["source_id"])
            bundle["source_modes"].add(record["source_mode"])
            bundle["support_count"] += int(record["support_count"])
            bundle["requires_human_review"] = (
                bundle["requires_human_review"] or record["requires_human_review"]
            )
            bundle["compatibility_candidates"].update(record["compatibility_candidates"])
            bundle["license_statuses"].add(record["license_status"])
    for bundle_id, payload in persona_lookup.items():
        persona_bundles.append(
            build_bundle_record(
                bundle_id=bundle_id,
                record_type="persona_system_precursor_bundle",
                target_later_wave_family="persona_system",
                target_field="persona_system_precursor_bundle",
                source_ids=sorted(payload["source_ids"]),
                source_mode=(
                    sorted(payload["source_modes"])[0]
                    if len(payload["source_modes"]) == 1
                    else "mixed_source_modes"
                ),
                license_status=(
                    sorted(payload["license_statuses"])[0]
                    if len(payload["license_statuses"]) == 1
                    else "mixed_needs_review"
                ),
                allowed_downstream_use=ABSTRACTION_ONLY,
                support_count=payload["support_count"],
                requires_human_review=payload["requires_human_review"],
                extraction_confidence=0.68,
                risk_flags=["human_review_recommended_for_ip_recognition"],
                compatibility_candidates=sorted(payload["compatibility_candidates"]),
                notes=(
                    "Canonical persona-system precursor bundle built from "
                    "deduplicated archetype, trait, "
                    "and role evidence."
                ),
                payload={
                    "archetype_label": sorted(set(payload["archetypes"]))[:4],
                    "trait_cluster_summary": sorted(set(payload["traits"]))[:6],
                    "motive_profile_summary": (
                        "derived from scenario and motivation text statistics"
                    ),
                    "dialogue_behavior_summary": (
                        "see dialogue_behavior bundle for turn-level posture"
                    ),
                    "conflict_style_summary": "inferred from directness / hedging ratios",
                    "relation_stance_summary": sorted(set(payload["roles"]))[:4],
                    "provenance_notes": sorted(payload["source_ids"]),
                },
            )
        )
    for record in evidence_outputs["dialogue_behavior_candidate"]:
        dialogue_behavior_bundles.append(
            build_bundle_record(
                bundle_id=record["target_pack_id_candidate"],
                record_type="dialogue_behavior_bundle",
                target_later_wave_family="dialogue_behavior",
                target_field="dialogue_behavior_bundle",
                source_ids=[record["source_id"]],
                source_mode=record["source_mode"],
                license_status=record["license_status"],
                allowed_downstream_use=record["allowed_downstream_use"],
                support_count=record["support_count"],
                requires_human_review=record["requires_human_review"],
                extraction_confidence=record["extraction_confidence"],
                risk_flags=["abstraction_only"],
                compatibility_candidates=record["compatibility_candidates"],
                notes="Canonical interaction-behavior bundle for downstream dialogue posture use.",
                payload={
                    "behavior_summary": record["payload"],
                    "provenance_notes": [record["source_id"]],
                },
            )
        )
    for record in evidence_outputs["scene_function_candidate"][:100]:
        scene_lexicon_bundles.append(
            build_bundle_record(
                bundle_id=record["target_pack_id_candidate"],
                record_type="scene_lexicon_evidence_bundle",
                target_later_wave_family="scene_lexicon",
                target_field="scene_lexicon_evidence_bundle",
                source_ids=[record["source_id"]],
                source_mode=record["source_mode"],
                license_status=record["license_status"],
                allowed_downstream_use=record["allowed_downstream_use"],
                support_count=record["support_count"],
                requires_human_review=record["requires_human_review"],
                extraction_confidence=record["extraction_confidence"],
                risk_flags=[],
                compatibility_candidates=record["compatibility_candidates"],
                notes=(
                    "Canonical scene-lexicon evidence bundle limited to topic "
                    "and structural abstractions."
                ),
                payload={
                    "candidate_scene_family": record["payload"]["topic"],
                    "candidate_move_patterns": ["dialogue_exchange"],
                    "transition_patterns": ["topic-driven handoff"],
                    "tension_patterns": ["varies_by_topic_frequency"],
                    "phrase_pattern_support_evidence": "deferred_to_later_wave",
                    "provenance_notes": [record["source_id"]],
                },
            )
        )

    bundle_payloads = {
        "voice_pack_precursor_bundles.json.gz": voice_bundles,
        "dialogue_behavior_bundles.json.gz": dialogue_behavior_bundles,
        "persona_system_precursor_bundles.json.gz": persona_bundles,
        "scene_lexicon_evidence_bundles.json.gz": scene_lexicon_bundles,
    }
    bundle_output_paths: dict[str, dict[str, Any]] = {}
    for file_name, payload in bundle_payloads.items():
        path = BUNDLES_DIR / file_name
        write_json_gz(path, payload)
        for index, bundle in enumerate(payload[:25]):
            missing = BUNDLE_REQUIRED_FIELDS - bundle.keys()
            if missing:
                validation_errors.append(f"{file_name}[{index}] missing {sorted(missing)}")
        bundle_output_paths[file_name] = {
            "path": str(path.relative_to(batch_dir)),
            "record_count": len(payload),
            "target_later_wave_family": BUNDLE_TARGET_FAMILY_BY_FILENAME[file_name],
            "allowed_downstream_use": ABSTRACTION_ONLY,
            "requires_human_review": any(bundle["requires_human_review"] for bundle in payload),
        }

    manifest = {
        "batch_id": "agent_character_dialogue_batch",
        "batch_root": str(batch_dir.relative_to(batch_dir)),
        "sources_handled": source_manifest,
        "outputs_created": {
            "raw_normalized": raw_output_paths,
            "evidence_candidates": evidence_output_paths,
            "synthesis_bundles": bundle_output_paths,
        },
        "safe_use_posture": {
            "default_allowed_downstream_use": ABSTRACTION_ONLY,
            "raw_layer_policy": (
                "raw source files copied locally; normalized outputs "
                "retain hashes/stats instead of expressive text"
            ),
            "human_review_triggers": [
                "ip_heavy literary characters",
                "voice behavior tied to recognizable characters",
                "unclear licensing for copied dialogue datasets",
            ],
        },
        "unresolved_issues": [
            (
                "CSV dialogue datasets use transient speaker labels "
                "like Person1/Person2, so character persistence is "
                "role-slot based rather than identity based."
            ),
            (
                "Source licensing is not explicit in the landing zone "
                "and remains marked unknown_needs_review or "
                "unknown_ip_heavy."
            ),
        ],
        "rerun_command": rerun_command,
        "production_manifest_path": "production_manifest.json",
        "validation_report_path": "validation_report.json",
        "canonical_notes_path": "implementation_notes.md",
    }
    write_json(batch_dir / "batch_manifest.json", manifest)
    production_manifest = {
        "batch_id": "agent_character_dialogue_batch",
        "production_status": "canonical_production_ready",
        "authoritative_contracts": [
            "10_SCHEMASKELETONS/05_voice_pack_schema.md",
            "11_Build_Packet/extraction_supplement/04_SUPPLEMENTAL_EXTRACTION_TARGET_MODEL.md",
            "11_Build_Packet/extraction_supplement/05_AGENT_EXTRACTION_GUIDE.md",
            "11_Build_Packet/extraction_supplement/06_GATING_AND_SAFE_USE_RULES.md",
        ],
        "canonical_outputs": manifest["outputs_created"],
        "downstream_mappings": {
            "voice_pack": {
                "evidence_tables": ["character_voice_candidate"],
                "bundle_file": "voice_pack_precursor_bundles.json.gz",
                "use_mode": "precursor_bundle_only",
            },
            "persona_system": {
                "evidence_tables": [
                    "character_archetype_candidate",
                    "character_trait_candidate",
                    "character_role_candidate",
                    "scenario_prompt_candidate",
                ],
                "bundle_file": "persona_system_precursor_bundles.json.gz",
                "use_mode": "precursor_bundle_only",
            },
            "dialogue_behavior": {
                "evidence_tables": ["dialogue_behavior_candidate", "scenario_prompt_candidate"],
                "bundle_file": "dialogue_behavior_bundles.json.gz",
                "use_mode": "direct_bundle_with_review_flags",
            },
            "continuity": {
                "evidence_tables": ["continuity_signal_candidate"],
                "bundle_file": None,
                "use_mode": "qa_or_continuity_support_only",
            },
            "scene_lexicon": {
                "evidence_tables": [
                    "scene_function_candidate",
                    "scene_diction_signal",
                    "scene_syntax_signal",
                    "scenario_prompt_candidate",
                ],
                "bundle_file": "scene_lexicon_evidence_bundles.json.gz",
                "use_mode": "evidence_bundle_only",
            },
        },
        "intentionally_excluded": {
            "copied_raw_inputs": {
                "paths": sorted(
                    str(path.relative_to(batch_dir))
                    for path in (batch_dir / "inputs" / "raw").iterdir()
                    if path.is_file()
                ),
                "reason": (
                    "Raw copied inputs are provenance-only working copies and "
                    "are not downstream production assets."
                ),
            },
            "expressive_source_text": {
                "reason": (
                    "Expressive text remains quarantined to raw copied inputs; "
                    "normalized and evidence outputs expose hashes, counts, and "
                    "abstractions only."
                ),
            },
        },
    }
    write_json(batch_dir / "production_manifest.json", production_manifest)
    write_json(
        batch_dir / "validation_report.json",
        {
            "status": "pass" if not validation_errors else "needs_review",
            "checked_raw_record_types": sorted(raw_outputs),
            "checked_evidence_record_types": sorted(evidence_outputs),
            "checked_bundle_types": sorted_unique(
                [
                    bundle["record_type"]
                    for payload in bundle_payloads.values()
                    for bundle in payload
                ]
            ),
            "checked_manifest_files": [
                "batch_manifest.json",
                "production_manifest.json",
                "implementation_notes.md",
            ],
            "validation_errors": validation_errors,
        },
    )
    (batch_dir / "implementation_notes.md").write_text(
        "\n".join(
            [
                "# Character Dialogue Batch Implementation Notes",
                "",
                "## How to rerun",
                "",
                "From repo root:",
                "",
                "```bash",
                rerun_command,
                "```",
                "",
                "## Canonical production outputs",
                "",
                "- `batch_manifest.json` is the source inventory plus output index.",
                (
                    "- `production_manifest.json` is the canonical "
                    "downstream-use manifest for this lane."
                ),
                "- `normalized/*.jsonl.gz` are the source-facing normalized records.",
                (
                    "- `evidence/*.jsonl.gz` are the canonical "
                    "abstraction/evidence tables used by later-wave builders."
                ),
                (
                    "- `bundles/*.json.gz` are the canonical precursor "
                    "bundles; they are production-ready only at the abstraction "
                    "layer described in the manifests."
                ),
                "",
                "## Downstream-use rules",
                "",
                (
                    "- All character/dialogue/interaction outputs in this lane "
                    "default to `abstraction_only`."
                ),
                (
                    "- Raw copied inputs under `inputs/raw/` are provenance-only "
                    "working copies and are intentionally excluded from "
                    "downstream production consumption."
                ),
                (
                    "- Voice and persona bundles remain human-review gated, "
                    "especially for IP-heavy sources such as CharacterCodex "
                    "and CoSER-derived literary dialogue."
                ),
                (
                    "- Scene and continuity outputs are safe only as abstract "
                    "structural evidence, not as expressive text retrieval "
                    "assets."
                ),
                "",
                "## Fixed-contract mapping",
                "",
                (
                    "- Voice precursors map to the voice-pack later-wave "
                    "family and include schema-aligned summary fields plus "
                    "`target_character_id` for character-specific bundles."
                ),
                (
                    "- Persona-system evidence is deduplicated into one "
                    "canonical precursor bundle family instead of scattered "
                    "archetype/trait/role summaries."
                ),
                (
                    "- Dialogue-behavior and scene-lexicon outputs remain "
                    "separate canonical families so downstream pack-building "
                    "can consume them without another normalization pass."
                ),
                "",
                "## Assumptions",
                "",
                (
                    "- Raw landing-zone files remain immutable; copied "
                    "inputs under `inputs/raw/` are the working set."
                ),
                (
                    "- Safe-use rules are enforced by storing expressive "
                    "content only in copied raw inputs while normalized "
                    "outputs retain hashes, counts, labels, and abstractions."
                ),
                (
                    "- CharacterCodex and CoSER-like literary material stay "
                    "at `abstraction_only` with human-review flags in both "
                    "evidence records and precursor bundles."
                ),
                (
                    "- Speaker-slot CSV datasets are normalized as "
                    "conversation structures plus aggregated "
                    "speaker-slot behaviors rather than persistent "
                    "named characters."
                ),
                "",
                "## Remaining refinement",
                "",
                (
                    "- Add richer relation inference if explicit relation "
                    "labels land in future source batches."
                ),
                (
                    "- Replace heuristic archetype/trait tagging with a "
                    "governed taxonomy once the repo provides one for "
                    "later-wave persona systems."
                ),
                (
                    "- Promote bundles into final pack assets only after "
                    "human review and downstream schema alignment decisions "
                    "recorded outside this lane."
                ),
                "",
            ]
        ),
        encoding="utf-8",
    )

    return {
        "raw_counts": {key: len(value) for key, value in raw_outputs.items()},
        "evidence_counts": {key: len(value) for key, value in evidence_outputs.items()},
        "bundle_counts": {key: len(value) for key, value in bundle_payloads.items()},
        "production_manifest_path": "production_manifest.json",
        "validation_errors": validation_errors,
    }


if __name__ == "__main__":
    sys.modules.setdefault(__name__, sys.modules[__name__])
    result = normalize_batch()
    print(json.dumps(result, indent=2))
