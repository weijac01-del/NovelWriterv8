# ruff: noqa: E501

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

BATCH_ROOT = Path(__file__).resolve().parent
RAW_INPUTS = BATCH_ROOT / "raw_inputs"
RAW_OUTPUTS = BATCH_ROOT / "outputs" / "raw_normalized"
EVIDENCE_OUTPUTS = BATCH_ROOT / "outputs" / "evidence_candidates"
BUNDLE_OUTPUTS = BATCH_ROOT / "outputs" / "synthesis_bundles"
PRODUCTION_OUTPUTS = BATCH_ROOT / "outputs" / "production_ready"
PRODUCTION_EVIDENCE_OUTPUTS = PRODUCTION_OUTPUTS / "evidence_candidates"
PRODUCTION_BUNDLE_OUTPUTS = PRODUCTION_OUTPUTS / "synthesis_bundles"
GATED_OUTPUTS = BATCH_ROOT / "outputs" / "gated"
GATED_EVIDENCE_OUTPUTS = GATED_OUTPUTS / "evidence_candidates"
GATED_BUNDLE_OUTPUTS = GATED_OUTPUTS / "synthesis_bundles"
MANIFEST_OUTPUTS = BATCH_ROOT / "manifests"

SEMANTIC_PREFIXES = ("noun.", "verb.", "adj.", "adv.")
ENTRY_PREFIX = "entries-"
SEMANTIC_ALLOWED_USE = "direct_structured_ingestion"
ABSTRACTION_ONLY = "abstraction_only"
GRAPH_ALLOWED_USE = "direct_structured_ingestion"

STOPWORDS = {
    "a",
    "about",
    "after",
    "again",
    "all",
    "also",
    "am",
    "an",
    "and",
    "any",
    "are",
    "as",
    "at",
    "be",
    "because",
    "been",
    "before",
    "being",
    "but",
    "by",
    "can",
    "could",
    "did",
    "do",
    "does",
    "doing",
    "for",
    "from",
    "had",
    "has",
    "have",
    "he",
    "her",
    "here",
    "hers",
    "him",
    "his",
    "how",
    "i",
    "if",
    "in",
    "into",
    "is",
    "it",
    "its",
    "itself",
    "just",
    "me",
    "more",
    "most",
    "my",
    "no",
    "not",
    "now",
    "of",
    "on",
    "one",
    "only",
    "or",
    "our",
    "out",
    "over",
    "own",
    "s",
    "same",
    "she",
    "should",
    "so",
    "some",
    "such",
    "than",
    "that",
    "the",
    "their",
    "them",
    "themselves",
    "then",
    "there",
    "these",
    "they",
    "this",
    "those",
    "through",
    "to",
    "too",
    "under",
    "until",
    "up",
    "very",
    "was",
    "we",
    "were",
    "what",
    "when",
    "where",
    "which",
    "while",
    "who",
    "why",
    "will",
    "with",
    "would",
    "you",
    "your",
}

PERSONA_ARCHETYPE_RULES = {
    "protective_guide": {"protective", "fierce", "guardian", "shield", "defend", "mother", "mentor"},
    "gentle_confidant": {"gentle", "kind", "compassion", "compassionate", "innocent", "comfort", "solace"},
    "cunning_operator": {"cunning", "scheming", "deceptive", "strategic", "calculating", "manipulative"},
    "dry_wit": {"sarcastic", "sardonic", "witty", "irreverent", "amused", "teasing"},
    "haunted_survivor": {"grief", "haunted", "wounded", "trauma", "survive", "scarred"},
    "duty_bound_authority": {"duty", "honor", "formal", "disciplined", "captain", "leader", "commander"},
}

FORMALITY_HIGH = {"formal", "polite", "courtly", "noble", "refined", "disciplined", "proper"}
FORMALITY_LOW = {"irreverent", "casual", "rough", "gritty", "street", "informal"}
DIRECTNESS_HIGH = {"blunt", "direct", "forceful", "commanding", "assertive", "frank", "urgent"}
DIRECTNESS_LOW = {"hesitant", "gentle", "careful", "indirect", "soft", "nervous"}
VERBOSITY_HIGH = {"talkative", "rambling", "eloquent", "storytelling", "verbose"}
VERBOSITY_LOW = {"quiet", "stoic", "brief", "laconic", "reserved"}
MASKING_HIGH = {"guarded", "stoic", "secretive", "reserved", "composed"}
METAPHOR_HIGH = {"poetic", "lyrical", "dreamy", "symbolic", "imaginative"}

MEDICAL_TERMS = {
    "doctor",
    "hospital",
    "patient",
    "medical",
    "nurse",
    "clinic",
    "vaccine",
    "vaccines",
    "medication",
    "medicine",
    "symptom",
    "treatment",
    "diagnosis",
    "smoking",
    "checkup",
    "check",
    "ward",
    "injuries",
}
COMMUNICATION_TERMS = {
    "letter",
    "tell",
    "ask",
    "reply",
    "conversation",
    "speak",
    "speech",
    "dialogue",
    "message",
    "explain",
    "discuss",
}
CONFLICT_TERMS = {
    "conflict",
    "danger",
    "threat",
    "fight",
    "argue",
    "war",
    "injury",
    "injuries",
    "recovering",
}
EMOTION_TERMS = {
    "fear",
    "hope",
    "worry",
    "grief",
    "comfort",
    "love",
    "anger",
    "anxious",
    "dread",
}


@dataclass
class JsonlGzWriter:
    path: Path

    def __post_init__(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = gzip.open(self.path, "wt", encoding="utf-8")
        self.count = 0

    def write(self, record: dict) -> None:
        self._fh.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
        self.count += 1

    def close(self) -> None:
        self._fh.close()


def tokenize(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-zA-Z][a-zA-Z'-]+", text.lower())
        if len(token) > 2 and token not in STOPWORDS
    ]


def top_terms(counter: Counter[str], size: int, *, reverse: bool = True) -> list[str]:
    items = sorted(counter.items(), key=lambda item: (item[1], item[0]), reverse=reverse)
    return [term for term, _count in items[:size]]


def classify_persona_archetype(tokens: Iterable[str]) -> str:
    token_set = set(tokens)
    best_label = "grounded_operator"
    best_score = 0
    for label, lexicon in PERSONA_ARCHETYPE_RULES.items():
        score = len(token_set & lexicon)
        if score > best_score:
            best_label = label
            best_score = score
    return best_label


def score_scale(tokens: set[str], high_terms: set[str], low_terms: set[str], *, high: str, low: str) -> str:
    high_score = len(tokens & high_terms)
    low_score = len(tokens & low_terms)
    if high_score > low_score:
        return high
    if low_score > high_score:
        return low
    return "mid"


def guess_voice_features(tokens: list[str], text: str) -> dict:
    token_set = set(tokens)
    sentence_count = max(1, len(re.findall(r"[.!?]", text)))
    avg_sentence_len = max(1, len(tokens) // sentence_count)
    verbosity = score_scale(token_set, VERBOSITY_HIGH, VERBOSITY_LOW, high="high", low="low")
    if verbosity == "mid":
        verbosity = "high" if avg_sentence_len >= 22 else "mid" if avg_sentence_len >= 11 else "low"
    return {
        "formality": score_scale(token_set, FORMALITY_HIGH, FORMALITY_LOW, high="high", low="low"),
        "verbosity": verbosity,
        "directness": score_scale(token_set, DIRECTNESS_HIGH, DIRECTNESS_LOW, high="high", low="low"),
        "metaphor_tendency": "high" if token_set & METAPHOR_HIGH else "mid",
        "hedging_rate": "high" if {"perhaps", "maybe", "seems", "appears"} & token_set else "mid",
        "baseline_masking": "high" if token_set & MASKING_HIGH else "mid",
    }


def summarize_terms(tokens: list[str], limit: int = 8) -> list[str]:
    counter = Counter(tokens)
    return [term for term, _count in counter.most_common(limit)]


def sha1_for_text(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def sha1_for_file(path: Path) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def listify(value) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def stringify_payload(value) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def relative(path: Path) -> str:
    return path.relative_to(BATCH_ROOT).as_posix()


def reset_directory(path: Path) -> None:
    """Remove and recreate a generated output directory before repopulating it."""
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def source_family(path: Path) -> str:
    name = path.name
    if name.startswith(SEMANTIC_PREFIXES):
        return "semantic_backbone"
    if name.startswith(ENTRY_PREFIX):
        return "diction_support"
    if name == "frames.json":
        return "phrase_pattern_support"
    if name == "character_codex.json":
        return "persona_system"
    if name == "test_set.json":
        return "scene_database"
    if name == "train 2.csv":
        return "narrative_graph"
    raise ValueError(f"Unsupported source family for {name}")


def source_license(path: Path) -> str:
    family = source_family(path)
    return "unknown" if family in {"persona_system", "scene_database", "narrative_graph"} else "licensed"


def source_allowed_use(path: Path) -> str:
    family = source_family(path)
    if family == "semantic_backbone":
        return SEMANTIC_ALLOWED_USE
    if family == "diction_support":
        return SEMANTIC_ALLOWED_USE
    if family == "narrative_graph":
        return GRAPH_ALLOWED_USE
    return ABSTRACTION_ONLY


def provenance_posture(path: Path) -> str:
    family = source_family(path)
    if family in {"semantic_backbone", "diction_support", "phrase_pattern_support"}:
        return "structured_import_requires_attribution_check"
    return "third_party_ip_requires_abstraction_only_gating"


def text_policy(path: Path) -> str:
    family = source_family(path)
    if family in {"semantic_backbone", "diction_support", "phrase_pattern_support"}:
        return "direct_structured_ingestion"
    if family == "narrative_graph":
        return "graph_structure_direct_text_abstracted"
    return "abstracted_profile_no_direct_text_reuse"


def make_source_meta(path: Path) -> dict:
    family = source_family(path)
    name = path.name
    split = name.replace(".json", "").replace(".csv", "")
    return {
        "source_id": f"AGENT3::{split.upper().replace(' ', '_').replace('.', '_').replace('-', '_')}",
        "source_name": name,
        "source_url": f"file://{path.resolve()}",
        "source_surface": family,
        "source_split": split,
        "source_config": {"family": family},
        "source_file_path": relative(path),
        "license_status": source_license(path),
        "provenance_posture": provenance_posture(path),
        "allowed_downstream_use": source_allowed_use(path),
        "source_mode": family,
    }


def build_raw_record(meta: dict, record_type: str, record_id: str, raw_payload: dict, notes: str, *, requires_review: bool | None = None) -> dict:
    record = {
        **meta,
        "record_type": record_type,
        "record_id": record_id,
        "raw_payload": raw_payload,
        "text_handling_policy": text_policy(Path(BATCH_ROOT / meta["source_file_path"])),
        "notes": notes,
    }
    if requires_review is not None:
        record["requires_human_review"] = requires_review
    return record


def build_candidate_record(
    *,
    source_id: str,
    source_name: str,
    source_mode: str,
    allowed_downstream_use: str,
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
    candidate_payload: dict,
    notes: str,
    source_url: str = "batch://agent_3_semantic_diction_supplemental_batch",
) -> dict:
    return {
        "source_id": source_id,
        "source_name": source_name,
        "source_url": source_url,
        "source_mode": source_mode,
        "allowed_downstream_use": allowed_downstream_use,
        "record_type": record_type,
        "record_id": record_id,
        "target_pack_family": target_pack_family,
        "target_pack_id_candidate": target_pack_id_candidate,
        "target_field": target_field,
        "evidence_role": evidence_role,
        "extraction_confidence": round(extraction_confidence, 4),
        "aggregation_method": aggregation_method,
        "support_count": support_count,
        "requires_human_review": requires_human_review,
        "candidate_payload": candidate_payload,
        "notes": notes,
    }


def build_bundle(
    *,
    bundle_id: str,
    target_pack_family: str,
    bundle_kind: str,
    production_status: str,
    allowed_downstream_use: str,
    requires_human_review: bool,
    source_modes: list[str],
    evidence_tables: list[str],
    text_handling_policy: str,
    downstream_use_notes: str,
    risk_flags: list[str],
    payload: dict,
) -> dict:
    return {
        "bundle_id": bundle_id,
        "bundle_version": "v1.0",
        "target_pack_family": target_pack_family,
        "bundle_kind": bundle_kind,
        "production_status": production_status,
        "allowed_downstream_use": allowed_downstream_use,
        "requires_human_review": requires_human_review,
        "source_modes": sorted(source_modes),
        "evidence_tables": evidence_tables,
        "text_handling_policy": text_handling_policy,
        "downstream_use_notes": downstream_use_notes,
        **payload,
        "risk_flags": risk_flags,
    }


def read_jsonl_gz(path: Path) -> list[dict]:
    records = []
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            records.append(json.loads(line))
    return records


def write_jsonl_gz(path: Path, records: list[dict]) -> int:
    writer = JsonlGzWriter(path)
    for record in records:
        writer.write(record)
    writer.close()
    return writer.count


def evidence_partition_metadata(source_path: Path, output_path: Path, records: list[dict], production_status: str) -> dict:
    return {
        "classification": production_status,
        "output_kind": "evidence_candidate",
        "path": relative(output_path),
        "source_path": relative(source_path),
        "record_count": len(records),
        "record_types": sorted({record["record_type"] for record in records}),
        "target_pack_families": sorted({record["target_pack_family"] for record in records}),
        "allowed_downstream_uses": sorted({record["allowed_downstream_use"] for record in records}),
        "requires_human_review": any(record["requires_human_review"] for record in records),
        "source_modes": sorted({record["source_mode"] for record in records}),
    }


def bundle_partition_metadata(source_path: Path, output_path: Path, bundle: dict, production_status: str) -> dict:
    return {
        "classification": production_status,
        "output_kind": "synthesis_bundle",
        "path": relative(output_path),
        "source_path": relative(source_path),
        "bundle_id": bundle["bundle_id"],
        "bundle_kind": bundle["bundle_kind"],
        "target_pack_family": bundle["target_pack_family"],
        "allowed_downstream_use": bundle["allowed_downstream_use"],
        "requires_human_review": bundle["requires_human_review"],
        "source_modes": bundle["source_modes"],
        "evidence_tables": bundle["evidence_tables"],
        "text_handling_policy": bundle["text_handling_policy"],
    }


def build_pack_map(canonical_outputs: list[dict], gated_outputs: list[dict]) -> dict:
    """Group canonical and gated output paths by target pack family for downstream consumers."""
    pack_map: dict[str, dict[str, list[str] | str]] = {}
    for classification, outputs in (("canonical", canonical_outputs), ("gated", gated_outputs)):
        for output in outputs:
            families = output.get("target_pack_families") or [output.get("target_pack_family")]
            for family in families:
                if family is None:
                    continue
                family_map = pack_map.setdefault(
                    family,
                    {
                        "canonical_outputs": [],
                        "gated_outputs": [],
                        "notes": "",
                    },
                )
                family_map[f"{classification}_outputs"].append(output["path"])
    for _family, family_map in pack_map.items():
        if family_map["canonical_outputs"]:
            family_map["notes"] = "Use canonical outputs directly for downstream pack-building."
        else:
            family_map["notes"] = "No canonical production-ready outputs yet; use gated assets only after review."
    return pack_map


def parse_train_dialogue(dialogue: str) -> list[dict]:
    turns = []
    for chunk in dialogue.splitlines():
        if ":" not in chunk:
            continue
        speaker, message = chunk.split(":", 1)
        turns.append({"speaker": speaker.strip("# "), "message": message.strip()})
    return turns


def classify_scene_family(text: str) -> str:
    tokens = set(tokenize(text))
    if tokens & {"letter", "secret", "astonished", "rumor", "engagement", "reveal", "truth"}:
        return "revelation_exchange"
    if tokens & MEDICAL_TERMS:
        return "consultation_scene"
    if tokens & {"investigate", "why", "how", "explain", "recover", "events"}:
        return "investigation_or_explanation"
    if tokens & {"comfort", "solace", "healing", "recovering"}:
        return "comfort_or_repair"
    if tokens & CONFLICT_TERMS:
        return "interpersonal_confrontation"
    return "dialogue_exchange"


def classify_phrase_pattern(text: str) -> str:
    lower = text.lower()
    if "?" in lower:
        return "question_answer_pressure"
    if any(phrase in lower for phrase in ["you should", "please", "let us", "let's", "must"]):
        return "instruction_guidance"
    if any(phrase in lower for phrase in ["don't worry", "it will", "ok", "okay", "fine"]):
        return "reassurance_or_compliance"
    if any(phrase in lower for phrase in ["i have", "i know", "i found", "i received", "it seems"]):
        return "disclosure_or_update"
    return "statement_exchange"


def domain_from_tokens(tokens: set[str]) -> str:
    if tokens & MEDICAL_TERMS:
        return "medical_dialogue"
    if tokens & CONFLICT_TERMS:
        return "conflict_management"
    if tokens & EMOTION_TERMS:
        return "emotional_support"
    if tokens & COMMUNICATION_TERMS:
        return "communication_management"
    return "general_dialogue"


def anonymize_speakers(speakers: list[str]) -> tuple[list[str], dict[str, str]]:
    mapping: dict[str, str] = {}
    anonymized: list[str] = []
    for speaker in speakers:
        key = speaker or "Unknown"
        if key not in mapping:
            mapping[key] = f"SPEAKER_{len(mapping) + 1}"
        anonymized.append(mapping[key])
    return anonymized, mapping


def main() -> None:
    RAW_OUTPUTS.mkdir(parents=True, exist_ok=True)
    EVIDENCE_OUTPUTS.mkdir(parents=True, exist_ok=True)
    BUNDLE_OUTPUTS.mkdir(parents=True, exist_ok=True)
    MANIFEST_OUTPUTS.mkdir(parents=True, exist_ok=True)
    reset_directory(PRODUCTION_OUTPUTS)
    reset_directory(GATED_OUTPUTS)

    raw_writer_names = [
        "raw_synset_record",
        "raw_lemma_record",
        "raw_example_record",
        "raw_semantic_relation_record",
        "raw_domain_term_record",
        "raw_phrase_pattern_record",
        "raw_voice_pattern_record",
        "raw_persona_record",
        "raw_scene_database_record",
        "raw_graph_record",
        "raw_metadata_record",
    ]
    evidence_writer_names = [
        "lexicon_band_candidate",
        "term_cluster_candidate",
        "support_term_candidate",
        "taboo_or_confusable_term_candidate",
        "semantic_relation_candidate",
        "diction_pack_enrichment_candidate",
        "voice_pattern_candidate",
        "phrase_pattern_candidate",
        "persona_system_candidate",
        "scene_database_candidate",
        "narrative_graph_candidate",
        "qa_check_candidate",
    ]

    raw_writers = {
        name: JsonlGzWriter(RAW_OUTPUTS / f"{name}.jsonl.gz") for name in raw_writer_names
    }
    evidence_writers = {
        name: JsonlGzWriter(EVIDENCE_OUTPUTS / f"{name}.jsonl.gz") for name in evidence_writer_names
    }

    source_registry = []
    source_summaries = []
    lemma_domains: dict[str, Counter[str]] = defaultdict(Counter)
    relation_domains: dict[str, Counter[str]] = defaultdict(Counter)
    entry_domains: dict[str, Counter[str]] = defaultdict(Counter)
    confusable_terms: dict[str, list[str]] = defaultdict(list)
    frame_patterns: Counter[str] = Counter()
    phrase_pattern_counts: Counter[str] = Counter()
    phrase_support: dict[str, Counter[str]] = defaultdict(Counter)
    persona_archetypes: Counter[str] = Counter()
    persona_genres: dict[str, Counter[str]] = defaultdict(Counter)
    voice_profiles: dict[str, Counter[str]] = defaultdict(Counter)
    voice_terms: dict[str, Counter[str]] = defaultdict(Counter)
    scene_families: Counter[str] = Counter()
    scene_terms: dict[str, Counter[str]] = defaultdict(Counter)
    scene_terms_by_family: dict[str, Counter[str]] = defaultdict(Counter)
    graph_motifs: Counter[str] = Counter()
    graph_topics: dict[str, Counter[str]] = defaultdict(Counter)
    source_counts: dict[str, Counter[str]] = defaultdict(Counter)

    for path in sorted(RAW_INPUTS.iterdir()):
        if not path.is_file():
            continue
        meta = make_source_meta(path)
        source_registry.append({
            **meta,
            "source_sha1": sha1_for_file(path),
            "file_size_bytes": path.stat().st_size,
        })

        if path.name.startswith(SEMANTIC_PREFIXES):
            data = json.loads(path.read_text())
            domain = path.stem.split(".", 1)[1] if "." in path.stem else path.stem
            for synset_id, payload in sorted(data.items()):
                record_id = f"{meta['source_id']}::{synset_id}"
                members = sorted(payload.get("members", []))
                definition = payload.get("definition", "")
                examples = listify(payload.get("example"))
                hypernyms = listify(payload.get("hypernym"))
                raw_writers["raw_synset_record"].write(
                    build_raw_record(
                        meta,
                        "raw_synset_record",
                        record_id,
                        {
                            "definition": definition,
                            "members": members,
                            "hypernym": hypernyms,
                            "part_of_speech": payload.get("partOfSpeech"),
                            "ili": payload.get("ili"),
                            "wikidata": payload.get("wikidata"),
                        },
                        f"Structured semantic synset from {path.name}.",
                    )
                )
                source_counts[path.name]["raw_synset_record"] += 1
                for lemma in members:
                    lemma_domains[domain][lemma.lower()] += 1
                    raw_writers["raw_lemma_record"].write(
                        build_raw_record(
                            meta,
                            "raw_lemma_record",
                            f"{record_id}::LEMMA::{lemma.lower()}",
                            {
                                "lemma": lemma,
                                "part_of_speech": payload.get("partOfSpeech"),
                                "synset_id": synset_id,
                                "semantic_domain": domain,
                            },
                            "Lemma membership extracted from structured synset data.",
                        )
                    )
                    source_counts[path.name]["raw_lemma_record"] += 1
                for idx, example in enumerate(examples):
                    example_text = stringify_payload(example)
                    raw_writers["raw_example_record"].write(
                        build_raw_record(
                            meta,
                            "raw_example_record",
                            f"{record_id}::EXAMPLE::{idx}",
                            {
                                "example_text": example_text,
                                "example_sha1": sha1_for_text(example_text),
                                "token_count": len(tokenize(example_text)),
                            },
                            "Example usage retained from structured semantic source.",
                        )
                    )
                    source_counts[path.name]["raw_example_record"] += 1
                for target in hypernyms:
                    relation_domains[domain][str(target)] += 1
                    raw_writers["raw_semantic_relation_record"].write(
                        build_raw_record(
                            meta,
                            "raw_semantic_relation_record",
                            f"{record_id}::HYPERNYM::{target}",
                            {
                                "relation_type": "hypernym",
                                "source_synset_id": synset_id,
                                "target_synset_id": target,
                                "semantic_domain": domain,
                            },
                            "Direct hypernym edge preserved for semantic backbone ingestion.",
                        )
                    )
                    source_counts[path.name]["raw_semantic_relation_record"] += 1

        elif path.name.startswith(ENTRY_PREFIX):
            data = json.loads(path.read_text())
            for term, pos_map in sorted(data.items()):
                confusable = len(pos_map) > 1 or term.lower() != term
                if confusable:
                    confusable_terms[path.stem].append(term)
                for pos, payload in sorted(pos_map.items()):
                    senses = payload.get("sense", [])
                    pronunciations = payload.get("pronunciation", [])
                    sense_ids = [sense.get("id") for sense in senses if isinstance(sense, dict) and sense.get("id")]
                    synsets = [sense.get("synset") for sense in senses if isinstance(sense, dict) and sense.get("synset")]
                    entry_domains[pos][term.lower()] += max(1, len(synsets))
                    raw_writers["raw_domain_term_record"].write(
                        build_raw_record(
                            meta,
                            "raw_domain_term_record",
                            f"{meta['source_id']}::{term.lower()}::{pos}",
                            {
                                "term": term,
                                "part_of_speech": pos,
                                "sense_ids": sense_ids,
                                "synset_ids": synsets,
                                "pronunciations": pronunciations,
                            },
                            "Dictionary entry normalized for diction-support lookups.",
                        )
                    )
                    source_counts[path.name]["raw_domain_term_record"] += 1
                    raw_writers["raw_lemma_record"].write(
                        build_raw_record(
                            meta,
                            "raw_lemma_record",
                            f"{meta['source_id']}::ENTRY::{term.lower()}::{pos}",
                            {
                                "lemma": term,
                                "part_of_speech": pos,
                                "sense_count": len(senses),
                                "dictionary_entry": True,
                            },
                            "Lemma extracted from Open English WordNet entry index.",
                        )
                    )
                    source_counts[path.name]["raw_lemma_record"] += 1

        elif path.name == "frames.json":
            data = json.loads(path.read_text())
            for frame_name, template in sorted(data.items()):
                pattern_family = classify_phrase_pattern(template)
                frame_patterns[pattern_family] += 1
                phrase_pattern_counts[pattern_family] += 1
                phrase_support[pattern_family][frame_name] += 1
                raw_writers["raw_phrase_pattern_record"].write(
                    build_raw_record(
                        meta,
                        "raw_phrase_pattern_record",
                        f"{meta['source_id']}::{frame_name}",
                        {
                            "frame_name": frame_name,
                            "template": template,
                            "placeholder_count": template.count("----"),
                            "pattern_family": pattern_family,
                        },
                        "Argument-structure frame captured as abstraction-safe phrase pattern support.",
                    )
                )
                source_counts[path.name]["raw_phrase_pattern_record"] += 1

        elif path.name == "character_codex.json":
            data = json.loads(path.read_text())
            for idx, item in enumerate(data):
                text = f"{item.get('description', '')} {item.get('scenario', '')}"
                tokens = tokenize(text)
                archetype = classify_persona_archetype(tokens)
                features = guess_voice_features(tokens, text)
                focus_terms = summarize_terms(tokens, 10)
                persona_archetypes[archetype] += 1
                persona_genres[item.get("genre", "unknown")][archetype] += 1
                for field, value in features.items():
                    voice_profiles[archetype][f"{field}:{value}"] += 1
                for term in focus_terms:
                    voice_terms[archetype][term] += 1
                base_id = f"{meta['source_id']}::{idx:05d}"
                raw_writers["raw_persona_record"].write(
                    build_raw_record(
                        meta,
                        "raw_persona_record",
                        base_id,
                        {
                            "media_type": item.get("media_type"),
                            "genre": item.get("genre"),
                            "character_name": item.get("character_name"),
                            "media_source": item.get("media_source"),
                            "archetype_label": archetype,
                            "description_focus_terms": focus_terms,
                        },
                        "IP-bearing persona source abstracted into traits and metadata only.",
                        requires_review=True,
                    )
                )
                source_counts[path.name]["raw_persona_record"] += 1
                raw_writers["raw_voice_pattern_record"].write(
                    build_raw_record(
                        meta,
                        "raw_voice_pattern_record",
                        f"{base_id}::VOICE",
                        {
                            "archetype_label": archetype,
                            "voice_features": features,
                            "focus_terms": focus_terms,
                        },
                        "Voice-support record derived from descriptive metadata without copying dialogue lines.",
                        requires_review=True,
                    )
                )
                source_counts[path.name]["raw_voice_pattern_record"] += 1

        elif path.name == "test_set.json":
            data = json.loads(path.read_text())
            for idx, item in enumerate(data):
                text = " ".join(
                    [
                        item.get("scenario", ""),
                        item.get("topic", ""),
                        item.get("plot", {}).get("summary", ""),
                    ]
                )
                tokens = tokenize(text)
                ip_tokens = set(tokenize(item.get("book", "")))
                for name in item.get("major_characters", []):
                    ip_tokens.update(tokenize(name))
                for character in item.get("key_characters", []):
                    if isinstance(character, dict):
                        ip_tokens.update(tokenize(character.get("name", "")))
                filtered_tokens = [token for token in tokens if token not in ip_tokens]
                family = classify_scene_family(text)
                scene_families[family] += 1
                scene_domain = domain_from_tokens(set(filtered_tokens))
                for term in summarize_terms(filtered_tokens, 12):
                    scene_terms[scene_domain][term] += 1
                    scene_terms_by_family[family][term] += 1
                dialogues = item.get("dialogues", [])
                turn_count = len(dialogues)
                speakers = [turn.get("character", "Unknown") for turn in dialogues if isinstance(turn, dict)]
                anonymized_speakers, speaker_map = anonymize_speakers(speakers)
                unique_speakers = sorted(set(anonymized_speakers))
                edges = []
                for first, second in zip(
                    anonymized_speakers, anonymized_speakers[1:], strict=False
                ):
                    motif = f"{first}->{second}"
                    graph_motifs[motif] += 1
                    graph_topics[family][motif] += 1
                    edges.append({"from": first, "to": second})
                scene_id = f"{meta['source_id']}::{idx:04d}"
                raw_writers["raw_scene_database_record"].write(
                    build_raw_record(
                        meta,
                        "raw_scene_database_record",
                        scene_id,
                        {
                            "book": item.get("book"),
                            "topic": item.get("topic"),
                            "scene_family": family,
                            "dialogue_turn_count": turn_count,
                            "unique_speaker_count": len(unique_speakers),
                            "speaker_alias_map": speaker_map,
                            "focus_terms": summarize_terms(filtered_tokens, 10),
                        },
                        "Scene database record kept at abstract scene-function level.",
                        requires_review=True,
                    )
                )
                source_counts[path.name]["raw_scene_database_record"] += 1
                raw_writers["raw_graph_record"].write(
                    build_raw_record(
                        meta,
                        "raw_graph_record",
                        f"{scene_id}::GRAPH",
                        {
                            "node_labels": unique_speakers,
                            "edge_count": len(edges),
                            "scene_family": family,
                            "edge_samples": edges[:8],
                        },
                        "Narrative graph structure extracted from speaker transitions only.",
                        requires_review=True,
                    )
                )
                source_counts[path.name]["raw_graph_record"] += 1
                raw_writers["raw_phrase_pattern_record"].write(
                    build_raw_record(
                        meta,
                        "raw_phrase_pattern_record",
                        f"{scene_id}::PATTERN",
                        {
                            "pattern_family": classify_phrase_pattern(" ".join(turn.get("message", "") for turn in dialogues[:4])),
                            "scene_family": family,
                            "dialogue_turn_count": turn_count,
                        },
                        "Dialogue shape abstracted into reusable phrase-pattern support cues.",
                        requires_review=True,
                    )
                )
                phrase_pattern_counts[
                    classify_phrase_pattern(" ".join(turn.get("message", "") for turn in dialogues[:4]))
                ] += 1
                source_counts[path.name]["raw_phrase_pattern_record"] += 1

        elif path.name == "train 2.csv":
            with path.open() as handle:
                reader = csv.DictReader(handle)
                for idx, row in enumerate(reader):
                    turns = parse_train_dialogue(row.get("dialogue", ""))
                    joined_text = " ".join([row.get("summary", ""), row.get("topic", "")])
                    pattern_family = classify_phrase_pattern(joined_text + " " + row.get("dialogue", ""))
                    phrase_pattern_counts[pattern_family] += 1
                    phrase_support[pattern_family][row.get("topic", "general")] += 1
                    nodes = sorted({turn["speaker"] for turn in turns})
                    edges = []
                    for first, second in zip(turns, turns[1:], strict=False):
                        motif = f"{first['speaker']}->{second['speaker']}"
                        graph_motifs[motif] += 1
                        graph_topics[domain_from_tokens(set(tokenize(joined_text)))][motif] += 1
                        edges.append({"from": first["speaker"], "to": second["speaker"]})
                    graph_id = f"{meta['source_id']}::{row.get('id', idx)}"
                    raw_writers["raw_graph_record"].write(
                        build_raw_record(
                            meta,
                            "raw_graph_record",
                            graph_id,
                            {
                                "topic": row.get("topic"),
                                "node_labels": nodes,
                                "edge_count": len(edges),
                                "turn_count": len(turns),
                                "pattern_family": pattern_family,
                            },
                            "Dialogue sample reduced to graph and turn-pattern structure.",
                            requires_review=False,
                        )
                    )
                    source_counts[path.name]["raw_graph_record"] += 1
                    raw_writers["raw_phrase_pattern_record"].write(
                        build_raw_record(
                            meta,
                            "raw_phrase_pattern_record",
                            f"{graph_id}::PATTERN",
                            {
                                "topic": row.get("topic"),
                                "pattern_family": pattern_family,
                                "turn_count": len(turns),
                            },
                            "Dialogue-turn pattern abstracted from training dialogue pairs.",
                            requires_review=False,
                        )
                    )
                    source_counts[path.name]["raw_phrase_pattern_record"] += 1
        else:
            raise ValueError(f"Unhandled raw input: {path}")

    for path in sorted(RAW_INPUTS.iterdir()):
        if not path.is_file():
            continue
        meta = make_source_meta(path)
        raw_writers["raw_metadata_record"].write(
            build_raw_record(
                meta,
                "raw_metadata_record",
                f"{meta['source_id']}::METADATA",
                {
                    "source_sha1": sha1_for_file(path),
                    "file_size_bytes": path.stat().st_size,
                    "generated_record_counts": dict(source_counts[path.name]),
                },
                "Batch-local metadata and provenance registry entry.",
                requires_review=source_family(path) in {"persona_system", "scene_database"},
            )
        )
        source_summaries.append(
            {
                **meta,
                "source_sha1": sha1_for_file(path),
                "file_size_bytes": path.stat().st_size,
                "generated_record_counts": dict(source_counts[path.name]),
            }
        )

    for domain in sorted(lemma_domains):
        counter = lemma_domains[domain]
        core = top_terms(counter, 12)
        secondary = top_terms(Counter({k: v for k, v in list(counter.items())[12:60]}), 12)
        rare = top_terms(Counter({k: v for k, v in counter.items() if v == 1}), 12, reverse=False)
        evidence_writers["lexicon_band_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::LEXICON::{domain.upper()}",
                source_name=f"semantic_backbone::{domain}",
                source_mode="semantic_backbone",
                allowed_downstream_use=SEMANTIC_ALLOWED_USE,
                record_type="lexicon_band_candidate",
                record_id=f"LEXICON::{domain}",
                target_pack_family="diction_pack",
                target_pack_id_candidate=f"DICTION-{domain.upper().replace('.', '-')}-ENRICHMENT-V1",
                target_field="term_bands",
                evidence_role="lemma_frequency_band",
                extraction_confidence=0.91,
                aggregation_method="synset_member_frequency",
                support_count=sum(counter.values()),
                requires_human_review=False,
                candidate_payload={
                    "semantic_domain": domain,
                    "core_terms": core,
                    "secondary_terms": secondary,
                    "rare_terms": rare,
                },
                notes="Derived from semantic synset member frequency counts.",
            )
        )
        evidence_writers["term_cluster_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::TERMCLUSTER::{domain.upper()}",
                source_name=f"semantic_backbone::{domain}",
                source_mode="semantic_backbone",
                allowed_downstream_use=SEMANTIC_ALLOWED_USE,
                record_type="term_cluster_candidate",
                record_id=f"TERMCLUSTER::{domain}",
                target_pack_family="diction_pack",
                target_pack_id_candidate=f"DICTION-{domain.upper().replace('.', '-')}-ENRICHMENT-V1",
                target_field="term_bands.core_terms",
                evidence_role="semantic_domain_cluster",
                extraction_confidence=0.88,
                aggregation_method="top_lemma_cluster",
                support_count=len(counter),
                requires_human_review=False,
                candidate_payload={
                    "cluster_label": domain,
                    "top_terms": core,
                    "support_terms": top_terms(counter, 24),
                },
                notes="Cluster candidate for diction-support and semantic backbone alignment.",
            )
        )

    for pos, counter in sorted(entry_domains.items()):
        evidence_writers["support_term_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::SUPPORTTERM::{pos.upper()}",
                source_name=f"entries::{pos}",
                source_mode="diction_support",
                allowed_downstream_use=SEMANTIC_ALLOWED_USE,
                record_type="support_term_candidate",
                record_id=f"SUPPORTTERM::{pos}",
                target_pack_family="diction_pack",
                target_pack_id_candidate=f"DICTION-ENTRY-{pos.upper()}-SUPPORT-V1",
                target_field="term_bands.secondary_terms",
                evidence_role="dictionary_entry_support",
                extraction_confidence=0.84,
                aggregation_method="entry_sense_frequency",
                support_count=sum(counter.values()),
                requires_human_review=False,
                candidate_payload={
                    "part_of_speech": pos,
                    "terms": top_terms(counter, 20),
                },
                notes="Entry-index support terms for diction pack enrichment.",
            )
        )

    for entry_file, terms in sorted(confusable_terms.items()):
        if not terms:
            continue
        evidence_writers["taboo_or_confusable_term_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::CONFUSABLE::{entry_file.upper().replace('-', '_')}",
                source_name=entry_file,
                source_mode="diction_support",
                allowed_downstream_use=SEMANTIC_ALLOWED_USE,
                record_type="taboo_or_confusable_term_candidate",
                record_id=f"CONFUSABLE::{entry_file}",
                target_pack_family="diction_pack",
                target_pack_id_candidate="DICTION-CLARITY-GUARDRAILS-V1",
                target_field="term_bands.terms_to_avoid_or_limit",
                evidence_role="multi_pos_or_surface_confusable",
                extraction_confidence=0.73,
                aggregation_method="entry_surface_scan",
                support_count=len(terms),
                requires_human_review=False,
                candidate_payload={
                    "confusable_terms": sorted(terms)[:40],
                },
                notes="Terms with multi-POS or unusual surface forms that need human editorial review.",
            )
        )

    for domain, counter in sorted(relation_domains.items()):
        evidence_writers["semantic_relation_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::RELATION::{domain.upper()}",
                source_name=f"semantic_relations::{domain}",
                source_mode="semantic_backbone",
                allowed_downstream_use=SEMANTIC_ALLOWED_USE,
                record_type="semantic_relation_candidate",
                record_id=f"SEMREL::{domain}",
                target_pack_family="scene_lexicon_pack",
                target_pack_id_candidate=f"SCENE-SEMANTIC-{domain.upper().replace('.', '-')}-V1",
                target_field="compatibility_constraints.semantic_relations",
                evidence_role="hypernym_backbone",
                extraction_confidence=0.93,
                aggregation_method="hypernym_frequency",
                support_count=sum(counter.values()),
                requires_human_review=False,
                candidate_payload={
                    "semantic_domain": domain,
                    "top_target_synsets": [target for target, _ in counter.most_common(20)],
                },
                notes="Hypernym backbone candidate for scene function and taxonomy-aware enrichment.",
            )
        )

    for domain, counter in sorted(scene_terms.items()):
        evidence_writers["diction_pack_enrichment_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::DICTION::{domain.upper()}",
                source_name=f"scene_terms::{domain}",
                source_mode="diction_support",
                allowed_downstream_use=ABSTRACTION_ONLY,
                record_type="diction_pack_enrichment_candidate",
                record_id=f"DICTIONCAND::{domain}",
                target_pack_family="diction_pack",
                target_pack_id_candidate=f"DICTION-{domain.upper().replace('_', '-')}-SUPPORT-V1",
                target_field="scene_contexts",
                evidence_role="scene_dialogue_domain_support",
                extraction_confidence=0.8,
                aggregation_method="scene_topic_term_frequency",
                support_count=sum(counter.values()),
                requires_human_review=domain != "general_dialogue",
                candidate_payload={
                    "domain": domain,
                    "support_terms": top_terms(counter, 18),
                    "reader_facing_goal": "Keep dialogue domain-aware without overloading scenes with jargon.",
                },
                notes="Supplemental diction enrichment candidate derived from scene and dialogue topics.",
            )
        )

    for archetype, count in persona_archetypes.most_common(8):
        dominant_features = [feature for feature, _ in voice_profiles[archetype].most_common(6)]
        evidence_writers["voice_pattern_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::VOICE::{archetype.upper()}",
                source_name=f"persona_voice::{archetype}",
                source_mode="voice_support",
                allowed_downstream_use=ABSTRACTION_ONLY,
                record_type="voice_pattern_candidate",
                record_id=f"VOICE::{archetype}",
                target_pack_family="voice_pack",
                target_pack_id_candidate=f"VOICE-{archetype.upper().replace('_', '-')}-V1",
                target_field="idiolect",
                evidence_role="persona_trait_abstraction",
                extraction_confidence=0.79,
                aggregation_method="trait_cluster_frequency",
                support_count=count,
                requires_human_review=True,
                candidate_payload={
                    "voice_label": archetype,
                    "dominant_features": dominant_features,
                    "focus_terms": top_terms(voice_terms[archetype], 12),
                },
                notes="Voice candidate built from abstract persona trait clustering only.",
            )
        )
        evidence_writers["persona_system_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::PERSONA::{archetype.upper()}",
                source_name=f"persona_system::{archetype}",
                source_mode="persona_system",
                allowed_downstream_use=ABSTRACTION_ONLY,
                record_type="persona_system_candidate",
                record_id=f"PERSONA::{archetype}",
                target_pack_family="persona_system",
                target_pack_id_candidate=f"PERSONA-{archetype.upper().replace('_', '-')}-V1",
                target_field="trait_cluster_summary",
                evidence_role="archetype_cluster",
                extraction_confidence=0.77,
                aggregation_method="description_trait_frequency",
                support_count=count,
                requires_human_review=True,
                candidate_payload={
                    "archetype_label": archetype,
                    "genre_support": {
                        genre: genre_counts[archetype]
                        for genre, genre_counts in persona_genres.items()
                        if genre_counts[archetype]
                    },
                    "focus_terms": top_terms(voice_terms[archetype], 12),
                },
                notes="Persona-system candidate suitable for later human curation into archetype bundles.",
            )
        )

    for pattern, count in phrase_pattern_counts.most_common():
        support = phrase_support.get(pattern, Counter())
        evidence_writers["phrase_pattern_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::PATTERN::{pattern.upper()}",
                source_name=f"phrase_patterns::{pattern}",
                source_mode="phrase_pattern_support",
                allowed_downstream_use=ABSTRACTION_ONLY,
                record_type="phrase_pattern_candidate",
                record_id=f"PATTERN::{pattern}",
                target_pack_family="phrase_pattern_pack",
                target_pack_id_candidate=f"PHRASE-{pattern.upper().replace('_', '-')}-V1",
                target_field="patterns",
                evidence_role="abstract_pattern_family",
                extraction_confidence=0.86,
                aggregation_method="frame_template_and_dialogue_shape_clustering",
                support_count=count + sum(support.values()),
                requires_human_review=False,
                candidate_payload={
                    "pattern_family": pattern,
                    "supporting_frames_or_topics": [term for term, _ in support.most_common(12)],
                    "forbidden_forms": ["do not store exact quoted phrases", "do not preserve signature wording"],
                },
                notes="Phrase-pattern abstraction combining frame templates with dialogue-shape heuristics.",
            )
        )

    for family, count in scene_families.most_common():
        support = graph_topics.get(family, Counter())
        evidence_writers["scene_database_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::SCENE::{family.upper()}",
                source_name=f"scene_database::{family}",
                source_mode="scene_database",
                allowed_downstream_use=ABSTRACTION_ONLY,
                record_type="scene_database_candidate",
                record_id=f"SCENE::{family}",
                target_pack_family="scene_lexicon_pack",
                target_pack_id_candidate=f"SCENE-{family.upper().replace('_', '-')}-V1",
                target_field="scene_function",
                evidence_role="scene_function_cluster",
                extraction_confidence=0.75,
                aggregation_method="topic_and_dialogue_shape_rules",
                support_count=count,
                requires_human_review=True,
                candidate_payload={
                    "scene_family": family,
                    "interaction_motifs": [motif for motif, _ in support.most_common(8)],
                    "support_terms": top_terms(scene_terms_by_family.get(family, Counter()), 10),
                },
                notes="Omnibus scene database candidate at abstract function level only.",
            )
        )

    for motif, count in graph_motifs.most_common(12):
        evidence_writers["narrative_graph_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::GRAPH::{motif.upper().replace('->', '_TO_')}",
                source_name=f"narrative_graph::{motif}",
                source_mode="narrative_graph",
                allowed_downstream_use=GRAPH_ALLOWED_USE,
                record_type="narrative_graph_candidate",
                record_id=f"GRAPH::{motif}",
                target_pack_family="narrative_graph",
                target_pack_id_candidate=f"GRAPH-{motif.upper().replace('->', '-TO-')}-V1",
                target_field="edge_summary",
                evidence_role="speaker_transition_motif",
                extraction_confidence=0.82,
                aggregation_method="speaker_transition_frequency",
                support_count=count,
                requires_human_review=False,
                candidate_payload={
                    "interaction_motif": motif,
                    "count": count,
                },
                notes="Narrative graph candidate distilled from interaction transitions rather than text.",
            )
        )

    qa_candidates = [
        {
            "record_id": "QA::SEMANTIC-DIRECT-INGESTION",
            "source_mode": "semantic_backbone",
            "allowed": SEMANTIC_ALLOWED_USE,
            "review": False,
            "note": "Semantic backbone files are suitable for direct structured ingestion with attribution review.",
        },
        {
            "record_id": "QA::PERSONA-ABSTRACTION-ONLY",
            "source_mode": "persona_system",
            "allowed": ABSTRACTION_ONLY,
            "review": True,
            "note": "Character codex outputs remain abstraction-only and require human review before any downstream pack build.",
        },
        {
            "record_id": "QA::SCENE-ABSTRACTION-ONLY",
            "source_mode": "scene_database",
            "allowed": ABSTRACTION_ONLY,
            "review": True,
            "note": "Scene database outputs preserve only scene-function abstractions and graph structure, not reusable expressive text.",
        },
        {
            "record_id": "QA::GRAPH-TEXT-ABSTRACTED",
            "source_mode": "narrative_graph",
            "allowed": GRAPH_ALLOWED_USE,
            "review": False,
            "note": "Narrative graph edges may be directly ingested structurally, but text-bearing payloads stay abstracted.",
        },
    ]
    for candidate in qa_candidates:
        evidence_writers["qa_check_candidate"].write(
            build_candidate_record(
                source_id=f"AGENT3::{candidate['record_id'].replace('::', '_')}",
                source_name=candidate["source_mode"],
                source_mode=candidate["source_mode"],
                allowed_downstream_use=candidate["allowed"],
                record_type="qa_check_candidate",
                record_id=candidate["record_id"],
                target_pack_family="qa_gate",
                target_pack_id_candidate="QA-SUPPLEMENTAL-NORMALIZATION-V1",
                target_field="safe_use_checks",
                evidence_role="gating_rule",
                extraction_confidence=0.99,
                aggregation_method="policy_mapping",
                support_count=1,
                requires_human_review=candidate["review"],
                candidate_payload={"policy_note": candidate["note"]},
                notes="Direct mapping from extraction supplement gating rules.",
            )
        )

    scene_bundle = build_bundle(
        bundle_id="scene_lexicon_pack_enrichment_bundle",
        target_pack_family="scene_lexicon_pack",
        bundle_kind="enrichment_bundle",
        production_status="gated",
        allowed_downstream_use=ABSTRACTION_ONLY,
        requires_human_review=True,
        source_modes=["scene_database", "narrative_graph"],
        evidence_tables=["semantic_relation_candidate", "scene_database_candidate"],
        text_handling_policy="abstraction_only_summary_no_expressive_text",
        downstream_use_notes="Keep this bundle gated until editorial review approves scene-function abstractions for promotion.",
        risk_flags=["Derived from IP-bearing scene corpora; keep only scene-function abstractions."],
        payload={
            "scene_families": [
                {"scene_family": family, "support_count": count}
                for family, count in scene_families.most_common(5)
            ],
        },
    )
    diction_bundle = build_bundle(
        bundle_id="diction_pack_enrichment_bundle",
        target_pack_family="diction_pack",
        bundle_kind="enrichment_bundle",
        production_status="canonical",
        allowed_downstream_use=SEMANTIC_ALLOWED_USE,
        requires_human_review=False,
        source_modes=["diction_support", "semantic_backbone"],
        evidence_tables=[
            "lexicon_band_candidate",
            "term_cluster_candidate",
            "support_term_candidate",
            "taboo_or_confusable_term_candidate",
        ],
        text_handling_policy="direct_structured_summary_only",
        downstream_use_notes="Use this bundle directly for diction-pack enrichment after attribution review of the underlying lexicon sources.",
        risk_flags=["Verify attribution and license posture before promoting to shared packs."],
        payload={
            "domains": [
                {
                    "domain": domain,
                    "core_terms": top_terms(counter, 10),
                    "secondary_terms": top_terms(counter, 20)[10:20],
                }
                for domain, counter in sorted(lemma_domains.items())[:8]
            ],
        },
    )
    voice_bundle = build_bundle(
        bundle_id="voice_pack_precursor_bundle",
        target_pack_family="voice_pack",
        bundle_kind="precursor_bundle",
        production_status="gated",
        allowed_downstream_use=ABSTRACTION_ONLY,
        requires_human_review=True,
        source_modes=["persona_system"],
        evidence_tables=["voice_pattern_candidate"],
        text_handling_policy="abstraction_only_summary_no_direct_dialogue",
        downstream_use_notes="Preserve only abstract cadence and idiolect traits; do not use for direct expressive generation.",
        risk_flags=["No direct dialogue reuse permitted; preserve only abstract traits and cadence signals."],
        payload={
            "voice_labels": [
                {
                    "voice_label": archetype,
                    "support_count": count,
                    "focus_terms": top_terms(voice_terms[archetype], 8),
                }
                for archetype, count in persona_archetypes.most_common(5)
            ],
        },
    )
    phrase_bundle = build_bundle(
        bundle_id="phrase_pattern_pack_precursor_bundle",
        target_pack_family="phrase_pattern_pack",
        bundle_kind="precursor_bundle",
        production_status="gated",
        allowed_downstream_use=ABSTRACTION_ONLY,
        requires_human_review=False,
        source_modes=["phrase_pattern_support", "scene_database", "narrative_graph"],
        evidence_tables=["phrase_pattern_candidate"],
        text_handling_policy="abstraction_only_pattern_shapes",
        downstream_use_notes="Use only abstract pattern families and originality rules; do not promote as direct wording templates.",
        risk_flags=["Pattern families remain abstraction-only until reviewed against originality-safe authoring rules."],
        payload={
            "pattern_families": [
                {"pattern_family": family, "support_count": count}
                for family, count in phrase_pattern_counts.most_common(5)
            ],
            "originality_rules": [
                "Store abstract shapes, not memorable phrasing.",
                "Forbid quote-bank or signature-phrase extraction.",
            ],
        },
    )
    persona_bundle = build_bundle(
        bundle_id="persona_system_precursor_bundle",
        target_pack_family="persona_system",
        bundle_kind="precursor_bundle",
        production_status="gated",
        allowed_downstream_use=ABSTRACTION_ONLY,
        requires_human_review=True,
        source_modes=["persona_system"],
        evidence_tables=["persona_system_candidate"],
        text_handling_policy="abstraction_only_profile_summary",
        downstream_use_notes="Treat this as an archetype-only precursor bundle until legal and editorial review approve later-wave use.",
        risk_flags=["Character-specific traces remain quarantined to raw records; bundles stay archetypal only."],
        payload={
            "archetypes": [
                {"archetype": archetype, "support_count": count}
                for archetype, count in persona_archetypes.most_common(6)
            ],
        },
    )
    scene_db_bundle = build_bundle(
        bundle_id="omnibus_scene_database_precursor_bundle",
        target_pack_family="omnibus_scene_database",
        bundle_kind="precursor_bundle",
        production_status="gated",
        allowed_downstream_use=ABSTRACTION_ONLY,
        requires_human_review=True,
        source_modes=["scene_database", "narrative_graph"],
        evidence_tables=["scene_database_candidate", "narrative_graph_candidate"],
        text_handling_policy="abstraction_only_scene_and_graph_summary",
        downstream_use_notes="Keep this omnibus precursor gated; downstream pack authoring should use only reviewed abstractions.",
        risk_flags=["Scene-database abstractions remain gated because the upstream corpus is IP-bearing."],
        payload={
            "scene_families": scene_bundle["scene_families"],
            "interaction_motifs": [{"motif": motif, "count": count} for motif, count in graph_motifs.most_common(8)],
        },
    )
    graph_bundle = build_bundle(
        bundle_id="narrative_graph_precursor_bundle",
        target_pack_family="narrative_graph",
        bundle_kind="precursor_bundle",
        production_status="canonical",
        allowed_downstream_use=GRAPH_ALLOWED_USE,
        requires_human_review=False,
        source_modes=["narrative_graph"],
        evidence_tables=["narrative_graph_candidate"],
        text_handling_policy="graph_structure_direct_text_abstracted",
        downstream_use_notes="Use graph topology and anonymized interaction motifs directly; keep any text-bearing evidence abstracted.",
        risk_flags=["Only graph structure is pack-ready; any text-bearing evidence remains abstracted."],
        payload={
            "interaction_motifs": [{"motif": motif, "count": count} for motif, count in graph_motifs.most_common(10)],
        },
    )

    bundle_map = {
        "scene_lexicon_pack_enrichment_bundle.json": scene_bundle,
        "diction_pack_enrichment_bundle.json": diction_bundle,
        "voice_pack_precursor_bundle.json": voice_bundle,
        "phrase_pattern_pack_precursor_bundle.json": phrase_bundle,
        "persona_system_precursor_bundle.json": persona_bundle,
        "omnibus_scene_database_precursor_bundle.json": scene_db_bundle,
        "narrative_graph_precursor_bundle.json": graph_bundle,
    }
    for filename, payload in bundle_map.items():
        (BUNDLE_OUTPUTS / filename).write_text(json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=True) + "\n")

    for writer in raw_writers.values():
        writer.close()
    for writer in evidence_writers.values():
        writer.close()

    canonical_outputs = []
    gated_outputs = []
    for writer in evidence_writers.values():
        source_path = writer.path
        records = read_jsonl_gz(source_path)
        canonical_records = [
            record
            for record in records
            if record["allowed_downstream_use"] == SEMANTIC_ALLOWED_USE and not record["requires_human_review"]
        ]
        gated_records = [record for record in records if record not in canonical_records]
        if canonical_records:
            output_path = PRODUCTION_EVIDENCE_OUTPUTS / source_path.name
            write_jsonl_gz(output_path, canonical_records)
            canonical_outputs.append(
                evidence_partition_metadata(source_path, output_path, canonical_records, "canonical")
            )
        if gated_records:
            output_path = GATED_EVIDENCE_OUTPUTS / source_path.name
            write_jsonl_gz(output_path, gated_records)
            gated_outputs.append(
                evidence_partition_metadata(source_path, output_path, gated_records, "gated")
            )

    for filename, bundle in bundle_map.items():
        source_path = BUNDLE_OUTPUTS / filename
        is_canonical = (
            bundle["allowed_downstream_use"] == SEMANTIC_ALLOWED_USE
            and bundle["requires_human_review"] is False
        )
        output_path = (
            PRODUCTION_BUNDLE_OUTPUTS / filename if is_canonical else GATED_BUNDLE_OUTPUTS / filename
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
        metadata = bundle_partition_metadata(
            source_path, output_path, bundle, "canonical" if is_canonical else "gated"
        )
        if is_canonical:
            canonical_outputs.append(metadata)
        else:
            gated_outputs.append(metadata)

    production_manifest = {
        "manifest_id": "agent_3_semantic_diction_supplemental_batch_production_layer",
        "manifest_version": "v1.0",
        "canonical_output_layer_root": relative(PRODUCTION_OUTPUTS),
        "gated_output_layer_root": relative(GATED_OUTPUTS),
        "canonical_outputs": canonical_outputs,
        "gated_outputs": gated_outputs,
        "supporting_source_layers": [
            {
                "path": relative(RAW_OUTPUTS),
                "role": "source_facing_normalized_tables",
                "downstream_policy": "supporting_reference_only",
            },
            {
                "path": relative(EVIDENCE_OUTPUTS),
                "role": "working_evidence_layer",
                "downstream_policy": "superseded_by_partitioned_production_and_gated_outputs",
            },
            {
                "path": relative(BUNDLE_OUTPUTS),
                "role": "working_bundle_layer",
                "downstream_policy": "superseded_by_partitioned_production_and_gated_outputs",
            },
        ],
        "intentionally_excluded_from_direct_downstream": [
            {
                "path": relative(RAW_INPUTS),
                "reason": "Copied source materials are preserved for reproducibility and provenance, not for pack-building consumption.",
            },
            {
                "path": relative(RAW_OUTPUTS),
                "reason": "Raw normalized tables remain source-facing support data; downstream pack-building should use the canonical production or gated layers instead.",
            },
            {
                "path": relative(EVIDENCE_OUTPUTS),
                "reason": "The working evidence layer is retained for traceability, but the partitioned production/gated copies are the source of truth for downstream use.",
            },
            {
                "path": relative(BUNDLE_OUTPUTS),
                "reason": "The working bundle layer is retained for traceability, but the partitioned production/gated copies are the source of truth for downstream use.",
            },
        ],
        "downstream_pack_map": build_pack_map(canonical_outputs, gated_outputs),
    }

    batch_manifest = {
        "batch_id": "agent_3_semantic_diction_supplemental_batch",
        "batch_root": relative(BATCH_ROOT),
        "sources_handled": source_summaries,
        "outputs_created": {
            "raw_normalized": {
                name: {"path": relative(writer.path), "record_count": writer.count}
                for name, writer in raw_writers.items()
            },
            "evidence_candidates": {
                name: {"path": relative(writer.path), "record_count": writer.count}
                for name, writer in evidence_writers.items()
            },
            "synthesis_bundles": {
                filename: relative(BUNDLE_OUTPUTS / filename) for filename in sorted(bundle_map)
            },
        },
        "safe_use_posture": {
            "semantic_backbone": SEMANTIC_ALLOWED_USE,
            "diction_support": SEMANTIC_ALLOWED_USE,
            "phrase_pattern_support": ABSTRACTION_ONLY,
            "voice_support": ABSTRACTION_ONLY,
            "persona_system": ABSTRACTION_ONLY,
            "scene_database": ABSTRACTION_ONLY,
            "narrative_graph": GRAPH_ALLOWED_USE,
        },
        "production_output_layers": {
            "canonical": relative(PRODUCTION_OUTPUTS),
            "gated": relative(GATED_OUTPUTS),
        },
        "canonical_output_manifest": relative(MANIFEST_OUTPUTS / "production_manifest.json"),
        "unresolved_issues": [
            "Source licenses should be confirmed before promoting any semantic or diction outputs into shared pack registries.",
            "Persona, scene, and voice precursors require human review because the upstream corpora are IP-bearing and abstraction-only.",
            "This batch now exposes a canonical production-ready layer and a separate gated layer, but final shared-pack authoring still needs human curation.",
        ],
        "rerun_command": "python /home/runner/work/NovelWriterv2/NovelWriterv2/Source Material/Working/agent_3_semantic_diction_supplemental_batch/normalize_batch.py",
    }

    (MANIFEST_OUTPUTS / "source_registry.json").write_text(
        json.dumps({"sources": source_registry}, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    )
    (MANIFEST_OUTPUTS / "batch_manifest.json").write_text(
        json.dumps(batch_manifest, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    )
    (MANIFEST_OUTPUTS / "production_manifest.json").write_text(
        json.dumps(production_manifest, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    main()
