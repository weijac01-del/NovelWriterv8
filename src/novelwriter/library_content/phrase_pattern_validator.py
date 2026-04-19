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


def validate_phrase_pattern_pack(records: list[PhrasePatternRecord]) -> PhrasePatternValidationReport:
    failures: list[str] = []
    if not records:
        return PhrasePatternValidationReport(passed=False, failure_reasons=["phrase_pattern_pack is empty"])

    # 1) repeated clauses across pack
    clause_counter: Counter[str] = Counter()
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
            clause_counter[_norm_clause(c)] += 1
    recycled = [c for c, n in clause_counter.items() if n >= 16 and len(c.split()) >= 8]
    if recycled:
        failures.append(f"Heavy clause recycling detected across pack ({len(recycled)} high-frequency clauses).")

    # 2) records that restate own fields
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

    # 3) near-template duplication inside each family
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

        if signatures and max(signatures.values()) >= 4:
            failures.append(
                f"Family {family} repeats the same underlying move sequence across {max(signatures.values())} records."
            )

        if neg_counter and max(neg_counter.values()) >= 4:
            failures.append(
                f"Family {family} overuses stock negative-indicator clauses ({max(neg_counter.values())} repeats)."
            )

        if allow_counter and max(allow_counter.values()) >= 4:
            failures.append(
                f"Family {family} overuses stock allowed-variation clauses ({max(allow_counter.values())} repeats)."
            )

        # semantic duplication via high Jaccard on key structure
        for i, left in enumerate(fam_records):
            for right in fam_records[i + 1 :]:
                sim = (
                    _jaccard(left.abstract_shape, right.abstract_shape)
                    + _jaccard(left.turn_structure.pressure_move, right.turn_structure.pressure_move)
                    + _jaccard(left.pressure_vector, right.pressure_vector)
                ) / 3
                if sim >= 0.72:
                    failures.append(
                        f"Family {family} has near-duplicate semantic template: {left.record_id} vs {right.record_id}."
                    )

    return PhrasePatternValidationReport(passed=not failures, failure_reasons=sorted(set(failures)))
