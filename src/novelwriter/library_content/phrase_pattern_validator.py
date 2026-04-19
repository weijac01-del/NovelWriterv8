from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass

from .models import PhrasePatternRecord

_WORD_RE = re.compile(r"[a-z0-9']+")
_STOP = {
    "the",
    "and",
    "for",
    "that",
    "with",
    "into",
    "from",
    "this",
    "when",
    "where",
    "while",
    "through",
    "only",
    "then",
    "than",
    "over",
    "under",
    "each",
    "same",
    "have",
    "has",
}

_TEMPLATE_PATTERNS = [
    re.compile(r"\bvariation\s+[abc]\b", re.IGNORECASE),
    re.compile(r"\bfailure\s+[123]\b", re.IGNORECASE),
    re.compile(r"\b(ppp|question|confess|repair|align|interrupt|hostile|disclose|reassure|refuse|instruct)-[a-z-]+\b", re.IGNORECASE),
]

_SCAFFOLD_STEMS = [
    "frame the exchange around",
    "inject a concrete constraint",
    "accept one demand publicly while embedding a condition",
    "close by recording a durable state change",
    "consequence ledger",
    "durable state change",
]


@dataclass(frozen=True)
class PhrasePatternValidationReport:
    passed: bool
    failure_reasons: list[str]


def _tokens(text: str) -> list[str]:
    return [w for w in _WORD_RE.findall(text.lower()) if w not in _STOP]


def _norm_clause(text: str) -> str:
    toks = _tokens(text)
    return " ".join(toks[:16])


def _jaccard(a: str, b: str) -> float:
    sa = set(_tokens(a))
    sb = set(_tokens(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _list_similarity(left: list[str], right: list[str]) -> float:
    if not left or not right:
        return 0.0
    pair_scores: list[float] = []
    for item in left:
        pair_scores.append(max(_jaccard(item, candidate) for candidate in right))
    for item in right:
        pair_scores.append(max(_jaccard(item, candidate) for candidate in left))
    return sum(pair_scores) / len(pair_scores)




def _variant_lane(record: PhrasePatternRecord) -> str:
    parts = record.record_id.split("-")
    if len(parts) < 5:
        return record.record_id
    return "-".join(parts[2:-1]).lower()

def _record_text(record: PhrasePatternRecord) -> str:
    return " ".join(
        [
            record.abstract_shape,
            record.pressure_vector,
            record.resolution_or_nonresolution_shape,
            record.turn_structure.setup_move,
            record.turn_structure.pressure_move,
            record.turn_structure.response_move,
            record.turn_structure.follow_through_move,
            *record.allowed_variations,
            *record.negative_indicators,
        ]
    ).lower()


def validate_phrase_pattern_pack(records: list[PhrasePatternRecord]) -> PhrasePatternValidationReport:
    failures: list[str] = []
    if not records:
        return PhrasePatternValidationReport(
            passed=False,
            failure_reasons=["phrase_pattern_pack is empty"],
        )

    # hard-fail explicit matrix-template artifacts
    for r in records:
        text = _record_text(r)
        for pattern in _TEMPLATE_PATTERNS:
            if pattern.search(text):
                failures.append(f"{r.record_id} contains matrix-template marker: {pattern.pattern}")
        for stem in _SCAFFOLD_STEMS:
            if stem in text:
                failures.append(f"{r.record_id} contains banned scaffold stem: {stem!r}")

    # repeated clauses across pack
    clause_counter: Counter[str] = Counter()
    scaffold_counter: Counter[str] = Counter()
    for r in records:
        clauses = [
            r.abstract_shape,
            r.pressure_vector,
            r.resolution_or_nonresolution_shape,
            r.turn_structure.setup_move,
            r.turn_structure.pressure_move,
            r.turn_structure.response_move,
            r.turn_structure.follow_through_move,
            *r.allowed_variations,
            *r.negative_indicators,
        ]
        for c in clauses:
            norm = _norm_clause(c)
            clause_counter[norm] += 1
            for stem in _SCAFFOLD_STEMS:
                if stem in c.lower():
                    scaffold_counter[stem] += 1

    recycled = [c for c, n in clause_counter.items() if n >= 12 and len(c.split()) >= 8]
    if recycled:
        failures.append(
            f"Heavy clause recycling detected across pack ({len(recycled)} high-frequency clauses)."
        )
    for stem, n in scaffold_counter.items():
        if n >= 3:
            failures.append(f"Scaffold stem over-reused across pack: {stem!r} appears {n} times.")

    # records that restate own fields
    for r in records:
        overlap = max(
            _jaccard(r.abstract_shape, r.pressure_vector),
            _jaccard(r.abstract_shape, r.resolution_or_nonresolution_shape),
            _jaccard(r.pressure_vector, r.turn_structure.pressure_move),
        )
        if overlap >= 0.78:
            failures.append(f"{r.record_id} restates key fields instead of adding distinct value.")

    by_family: dict[str, list[PhrasePatternRecord]] = defaultdict(list)
    for r in records:
        by_family[r.pattern_family].append(r)

    # near-template duplication inside each family
    for family, fam_records in by_family.items():
        signatures: Counter[str] = Counter()
        neg_counter: Counter[str] = Counter()
        allow_counter: Counter[str] = Counter()

        for r in fam_records:
            sig = " | ".join(
                [
                    _norm_clause(r.turn_structure.setup_move),
                    _norm_clause(r.turn_structure.pressure_move),
                    _norm_clause(r.turn_structure.response_move),
                    _norm_clause(r.turn_structure.follow_through_move),
                ]
            )
            signatures[sig] += 1
            for item in r.negative_indicators:
                neg_counter[_norm_clause(item)] += 1
            for item in r.allowed_variations:
                allow_counter[_norm_clause(item)] += 1

        if signatures and max(signatures.values()) >= 3:
            failures.append(
                f"Family {family} repeats the same underlying move sequence across {max(signatures.values())} records."
            )

        if neg_counter and max(neg_counter.values()) >= 3:
            failures.append(
                f"Family {family} overuses stock negative-indicator clauses ({max(neg_counter.values())} repeats)."
            )

        if allow_counter and max(allow_counter.values()) >= 3:
            failures.append(
                f"Family {family} overuses stock allowed-variation clauses ({max(allow_counter.values())} repeats)."
            )

        for i, left in enumerate(fam_records):
            for right in fam_records[i + 1 :]:
                sim = (
                    _jaccard(left.abstract_shape, right.abstract_shape)
                    + _jaccard(left.turn_structure.pressure_move, right.turn_structure.pressure_move)
                    + _jaccard(left.pressure_vector, right.pressure_vector)
                ) / 3
                if sim >= 0.70:
                    failures.append(
                        f"Family {family} has near-duplicate semantic template: {left.record_id} vs {right.record_id}."
                    )


    # cross-family lane reuse checks (cleaned prose but shared scaffold)
    by_lane: dict[str, list[PhrasePatternRecord]] = defaultdict(list)
    for r in records:
        by_lane[_variant_lane(r)].append(r)

    for lane, lane_records in by_lane.items():
        if len(lane_records) < 3:
            continue
        # repeated repair skeletons across families
        repair_norm = Counter(_norm_clause(r.repair_implication.repair_guidance) for r in lane_records)
        if repair_norm and max(repair_norm.values()) >= 3:
            failures.append(
                f"Variant lane {lane} reuses repair-guidance skeleton across families ({max(repair_norm.values())} repeats)."
            )

        # repeated abstract scaffolds across families
        abstract_norm = Counter(_norm_clause(r.abstract_shape) for r in lane_records)
        if abstract_norm and max(abstract_norm.values()) >= 3:
            failures.append(
                f"Variant lane {lane} reuses abstract-shape scaffold across families ({max(abstract_norm.values())} repeats)."
            )

        # pairwise semantic similarity on pressure/response/follow across families
        for i, left in enumerate(lane_records):
            for right in lane_records[i + 1 :]:
                if left.pattern_family == right.pattern_family:
                    continue
                sim = (
                    _jaccard(left.turn_structure.pressure_move, right.turn_structure.pressure_move)
                    + _jaccard(left.turn_structure.response_move, right.turn_structure.response_move)
                    + _jaccard(left.turn_structure.follow_through_move, right.turn_structure.follow_through_move)
                ) / 3
                if sim >= 0.66:
                    failures.append(
                        f"Variant lane {lane} has cross-family scaffold reuse: {left.record_id} vs {right.record_id}."
                    )
                engine_sim = (
                    _jaccard(left.abstract_shape, right.abstract_shape)
                    + _jaccard(left.pressure_vector, right.pressure_vector)
                    + _jaccard(left.resolution_or_nonresolution_shape, right.resolution_or_nonresolution_shape)
                    + _jaccard(left.relational_dynamic, right.relational_dynamic)
                    + _jaccard(
                        left.repair_implication.repair_guidance,
                        right.repair_implication.repair_guidance,
                    )
                ) / 5
                allow_sim = _list_similarity(left.allowed_variations, right.allowed_variations)
                neg_sim = _list_similarity(left.negative_indicators, right.negative_indicators)
                if engine_sim >= 0.57 and (sim >= 0.58 or allow_sim >= 0.60 or neg_sim >= 0.60):
                    failures.append(
                        "Variant lane "
                        f"{lane} retains cleaned pseudo-variety across families: "
                        f"{left.record_id} vs {right.record_id} "
                        f"(engine={engine_sim:.2f}, moves={sim:.2f}, allow={allow_sim:.2f}, neg={neg_sim:.2f})."
                    )

    return PhrasePatternValidationReport(passed=not failures, failure_reasons=sorted(set(failures)))
