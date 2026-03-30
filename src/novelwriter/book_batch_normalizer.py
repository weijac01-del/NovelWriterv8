from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import unquote

DEFAULT_BATCH_DIR = (
    Path(__file__).resolve().parents[3]
    / "Source Material"
    / "Working"
    / "agent_book_chunk_relation_evaluation_batch"
)

RAW_RECORD_TYPES = {
    "raw_book_record",
    "raw_book_chunk",
    "raw_scene_record",
    "raw_relation_record",
    "raw_summary_record",
    "raw_metadata_record",
}

EVALUATION_RECORD_TYPES = {
    "continuity_eval_case",
    "dialogue_summary_benchmark",
    "story_comprehension_benchmark",
}

SOURCE_FIELDS = {
    "source_id",
    "source_name",
    "source_url",
    "source_surface",
    "source_type",
    "source_split",
    "source_config",
    "source_file_path",
    "provenance_source",
    "license_status",
    "provenance_posture",
    "allowed_downstream_use",
    "supplement_class",
    "target_later_wave_family",
    "compatibility_candidates",
    "production_layer",
    "source_mode",
    "record_type",
    "record_id",
    "raw_payload",
    "text_handling_policy",
    "notes",
}

EVIDENCE_FIELDS = {
    "target_pack_family",
    "target_pack_id_candidate",
    "target_field",
    "evidence_role",
    "extraction_confidence",
    "aggregation_method",
    "support_count",
    "requires_human_review",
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
    "he",
    "her",
    "his",
    "i",
    "in",
    "into",
    "is",
    "it",
    "its",
    "of",
    "on",
    "or",
    "she",
    "that",
    "the",
    "their",
    "them",
    "they",
    "this",
    "to",
    "was",
    "were",
    "with",
    "you",
}

SCENE_FUNCTION_RULES: list[tuple[str, set[str]]] = [
    ("investigation", {"investigate", "investigation", "mystery", "search", "clue", "discover"}),
    ("revelation", {"reveal", "truth", "secret", "learns", "discovers", "realize", "revelation"}),
    ("confrontation", {"confront", "argument", "fight", "threat", "challenge", "attack"}),
    ("aftermath", {"aftermath", "recover", "recovery", "reflection", "mourning", "consequence"}),
    ("transition", {"journey", "travel", "arrives", "departure", "returns", "leaves", "approach"}),
    ("planning", {"plan", "strategy", "prepare", "mission", "decide", "proposal"}),
    ("romantic_exchange", {"love", "kiss", "romance", "engagement", "wedding", "desire"}),
    ("trial", {"test", "trial", "training", "exam", "ordeal", "prove"}),
]

SENSORY_TERMS = {
    "visual": {"look", "see", "glance", "shadow", "light", "dark", "visible", "gaze", "watch"},
    "auditory": {"sound", "hear", "voice", "whisper", "silence", "echo", "clicking", "noise"},
    "tactile": {"touch", "grip", "cold", "warm", "pain", "pressure", "rough", "smooth"},
    "olfactory": {"smell", "scent", "odor", "perfume", "stale"},
    "gustatory": {"taste", "bitter", "sweet", "salt", "drink"},
    "kinesthetic": {"move", "step", "walk", "run", "hover", "land", "turn", "leans"},
}

REGISTER_HIGH_MARKERS = {"however", "therefore", "indeed", "moreover", "certainly", "perhaps"}
REGISTER_LOW_MARKERS = {"yeah", "gonna", "wanna", "ain't", "damn", "okay"}

if TYPE_CHECKING:
    RecordListMap = dict[str, list[dict[str, Any]]]
else:
    RecordListMap = dict


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return slug or "unknown"


def trim_text(value: str | None, limit: int = 280) -> str:
    if not value:
        return ""
    compact = re.sub(r"\s+", " ", value).strip()
    if len(compact) <= limit:
        return compact
    return compact[: limit - 3].rstrip() + "..."


def tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z][A-Za-z'-]+", text.lower())


def unique_nonempty(items: list[str]) -> list[str]:
    seen: list[str] = []
    for item in items:
        cleaned = re.sub(r"\s+", " ", item or "").strip()
        if cleaned and cleaned not in seen:
            seen.append(cleaned)
    return seen


def count_dialogues(conversations: list[dict[str, Any]]) -> int:
    return sum(len(conversation.get("dialogues", [])) for conversation in conversations)


def speakers_from_dialogues(dialogues: list[dict[str, Any]]) -> list[str]:
    speakers = [
        dialogue.get("character", "").strip()
        for dialogue in dialogues
        if dialogue.get("character", "").strip()
    ]
    return unique_nonempty(speakers)


def collect_plot_characters(plot: dict[str, Any]) -> list[str]:
    key_characters = [
        character.get("name", "")
        for character in plot.get("key_characters", [])
        if isinstance(character, dict)
    ]
    conversation_characters: list[str] = []
    for conversation in plot.get("conversation", []):
        for character in conversation.get("key_characters", []):
            if isinstance(character, dict):
                conversation_characters.append(character.get("name", ""))
        conversation_characters.extend(
            speaker
            for speaker in speakers_from_dialogues(conversation.get("dialogues", []))
            if speaker != "Environment"
        )
    return unique_nonempty(key_characters + conversation_characters)


def narrative_terms(*texts: str, limit: int = 12) -> list[str]:
    counter: Counter[str] = Counter()
    for text in texts:
        for token in tokenize(text):
            if token not in STOPWORDS and len(token) > 3:
                counter[token] += 1
    return [term for term, _count in counter.most_common(limit)]


def infer_scene_function(*texts: str) -> tuple[str, float, list[str]]:
    haystack = " ".join(texts).lower()
    best_label = "scene_progression"
    best_hits: set[str] = set()
    for label, keywords in SCENE_FUNCTION_RULES:
        hits = {keyword for keyword in keywords if keyword in haystack}
        if len(hits) > len(best_hits):
            best_label = label
            best_hits = hits
    confidence = min(0.95, 0.45 + (0.1 * len(best_hits)))
    return best_label, round(confidence, 2), sorted(best_hits)


def infer_register(text: str) -> str:
    tokens = tokenize(text)
    if not tokens:
        return "mid"
    high_hits = sum(1 for token in tokens if token in REGISTER_HIGH_MARKERS)
    low_hits = sum(1 for token in tokens if token in REGISTER_LOW_MARKERS)
    avg_len = sum(len(token) for token in tokens) / len(tokens)
    if high_hits > low_hits or avg_len > 5.4:
        return "high"
    if low_hits > high_hits or avg_len < 4.2:
        return "low"
    return "mid"


def infer_density(text: str) -> str:
    tokens = tokenize(text)
    if not tokens:
        return "lean"
    lexical_ratio = len(set(tokens)) / len(tokens)
    if lexical_ratio > 0.72:
        return "rich"
    if lexical_ratio > 0.52:
        return "balanced"
    return "lean"


def infer_sentence_length_bias(text: str) -> str:
    sentences = [segment for segment in re.split(r"[.!?]+", text) if segment.strip()]
    if not sentences:
        return "short_to_medium"
    lengths = [len(tokenize(sentence)) for sentence in sentences if tokenize(sentence)]
    if not lengths:
        return "short_to_medium"
    average = sum(lengths) / len(lengths)
    if average <= 7:
        return "very_short"
    if average <= 12:
        return "short_to_medium"
    if average <= 18:
        return "medium"
    if average <= 25:
        return "medium_to_long"
    return "long"


def infer_fragment_tolerance(text: str) -> str:
    sentences = [segment.strip() for segment in re.split(r"[.!?]+", text) if segment.strip()]
    if not sentences:
        return "low"
    fragment_like = sum(
        1
        for sentence in sentences
        if len(tokenize(sentence)) <= 4 or sentence.startswith("(") or sentence.startswith("[")
    )
    ratio = fragment_like / len(sentences)
    if ratio >= 0.35:
        return "high"
    if ratio >= 0.15:
        return "moderate"
    return "low"


def infer_frequency(value: float) -> str:
    if value >= 0.35:
        return "high"
    if value >= 0.12:
        return "moderate"
    return "low"


def infer_sensory_channels(*texts: str) -> list[str]:
    haystack = " ".join(texts).lower()
    counts = {
        channel: sum(1 for marker in markers if marker in haystack)
        for channel, markers in SENSORY_TERMS.items()
    }
    ranked = [
        channel
        for channel, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        if count
    ]
    return ranked[:3]


def build_move_pattern(
    scenario: str,
    summary: str,
    dialogues: list[dict[str, Any]],
    scene_function: str,
) -> list[str]:
    pattern = ["establish_context"]
    if scenario:
        pattern.append("situate_characters")
    if dialogues:
        pattern.append("dialogue_exchange")
    if any(dialogue.get("character") == "Environment" for dialogue in dialogues):
        pattern.append("environmental_beat")
    if "?" in " ".join(dialogue.get("message", "") for dialogue in dialogues):
        pattern.append("question_or_probe")
    if scene_function in {"revelation", "confrontation", "investigation"}:
        pattern.append(scene_function)
    if "end" in summary.lower() or "final" in summary.lower() or "leaves" in summary.lower():
        pattern.append("exit_shift")
    return unique_nonempty(pattern)


def source_defaults(
    source_id: str,
    source_name: str,
    source_path: Path,
    *,
    source_split: str,
    source_surface: str,
    supplement_class: str,
    source_mode: str,
    source_config: dict[str, Any],
) -> dict[str, Any]:
    return {
        "source_id": source_id,
        "source_name": source_name,
        "source_url": None,
        "source_surface": source_surface,
        "source_type": source_surface,
        "source_split": source_split,
        "source_config": source_config,
        "source_file_path": str(source_path.resolve()),
        "provenance_source": "working_copy_batch_input",
        "license_status": "unknown",
        "provenance_posture": "imported_expressive_text",
        "allowed_downstream_use": "abstraction_only",
        "supplement_class": supplement_class,
        "target_later_wave_family": "raw_normalized_layer",
        "compatibility_candidates": [],
        "production_layer": "raw_normalized",
        "source_mode": source_mode,
        "text_handling_policy": "summary_and_signal_extraction_only",
        "notes": "Derived from isolated working-copy inputs. No direct retrieval use allowed.",
    }


def build_raw_record(
    base: dict[str, Any],
    *,
    record_type: str,
    record_id: str,
    raw_payload: dict[str, Any],
    notes: str | None = None,
    target_later_wave_family: str | None = None,
    compatibility_candidates: list[str] | None = None,
) -> dict[str, Any]:
    record = dict(base)
    record.update(
        {
            "record_type": record_type,
            "record_id": record_id,
            "raw_payload": raw_payload,
            "target_later_wave_family": target_later_wave_family or "raw_normalized_layer",
            "compatibility_candidates": compatibility_candidates or [],
            "production_layer": "raw_normalized",
        }
    )
    if notes:
        record["notes"] = notes
    return record


def build_evidence_record(
    base: dict[str, Any],
    *,
    record_type: str,
    record_id: str,
    raw_payload: dict[str, Any],
    target_pack_family: str,
    target_pack_id_candidate: str,
    target_field: str,
    evidence_role: str,
    extraction_confidence: float,
    aggregation_method: str,
    support_count: int,
    requires_human_review: bool,
    allowed_downstream_use: str = "abstraction_only",
    compatibility_candidates: list[str] | None = None,
) -> dict[str, Any]:
    record = build_raw_record(
        base,
        record_type=record_type,
        record_id=record_id,
        raw_payload=raw_payload,
        target_later_wave_family=target_pack_family,
        compatibility_candidates=compatibility_candidates or [target_pack_family],
    )
    record.update(
        {
            "allowed_downstream_use": allowed_downstream_use,
            "target_pack_family": target_pack_family,
            "target_pack_id_candidate": target_pack_id_candidate,
            "target_field": target_field,
            "evidence_role": evidence_role,
            "extraction_confidence": extraction_confidence,
            "aggregation_method": aggregation_method,
            "support_count": support_count,
            "requires_human_review": requires_human_review,
            "production_layer": (
                "evaluation" if record_type in EVALUATION_RECORD_TYPES else "evidence"
            ),
        }
    )
    return record


def normalize_book_source(
    path: Path, payload: dict[str, Any]
) -> tuple[RecordListMap, dict[str, Any]]:
    decoded_name = re.sub(r"\s+", " ", unquote(path.stem)).strip()
    source_id = slugify(decoded_name)
    plots = payload.get("plots", [])
    source_base = source_defaults(
        source_id,
        decoded_name,
        path,
        source_split="full",
        source_surface="book_plot_corpus",
        supplement_class="omnibus_scene_database",
        source_mode="book_plot_json",
        source_config={
            "top_level_keys": sorted(payload.keys()),
            "plot_count": len(plots),
            "split_plot_index": payload.get("split_plot_index"),
        },
    )
    outputs: RecordListMap = defaultdict(list)
    outputs["raw_book_record"].append(
        build_raw_record(
            source_base,
            record_type="raw_book_record",
            record_id=f"{source_id}:book",
            raw_payload={
                "book_title": decoded_name,
                "plot_count": len(plots),
                "character_dataset_count": len(payload.get("character_datasets", {})),
                "split_plot_index": payload.get("split_plot_index"),
                "fail_to_parse_count": len(payload.get("fail_to_parse_responses", [])),
            },
        )
    )
    outputs["raw_metadata_record"].append(
        build_raw_record(
            source_base,
            record_type="raw_metadata_record",
            record_id=f"{source_id}:metadata",
            raw_payload={
                "top_level_keys": sorted(payload.keys()),
                "character_dataset_keys": sorted(payload.get("character_datasets", {}).keys())[:25],
                "plot_count": len(plots),
            },
        )
    )

    scene_aggregate: list[dict[str, Any]] = []
    relation_support: Counter[tuple[str, str]] = Counter()
    book_characters: Counter[str] = Counter()

    for plot_index, plot in enumerate(plots):
        chapter = plot.get("chapter") or f"plot_{plot_index}"
        summary = plot.get("summary", "")
        conversations = plot.get("conversation", [])
        plot_characters = collect_plot_characters(plot)
        for character in plot_characters:
            book_characters[character] += 1
        chunk_id = f"{source_id}:chunk:{plot_index:04d}"
        outputs["raw_book_chunk"].append(
            build_raw_record(
                source_base,
                record_type="raw_book_chunk",
                record_id=chunk_id,
                raw_payload={
                    "book_title": decoded_name,
                    "chapter": chapter,
                    "summary_excerpt": trim_text(summary),
                    "key_characters": plot_characters,
                    "prominence": plot.get("prominence"),
                    "conversation_count": len(conversations),
                    "dialogue_count": count_dialogues(conversations),
                    "plot_indices": {"i_p": plot.get("i_p"), "i_chunk": plot.get("i_chunk")},
                },
            )
        )
        outputs["raw_summary_record"].append(
            build_raw_record(
                source_base,
                record_type="raw_summary_record",
                record_id=f"{chunk_id}:summary",
                raw_payload={
                    "book_title": decoded_name,
                    "chapter": chapter,
                    "summary_excerpt": trim_text(summary),
                    "prominence": plot.get("prominence"),
                },
            )
        )
        for left, right in combinations(sorted(plot_characters), 2):
            relation_support[(left, right)] += 1
            outputs["raw_relation_record"].append(
                build_raw_record(
                    source_base,
                    record_type="raw_relation_record",
                    record_id=f"{chunk_id}:relation:{slugify(left)}:{slugify(right)}",
                    raw_payload={
                        "book_title": decoded_name,
                        "chapter": chapter,
                        "left_entity": left,
                        "right_entity": right,
                        "relation_type": "co_present_in_chunk",
                        "scene_reference_count": len(conversations),
                    },
                )
            )
        if plot_characters:
            outputs["continuity_eval_case"].append(
                build_evidence_record(
                    source_base,
                    record_type="continuity_eval_case",
                    record_id=f"{chunk_id}:continuity",
                    raw_payload={
                        "book_title": decoded_name,
                        "chapter": chapter,
                        "tracked_characters": plot_characters,
                        "summary_excerpt": trim_text(summary),
                    },
                    target_pack_family="continuity_checkpoint_bundle",
                    target_pack_id_candidate=f"continuity__{source_id}",
                    target_field="checkpoint_case",
                    evidence_role="continuity_probe",
                    extraction_confidence=0.7,
                    aggregation_method="chapter_character_presence",
                    support_count=len(plot_characters),
                    requires_human_review=True,
                    allowed_downstream_use="qa_only",
                    compatibility_candidates=[
                        "continuity_checkpoint_bundle",
                        "qa_evaluation_fixture_bundle",
                    ],
                )
            )

        for conversation_index, conversation in enumerate(conversations):
            scenario = conversation.get("scenario", "")
            topic = conversation.get("topic", "")
            dialogues = conversation.get("dialogues", [])
            speakers = [
                speaker
                for speaker in speakers_from_dialogues(dialogues)
                if speaker != "Environment"
            ]
            scene_function, function_confidence, matched_keywords = infer_scene_function(
                topic, summary, scenario
            )
            move_pattern = build_move_pattern(scenario, summary, dialogues, scene_function)
            sensory_channels = infer_sensory_channels(scenario, summary)
            dialogue_text = " ".join(dialogue.get("message", "") for dialogue in dialogues)
            narrative_text = " ".join([summary, scenario, topic, dialogue_text])
            register = infer_register(narrative_text)
            density = infer_density(narrative_text)
            sentence_bias = infer_sentence_length_bias(narrative_text)
            fragment_tolerance = infer_fragment_tolerance(dialogue_text or scenario)
            question_rate = infer_frequency(dialogue_text.count("?") / max(len(dialogues), 1))
            interruption_markers = sum(
                1
                for dialogue in dialogues
                if "..." in dialogue.get("message", "") or "—" in dialogue.get("message", "")
            )
            interruption_rate = infer_frequency(interruption_markers / max(len(dialogues), 1))
            scene_id = f"{chunk_id}:scene:{conversation_index:02d}"
            scene_payload = {
                "book_title": decoded_name,
                "chapter": chapter,
                "scenario_excerpt": trim_text(scenario),
                "topic": topic,
                "speaker_count": len(speakers),
                "speakers": speakers,
                "dialogue_count": len(dialogues),
                "environment_turns": sum(
                    1 for dialogue in dialogues if dialogue.get("character") == "Environment"
                ),
            }
            outputs["raw_scene_record"].append(
                build_raw_record(
                    source_base,
                    record_type="raw_scene_record",
                    record_id=scene_id,
                    raw_payload=scene_payload,
                )
            )
            outputs["scene_function_candidate"].append(
                build_evidence_record(
                    source_base,
                    record_type="scene_function_candidate",
                    record_id=f"{scene_id}:function",
                    raw_payload={
                        **scene_payload,
                        "scene_function": scene_function,
                        "matched_keywords": matched_keywords,
                    },
                    target_pack_family="scene_lexicon_pack",
                    target_pack_id_candidate=f"scene_lexicon__{scene_function}",
                    target_field="scene_function",
                    evidence_role="function_inference",
                    extraction_confidence=function_confidence,
                    aggregation_method="keyword_heuristic",
                    support_count=max(len(matched_keywords), 1),
                    requires_human_review=True,
                )
            )
            outputs["scene_diction_signal"].append(
                build_evidence_record(
                    source_base,
                    record_type="scene_diction_signal",
                    record_id=f"{scene_id}:diction",
                    raw_payload={
                        **scene_payload,
                        "register": register,
                        "density": density,
                        "candidate_terms": narrative_terms(topic, summary, scenario),
                    },
                    target_pack_family="scene_lexicon_pack",
                    target_pack_id_candidate=f"scene_lexicon__{scene_function}",
                    target_field="diction_profile",
                    evidence_role="diction_signal",
                    extraction_confidence=0.65,
                    aggregation_method="lexical_profile",
                    support_count=max(len(dialogues), 1),
                    requires_human_review=True,
                )
            )
            outputs["scene_syntax_signal"].append(
                build_evidence_record(
                    source_base,
                    record_type="scene_syntax_signal",
                    record_id=f"{scene_id}:syntax",
                    raw_payload={
                        **scene_payload,
                        "sentence_length_bias": sentence_bias,
                        "fragment_tolerance": fragment_tolerance,
                        "question_rate": question_rate,
                        "interruption_rate": interruption_rate,
                    },
                    target_pack_family="scene_lexicon_pack",
                    target_pack_id_candidate=f"scene_lexicon__{scene_function}",
                    target_field="syntax_profile",
                    evidence_role="syntax_signal",
                    extraction_confidence=0.64,
                    aggregation_method="punctuation_sentence_heuristic",
                    support_count=max(len(dialogues), 1),
                    requires_human_review=True,
                )
            )
            outputs["scene_sensory_signal"].append(
                build_evidence_record(
                    source_base,
                    record_type="scene_sensory_signal",
                    record_id=f"{scene_id}:sensory",
                    raw_payload={
                        **scene_payload,
                        "preferred_channels": sensory_channels or ["visual"],
                    },
                    target_pack_family="scene_lexicon_pack",
                    target_pack_id_candidate=f"scene_lexicon__{scene_function}",
                    target_field="sensory_profile",
                    evidence_role="sensory_signal",
                    extraction_confidence=0.58,
                    aggregation_method="sensory_marker_scan",
                    support_count=max(len(sensory_channels), 1),
                    requires_human_review=True,
                )
            )
            outputs["scene_move_pattern_candidate"].append(
                build_evidence_record(
                    source_base,
                    record_type="scene_move_pattern_candidate",
                    record_id=f"{scene_id}:move_pattern",
                    raw_payload={
                        **scene_payload,
                        "move_pattern": move_pattern,
                    },
                    target_pack_family="scene_lexicon_pack",
                    target_pack_id_candidate=f"scene_lexicon__{scene_function}",
                    target_field="move_patterns",
                    evidence_role="scene_pattern",
                    extraction_confidence=0.66,
                    aggregation_method="scene_structure_heuristic",
                    support_count=len(move_pattern),
                    requires_human_review=True,
                )
            )
            if speakers:
                for left, right in combinations(sorted(speakers), 2):
                    relation_support[(left, right)] += 1
                    outputs["semantic_relation_candidate"].append(
                        build_evidence_record(
                            source_base,
                            record_type="semantic_relation_candidate",
                            record_id=f"{scene_id}:relation:{slugify(left)}:{slugify(right)}",
                            raw_payload={
                                "book_title": decoded_name,
                                "chapter": chapter,
                                "left_entity": left,
                                "right_entity": right,
                                "relation_type": "dialogue_exchange",
                                "topic": topic,
                            },
                            target_pack_family="continuity_checkpoint_bundle",
                            target_pack_id_candidate=f"relation__{source_id}",
                            target_field="character_relation_signal",
                            evidence_role="co_dialogue_signal",
                            extraction_confidence=0.62,
                            aggregation_method="speaker_pairing",
                            support_count=1,
                            requires_human_review=True,
                        )
                    )
            outputs["dialogue_summary_benchmark"].append(
                build_evidence_record(
                    source_base,
                    record_type="dialogue_summary_benchmark",
                    record_id=f"{scene_id}:dialogue_summary_benchmark",
                    raw_payload={
                        "book_title": decoded_name,
                        "chapter": chapter,
                        "topic": topic,
                        "dialogue_count": len(dialogues),
                        "reference_summary": trim_text(summary),
                    },
                    target_pack_family="qa_evaluation_fixture_bundle",
                    target_pack_id_candidate="benchmark__dialogue_summary",
                    target_field="dialogue_summary_fixture",
                    evidence_role="benchmark_fixture",
                    extraction_confidence=0.73,
                    aggregation_method="source_aligned_reference_summary",
                    support_count=max(len(dialogues), 1),
                    requires_human_review=True,
                    allowed_downstream_use="qa_only",
                )
            )
            scene_aggregate.append(
                {
                    "scene_function": scene_function,
                    "register": register,
                    "density": density,
                    "sentence_length_bias": sentence_bias,
                    "sensory_channels": sensory_channels or ["visual"],
                    "move_pattern": move_pattern,
                    "topic": topic,
                }
            )

    bundle = {
        "source_id": source_id,
        "source_base": source_base,
        "book_title": decoded_name,
        "scene_count": len(scene_aggregate),
        "scene_function_counts": Counter(item["scene_function"] for item in scene_aggregate),
        "register_counts": Counter(item["register"] for item in scene_aggregate),
        "density_counts": Counter(item["density"] for item in scene_aggregate),
        "sentence_length_bias_counts": Counter(
            item["sentence_length_bias"] for item in scene_aggregate
        ),
        "sensory_channel_counts": Counter(
            channel for item in scene_aggregate for channel in item["sensory_channels"]
        ),
        "move_pattern_counts": Counter(
            " > ".join(item["move_pattern"]) for item in scene_aggregate
        ),
        "representative_topics": unique_nonempty(
            [trim_text(item["topic"], 90) for item in scene_aggregate if item["topic"]]
        )[:8],
        "top_characters": [name for name, _count in book_characters.most_common(10)],
        "relation_support": [
            {"left": left, "right": right, "support_count": count}
            for (left, right), count in relation_support.most_common(10)
        ],
    }
    return outputs, bundle


def normalize_test_set(
    path: Path, payload: list[dict[str, Any]]
) -> tuple[RecordListMap, dict[str, Any]]:
    decoded_name = path.stem
    source_id = slugify(decoded_name)
    source_base = source_defaults(
        source_id,
        decoded_name,
        path,
        source_split="test",
        source_surface="scene_benchmark_corpus",
        supplement_class="omnibus_scene_database",
        source_mode="benchmark_scene_json",
        source_config={"entry_count": len(payload)},
    )
    outputs: RecordListMap = defaultdict(list)
    outputs["raw_metadata_record"].append(
        build_raw_record(
            source_base,
            record_type="raw_metadata_record",
            record_id=f"{source_id}:metadata",
            raw_payload={
                "entry_count": len(payload),
                "sample_books": unique_nonempty([item.get("book", "") for item in payload])[:20],
            },
        )
    )
    per_book_entries: defaultdict[str, list[dict[str, Any]]] = defaultdict(list)
    scene_functions: Counter[str] = Counter()
    dialogue_benchmark_count = 0

    for index, item in enumerate(payload):
        book_title = item.get("book", "Unknown Book")
        per_book_entries[book_title].append(item)
        plot = item.get("plot", {})
        chapter = plot.get("chapter") or f"entry_{index}"
        summary = plot.get("summary", "")
        topic = item.get("topic", "")
        scenario = item.get("scenario", "")
        dialogues = item.get("dialogues", [])
        speakers = [
            speaker
            for speaker in unique_nonempty(
                item.get("major_characters", [])
                + [
                    character.get("name", "")
                    for character in item.get("key_characters", [])
                    if isinstance(character, dict)
                ]
                + speakers_from_dialogues(dialogues)
            )
            if speaker != "Environment"
        ]
        book_slug = slugify(book_title)
        chunk_id = f"{source_id}:{book_slug}:chunk:{index:04d}"
        outputs["raw_book_chunk"].append(
            build_raw_record(
                source_base,
                record_type="raw_book_chunk",
                record_id=chunk_id,
                raw_payload={
                    "book_title": book_title,
                    "chapter": chapter,
                    "summary_excerpt": trim_text(summary),
                    "topic": topic,
                    "weight": item.get("weight"),
                    "speaker_count": len(speakers),
                    "plot_indices": {"i_p": item.get("i_p"), "i_c": item.get("i_c")},
                },
            )
        )
        outputs["raw_summary_record"].append(
            build_raw_record(
                source_base,
                record_type="raw_summary_record",
                record_id=f"{chunk_id}:summary",
                raw_payload={
                    "book_title": book_title,
                    "chapter": chapter,
                    "summary_excerpt": trim_text(summary),
                },
            )
        )
        outputs["raw_scene_record"].append(
            build_raw_record(
                source_base,
                record_type="raw_scene_record",
                record_id=f"{chunk_id}:scene",
                raw_payload={
                    "book_title": book_title,
                    "chapter": chapter,
                    "scenario_excerpt": trim_text(scenario),
                    "topic": topic,
                    "speakers": speakers,
                    "dialogue_count": len(dialogues),
                },
            )
        )
        for left, right in combinations(sorted(speakers), 2):
            outputs["raw_relation_record"].append(
                build_raw_record(
                    source_base,
                    record_type="raw_relation_record",
                    record_id=f"{chunk_id}:relation:{slugify(left)}:{slugify(right)}",
                    raw_payload={
                        "book_title": book_title,
                        "chapter": chapter,
                        "left_entity": left,
                        "right_entity": right,
                        "relation_type": "co_present_in_benchmark_scene",
                    },
                )
            )
        scene_function, function_confidence, matched_keywords = infer_scene_function(
            book_title, topic, scenario, summary
        )
        scene_functions[scene_function] += 1
        outputs["story_comprehension_benchmark"].append(
            build_evidence_record(
                source_base,
                record_type="story_comprehension_benchmark",
                record_id=f"{chunk_id}:story_benchmark",
                raw_payload={
                    "book_title": book_title,
                    "chapter": chapter,
                    "topic": topic,
                    "scenario_excerpt": trim_text(scenario),
                    "reference_summary": trim_text(summary),
                    "major_characters": speakers,
                },
                target_pack_family="qa_evaluation_fixture_bundle",
                target_pack_id_candidate="benchmark__story_comprehension",
                target_field="story_comprehension_fixture",
                evidence_role="benchmark_fixture",
                extraction_confidence=max(function_confidence, 0.72),
                aggregation_method="evaluation_fixture_alignment",
                support_count=max(len(speakers), 1),
                requires_human_review=True,
                allowed_downstream_use="qa_only",
            )
        )
        outputs["scene_function_candidate"].append(
            build_evidence_record(
                source_base,
                record_type="scene_function_candidate",
                record_id=f"{chunk_id}:function",
                raw_payload={
                    "book_title": book_title,
                    "chapter": chapter,
                    "topic": topic,
                    "matched_keywords": matched_keywords,
                    "scene_function": scene_function,
                },
                target_pack_family="scene_lexicon_pack",
                target_pack_id_candidate=f"scene_lexicon__{scene_function}",
                target_field="scene_function",
                evidence_role="benchmark_scene_label",
                extraction_confidence=function_confidence,
                aggregation_method="keyword_heuristic",
                support_count=max(len(matched_keywords), 1),
                requires_human_review=True,
            )
        )
        if dialogues:
            dialogue_benchmark_count += 1
            outputs["dialogue_summary_benchmark"].append(
                build_evidence_record(
                    source_base,
                    record_type="dialogue_summary_benchmark",
                    record_id=f"{chunk_id}:dialogue_summary",
                    raw_payload={
                        "book_title": book_title,
                        "chapter": chapter,
                        "topic": topic,
                        "dialogue_count": len(dialogues),
                        "reference_summary": trim_text(summary),
                    },
                    target_pack_family="qa_evaluation_fixture_bundle",
                    target_pack_id_candidate="benchmark__dialogue_summary",
                    target_field="dialogue_summary_fixture",
                    evidence_role="benchmark_fixture",
                    extraction_confidence=0.75,
                    aggregation_method="evaluation_fixture_alignment",
                    support_count=len(dialogues),
                    requires_human_review=True,
                    allowed_downstream_use="qa_only",
                )
            )
        if speakers:
            outputs["continuity_eval_case"].append(
                build_evidence_record(
                    source_base,
                    record_type="continuity_eval_case",
                    record_id=f"{chunk_id}:continuity",
                    raw_payload={
                        "book_title": book_title,
                        "chapter": chapter,
                        "major_characters": speakers,
                        "reference_summary": trim_text(summary),
                    },
                    target_pack_family="continuity_checkpoint_bundle",
                    target_pack_id_candidate=f"continuity__{book_slug}",
                    target_field="benchmark_continuity_case",
                    evidence_role="evaluation_probe",
                    extraction_confidence=0.71,
                    aggregation_method="benchmark_character_presence",
                    support_count=len(speakers),
                    requires_human_review=True,
                    allowed_downstream_use="qa_only",
                    compatibility_candidates=[
                        "continuity_checkpoint_bundle",
                        "qa_evaluation_fixture_bundle",
                    ],
                )
            )

    for book_title, entries in sorted(per_book_entries.items()):
        outputs["raw_book_record"].append(
            build_raw_record(
                source_base,
                record_type="raw_book_record",
                record_id=f"{source_id}:{slugify(book_title)}:book",
                raw_payload={
                    "book_title": book_title,
                    "benchmark_scene_count": len(entries),
                    "chapters": unique_nonempty(
                        [entry.get("plot", {}).get("chapter", "") for entry in entries]
                    )[:20],
                },
            )
        )

    bundle = {
        "source_id": source_id,
        "source_base": source_base,
        "entry_count": len(payload),
        "book_count": len(per_book_entries),
        "dialogue_summary_benchmark_count": dialogue_benchmark_count,
        "story_comprehension_benchmark_count": len(payload),
        "scene_function_counts": scene_functions,
        "representative_books": sorted(per_book_entries.keys())[:20],
    }
    return outputs, bundle


def normalize_ood_manifest(path: Path) -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any]]:
    decoded_name = path.stem
    source_id = slugify(decoded_name)
    books = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    source_base = source_defaults(
        source_id,
        decoded_name,
        path,
        source_split="ood_reference",
        source_surface="evaluation_book_manifest",
        supplement_class="qa_evaluation_catalogue",
        source_mode="book_list_txt",
        source_config={"entry_count": len(books)},
    )
    outputs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    outputs["raw_metadata_record"].append(
        build_raw_record(
            source_base,
            record_type="raw_metadata_record",
            record_id=f"{source_id}:metadata",
            raw_payload={
                "book_count": len(books),
                "books": books[:50],
            },
            notes="Out-of-domain evaluation title manifest; used as benchmark context only.",
        )
    )
    outputs["story_comprehension_benchmark"].append(
        build_evidence_record(
            source_base,
            record_type="story_comprehension_benchmark",
            record_id=f"{source_id}:ood_catalogue",
            raw_payload={
                "benchmark_type": "out_of_domain_book_catalogue",
                "book_count": len(books),
                "sample_titles": books[:20],
            },
            target_pack_family="qa_evaluation_fixture_bundle",
            target_pack_id_candidate="benchmark__ood_book_catalogue",
            target_field="ood_book_manifest",
            evidence_role="evaluation_catalogue",
            extraction_confidence=0.92,
            aggregation_method="manifest_copy",
            support_count=len(books),
            requires_human_review=False,
            allowed_downstream_use="qa_only",
        )
    )
    bundle = {
        "source_id": source_id,
        "source_base": source_base,
        "book_count": len(books),
        "sample_titles": books[:20],
    }
    return outputs, bundle


def merge_outputs(target: RecordListMap, addition: RecordListMap) -> None:
    for key, value in addition.items():
        target.setdefault(key, []).extend(value)


def output_layer_for_record_type(record_type: str) -> str:
    if record_type in RAW_RECORD_TYPES:
        return "raw_normalized"
    if record_type in EVALUATION_RECORD_TYPES:
        return "evaluation"
    return "evidence"


def expected_downstream_use(record_type: str) -> str:
    return "qa_only" if record_type in EVALUATION_RECORD_TYPES else "abstraction_only"


def sha1_for_path(path: Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def source_manifest_entry(
    *,
    path: Path,
    source_kind: str,
    source_base: dict[str, Any],
    outputs: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    return {
        "source_id": source_base["source_id"],
        "source_name": path.name,
        "source_kind": source_kind,
        "source_file_path": str(path.resolve()),
        "source_size_bytes": path.stat().st_size,
        "source_sha1": sha1_for_path(path),
        "source_surface": source_base["source_surface"],
        "source_mode": source_base["source_mode"],
        "supplement_class": source_base["supplement_class"],
        "allowed_downstream_use": source_base["allowed_downstream_use"],
        "license_status": source_base["license_status"],
        "generated_record_counts": {
            record_type: len(records) for record_type, records in sorted(outputs.items())
        },
    }


def remove_generated_outputs(*paths: Path) -> None:
    for path in paths:
        if path.exists():
            shutil.rmtree(path)


def serialise_counter(counter: Counter[str]) -> dict[str, int]:
    return {key: counter[key] for key in sorted(counter)}


def build_synthesis_bundle(
    source_bundles: list[dict[str, Any]],
    outputs: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    scene_function_counts: Counter[str] = Counter()
    register_counts: Counter[str] = Counter()
    density_counts: Counter[str] = Counter()
    sentence_bias_counts: Counter[str] = Counter()
    sensory_counts: Counter[str] = Counter()
    move_pattern_counts: Counter[str] = Counter()
    relation_counts: Counter[str] = Counter()
    top_terms: Counter[str] = Counter()

    for record in outputs.get("scene_function_candidate", []):
        scene_function_counts.update([record["raw_payload"]["scene_function"]])
        top_terms.update(record["raw_payload"].get("matched_keywords", []))
    for record in outputs.get("scene_diction_signal", []):
        raw = record["raw_payload"]
        register_counts.update([raw["register"]])
        density_counts.update([raw["density"]])
        top_terms.update(raw.get("candidate_terms", []))
    for record in outputs.get("scene_syntax_signal", []):
        sentence_bias_counts.update([record["raw_payload"]["sentence_length_bias"]])
    for record in outputs.get("scene_sensory_signal", []):
        sensory_counts.update(record["raw_payload"].get("preferred_channels", []))
    for record in outputs.get("scene_move_pattern_candidate", []):
        move_pattern_counts.update([" > ".join(record["raw_payload"].get("move_pattern", []))])
    for record in outputs.get("semantic_relation_candidate", []):
        relation_counts.update(
            [f"{record['raw_payload']['left_entity']} ↔ {record['raw_payload']['right_entity']}"]
        )

    return {
        "scene_lexicon_evidence_bundle": {
            "bundle_id": (
                "scene_lexicon_evidence_bundle__agent_book_chunk_relation_evaluation_batch"
            ),
            "target_pack_family": "scene_lexicon_pack",
            "safe_use_posture": "abstraction_only",
            "scene_function_counts": serialise_counter(scene_function_counts),
            "register_counts": serialise_counter(register_counts),
            "density_counts": serialise_counter(density_counts),
            "sentence_length_bias_counts": serialise_counter(sentence_bias_counts),
            "sensory_channel_counts": serialise_counter(sensory_counts),
            "move_pattern_counts": serialise_counter(move_pattern_counts),
            "representative_sources": [bundle["source_id"] for bundle in source_bundles[:20]],
            "risk_flags": [
                "copyrighted_expressive_text_present_in_raw_inputs",
                "human_review_required_before_pack_population",
            ],
        },
        "diction_pack_evidence_bundle": {
            "bundle_id": "diction_pack_evidence_bundle__agent_book_chunk_relation_evaluation_batch",
            "target_pack_family": "diction_pack",
            "safe_use_posture": "abstraction_only",
            "domain": "narrative_scene_analysis",
            "reader_facing_goal": (
                "Support abstraction-only scene diction calibration for book-scale sources."
            ),
            "register_counts": serialise_counter(register_counts),
            "density_counts": serialise_counter(density_counts),
            "term_bands": {
                "core_terms": [term for term, _count in top_terms.most_common(20)],
                "secondary_terms": [term for term, _count in top_terms.most_common()[20:40]],
            },
            "authenticity_rules": [
                "Use only abstracted narrative terms, not memorable source phrasing.",
                (
                    "Treat scene-derived diction as evidence for editorial packs, "
                    "not generation retrieval."
                ),
            ],
        },
        "qa_evaluation_fixture_bundle": {
            "bundle_id": "qa_evaluation_fixture_bundle__agent_book_chunk_relation_evaluation_batch",
            "target_pack_family": "qa_evaluation_fixture_bundle",
            "safe_use_posture": "qa_only",
            "story_comprehension_benchmark_count": len(
                outputs.get("story_comprehension_benchmark", [])
            ),
            "dialogue_summary_benchmark_count": len(outputs.get("dialogue_summary_benchmark", [])),
            "fixture_sources": [
                bundle["source_id"]
                for bundle in source_bundles
                if "entry_count" in bundle or "book_count" in bundle
            ],
            "notes": "Benchmarks align scene/topic/summary triples for evaluation and review.",
        },
        "continuity_checkpoint_bundle": {
            "bundle_id": "continuity_checkpoint_bundle__agent_book_chunk_relation_evaluation_batch",
            "target_pack_family": "continuity_checkpoint_bundle",
            "safe_use_posture": "qa_only",
            "continuity_case_count": len(outputs.get("continuity_eval_case", [])),
            "top_relation_pairs": [
                {"pair": pair, "support_count": count}
                for pair, count in relation_counts.most_common(20)
            ],
            "notes": (
                "Character co-presence and benchmark scene coverage support continuity QA, "
                "not direct generation."
            ),
        },
    }


def validate_outputs(outputs: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    failures: list[dict[str, Any]] = []
    downstream_use_failures: list[dict[str, Any]] = []
    for record_type, records in outputs.items():
        for index, record in enumerate(records):
            missing_source = sorted(field for field in SOURCE_FIELDS if field not in record)
            if missing_source:
                failures.append(
                    {
                        "record_type": record_type,
                        "index": index,
                        "missing_fields": missing_source,
                    }
                )
            if record_type in {
                "scene_function_candidate",
                "scene_diction_signal",
                "scene_syntax_signal",
                "scene_sensory_signal",
                "scene_move_pattern_candidate",
                "semantic_relation_candidate",
                "story_comprehension_benchmark",
                "dialogue_summary_benchmark",
                "continuity_eval_case",
            }:
                missing_evidence = sorted(field for field in EVIDENCE_FIELDS if field not in record)
                if missing_evidence:
                    failures.append(
                        {
                            "record_type": record_type,
                            "index": index,
                            "missing_fields": missing_evidence,
                        }
                    )
            expected_use = expected_downstream_use(record_type)
            if record.get("allowed_downstream_use") != expected_use:
                downstream_use_failures.append(
                    {
                        "record_type": record_type,
                        "index": index,
                        "expected_allowed_downstream_use": expected_use,
                        "actual_allowed_downstream_use": record.get("allowed_downstream_use"),
                    }
                )
    return {
        "status": "pass" if not failures and not downstream_use_failures else "fail",
        "checked_at": datetime.now(UTC).isoformat(),
        "record_counts": {
            record_type: len(records) for record_type, records in sorted(outputs.items())
        },
        "missing_field_failures": failures,
        "downstream_use_failures": downstream_use_failures,
        "layer_record_counts": {
            layer: sum(
                len(records)
                for record_type, records in outputs.items()
                if output_layer_for_record_type(record_type) == layer
            )
            for layer in ("raw_normalized", "evidence", "evaluation")
        },
        "requires_human_review_counts": {
            record_type: sum(1 for record in records if record.get("requires_human_review"))
            for record_type, records in sorted(outputs.items())
            if any("requires_human_review" in record for record in records)
        },
    }


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def run_batch(batch_dir: Path) -> dict[str, Any]:
    raw_inputs = batch_dir / "raw_inputs"
    output_dir = batch_dir / "outputs"
    raw_output_dir = output_dir / "raw_normalized"
    evidence_output_dir = output_dir / "evidence"
    evaluation_output_dir = output_dir / "evaluation"
    synthesis_output_dir = output_dir / "synthesis"
    validation_dir = batch_dir / "validation"

    remove_generated_outputs(output_dir, validation_dir)

    outputs: dict[str, list[dict[str, Any]]] = {}
    source_manifests: list[dict[str, Any]] = []
    source_bundles: list[dict[str, Any]] = []

    for path in sorted(raw_inputs.iterdir()):
        if path.suffix == ".json":
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, dict) and "plots" in payload:
                addition, bundle = normalize_book_source(path, payload)
                source_kind = "book_plot_corpus"
            elif isinstance(payload, list):
                addition, bundle = normalize_test_set(path, payload)
                source_kind = "scene_benchmark_corpus"
            else:
                continue
        elif path.name == "ood_books_for_coser_models.txt":
            addition, bundle = normalize_ood_manifest(path)
            source_kind = "evaluation_book_manifest"
        else:
            continue
        merge_outputs(outputs, addition)
        source_bundles.append(bundle)
        source_manifests.append(
            source_manifest_entry(
                path=path,
                source_kind=source_kind,
                source_base=bundle["source_base"],
                outputs=addition,
            )
        )

    validation_report = validate_outputs(outputs)
    synthesis_bundle = build_synthesis_bundle(source_bundles, outputs)

    for record_type, records in sorted(outputs.items()):
        layer = output_layer_for_record_type(record_type)
        if layer == "raw_normalized":
            target_dir = raw_output_dir
        elif layer == "evaluation":
            target_dir = evaluation_output_dir
        else:
            target_dir = evidence_output_dir
        write_jsonl(target_dir / f"{record_type}.jsonl", records)

    for bundle_name, bundle_payload in synthesis_bundle.items():
        write_json(synthesis_output_dir / f"{bundle_name}.json", bundle_payload)

    write_json(validation_dir / "validation_report.json", validation_report)

    manifest = {
        "batch_id": "agent_book_chunk_relation_evaluation_batch",
        "created_at": datetime.now(UTC).isoformat(),
        "production_status": "canonical_production_ready",
        "sources_handled": source_manifests,
        "outputs_created": [
            {
                "record_type": record_type,
                "output_layer": output_layer_for_record_type(record_type),
                "relative_path": str(
                    (
                        raw_output_dir
                        if output_layer_for_record_type(record_type) == "raw_normalized"
                        else (
                            evaluation_output_dir
                            if output_layer_for_record_type(record_type) == "evaluation"
                            else evidence_output_dir
                        )
                    )
                    .joinpath(f"{record_type}.jsonl")
                    .relative_to(batch_dir)
                ),
                "record_count": len(records),
                "allowed_downstream_use": expected_downstream_use(record_type),
            }
            for record_type, records in sorted(outputs.items())
        ]
        + [
            {
                "record_type": bundle_name,
                "output_layer": "synthesis",
                "relative_path": str(
                    synthesis_output_dir.joinpath(f"{bundle_name}.json").relative_to(batch_dir)
                ),
                "record_count": 1,
                "allowed_downstream_use": (
                    "qa_only"
                    if bundle_name
                    in {"qa_evaluation_fixture_bundle", "continuity_checkpoint_bundle"}
                    else "abstraction_only"
                ),
            }
            for bundle_name in sorted(synthesis_bundle)
        ],
        "canonical_output_roots": {
            "raw_normalized": "outputs/raw_normalized",
            "evidence": "outputs/evidence",
            "evaluation": "outputs/evaluation",
            "synthesis": "outputs/synthesis",
            "validation": "validation",
        },
        "canonical_outputs": {
            "raw_normalized": {
                record_type: {
                    "path": str(
                        raw_output_dir.joinpath(f"{record_type}.jsonl").relative_to(batch_dir)
                    ),
                    "record_count": len(records),
                }
                for record_type, records in sorted(outputs.items())
                if output_layer_for_record_type(record_type) == "raw_normalized"
            },
            "evidence": {
                record_type: {
                    "path": str(
                        evidence_output_dir.joinpath(f"{record_type}.jsonl").relative_to(batch_dir)
                    ),
                    "record_count": len(records),
                    "allowed_downstream_use": "abstraction_only",
                }
                for record_type, records in sorted(outputs.items())
                if output_layer_for_record_type(record_type) == "evidence"
            },
            "evaluation": {
                record_type: {
                    "path": str(
                        evaluation_output_dir.joinpath(f"{record_type}.jsonl").relative_to(
                            batch_dir
                        )
                    ),
                    "record_count": len(records),
                    "allowed_downstream_use": "qa_only",
                }
                for record_type, records in sorted(outputs.items())
                if output_layer_for_record_type(record_type) == "evaluation"
            },
            "synthesis": {
                bundle_name: {
                    "path": str(
                        synthesis_output_dir.joinpath(f"{bundle_name}.json").relative_to(batch_dir)
                    ),
                    "allowed_downstream_use": payload["safe_use_posture"],
                }
                for bundle_name, payload in sorted(synthesis_bundle.items())
            },
        },
        "downstream_entrypoints": {
            "scene_lexicon_pack": "outputs/synthesis/scene_lexicon_evidence_bundle.json",
            "diction_pack": "outputs/synthesis/diction_pack_evidence_bundle.json",
            "qa_evaluation_fixture_bundle": "outputs/synthesis/qa_evaluation_fixture_bundle.json",
            "continuity_checkpoint_bundle": "outputs/synthesis/continuity_checkpoint_bundle.json",
        },
        "safe_use_posture": {
            "default_allowed_downstream_use": "abstraction_only",
            "evaluation_record_posture": "qa_only",
            "qa_bundle_posture": "qa_only",
            "license_status": "unknown",
            "requires_human_review": True,
            "rationale": [
                "The copied raw sources contain expressive narrative text.",
                (
                    "Outputs are restricted to summaries, counts, abstractions, "
                    "and benchmark fixtures."
                ),
            ],
        },
        "intentionally_excluded": [
            {
                "path": "raw_inputs",
                "reason": (
                    "Copied working inputs remain non-canonical source material and are excluded "
                    "from downstream retrieval or generation."
                ),
            }
        ],
        "unresolved_issues": [
            "Source licenses are not declared inside the raw batch and remain unknown.",
            (
                "Scene-function labels are heuristic and require editorial review "
                "before pack population."
            ),
            (
                "Raw sources do not expose explicit QA questions/answers, so "
                "evaluation outputs stay fixture-oriented."
            ),
        ],
        "validation_report": "validation/validation_report.json",
        "rerun_command": (
            "python -m novelwriter.book_batch_normalizer " f"--batch-dir '{batch_dir}'"
        ),
    }
    write_json(batch_dir / "batch_manifest.json", manifest)
    notes = "\n".join(
        [
            "# Batch Implementation Notes",
            "",
            f"- Batch folder: `{batch_dir}`",
            f"- Rerun command: `{manifest['rerun_command']}`",
            "- Canonical production outputs:",
            "  - `outputs/raw_normalized/` for source-facing normalized tables",
            "  - `outputs/evidence/` for abstraction-only promotion candidates",
            "  - `outputs/evaluation/` for QA-only benchmark and continuity fixtures",
            "  - `outputs/synthesis/` for downstream-ready bundle entrypoints",
            (
                "- Safe-use posture: raw/evidence outputs are abstraction-only, while "
                "evaluation records and QA bundles are QA-only."
            ),
            (
                "- Downstream entrypoints: use `scene_lexicon_evidence_bundle.json` and "
                "`diction_pack_evidence_bundle.json` for editorial pack authoring, and "
                "use `qa_evaluation_fixture_bundle.json` plus "
                "`continuity_checkpoint_bundle.json` only for QA/evaluation tooling."
            ),
            (
                "- Intentionally excluded: `raw_inputs/` stays as copied source material "
                "for provenance only and is not part of the canonical downstream asset layer."
            ),
            (
                "- Remaining integration: pack-population should consume the synthesis "
                "bundles directly after human review confirms the heuristic scene-function "
                "and diction abstractions."
            ),
            "- Validation: inspect `validation/validation_report.json` after every rerun.",
        ]
    )
    (batch_dir / "IMPLEMENTATION_NOTES.md").write_text(notes + "\n", encoding="utf-8")
    return {
        "outputs": outputs,
        "validation_report": validation_report,
        "manifest": manifest,
        "synthesis_bundle": synthesis_bundle,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Normalize the isolated book/chunk/relation/evaluation batch."
    )
    parser.add_argument(
        "--batch-dir",
        type=Path,
        default=DEFAULT_BATCH_DIR,
        help="Path to the agent-specific batch working directory.",
    )
    args = parser.parse_args()
    result = run_batch(args.batch_dir.resolve())
    print(
        json.dumps(
            {
                "status": result["validation_report"]["status"],
                "record_counts": result["validation_report"]["record_counts"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
