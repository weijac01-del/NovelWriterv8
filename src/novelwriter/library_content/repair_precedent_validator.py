from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations

from .models import RepairPrecedentRecord, RuntimeOptionRecord

_WORD_RE = re.compile(r"[a-z0-9']+")
_VARIANT_FROM_ID_RE = re.compile(
    r"^PREC-[A-Z0-9]+-(LOW-LOCAL|MEDIUM-HOLDING|HIGH-PUBLIC|HIGH2-CASCADE|CRITICAL-GLOBAL)-V\d+$"
)

_GENERIC_STOP = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "when",
    "where",
    "while",
    "into",
    "from",
    "under",
    "over",
    "each",
    "have",
    "has",
    "had",
    "after",
    "before",
    "then",
    "than",
    "across",
    "through",
    "about",
    "record",
    "precedent",
    "repair",
    "defect",
    "category",
    "severity",
    "tier",
    "variant",
    "level",
    "reader",
    "scene",
    "project",
    "governing",
}
_CATEGORY_STOP = {
    "continuity",
    "drift",
    "contradiction",
    "diction",
    "false",
    "note",
    "exposition",
    "overload",
    "pacing",
    "distortion",
    "relational",
    "incoherence",
    "scene",
    "pressure",
    "failure",
    "structure",
    "beat",
    "mismatch",
    "voice",
    "collapse",
    "world",
    "rule",
    "breach",
}
_SEVERITY_STOP = {
    "low",
    "local",
    "medium",
    "holding",
    "high",
    "public",
    "high2",
    "cascade",
    "critical",
    "global",
}

_BANNED_PATTERNS = [
    re.compile(r"matrix_driven_substantive_authoring", re.IGNORECASE),
    re.compile(r"staging_substantive_reauthoring", re.IGNORECASE),
    re.compile(r"authored for repair category", re.IGNORECASE),
    re.compile(r"severity variant", re.IGNORECASE),
    re.compile(r"primary indicator:", re.IGNORECASE),
    re.compile(r"boundary check confirms defect remains localized", re.IGNORECASE),
    re.compile(r"category check:", re.IGNORECASE),
    re.compile(r"severity check:", re.IGNORECASE),
    re.compile(r"downstream check:", re.IGNORECASE),
    re.compile(r"staging re-authored to eliminate matrix boilerplate", re.IGNORECASE),
]

_SAME_CATEGORY_PAIR_SCORE_MAX = 0.56
_SAME_CATEGORY_PAIR_SCORE_UNCERTAIN = 0.53
_SAME_SEVERITY_PAIR_SCORE_MAX = 0.58
_SAME_SEVERITY_PAIR_SCORE_UNCERTAIN = 0.55
_RUNTIME_SUMMARY_SIM_MAX = 0.58
_RUNTIME_SUMMARY_UNCERTAIN = 0.55


@dataclass(frozen=True)
class RepairPrecedentValidationReport:
    passed: bool
    failure_reasons: list[str]


@dataclass(frozen=True)
class _PairMetrics:
    semantic_similarity: float
    detection_signals: float
    downstream_uses: float
    repair_steps: float
    validation_checks: float
    escalation_rule: float
    when_surgical_fix_is_enough: float
    when_regeneration_is_required: float
    repair_implication: float
    linked_rationale: float
    provenance: float
    optional_notes: float

    @property
    def same_category_score(self) -> float:
        return (
            self.semantic_similarity * 0.25
            + self.detection_signals * 0.14
            + self.repair_steps * 0.18
            + self.validation_checks * 0.10
            + self.when_surgical_fix_is_enough * 0.12
            + self.when_regeneration_is_required * 0.12
            + self.escalation_rule * 0.07
            + self.downstream_uses * 0.04
            + self.repair_implication * 0.03
            + self.linked_rationale * 0.03
            + self.provenance * 0.01
            + self.optional_notes * 0.01
        )

    @property
    def same_severity_score(self) -> float:
        return (
            self.semantic_similarity * 0.35
            + self.detection_signals * 0.12
            + self.repair_steps * 0.14
            + self.validation_checks * 0.10
            + self.downstream_uses * 0.10
            + self.repair_implication * 0.08
            + self.linked_rationale * 0.06
            + self.escalation_rule * 0.05
            + self.when_surgical_fix_is_enough * 0.04
            + self.when_regeneration_is_required * 0.03
            + self.provenance * 0.02
            + self.optional_notes * 0.01
        )


def _tokens(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())


def _normalize_text(text: str, record: RepairPrecedentRecord) -> str:
    banned = {
        *_CATEGORY_STOP,
        *(_tokens(record.defect_category.replace("_", " "))),
        *(_tokens(_severity_variant(record).replace("-", " "))),
        *(_SEVERITY_STOP),
        *(_GENERIC_STOP),
    }
    return " ".join(token for token in _tokens(text) if len(token) > 2 and token not in banned)


def _jaccard_text(
    left: str,
    right: str,
    *,
    left_record: RepairPrecedentRecord,
    right_record: RepairPrecedentRecord,
) -> float:
    lset = set(_normalize_text(left, left_record).split())
    rset = set(_normalize_text(right, right_record).split())
    if not lset or not rset:
        return 0.0
    return len(lset & rset) / len(lset | rset)


def _list_similarity(
    left: list[str],
    right: list[str],
    *,
    left_record: RepairPrecedentRecord,
    right_record: RepairPrecedentRecord,
) -> float:
    if not left or not right:
        return 0.0
    scores: list[float] = []
    for item in left:
        scores.append(
            max(
                _jaccard_text(item, candidate, left_record=left_record, right_record=right_record)
                for candidate in right
            )
        )
    for item in right:
        scores.append(
            max(
                _jaccard_text(candidate, item, left_record=left_record, right_record=right_record)
                for candidate in left
            )
        )
    return sum(scores) / len(scores)


def _semantic_signature(record: RepairPrecedentRecord) -> set[str]:
    text = " ".join(
        [
            record.definition,
            record.likely_cause,
            record.scope_of_damage,
            *record.detection_signals,
            *record.repair_steps,
            record.when_surgical_fix_is_enough,
            record.when_regeneration_is_required,
            *record.continuity_risks,
            *record.validation_checks,
            record.escalation_rule,
            *(record.genre_specific_notes or []),
            *(record.voice_specific_notes or []),
            *(record.scene_specific_notes or []),
            record.human_review_trigger or "",
            record.repair_implication.downstream_use,
            record.repair_implication.failure_if_ignored,
            record.repair_implication.repair_guidance,
            *(use.guidance for use in record.downstream_uses),
            *(link.rationale for link in record.linked_constructs),
            record.provenance.notes,
        ]
    )
    return set(_normalize_text(text, record).split())


def _leading_shape(text: str, record: RepairPrecedentRecord, *, limit: int = 5) -> tuple[str, ...]:
    tokens = _normalize_text(text, record).split()
    return tuple(tokens[:limit])


def _sequence_shape_ratio(
    left: tuple[tuple[str, ...], ...],
    right: tuple[tuple[str, ...], ...],
) -> float:
    if not left or not right:
        return 0.0
    max_len = max(len(left), len(right))
    matches = sum(
        1
        for l_item, r_item in zip(left, right, strict=False)
        if l_item and r_item and l_item == r_item
    )
    return matches / max_len


def _classify_detection_signal(text: str, record: RepairPrecedentRecord) -> str:
    normalized = _normalize_text(text, record)
    if any(token in normalized for token in ("reader", "audience", "public", "visible", "reread")):
        return "reader_surface"
    if any(token in normalized for token in ("cascade", "branch", "dependency", "downstream")):
        return "cascade_map"
    if any(
        token in normalized
        for token in ("cluster", "holding", "spillover", "boundary", "neighbors")
    ):
        return "containment_map"
    if any(
        token in normalized for token in ("baseline", "canon", "authority", "project", "surfaces")
    ):
        return "baseline_conflict"
    if any(token in normalized for token in ("source", "cause", "origin", "culprit", "upstream")):
        return "upstream_cause"
    if any(token in normalized for token in ("next", "local", "beat", "bounded", "surrounding")):
        return "local_scope"
    return "other"


def _classify_guidance(text: str, record: RepairPrecedentRecord) -> str:
    normalized = _normalize_text(text, record)
    if any(
        token in normalized
        for token in ("reader", "audience", "public", "visible", "cold", "section")
    ):
        if any(token in normalized for token in ("block", "closed", "ship", "gate", "trust")):
            return "public_gate"
        if any(token in normalized for token in ("rebuild", "restage", "apply")):
            return "public_repair"
        return "public_probe"
    if any(token in normalized for token in ("cascade", "branch", "dependency", "downstream")):
        if any(token in normalized for token in ("fail", "open", "close", "branch")):
            return "cascade_gate"
        if any(token in normalized for token in ("interrupt", "walk", "clear")):
            return "cascade_repair"
        return "cascade_probe"
    if any(token in normalized for token in ("baseline", "authority", "canon", "project", "lane")):
        if any(token in normalized for token in ("block", "blocked", "fail", "promote")):
            return "baseline_gate"
        if any(token in normalized for token in ("restore", "reconcile", "reset")):
            return "baseline_repair"
        return "baseline_probe"
    if any(token in normalized for token in ("cluster", "holding", "spillover", "boundary")):
        if any(token in normalized for token in ("refuse", "stop", "escalate")):
            return "containment_gate"
        if any(token in normalized for token in ("stabilize", "contain", "collapse")):
            return "containment_repair"
        return "containment_probe"
    if any(
        token in normalized for token in ("source", "local", "edit", "beat", "radius", "pinpoint")
    ):
        if any(token in normalized for token in ("block", "reject", "cut", "collateral")):
            return "local_gate"
        if any(token in normalized for token in ("repair", "patch", "correct", "restage")):
            return "local_repair"
        return "local_probe"
    return "other"


def _classify_threshold(text: str, record: RepairPrecedentRecord) -> str:
    normalized = _normalize_text(text, record)
    if any(token in normalized for token in ("reader", "audience", "public", "visible", "reread")):
        return "public_threshold"
    if any(token in normalized for token in ("cascade", "branch", "dependency", "ledger")):
        return "cascade_threshold"
    if any(token in normalized for token in ("baseline", "canon", "authority", "project")):
        return "baseline_threshold"
    if any(token in normalized for token in ("cluster", "holding", "spillover", "boundary")):
        return "containment_threshold"
    if any(token in normalized for token in ("local", "source", "next", "beat", "bounded")):
        return "local_threshold"
    return "other"


def _pair_metrics(left: RepairPrecedentRecord, right: RepairPrecedentRecord) -> _PairMetrics:
    left_sig = _semantic_signature(left)
    right_sig = _semantic_signature(right)
    semantic_similarity = (
        len(left_sig & right_sig) / len(left_sig | right_sig) if left_sig and right_sig else 0.0
    )
    return _PairMetrics(
        semantic_similarity=semantic_similarity,
        detection_signals=_list_similarity(
            left.detection_signals,
            right.detection_signals,
            left_record=left,
            right_record=right,
        ),
        downstream_uses=_list_similarity(
            [use.guidance for use in left.downstream_uses],
            [use.guidance for use in right.downstream_uses],
            left_record=left,
            right_record=right,
        ),
        repair_steps=_list_similarity(
            left.repair_steps,
            right.repair_steps,
            left_record=left,
            right_record=right,
        ),
        validation_checks=_list_similarity(
            left.validation_checks,
            right.validation_checks,
            left_record=left,
            right_record=right,
        ),
        escalation_rule=_jaccard_text(
            left.escalation_rule,
            right.escalation_rule,
            left_record=left,
            right_record=right,
        ),
        when_surgical_fix_is_enough=_jaccard_text(
            left.when_surgical_fix_is_enough,
            right.when_surgical_fix_is_enough,
            left_record=left,
            right_record=right,
        ),
        when_regeneration_is_required=_jaccard_text(
            left.when_regeneration_is_required,
            right.when_regeneration_is_required,
            left_record=left,
            right_record=right,
        ),
        repair_implication=(
            _jaccard_text(
                left.repair_implication.downstream_use,
                right.repair_implication.downstream_use,
                left_record=left,
                right_record=right,
            )
            + _jaccard_text(
                left.repair_implication.failure_if_ignored,
                right.repair_implication.failure_if_ignored,
                left_record=left,
                right_record=right,
            )
            + _jaccard_text(
                left.repair_implication.repair_guidance,
                right.repair_implication.repair_guidance,
                left_record=left,
                right_record=right,
            )
        )
        / 3,
        linked_rationale=_list_similarity(
            [link.rationale for link in left.linked_constructs],
            [link.rationale for link in right.linked_constructs],
            left_record=left,
            right_record=right,
        ),
        provenance=_jaccard_text(
            left.provenance.notes,
            right.provenance.notes,
            left_record=left,
            right_record=right,
        ),
        optional_notes=max(
            _list_similarity(
                left.genre_specific_notes or [""],
                right.genre_specific_notes or [""],
                left_record=left,
                right_record=right,
            ),
            _list_similarity(
                left.voice_specific_notes or [""],
                right.voice_specific_notes or [""],
                left_record=left,
                right_record=right,
            ),
            _list_similarity(
                left.scene_specific_notes or [""],
                right.scene_specific_notes or [""],
                left_record=left,
                right_record=right,
            ),
        ),
    )


def _severity_variant(record: RepairPrecedentRecord) -> str:
    match = _VARIANT_FROM_ID_RE.match(record.record_id)
    if match is None:
        return record.severity.value.upper()
    return match.group(1)


def _record_text(record: RepairPrecedentRecord) -> str:
    return " ".join(
        [
            record.definition,
            record.likely_cause,
            record.scope_of_damage,
            *record.detection_signals,
            *record.repair_steps,
            record.when_surgical_fix_is_enough,
            record.when_regeneration_is_required,
            *record.continuity_risks,
            *record.validation_checks,
            record.escalation_rule,
            *(record.genre_specific_notes or []),
            *(record.voice_specific_notes or []),
            *(record.scene_specific_notes or []),
            record.human_review_trigger or "",
            record.repair_implication.downstream_use,
            record.repair_implication.failure_if_ignored,
            record.repair_implication.repair_guidance,
            *(use.guidance for use in record.downstream_uses),
            *(link.rationale for link in record.linked_constructs),
            record.provenance.notes,
            record.provenance.method,
        ]
    )


def _fail_open_if_banned_patterns(records: list[RepairPrecedentRecord]) -> list[str]:
    failures: list[str] = []
    for record in records:
        text = _record_text(record)
        for pattern in _BANNED_PATTERNS:
            if pattern.search(text):
                failures.append(
                    f"{record.record_id} contains banned scaffold marker: {pattern.pattern}."
                )
    return failures


def _pack_level_reuse_failures(records: list[RepairPrecedentRecord]) -> list[str]:
    failures: list[str] = []

    tuple_counters: dict[str, Counter[tuple[str, ...]]] = defaultdict(Counter)
    item_counters: dict[str, Counter[str]] = defaultdict(Counter)

    for record in records:
        tuple_counters["downstream_uses"][
            tuple(_normalize_text(use.guidance, record) for use in record.downstream_uses)
        ] += 1
        tuple_counters["repair_implication"][
            (
                _normalize_text(record.repair_implication.downstream_use, record),
                _normalize_text(record.repair_implication.failure_if_ignored, record),
                _normalize_text(record.repair_implication.repair_guidance, record),
            )
        ] += 1
        tuple_counters["repair_steps"][
            tuple(_normalize_text(step, record) for step in record.repair_steps)
        ] += 1
        tuple_counters["detection_signals"][
            tuple(_leading_shape(signal, record) for signal in record.detection_signals)
        ] += 1
        tuple_counters["validation_checks"][
            tuple(_normalize_text(check, record) for check in record.validation_checks)
        ] += 1
        tuple_counters["linked_rationale"][
            tuple(_normalize_text(link.rationale, record) for link in record.linked_constructs)
        ] += 1
        tuple_counters["threshold_shapes"][
            (
                _leading_shape(record.escalation_rule, record),
                _leading_shape(record.when_surgical_fix_is_enough, record),
                _leading_shape(record.when_regeneration_is_required, record),
            )
        ] += 1

        item_counters["escalation_rule"][_normalize_text(record.escalation_rule, record)] += 1
        item_counters["when_surgical_fix_is_enough"][
            _normalize_text(record.when_surgical_fix_is_enough, record)
        ] += 1
        item_counters["when_regeneration_is_required"][
            _normalize_text(record.when_regeneration_is_required, record)
        ] += 1
        item_counters["provenance_notes"][_normalize_text(record.provenance.notes, record)] += 1

    for label, counter in tuple_counters.items():
        for signature, count in counter.items():
            if signature and count >= 2:
                failures.append(f"Pack-level {label} scaffold reused {count} times: {signature!r}.")

    for label, counter in item_counters.items():
        for signature, count in counter.items():
            if signature and count >= 2:
                failures.append(f"Pack-level {label} scaffold reused {count} times: {signature!r}.")

    return failures


def _same_severity_component_overlap(metrics: _PairMetrics) -> tuple[int, dict[str, float]]:
    overlaps = {
        "detection": metrics.detection_signals,
        "downstream": metrics.downstream_uses,
        "escalation": metrics.escalation_rule,
        "surgical": metrics.when_surgical_fix_is_enough,
        "regeneration": metrics.when_regeneration_is_required,
        "implication": metrics.repair_implication,
    }
    count = sum(
        [
            overlaps["detection"] >= 0.72,
            overlaps["downstream"] >= 0.58,
            overlaps["escalation"] >= 0.68,
            overlaps["surgical"] >= 0.60,
            overlaps["regeneration"] >= 0.60,
            overlaps["implication"] >= 0.48,
        ]
    )
    return count, overlaps


def _same_category_threshold_overlap(metrics: _PairMetrics) -> tuple[int, dict[str, float]]:
    overlaps = {
        "downstream": metrics.downstream_uses,
        "escalation": metrics.escalation_rule,
        "surgical": metrics.when_surgical_fix_is_enough,
        "regeneration": metrics.when_regeneration_is_required,
        "implication": metrics.repair_implication,
    }
    count = sum(
        [
            overlaps["downstream"] >= 0.40,
            overlaps["escalation"] >= 0.40,
            overlaps["surgical"] >= 0.45,
            overlaps["regeneration"] >= 0.45,
            overlaps["implication"] >= 0.40,
        ]
    )
    return count, overlaps


def _architecture_failures(
    left: RepairPrecedentRecord,
    right: RepairPrecedentRecord,
    *,
    metrics: _PairMetrics,
    same_category: bool,
    variant_label: str,
) -> list[str]:
    failures: list[str] = []

    detection_shape_ratio = _sequence_shape_ratio(
        tuple(_leading_shape(signal, left) for signal in left.detection_signals),
        tuple(_leading_shape(signal, right) for signal in right.detection_signals),
    )
    downstream_shape_ratio = _sequence_shape_ratio(
        tuple(_leading_shape(use.guidance, left) for use in left.downstream_uses),
        tuple(_leading_shape(use.guidance, right) for use in right.downstream_uses),
    )
    implication_shape_ratio = _sequence_shape_ratio(
        (
            _leading_shape(left.repair_implication.downstream_use, left),
            _leading_shape(left.repair_implication.failure_if_ignored, left),
            _leading_shape(left.repair_implication.repair_guidance, left),
        ),
        (
            _leading_shape(right.repair_implication.downstream_use, right),
            _leading_shape(right.repair_implication.failure_if_ignored, right),
            _leading_shape(right.repair_implication.repair_guidance, right),
        ),
    )
    threshold_shape_ratio = _sequence_shape_ratio(
        (
            _leading_shape(left.escalation_rule, left),
            _leading_shape(left.when_surgical_fix_is_enough, left),
            _leading_shape(left.when_regeneration_is_required, left),
        ),
        (
            _leading_shape(right.escalation_rule, right),
            _leading_shape(right.when_surgical_fix_is_enough, right),
            _leading_shape(right.when_regeneration_is_required, right),
        ),
    )
    detection_roles_left = tuple(
        _classify_detection_signal(signal, left) for signal in left.detection_signals
    )
    detection_roles_right = tuple(
        _classify_detection_signal(signal, right) for signal in right.detection_signals
    )
    downstream_roles_left = tuple(
        _classify_guidance(use.guidance, left) for use in left.downstream_uses
    )
    downstream_roles_right = tuple(
        _classify_guidance(use.guidance, right) for use in right.downstream_uses
    )
    threshold_roles_left = (
        _classify_threshold(left.escalation_rule, left),
        _classify_threshold(left.when_surgical_fix_is_enough, left),
        _classify_threshold(left.when_regeneration_is_required, left),
    )
    threshold_roles_right = (
        _classify_threshold(right.escalation_rule, right),
        _classify_threshold(right.when_surgical_fix_is_enough, right),
        _classify_threshold(right.when_regeneration_is_required, right),
    )

    if (
        detection_shape_ratio >= 0.67
        and downstream_shape_ratio >= 0.67
        and threshold_shape_ratio >= 0.67
    ):
        label = (
            "Same-category cross-severity architecture reuse"
            if same_category
            else "Same-severity cross-category architecture reuse"
        )
        failures.append(
            f"{label}: {left.record_id} vs {right.record_id} "
            f"(variant={variant_label}, detection_shape={detection_shape_ratio:.2f}, "
            "downstream_shape="
            f"{downstream_shape_ratio:.2f}, "
            f"threshold_shape={threshold_shape_ratio:.2f})."
        )
    if (
        detection_roles_left == detection_roles_right
        and downstream_roles_left == downstream_roles_right
        and max(detection_shape_ratio, downstream_shape_ratio) >= 0.80
    ):
        label = (
            "Detection/downstream role architecture reused across severities"
            if same_category
            else "Detection/downstream role architecture reused across categories"
        )
        failures.append(
            f"{label}: {left.record_id} vs {right.record_id} "
            f"(roles={detection_roles_left!r} / {downstream_roles_left!r})."
        )
    if (
        threshold_roles_left == threshold_roles_right
        and threshold_shape_ratio >= 0.80
        and implication_shape_ratio >= 0.33
    ):
        label = (
            "Threshold and repair-implication framing reused across severities"
            if same_category
            else "Threshold and repair-implication framing reused across categories"
        )
        failures.append(
            f"{label}: {left.record_id} vs {right.record_id} "
            f"(threshold_roles={threshold_roles_left!r}, "
            f"implication_shape={implication_shape_ratio:.2f})."
        )
    if (
        same_category
        and detection_shape_ratio >= 0.66
        and threshold_shape_ratio >= 0.66
        and threshold_roles_left == threshold_roles_right
    ):
        failures.append(
            "Severity label changed but repair posture did not: "
            f"{left.record_id} vs {right.record_id} "
            f"(variant={variant_label}, detect_shape={detection_shape_ratio:.2f}, "
            f"threshold_shape={threshold_shape_ratio:.2f}, "
            f"threshold_roles={threshold_roles_left!r})."
        )
    if same_category and detection_shape_ratio >= 0.66 and downstream_shape_ratio >= 0.66:
        failures.append(
            "Same-category cross-severity shell reuse persists: "
            f"{left.record_id} vs {right.record_id} "
            f"(detect_shape={detection_shape_ratio:.2f}, down_shape={downstream_shape_ratio:.2f})."
        )
    same_category_overlap_count, same_category_overlaps = _same_category_threshold_overlap(metrics)
    if same_category and same_category_overlap_count >= 4:
        failures.append(
            "Same-category cross-severity threshold shell reuse persists: "
            f"{left.record_id} vs {right.record_id} "
            f"(variant={variant_label}, threshold_shape={threshold_shape_ratio:.2f}, "
            f"down={same_category_overlaps['downstream']:.2f}, "
            f"esc={same_category_overlaps['escalation']:.2f}, "
            f"surg={same_category_overlaps['surgical']:.2f}, "
            f"regen={same_category_overlaps['regeneration']:.2f}, "
            f"imp={same_category_overlaps['implication']:.2f})."
        )
    if (
        not same_category
        and detection_shape_ratio >= 0.66
        and threshold_shape_ratio >= 0.66
        and threshold_roles_left == threshold_roles_right
    ):
        failures.append(
            "Same-severity cross-category shell reuse persists: "
            f"{left.record_id} vs {right.record_id} "
            f"(variant={variant_label}, detect_shape={detection_shape_ratio:.2f}, "
            f"threshold_shape={threshold_shape_ratio:.2f})."
        )
    if (
        not same_category
        and left.repair_strategy == right.repair_strategy
        and detection_shape_ratio >= 0.66
        and downstream_shape_ratio >= 0.66
    ):
        failures.append(
            "Defect category changed but repair logic did not: "
            f"{left.record_id} vs {right.record_id} "
            f"(variant={variant_label}, strategy={left.repair_strategy}, "
            f"detect_shape={detection_shape_ratio:.2f}, "
            f"down_shape={downstream_shape_ratio:.2f})."
        )
    if (
        not same_category
        and left.repair_strategy == right.repair_strategy
        and detection_shape_ratio >= 0.66
        and downstream_shape_ratio >= 0.66
        and threshold_shape_ratio >= 0.66
    ):
        failures.append(
            "Matrix-style noun-swapped pack behavior persists: "
            f"{left.record_id} vs {right.record_id} "
            f"(variant={variant_label}, strategy={left.repair_strategy}, "
            f"detect_shape={detection_shape_ratio:.2f}, "
            f"down_shape={downstream_shape_ratio:.2f}, "
            f"threshold_shape={threshold_shape_ratio:.2f})."
        )
    same_severity_overlap_count, same_severity_overlaps = _same_severity_component_overlap(metrics)
    if not same_category and same_severity_overlap_count >= 4:
        failures.append(
            "Same-severity cross-category multi-field scaffold reuse: "
            f"{left.record_id} vs {right.record_id} "
            f"(variant={variant_label}, detect={same_severity_overlaps['detection']:.2f}, "
            f"down={same_severity_overlaps['downstream']:.2f}, "
            f"esc={same_severity_overlaps['escalation']:.2f}, "
            f"surg={same_severity_overlaps['surgical']:.2f}, "
            f"regen={same_severity_overlaps['regeneration']:.2f}, "
            f"imp={same_severity_overlaps['implication']:.2f})."
        )

    return failures


def _same_category_failures(records: list[RepairPrecedentRecord]) -> list[str]:
    failures: list[str] = []
    by_category: dict[str, list[RepairPrecedentRecord]] = defaultdict(list)
    for record in records:
        by_category[record.defect_category].append(record)

    for _category, bucket in by_category.items():
        for left, right in combinations(bucket, 2):
            if _severity_variant(left) == _severity_variant(right):
                continue
            metrics = _pair_metrics(left, right)
            score = metrics.same_category_score
            near_threshold = (
                score >= _SAME_CATEGORY_PAIR_SCORE_UNCERTAIN and metrics.semantic_similarity >= 0.60
            )
            if (
                score >= _SAME_CATEGORY_PAIR_SCORE_MAX
                or (metrics.repair_steps >= 0.70 and metrics.validation_checks >= 0.70)
                or metrics.when_surgical_fix_is_enough >= 0.82
                or metrics.when_regeneration_is_required >= 0.82
                or metrics.escalation_rule >= 0.82
                or metrics.downstream_uses >= 0.82
                or metrics.repair_implication >= 0.80
                or metrics.linked_rationale >= 0.80
                or metrics.provenance >= 0.85
                or near_threshold
            ):
                failures.append(
                    "Same-category cross-severity collision risk: "
                    f"{left.record_id} vs {right.record_id} "
                    f"(detect={metrics.detection_signals:.2f}, "
                    f"score={score:.2f}, steps={metrics.repair_steps:.2f}, "
                    "checks="
                    f"{metrics.validation_checks:.2f}, "
                    f"surg={metrics.when_surgical_fix_is_enough:.2f}, "
                    f"regen={metrics.when_regeneration_is_required:.2f}, "
                    f"esc={metrics.escalation_rule:.2f})."
                )
            failures.extend(
                _architecture_failures(
                    left,
                    right,
                    metrics=metrics,
                    same_category=True,
                    variant_label=f"{_severity_variant(left)} vs {_severity_variant(right)}",
                )
            )
    return failures


def _same_severity_failures(records: list[RepairPrecedentRecord]) -> list[str]:
    failures: list[str] = []
    by_variant: dict[str, list[RepairPrecedentRecord]] = defaultdict(list)
    for record in records:
        by_variant[_severity_variant(record)].append(record)

    for variant, bucket in by_variant.items():
        for left, right in combinations(bucket, 2):
            if left.defect_category == right.defect_category:
                continue
            metrics = _pair_metrics(left, right)
            score = metrics.same_severity_score
            near_threshold = (
                score >= _SAME_SEVERITY_PAIR_SCORE_UNCERTAIN and metrics.semantic_similarity >= 0.60
            )
            if (
                score >= _SAME_SEVERITY_PAIR_SCORE_MAX
                or metrics.semantic_similarity >= 0.90
                or (metrics.repair_steps >= 0.70 and metrics.validation_checks >= 0.70)
                or (metrics.repair_implication >= 0.90 and metrics.downstream_uses >= 0.88)
                or metrics.linked_rationale >= 0.85
                or metrics.provenance >= 0.85
                or near_threshold
            ):
                failures.append(
                    "Same-severity cross-category collision risk: "
                    f"{left.record_id} vs {right.record_id} "
                    f"(variant={variant}, score={score:.2f}, "
                    f"sem={metrics.semantic_similarity:.2f}, "
                    f"detect={metrics.detection_signals:.2f}, "
                    f"steps={metrics.repair_steps:.2f}, "
                    f"checks={metrics.validation_checks:.2f}, "
                    f"repair_imp={metrics.repair_implication:.2f}, "
                    f"down={metrics.downstream_uses:.2f})."
                )
            failures.extend(
                _architecture_failures(
                    left,
                    right,
                    metrics=metrics,
                    same_category=False,
                    variant_label=variant,
                )
            )
    return failures


def _runtime_failures(runtime_records: list[RuntimeOptionRecord] | None) -> list[str]:
    if not runtime_records:
        return []
    failures: list[str] = []
    for left, right in combinations(runtime_records, 2):
        summary_sim = len(set(_tokens(left.summary)) & set(_tokens(right.summary))) / max(
            1, len(set(_tokens(left.summary)) | set(_tokens(right.summary)))
        )
        shared_cues = len(set(left.selection_cues) & set(right.selection_cues))
        if summary_sim >= _RUNTIME_SUMMARY_SIM_MAX and shared_cues >= 2:
            failures.append(
                f"Runtime summary/cue collision: {left.record_id} vs {right.record_id} "
                f"(summary={summary_sim:.2f}, shared_cues={shared_cues})."
            )
        elif summary_sim >= _RUNTIME_SUMMARY_UNCERTAIN and shared_cues >= 2:
            failures.append(
                "Runtime summary/cue near-threshold; fail open for review: "
                f"{left.record_id} vs {right.record_id} "
                f"(summary={summary_sim:.2f}, shared_cues={shared_cues})."
            )
    return failures


def validate_repair_precedents(
    records: list[RepairPrecedentRecord],
    runtime_records: list[RuntimeOptionRecord] | None = None,
) -> RepairPrecedentValidationReport:
    failures: list[str] = []
    if not records:
        return RepairPrecedentValidationReport(False, ["repair_precedents is empty"])

    failures.extend(_fail_open_if_banned_patterns(records))
    failures.extend(_pack_level_reuse_failures(records))
    failures.extend(_same_category_failures(records))
    failures.extend(_same_severity_failures(records))
    failures.extend(_runtime_failures(runtime_records))

    return RepairPrecedentValidationReport(
        passed=not failures,
        failure_reasons=sorted(set(failures)),
    )
