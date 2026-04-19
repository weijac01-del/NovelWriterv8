from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from itertools import combinations

from .models import DictionDomainRecord, RuntimeOptionRecord

_WORD_RE = re.compile(r"[a-z0-9']+")

# ---------------------------------------------------------------------------
# Named threshold constants — tuning these here keeps all magic numbers in one
# place and makes the intent of each check immediately clear.
# ---------------------------------------------------------------------------

# Rule 1 – boilerplate downstream guidance
_DOWNSTREAM_GUIDANCE_MIN_WORDS = 6       # minimum word count for a guidance fragment to be counted
_DOWNSTREAM_GUIDANCE_MAX_REUSE = 2       # repetition count at which a guidance template is flagged

# Rule 2 – repair scaffold reuse
_REPAIR_SCAFFOLD_MAX_REUSE = 2

# Rule 3 – linked-construct overuse
_LINKED_RATIONALE_MAX_REUSE = 3
_LINKED_TARGET_SUSPICIOUS_MAX = 5        # per-target appearance count that flags suspicious overuse

# Rule 5 – usage-pattern quality
_USAGE_PATTERN_MIN_CHARS = 24            # minimum character length of any usage-pattern item
_USAGE_PATTERN_INTERCHANGE_SIM = 0.74   # Jaccard threshold above which patterns are interchangeable

# Rule 6 – confusable/translate/avoid control depth
_CONTROL_DEPTH_MIN_TOKENS = 8           # distinct content tokens expected across the three lists

# Rule 7 – domain-swapped template / pack-level similarity
_DOMAIN_SWAPPED_SIM_THRESHOLD = 0.56    # per-pair Jaccard above which domain-swap risk is flagged
_PACK_AVG_SIM_THRESHOLD = 0.38          # pack-level mean Jaccard cap before blob-risk failure

# Rule 8 – overlap boundary
_OVERLAP_BOUNDARY_SIM_THRESHOLD = 0.40  # per-pair Jaccard cap for semantically adjacent groups

# Rule 11 – collocation shallow reuse
_COLLOCATION_MIN_WORDS = 2              # minimum word count for a valid collocation entry
_COLLOCATION_MAX_REUSE = 3              # pack-wide repetition count that flags generic collocations

# Rule 12 – runtime summary / selection-cue coherence
_RUNTIME_SUMMARY_SIM_THRESHOLD = 0.62  # Jaccard threshold for runtime summary similarity
_RUNTIME_SHARED_CUES_MAX = 2           # shared selection-cue count above which records are flagged

# Rule 13 – scaffold-stem repetition
_SCAFFOLD_STEM_REPEAT_MAX = 5          # max times a 4-token stem may appear pack-wide

_GENERIC_STOPS = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "into",
    "from",
    "under",
    "over",
    "while",
    "without",
    "about",
    "across",
    "through",
    "around",
    "during",
    "scene",
    "reader",
    "domain",
    "diction",
    "language",
    "terms",
    "term",
}
_GENERIC_AUTHENTICITY = (
    "be accurate",
    "sound authentic",
    "be authentic",
    "feel real",
    "be realistic",
)
_ACTION_VERBS = {
    "anchor",
    "translate",
    "name",
    "show",
    "tie",
    "limit",
    "reserve",
    "avoid",
    "escalate",
    "defer",
    "quantify",
    "sequence",
    "confirm",
    "state",
    "mark",
    "route",
}


@dataclass(frozen=True)
class DictionValidationReport:
    passed: bool
    failure_reasons: list[str]


def _tokens(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())


def _norm_text(text: str, record: DictionDomainRecord | None = None) -> str:
    tokens = _tokens(text)
    if record is not None:
        banned = {*_tokens(record.domain), *_tokens(record.subdomain.replace("_", " "))}
        tokens = [t for t in tokens if t not in banned]
    tokens = [t for t in tokens if t not in _GENERIC_STOPS]
    return " ".join(tokens)


def _jaccard(left: str, right: str) -> float:
    lset = set(_tokens(left))
    rset = set(_tokens(right))
    if not lset or not rset:
        return 0.0
    return len(lset & rset) / len(lset | rset)


def _mean_best_similarity(left: list[str], right: list[str]) -> float:
    if not left or not right:
        return 0.0
    scores: list[float] = []
    for item in left:
        scores.append(max(_jaccard(item, candidate) for candidate in right))
    for item in right:
        scores.append(max(_jaccard(item, candidate) for candidate in left))
    return sum(scores) / len(scores)


def _record_semantic_signature(record: DictionDomainRecord) -> set[str]:
    text = " ".join(
        [
            *record.core_terms,
            *record.support_terms,
            *record.confusable_terms,
            *record.terms_to_translate_for_reader,
            *record.terms_to_avoid_or_limit,
            *record.insider_usage_pattern,
            *record.narrator_usage_pattern,
            *record.dialogue_usage_pattern,
        ]
    )
    return {t for t in _tokens(_norm_text(text, record)) if len(t) > 3}


def validate_diction_pack(
    records: list[DictionDomainRecord],
    runtime_records: list[RuntimeOptionRecord] | None = None,
) -> DictionValidationReport:
    failures: list[str] = []
    if not records:
        return DictionValidationReport(False, ["diction_pack is empty"])

    # Rule 1: boilerplate downstream guidance
    guidance_counter: Counter[str] = Counter()
    for record in records:
        for use in record.downstream_uses:
            guidance_counter[_norm_text(use.guidance, record)] += 1
    for guidance, count in guidance_counter.items():
        if len(guidance.split()) >= _DOWNSTREAM_GUIDANCE_MIN_WORDS and count >= _DOWNSTREAM_GUIDANCE_MAX_REUSE:
            failures.append(f"Downstream-use guidance scaffold repeated {count} times: {guidance!r}.")

    # Rule 2: boilerplate repair scaffold
    repair_signatures = [
        (
            record.record_id,
            _norm_text(record.repair_implication.downstream_use, record),
            _norm_text(record.repair_implication.failure_if_ignored, record),
            _norm_text(record.repair_implication.repair_guidance, record),
        )
        for record in records
    ]
    sig_counter = Counter(sig[1:] for sig in repair_signatures)
    for sig, count in sig_counter.items():
        if count >= _REPAIR_SCAFFOLD_MAX_REUSE:
            failures.append(f"Repair scaffold reused across records ({count}): {sig!r}.")

    # Rule 3: linked construct overuse
    link_counter: Counter[tuple[str, str]] = Counter()
    target_counter: Counter[str] = Counter()
    for record in records:
        for link in record.linked_constructs:
            target_counter[link.record_id] += 1
            link_counter[(link.record_id, _norm_text(link.rationale, record))] += 1
    for (target, rationale), count in link_counter.items():
        if count >= _LINKED_RATIONALE_MAX_REUSE:
            failures.append(
                f"Linked-construct rationale scaffold reused for {target} across {count} records."
            )
    for suspicious in ("VP-CMD-FIELD-LEADER-V1", "PREC-DICT-HIGH-PUBLIC-V1"):
        if target_counter[suspicious] >= _LINKED_TARGET_SUSPICIOUS_MAX:
            failures.append(f"Suspicious linked-construct overuse: {suspicious} appears {target_counter[suspicious]} times.")

    # Rule 4: provenance template check
    template_re = re.compile(r"authored for diction domain\s+\w+\s*/\s*[\w_]+", re.IGNORECASE)
    for record in records:
        notes = record.provenance.notes.strip()
        if template_re.search(notes):
            failures.append(f"{record.record_id} has templated provenance notes.")
        if record.provenance.method == "matrix_driven_substantive_authoring" and len(notes.split()) < 8:
            failures.append(f"{record.record_id} over-relies on matrix_driven_substantive_authoring without substantive note.")

    # Rule 5/6/9/10/11: record-level quality checks
    collocation_counter: Counter[str] = Counter()
    for record in records:
        usage_min_chars = min(
            len(item)
            for item in [
                *record.insider_usage_pattern,
                *record.narrator_usage_pattern,
                *record.dialogue_usage_pattern,
            ]
        )
        if usage_min_chars < _USAGE_PATTERN_MIN_CHARS:
            failures.append(f"{record.record_id} has weak usage-pattern content (too short).")

        usage_gap = max(
            _mean_best_similarity(record.insider_usage_pattern, record.narrator_usage_pattern),
            _mean_best_similarity(record.insider_usage_pattern, record.dialogue_usage_pattern),
            _mean_best_similarity(record.narrator_usage_pattern, record.dialogue_usage_pattern),
        )
        if usage_gap >= _USAGE_PATTERN_INTERCHANGE_SIM:
            failures.append(f"{record.record_id} usage patterns are overly interchangeable.")

        control_terms = {
            *_tokens(" ".join(record.confusable_terms)),
            *_tokens(" ".join(record.terms_to_translate_for_reader)),
            *_tokens(" ".join(record.terms_to_avoid_or_limit)),
        }
        if len({t for t in control_terms if len(t) > 3}) < _CONTROL_DEPTH_MIN_TOKENS:
            failures.append(f"{record.record_id} lacks confusable/translate/avoid control depth.")

        for rule in record.authenticity_rules:
            rule_lower = rule.lower()
            if any(bad in rule_lower for bad in _GENERIC_AUTHENTICITY):
                failures.append(f"{record.record_id} has weak generic authenticity rule: {rule!r}.")
            if not any(v in rule_lower for v in _ACTION_VERBS):
                failures.append(f"{record.record_id} authenticity rule is non-operational: {rule!r}.")

        for collocation in record.collocations:
            collocation_counter[_norm_text(collocation, record)] += 1
            if len(collocation.split()) < _COLLOCATION_MIN_WORDS:
                failures.append(f"{record.record_id} has shallow collocation: {collocation!r}.")

    for collocation, count in collocation_counter.items():
        if len(collocation.split()) >= _COLLOCATION_MIN_WORDS and count >= _COLLOCATION_MAX_REUSE:
            failures.append(f"Generic collocation reused across pack: {collocation!r} ({count}x).")

    # Rule 7 + 14: domain-swapped template and accept-count-only similarity
    signatures = [(record.record_id, _record_semantic_signature(record)) for record in records]
    similarities: list[float] = []
    for (left_id, left_sig), (right_id, right_sig) in combinations(signatures, 2):
        if not left_sig or not right_sig:
            continue
        sim = len(left_sig & right_sig) / len(left_sig | right_sig)
        similarities.append(sim)
        if sim >= _DOMAIN_SWAPPED_SIM_THRESHOLD:
            failures.append(f"Domain-swapped template risk: {left_id} vs {right_id} similarity={sim:.2f}.")
    if similarities and (sum(similarities) / len(similarities)) >= _PACK_AVG_SIM_THRESHOLD:
        failures.append("Pack-level diction similarity remains too high (cross-domain semantic blob risk).")

    # Rule 8: overlap boundary checks
    groups = [
        ("legal/bureaucratic/academic", ["DP-LEGAL-TRIAL-PREP-V1", "DP-BUREAUCRATIC-CASEWORK-V1", "DP-ACADEMIC-THEORETICAL-V1"]),
        ("medical/military/speculative", ["DP-MEDICAL-TRIAGE-V1", "DP-MILITARY-COMMAND-BRIEF-V1", "DP-SPECULATIVE-TECHNICAL-V1"]),
        ("occult/religious", ["DP-OCCULT-RITUAL-INSTRUCTION-V1", "DP-RELIGIOUS-DEVOTIONAL-V1"]),
        ("criminal/street", ["DP-CRIMINAL-STREET-DEAL-V1", "DP-STREET-INFORMAL-POWER-V1"]),
    ]
    sig_by_id = {record_id: sig for record_id, sig in signatures}
    for label, ids in groups:
        for id_ in ids:
            if id_ not in sig_by_id:
                failures.append(
                    f"Overlap boundary group {label!r}: expected record {id_!r} not found in pack."
                )
        for left_id, right_id in combinations(ids, 2):
            left_sig = sig_by_id.get(left_id, set())
            right_sig = sig_by_id.get(right_id, set())
            if not left_sig or not right_sig:
                continue
            sim = len(left_sig & right_sig) / len(left_sig | right_sig)
            if sim >= _OVERLAP_BOUNDARY_SIM_THRESHOLD:
                failures.append(f"Overlap boundary failure in {label}: {left_id} vs {right_id} ({sim:.2f}).")

    # Rule 12 runtime summary coherence
    if runtime_records:
        for left, right in combinations(runtime_records, 2):
            if left.record_id == right.record_id:
                continue
            summary_sim = _jaccard(left.summary, right.summary)
            cues_sim = len(set(left.selection_cues) & set(right.selection_cues))
            if summary_sim >= _RUNTIME_SUMMARY_SIM_THRESHOLD and cues_sim >= _RUNTIME_SHARED_CUES_MAX:
                failures.append(
                    f"Runtime summary/selection cues are too generic between {left.record_id} and {right.record_id}."
                )

    # Rule 13 scaffold stem repetition
    stems = Counter()
    for record in records:
        for text in [
            record.repair_implication.downstream_use,
            record.repair_implication.failure_if_ignored,
            record.repair_implication.repair_guidance,
            *record.authenticity_rules,
            *record.narrator_usage_pattern,
            *record.dialogue_usage_pattern,
            *(use.guidance for use in record.downstream_uses),
        ]:
            stem = " ".join(_norm_text(text, record).split()[:4])
            if stem:
                stems[stem] += 1
    for stem, count in stems.items():
        if count >= _SCAFFOLD_STEM_REPEAT_MAX:
            failures.append(f"Pack-wide scaffold stem repeated {count} times: {stem!r}.")

    return DictionValidationReport(passed=not failures, failure_reasons=failures)
