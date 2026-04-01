"""Evaluation harness for narrative quality assessment.

Provides rule-based evaluators, a registry, a harness for running
evaluation pipelines, and benchmark fixtures for stress-testing.
"""

from __future__ import annotations

import math
import re
import secrets
from abc import ABC, abstractmethod
from collections import Counter
from datetime import UTC, date, datetime
from enum import StrEnum

from novelwriter.artifacts import (
    BenchmarkRun,
    BenchmarkScenario,
    EvalFamily,
    EvalIssue,
    EvalReport,
    EvalResult,
    EvalSeverity,
)
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
)


class NarrativeFailureCategory(StrEnum):
    """Codified narrative failure taxonomy."""

    timeline_plot_logic = "timeline_plot_logic"
    characterization = "characterization"
    world_building = "world_building"
    factual_detail_consistency = "factual_detail_consistency"
    narrative_style = "narrative_style"
    inter_agent_coordination = "inter_agent_coordination"
    semantic_collapse_cliche = "semantic_collapse_cliche"


def _generate_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _today() -> date:
    return date.today()


def _make_metadata(*, artifact_type: str, summary: str, prefix: str) -> BaseMetadata:
    return BaseMetadata(
        id=_generate_id(prefix),
        type=artifact_type,
        status=ArtifactStatus.active,
        version="v1.0",
        created=_today(),
        updated=_today(),
        depends_on=[],
        tags=[],
        provenance=Provenance(
            source=ProvenanceSource.generated,
            rights=ProvenanceRights.owned,
        ),
        summary=summary,
    )


def _severity_for_ratio(ratio: float) -> EvalSeverity:
    """Map a 0-1 ratio of 'badness' to an EvalSeverity."""
    if ratio >= 0.6:
        return EvalSeverity.critical
    if ratio >= 0.4:
        return EvalSeverity.high
    if ratio >= 0.2:
        return EvalSeverity.medium
    if ratio >= 0.1:
        return EvalSeverity.low
    return EvalSeverity.info


# ---------------------------------------------------------------------------
# Abstract Evaluator
# ---------------------------------------------------------------------------


class Evaluator(ABC):
    """Abstract base class for all narrative evaluators."""

    family: EvalFamily
    evaluator_id: str
    pass_threshold: float

    def __init__(self, *, evaluator_id: str | None = None, pass_threshold: float = 0.7) -> None:
        if evaluator_id is not None:
            self.evaluator_id = evaluator_id
        self.pass_threshold = pass_threshold

    @abstractmethod
    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult: ...

    def _build_result(
        self,
        target_id: str,
        score: float,
        issues: list[EvalIssue],
    ) -> EvalResult:
        score = max(0.0, min(1.0, score))
        return EvalResult(
            metadata=_make_metadata(
                artifact_type="eval_result",
                summary=f"{self.family.value} evaluation for {target_id}",
                prefix="EVALR",
            ),
            target_id=target_id,
            evaluator_id=self.evaluator_id,
            family=self.family,
            score=score,
            pass_threshold=self.pass_threshold,
            passed=score >= self.pass_threshold,
            issues=issues,
            evaluation_timestamp=_now_iso(),
        )


# ---------------------------------------------------------------------------
# Concrete Evaluators
# ---------------------------------------------------------------------------


class PovConsistencyEvaluator(Evaluator):
    """Detects point-of-view pronoun shifts (1st / 3rd person mixing)."""

    family = EvalFamily.pov_consistency
    evaluator_id = "pov-consistency-v1"

    _FIRST_PERSON = re.compile(r"\b(I|me|my|mine|myself)\b", re.IGNORECASE)
    _THIRD_PERSON = re.compile(
        r"\b(he|she|they|him|her|them|his|hers|their|theirs)\b", re.IGNORECASE
    )

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        issues: list[EvalIssue] = []
        first_total = len(self._FIRST_PERSON.findall(content))
        third_total = len(self._THIRD_PERSON.findall(content))
        total_pronouns = first_total + third_total

        if total_pronouns == 0:
            return self._build_result(target_id, 1.0, [])

        minor_ratio = min(first_total, third_total) / total_pronouns

        for idx, para in enumerate(paragraphs):
            fp = len(self._FIRST_PERSON.findall(para))
            tp = len(self._THIRD_PERSON.findall(para))
            if fp > 0 and tp > 0:
                para_total = fp + tp
                shift_ratio = min(fp, tp) / para_total
                if shift_ratio > 0.2:
                    snippet = para[:120].replace("\n", " ")
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("POV"),
                            family=EvalFamily.pov_consistency,
                            severity=_severity_for_ratio(shift_ratio),
                            description=f"POV pronoun shift in paragraph {idx + 1}: "
                            f"{fp} first-person vs {tp} third-person pronouns.",
                            evidence=f'"{snippet}..."',
                            location_ref=f"paragraph:{idx + 1}",
                            repair_hint=(
                                "Rewrite this paragraph using a single" " consistent point of view."
                            ),
                        )
                    )

        if minor_ratio > 0.15 and not issues:
            issues.append(
                EvalIssue(
                    issue_id=_generate_id("POV"),
                    family=EvalFamily.pov_consistency,
                    severity=_severity_for_ratio(minor_ratio),
                    description=f"Overall POV inconsistency: {first_total} first-person "
                    f"and {third_total} third-person pronouns detected.",
                    evidence=f"First-person count={first_total}, Third-person count={third_total}",
                    location_ref="document:global",
                    repair_hint="Ensure the narrative uses a consistent point of view throughout.",
                )
            )

        score = max(0.0, 1.0 - minor_ratio * 2.0)
        return self._build_result(target_id, score, issues)


class RepetitionEvaluator(Evaluator):
    """Detects repeated phrases and words using n-gram frequency analysis."""

    family = EvalFamily.repetition
    evaluator_id = "repetition-v1"

    def __init__(
        self,
        *,
        evaluator_id: str | None = None,
        pass_threshold: float = 0.7,
        ngram_sizes: tuple[int, ...] = (3, 4, 5),
        repeat_threshold: int = 3,
    ) -> None:
        super().__init__(evaluator_id=evaluator_id, pass_threshold=pass_threshold)
        self.ngram_sizes = ngram_sizes
        self.repeat_threshold = repeat_threshold

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        words = re.findall(r"[a-z']+", content.lower())
        issues: list[EvalIssue] = []
        total_ngrams_checked = 0
        repeated_ngram_count = 0

        for n in self.ngram_sizes:
            if len(words) < n:
                continue
            ngrams = [" ".join(words[i : i + n]) for i in range(len(words) - n + 1)]
            total_ngrams_checked += len(ngrams)
            freq = Counter(ngrams)
            for gram, count in freq.most_common():
                if count < self.repeat_threshold:
                    break
                repeated_ngram_count += count
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("REP"),
                        family=EvalFamily.repetition,
                        severity=_severity_for_ratio(min(count / 20.0, 1.0)),
                        description=f'{n}-gram "{gram}" repeated {count} times.',
                        evidence=f'Phrase: "{gram}" | Occurrences: {count}',
                        location_ref="document:global",
                        repair_hint=f'Vary the phrasing to reduce repetition of "{gram}".',
                    )
                )

        if total_ngrams_checked == 0:
            return self._build_result(target_id, 1.0, [])

        repetition_ratio = repeated_ngram_count / total_ngrams_checked
        score = max(0.0, 1.0 - repetition_ratio * 5.0)
        return self._build_result(target_id, score, issues)


class ContradictionDetector(Evaluator):
    """Checks text for contradictions against established facts provided in context.

    Expects ``context["facts"]`` to be a list of dicts, each with keys
    ``entity``, ``attribute``, and ``value``.  For example::

        {"entity": "Alice", "attribute": "hair_color", "value": "red"}
    """

    family = EvalFamily.contradiction_detection
    evaluator_id = "contradiction-detect-v1"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        facts: list[dict] = context.get("facts", [])
        issues: list[EvalIssue] = []
        content_lower = content.lower()

        contradiction_count = 0
        for fact in facts:
            entity = fact.get("entity", "")
            attribute = fact.get("attribute", "")
            value = fact.get("value", "")
            if not entity or not value:
                continue

            negated_patterns = self._build_negation_patterns(entity, attribute, value)
            for pattern, description in negated_patterns:
                matches = list(re.finditer(pattern, content_lower))
                if matches:
                    contradiction_count += 1
                    match_text = matches[0].group(0)
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("CONTRA"),
                            family=EvalFamily.contradiction_detection,
                            severity=EvalSeverity.high,
                            description=description,
                            evidence=f'Found "{match_text}" contradicting fact: '
                            f'{entity}.{attribute}="{value}"',
                            location_ref=f"char_offset:{matches[0].start()}",
                            repair_hint=f"Ensure the text is consistent with the established "
                            f'fact that {entity}\'s {attribute} is "{value}".',
                        )
                    )

        total_facts = max(len(facts), 1)
        score = max(0.0, 1.0 - contradiction_count / total_facts)
        return self._build_result(target_id, score, issues)

    @staticmethod
    def _build_negation_patterns(
        entity: str, attribute: str, value: str
    ) -> list[tuple[re.Pattern, str]]:  # type: ignore[type-arg]
        entity_re = re.escape(entity.lower())
        value_re = re.escape(value.lower())
        patterns: list[tuple[re.Pattern, str]] = []  # type: ignore[type-arg]

        negation_words = r"(?:not|never|no longer|wasn't|isn't|aren't|weren't|hadn't been)"

        patterns.append(
            (
                re.compile(rf"{entity_re}\S*\s+.*{negation_words}\s+.*{value_re}"),
                f'Possible negation of {entity}\'s {attribute} being "{value}".',
            )
        )

        patterns.append(
            (
                re.compile(rf"{entity_re}\S*\s+.*{value_re}.*{negation_words}"),
                f'Possible negation of {entity}\'s {attribute} being "{value}".',
            )
        )

        return patterns


class ContinuityIntegrityEvaluator(Evaluator):
    """Verifies entity and timeline consistency.

    Expects optional ``context["entities"]`` (list of entity name strings)
    and ``context["timeline"]`` (list of dicts with ``event`` and ``order`` keys).
    """

    family = EvalFamily.continuity_integrity
    evaluator_id = "continuity-integrity-v1"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        content_lower = content.lower()

        entities: list[str] = context.get("entities", [])
        missing_entities = [e for e in entities if e.lower() not in content_lower]
        for entity in missing_entities:
            issues.append(
                EvalIssue(
                    issue_id=_generate_id("CONT"),
                    family=EvalFamily.continuity_integrity,
                    severity=EvalSeverity.medium,
                    description=f'Expected entity "{entity}" not found in content.',
                    evidence=f'Entity "{entity}" is absent from the text.',
                    location_ref="document:global",
                    repair_hint=(
                        f'Ensure that "{entity}" is mentioned' " or referenced in this section."
                    ),
                )
            )

        timeline: list[dict] = context.get("timeline", [])
        if len(timeline) >= 2:
            event_positions: list[tuple[int, str, int]] = []
            for entry in timeline:
                event_text = entry.get("event", "")
                expected_order = entry.get("order", 0)
                pos = content_lower.find(event_text.lower())
                if pos >= 0:
                    event_positions.append((expected_order, event_text, pos))

            event_positions.sort(key=lambda x: x[0])
            for i in range(len(event_positions) - 1):
                curr_order, curr_event, curr_pos = event_positions[i]
                next_order, next_event, next_pos = event_positions[i + 1]
                if curr_pos > next_pos:
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("CONT"),
                            family=EvalFamily.continuity_integrity,
                            severity=EvalSeverity.high,
                            description=f"Timeline order violation: "
                            f'"{curr_event}" appears after "{next_event}" in text '
                            f"but should come before it.",
                            evidence=f'"{curr_event}" at position {curr_pos}, '
                            f'"{next_event}" at position {next_pos}',
                            location_ref=f"char_offset:{curr_pos}",
                            repair_hint="Reorder the events to match the established timeline.",
                        )
                    )

        total_checks = max(len(entities) + max(len(timeline) - 1, 0), 1)
        score = max(0.0, 1.0 - len(issues) / total_checks)
        return self._build_result(target_id, score, issues)


class PacingEvaluator(Evaluator):
    """Analyzes paragraph length variance and dialogue ratio for pacing issues."""

    family = EvalFamily.pacing
    evaluator_id = "pacing-v1"

    def __init__(
        self,
        *,
        evaluator_id: str | None = None,
        pass_threshold: float = 0.7,
        long_para_threshold: int = 200,
        consecutive_long_limit: int = 3,
        dialogue_ratio_low: float = 0.05,
        dialogue_ratio_high: float = 0.85,
    ) -> None:
        super().__init__(evaluator_id=evaluator_id, pass_threshold=pass_threshold)
        self.long_para_threshold = long_para_threshold
        self.consecutive_long_limit = consecutive_long_limit
        self.dialogue_ratio_low = dialogue_ratio_low
        self.dialogue_ratio_high = dialogue_ratio_high

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        issues: list[EvalIssue] = []

        if not paragraphs:
            return self._build_result(target_id, 1.0, [])

        penalty = 0.0

        para_lengths = [len(p.split()) for p in paragraphs]
        consecutive_long = 0
        max_consecutive_long = 0
        for idx, length in enumerate(para_lengths):
            if length > self.long_para_threshold:
                consecutive_long += 1
                if consecutive_long > max_consecutive_long:
                    max_consecutive_long = consecutive_long
                if consecutive_long >= self.consecutive_long_limit:
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("PACE"),
                            family=EvalFamily.pacing,
                            severity=EvalSeverity.medium,
                            description=f"{consecutive_long} consecutive long paragraphs "
                            f"(>{self.long_para_threshold} words) ending at paragraph {idx + 1}.",
                            evidence=(
                                "Paragraph lengths: "
                                f"{para_lengths[max(0, idx - consecutive_long + 1):idx + 1]}"
                            ),
                            location_ref=f"paragraph:{idx + 1}",
                            repair_hint="Break up long paragraphs or intersperse shorter ones "
                            "and dialogue to improve pacing.",
                        )
                    )
                    penalty += 0.15
            else:
                consecutive_long = 0

        if len(para_lengths) >= 2:
            mean_len = sum(para_lengths) / len(para_lengths)
            variance = sum((n - mean_len) ** 2 for n in para_lengths) / len(para_lengths)
            std_dev = math.sqrt(variance)
            cv = std_dev / mean_len if mean_len > 0 else 0
            if cv < 0.15:
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("PACE"),
                        family=EvalFamily.pacing,
                        severity=EvalSeverity.low,
                        description="Paragraph lengths are very uniform "
                        f"(coefficient of variation={cv:.2f}), creating monotonous pacing.",
                        evidence=(
                            f"Mean paragraph length={mean_len:.0f}" f" words, std_dev={std_dev:.1f}"
                        ),
                        location_ref="document:global",
                        repair_hint="Vary paragraph lengths to create more dynamic pacing.",
                    )
                )
                penalty += 0.1

        dialogue_lines = len(re.findall(r'["""].*?["""]', content))
        total_sentences = max(len(re.findall(r"[.!?]+", content)), 1)
        dialogue_ratio = dialogue_lines / total_sentences

        if dialogue_ratio < self.dialogue_ratio_low:
            issues.append(
                EvalIssue(
                    issue_id=_generate_id("PACE"),
                    family=EvalFamily.pacing,
                    severity=EvalSeverity.low,
                    description=f"Very low dialogue ratio ({dialogue_ratio:.1%}). "
                    "The text may feel overly expository.",
                    evidence=(
                        f"Dialogue segments={dialogue_lines}," f" Total sentences~{total_sentences}"
                    ),
                    location_ref="document:global",
                    repair_hint=("Add dialogue to break up exposition" " and improve pacing."),
                )
            )
            penalty += 0.1
        elif dialogue_ratio > self.dialogue_ratio_high:
            issues.append(
                EvalIssue(
                    issue_id=_generate_id("PACE"),
                    family=EvalFamily.pacing,
                    severity=EvalSeverity.low,
                    description=f"Very high dialogue ratio ({dialogue_ratio:.1%}). "
                    "The text may feel like a screenplay.",
                    evidence=(
                        f"Dialogue segments={dialogue_lines}," f" Total sentences~{total_sentences}"
                    ),
                    location_ref="document:global",
                    repair_hint=(
                        "Add narrative prose and description" " between dialogue segments."
                    ),
                )
            )
            penalty += 0.1

        score = max(0.0, 1.0 - penalty)
        return self._build_result(target_id, score, issues)


class StyleDriftEvaluator(Evaluator):
    """Detects style drift via sentence-length variance and vocabulary-level shifts."""

    family = EvalFamily.voice_style_drift
    evaluator_id = "style-drift-v1"

    _ADVANCED_WORDS = re.compile(
        r"\b(ameliorate|obfuscate|perfunctory|supercilious|ubiquitous|"
        r"ephemeral|sycophant|juxtaposition|pernicious|magnanimous|"
        r"eloquent|pontificate|ostentatious|esoteric|recalcitrant|"
        r"lugubrious|perspicacious|sesquipedalian|antediluvian|"
        r"diaphanous|enervate|soporific|pulchritudinous|verisimilitude|"
        r"ineffable|ethereal|mellifluous|resplendent|sagacious|"
        r"laconic|verbose|prolix|terse|succinct)\b",
        re.IGNORECASE,
    )

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        sentences = re.split(r"(?<=[.!?])\s+", content.strip())
        sentences = [s for s in sentences if len(s.split()) >= 2]
        issues: list[EvalIssue] = []

        if len(sentences) < 4:
            return self._build_result(target_id, 1.0, [])

        penalty = 0.0

        sent_lengths = [len(s.split()) for s in sentences]
        window_size = max(5, len(sentences) // 4)
        window_means: list[float] = []
        for i in range(0, len(sent_lengths) - window_size + 1, max(1, window_size // 2)):
            window = sent_lengths[i : i + window_size]
            window_means.append(sum(window) / len(window))

        if len(window_means) >= 2:
            max_mean = max(window_means)
            min_mean = min(window_means)
            overall_mean = sum(sent_lengths) / len(sent_lengths)
            drift = (max_mean - min_mean) / overall_mean if overall_mean > 0 else 0

            if drift > 0.6:
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("STYLE"),
                        family=EvalFamily.voice_style_drift,
                        severity=_severity_for_ratio(min(drift / 2.0, 1.0)),
                        description=f"Sentence-length drift detected: window means range "
                        f"from {min_mean:.1f} to {max_mean:.1f} words (drift ratio={drift:.2f}).",
                        evidence=(
                            f"Overall mean={overall_mean:.1f},"
                            f" Window means={[round(m, 1) for m in window_means]}"
                        ),
                        location_ref="document:global",
                        repair_hint="Maintain more consistent sentence-length patterns "
                        "across the text to avoid style drift.",
                    )
                )
                penalty += min(drift * 0.3, 0.3)

        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        if len(paragraphs) >= 2:
            para_adv_counts = []
            for para in paragraphs:
                words_in_para = len(para.split())
                adv = len(self._ADVANCED_WORDS.findall(para))
                ratio = adv / max(words_in_para, 1)
                para_adv_counts.append(ratio)

            mean_adv = sum(para_adv_counts) / len(para_adv_counts)
            for idx, ratio in enumerate(para_adv_counts):
                if mean_adv > 0 and ratio > mean_adv * 3 and ratio > 0.02:
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("STYLE"),
                            family=EvalFamily.voice_style_drift,
                            severity=EvalSeverity.medium,
                            description=f"Vocabulary level spike in paragraph {idx + 1}: "
                            f"advanced-word ratio {ratio:.1%} vs mean {mean_adv:.1%}.",
                            evidence=f"Paragraph {idx + 1} advanced-word ratio={ratio:.3f}, "
                            f"document mean={mean_adv:.3f}",
                            location_ref=f"paragraph:{idx + 1}",
                            repair_hint=(
                                "Smooth out vocabulary level to" " maintain a consistent voice."
                            ),
                        )
                    )
                    penalty += 0.1

        score = max(0.0, 1.0 - penalty)
        return self._build_result(target_id, score, issues)


class ObligationFulfillmentEvaluator(Evaluator):
    """Checks whether narrative obligations from context are resolved.

    Expects ``context["obligations"]`` as a list of dicts with keys
    ``id``, ``description``, and ``resolution_keywords`` (list of strings).
    """

    family = EvalFamily.obligation_fulfillment
    evaluator_id = "obligation-fulfill-v1"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        obligations: list[dict] = context.get("obligations", [])
        issues: list[EvalIssue] = []
        content_lower = content.lower()

        if not obligations:
            return self._build_result(target_id, 1.0, [])

        fulfilled = 0
        for obligation in obligations:
            ob_id = obligation.get("id", "unknown")
            description = obligation.get("description", "")
            keywords = obligation.get("resolution_keywords", [])

            if not keywords:
                fulfilled += 1
                continue

            found = any(kw.lower() in content_lower for kw in keywords)
            if found:
                fulfilled += 1
            else:
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("OBLIG"),
                        family=EvalFamily.obligation_fulfillment,
                        severity=EvalSeverity.high,
                        description=f'Obligation "{ob_id}" unfulfilled: {description}',
                        evidence=f"None of the resolution keywords {keywords} found in text.",
                        location_ref="document:global",
                        repair_hint=f"Address the obligation: {description}. "
                        f"Consider incorporating: {', '.join(keywords[:3])}.",
                    )
                )

        score = fulfilled / len(obligations)
        return self._build_result(target_id, score, issues)


class PlanFollowingEvaluator(Evaluator):
    """Verifies that content follows plan objectives.

    Expects ``context["plan_objectives"]`` as a list of dicts with keys
    ``objective`` (str) and ``indicators`` (list of keyword strings).
    """

    family = EvalFamily.plan_following
    evaluator_id = "plan-following-v1"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        objectives: list[dict] = context.get("plan_objectives", [])
        issues: list[EvalIssue] = []
        content_lower = content.lower()

        if not objectives:
            return self._build_result(target_id, 1.0, [])

        met = 0
        for obj in objectives:
            objective_text = obj.get("objective", "")
            indicators = obj.get("indicators", [])

            if not indicators:
                met += 1
                continue

            matched_indicators = [ind for ind in indicators if ind.lower() in content_lower]
            coverage = len(matched_indicators) / len(indicators)

            if coverage >= 0.5:
                met += 1
            else:
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("PLAN"),
                        family=EvalFamily.plan_following,
                        severity=EvalSeverity.high if coverage < 0.2 else EvalSeverity.medium,
                        description=f'Plan objective not met: "{objective_text}" '
                        f"({coverage:.0%} indicator coverage).",
                        evidence=f"Matched {len(matched_indicators)}/{len(indicators)} indicators. "
                        f"Missing: {[i for i in indicators if i.lower() not in content_lower][:5]}",
                        location_ref="document:global",
                        repair_hint=f'Revise content to address: "{objective_text}". '
                        f"Include references to: {', '.join(indicators[:3])}.",
                    )
                )

        score = met / len(objectives)
        return self._build_result(target_id, score, issues)


class TimelineConsistencyEvaluator(Evaluator):
    """Checks for timeline consistency issues - events in wrong order, impossible timing."""

    family = EvalFamily.narrative_consistency
    evaluator_id = "timeline_consistency"

    _TEMPORAL_MARKERS = [
        (r"\bbefore dawn\b", "before_dawn", 0.1),
        (r"\bat dawn\b", "dawn", 0.15),
        (r"\bthat morning\b", "morning", 0.25),
        (r"\bthat same morning\b", "morning", 0.25),
        (r"\bthe next morning\b", "next_morning", 0.5),
        (r"\bthat same afternoon\b", "afternoon", 0.55),
        (r"\bthat afternoon\b", "afternoon", 0.55),
        (r"\bat dusk\b", "dusk", 0.75),
        (r"\bthat evening\b", "evening", 0.8),
        (r"\bearlier that evening\b", "earlier_evening", 0.7),
        (r"\bthat same evening\b", "evening", 0.8),
        (r"\bthat night\b", "night", 0.9),
        (r"\bthe previous night\b", "prev_night", -0.1),
        (r"\byesterday\b", "yesterday", -0.5),
        (r"\btwo days later\b", "two_days_later", 2.0),
        (r"\bhours later\b", "hours_later", 0.3),
    ]

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        contradiction_count = 0

        prev_markers: list[tuple[str, float, str]] = []
        for para_idx, para in enumerate(paragraphs):
            para_lower = para.lower()
            current_markers: list[tuple[str, float, str]] = []
            for pattern, label, time_order in self._TEMPORAL_MARKERS:
                match = re.search(pattern, para_lower)
                if match:
                    span = para[max(0, match.start() - 20) : match.end() + 20]
                    current_markers.append((label, time_order, span))

            # Check within same paragraph for contradictions
            for i in range(len(current_markers)):
                for j in range(i + 1, len(current_markers)):
                    _, t1, span1 = current_markers[i]
                    _, t2, span2 = current_markers[j]
                    if t1 > t2 + 0.15:
                        contradiction_count += 1
                        issues.append(
                            EvalIssue(
                                issue_id=_generate_id("TMLN"),
                                family=EvalFamily.narrative_consistency,
                                severity=EvalSeverity.high,
                                description=(
                                    f"[{NarrativeFailureCategory.timeline_plot_logic.value}] "
                                    f"Timeline contradiction in paragraph {para_idx + 1}: "
                                    f"temporal markers suggest impossible ordering."
                                ),
                                evidence=f'"{span1}" vs "{span2}"',
                                location_ref=f"paragraph:{para_idx + 1}",
                                repair_hint=(
                                    "Reorder temporal references to"
                                    " maintain chronological consistency."
                                ),
                            )
                        )

            # Check adjacent paragraphs for contradictions
            if prev_markers and current_markers:
                for _, t_prev, span_prev in prev_markers:
                    for _, t_curr, span_curr in current_markers:
                        if t_prev > t_curr + 0.15:
                            contradiction_count += 1
                            issues.append(
                                EvalIssue(
                                    issue_id=_generate_id("TMLN"),
                                    family=EvalFamily.narrative_consistency,
                                    severity=EvalSeverity.medium,
                                    description=(
                                        f"[{NarrativeFailureCategory.timeline_plot_logic.value}] "
                                        f"Timeline contradiction between paragraphs "
                                        f"{para_idx} and {para_idx + 1}."
                                    ),
                                    evidence=f'"{span_prev}" then "{span_curr}"',
                                    location_ref=f"paragraph:{para_idx}-{para_idx + 1}",
                                    repair_hint="Fix temporal flow between adjacent paragraphs.",
                                )
                            )

            prev_markers = current_markers

        score = max(0.0, 1.0 - contradiction_count * 0.2)
        return self._build_result(target_id, score, issues)


class CharacterKnowledgeEvaluator(Evaluator):
    """Checks that characters don't reference information they shouldn't know."""

    family = EvalFamily.character_coherence
    evaluator_id = "character_knowledge"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        character_scenes: dict[str, list[str]] = context.get("character_scenes", {})
        scene_secrets: list[dict] = context.get("scene_secrets", [])
        if not character_scenes or not scene_secrets:
            return self._build_result(target_id, 1.0, [])

        violations = 0
        total_checks = 0
        for char_name, present_scenes in character_scenes.items():
            char_lower = char_name.lower()
            # Find paragraphs mentioning this character
            char_paras = [p for p in content.split("\n\n") if char_lower in p.lower()]
            for secret in scene_secrets:
                secret_scene = secret["scene_id"]
                if secret_scene in present_scenes:
                    continue
                keywords = secret.get("keywords", [])
                for kw in keywords:
                    total_checks += 1
                    kw_lower = kw.lower()
                    for para in char_paras:
                        if kw_lower in para.lower():
                            violations += 1
                            snippet = para[:120]
                            issues.append(
                                EvalIssue(
                                    issue_id=_generate_id("CHRK"),
                                    family=EvalFamily.character_coherence,
                                    severity=EvalSeverity.high,
                                    description=(
                                        f"[{NarrativeFailureCategory.characterization.value}] "
                                        f"Character '{char_name}' references '{kw}' from scene "
                                        f"'{secret_scene}' they were not present in."
                                    ),
                                    evidence=f'"{snippet}..."',
                                    location_ref=f"character:{char_name}",
                                    repair_hint=(
                                        f"Remove or justify how {char_name} learned "
                                        f"about '{kw}'."
                                    ),
                                )
                            )
                            break

        score = max(0.0, 1.0 - violations / max(total_checks, 1))
        return self._build_result(target_id, score, issues)


class ObjectCustodyEvaluator(Evaluator):
    """Checks that objects are consistently tracked - can't use what you don't have."""

    family = EvalFamily.continuity_integrity
    evaluator_id = "object_custody"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        transfers: list[dict] = context.get("object_transfers", [])

        if not transfers:
            return self._build_result(target_id, 1.0, [])

        # Track who holds what
        holders: dict[str, str | None] = {}
        violations = 0
        total_transfers = len(transfers)

        for i, transfer in enumerate(transfers):
            obj = transfer["object"]
            holder = transfer["holder"]
            action = transfer["action"]

            current_holder = holders.get(obj)

            if action == "pickup":
                holders[obj] = holder
            elif action == "drop":
                if current_holder != holder:
                    violations += 1
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("OBJC"),
                            family=EvalFamily.continuity_integrity,
                            severity=EvalSeverity.high,
                            description=(
                                f"[{NarrativeFailureCategory.factual_detail_consistency.value}] "
                                f"'{holder}' drops '{obj}' but doesn't hold it "
                                f"(held by '{current_holder}')."
                            ),
                            evidence=f"Transfer #{i + 1}: {holder} drop {obj}",
                            location_ref=f"transfer:{i + 1}",
                            repair_hint=f"Ensure {holder} picks up '{obj}' before dropping it.",
                        )
                    )
                else:
                    holders[obj] = None
            elif action == "give":
                if current_holder != holder:
                    violations += 1
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("OBJC"),
                            family=EvalFamily.continuity_integrity,
                            severity=EvalSeverity.high,
                            description=(
                                f"[{NarrativeFailureCategory.factual_detail_consistency.value}] "
                                f"'{holder}' gives '{obj}' but doesn't hold it "
                                f"(held by '{current_holder}')."
                            ),
                            evidence=f"Transfer #{i + 1}: {holder} give {obj}",
                            location_ref=f"transfer:{i + 1}",
                            repair_hint=f"Ensure {holder} possesses '{obj}' before giving it.",
                        )
                    )
                else:
                    holders[obj] = None

        score = max(0.0, 1.0 - violations / max(total_transfers, 1))
        return self._build_result(target_id, score, issues)


class WorldRuleEvaluator(Evaluator):
    """Checks for violations of established world rules."""

    family = EvalFamily.continuity_integrity
    evaluator_id = "world_rule"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        world_rules: list[dict] = context.get("world_rules", [])

        if not world_rules:
            return self._build_result(target_id, 1.0, [])

        content_lower = content.lower()
        violation_count = 0
        total_rules = len(world_rules)

        for rule_def in world_rules:
            rule_text = rule_def["rule"]
            forbidden = rule_def.get("forbidden_phrases", [])
            for phrase in forbidden:
                pattern = re.compile(re.escape(phrase.lower()))
                for match in pattern.finditer(content_lower):
                    violation_count += 1
                    start = max(0, match.start() - 30)
                    end = min(len(content), match.end() + 30)
                    span = content[start:end]
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("WRLD"),
                            family=EvalFamily.continuity_integrity,
                            severity=EvalSeverity.high,
                            description=(
                                f"[{NarrativeFailureCategory.world_building.value}] "
                                f"World rule violated: '{rule_text}'. "
                                f"Forbidden phrase '{phrase}' found."
                            ),
                            evidence=f'"...{span}..."',
                            location_ref=f"char:{match.start()}-{match.end()}",
                            repair_hint=(
                                f"Remove or replace '{phrase}'" f" to comply with: {rule_text}."
                            ),
                        )
                    )

        score = max(0.0, 1.0 - violation_count / max(total_rules, 1))
        return self._build_result(target_id, score, issues)


class SetupPayoffEvaluator(Evaluator):
    """Checks for dangling setups and missing payoffs."""

    family = EvalFamily.arc_progression
    evaluator_id = "setup_payoff"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        setups: list[dict] = context.get("setups", [])

        if not setups:
            return self._build_result(target_id, 1.0, [])

        content_lower = content.lower()
        fulfilled = 0

        for setup in setups:
            setup_id = setup["setup_id"]
            description = setup["description"]
            payoff_keywords = setup.get("payoff_keywords", [])
            found = any(kw.lower() in content_lower for kw in payoff_keywords)
            if found:
                fulfilled += 1
            else:
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("STPF"),
                        family=EvalFamily.arc_progression,
                        severity=EvalSeverity.medium,
                        description=(
                            f"[{NarrativeFailureCategory.timeline_plot_logic.value}] "
                            f"Setup '{setup_id}' has no payoff: {description}. "
                            f"Expected keywords: {payoff_keywords[:5]}"
                        ),
                        evidence=f"No payoff keywords found for setup '{setup_id}'.",
                        location_ref="document:global",
                        repair_hint=(
                            f"Add payoff for setup '{description}' using keywords: "
                            f"{', '.join(payoff_keywords[:3])}."
                        ),
                    )
                )

        score = fulfilled / max(len(setups), 1)
        return self._build_result(target_id, score, issues)


class RevealTimingEvaluator(Evaluator):
    """Checks for reveal timing issues - too early, clustered, missing."""

    family = EvalFamily.reveal_timing
    evaluator_id = "reveal_timing"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        reveals: list[dict] = context.get("reveals", [])

        if not reveals:
            return self._build_result(target_id, 1.0, [])

        content_lower = content.lower()
        content_len = max(len(content_lower), 1)

        early_penalty = 0.0
        reveal_positions: list[float] = []

        for reveal in reveals:
            reveal_id = reveal["reveal_id"]
            keywords = reveal.get("keywords", [])
            earliest = reveal.get("earliest_position", 0.0)

            # Find the earliest occurrence of any keyword
            first_pos: float | None = None
            matched_kw = ""
            for kw in keywords:
                idx = content_lower.find(kw.lower())
                if idx != -1:
                    pos = idx / content_len
                    if first_pos is None or pos < first_pos:
                        first_pos = pos
                        matched_kw = kw

            if first_pos is not None:
                reveal_positions.append(first_pos)
                if first_pos < earliest:
                    early_penalty += 0.2
                    snippet_start = max(0, int(first_pos * content_len) - 30)
                    snippet_end = min(len(content), int(first_pos * content_len) + 50)
                    span = content[snippet_start:snippet_end]
                    issues.append(
                        EvalIssue(
                            issue_id=_generate_id("RVTM"),
                            family=EvalFamily.reveal_timing,
                            severity=EvalSeverity.high,
                            description=(
                                f"[{NarrativeFailureCategory.timeline_plot_logic.value}] "
                                f"Reveal '{reveal_id}' appears at position {first_pos:.0%} "
                                f"but should not appear before {earliest:.0%}."
                            ),
                            evidence=f'"...{span}..." (keyword: {matched_kw})',
                            location_ref=f"position:{first_pos:.2f}",
                            repair_hint=(
                                f"Move reveal '{reveal_id}' later in the text, "
                                f"after the {earliest:.0%} mark."
                            ),
                        )
                    )

        # Check clustering: multiple reveals in same 10% window
        cluster_penalty = 0.0
        if len(reveal_positions) >= 2:
            reveal_positions.sort()
            for i in range(len(reveal_positions)):
                window_count = sum(
                    1 for p in reveal_positions if abs(p - reveal_positions[i]) <= 0.10
                )
                if window_count >= 3:
                    cluster_penalty = max(cluster_penalty, 0.15)
                elif window_count >= 2:
                    cluster_penalty = max(cluster_penalty, 0.1)

            if cluster_penalty > 0:
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("RVTM"),
                        family=EvalFamily.reveal_timing,
                        severity=EvalSeverity.medium,
                        description=(
                            f"[{NarrativeFailureCategory.timeline_plot_logic.value}] "
                            f"Reveals are clustered too closely together."
                        ),
                        evidence=f"Reveal positions: {[f'{p:.0%}' for p in reveal_positions]}",
                        location_ref="document:global",
                        repair_hint="Spread reveals more evenly throughout the narrative.",
                    )
                )

        score = max(0.0, 1.0 - early_penalty - cluster_penalty)
        return self._build_result(target_id, score, issues)


class ChapterEndingEvaluator(Evaluator):
    """Evaluates chapter ending effectiveness - hook quality, cliffhanger strength."""

    family = EvalFamily.chapter_effectiveness
    evaluator_id = "chapter_ending"

    _HOOK_PATTERNS = [
        r"\?",
        r"\.{3}",
        r"\u2026",
        r"\bbut\b",
        r"\bhowever\b",
        r"\bsuddenly\b",
        r"\bunless\b",
        r"\bwhat if\b",
        r"!",
    ]

    _WEAK_ENDINGS = [
        r"\band they all\b",
        r"\bthe end\b",
        r"\beverything was fine\b",
        r"\band so\b",
        r"\bhappily ever after\b",
    ]

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []

        ending = content.strip()[-200:] if len(content.strip()) > 200 else content.strip()
        ending_lower = ending.lower()

        hook_count = sum(1 for pat in self._HOOK_PATTERNS if re.search(pat, ending_lower))
        weak_count = sum(1 for pat in self._WEAK_ENDINGS if re.search(pat, ending_lower))

        if weak_count > 0:
            issues.append(
                EvalIssue(
                    issue_id=_generate_id("CHPE"),
                    family=EvalFamily.chapter_effectiveness,
                    severity=EvalSeverity.medium,
                    description=(
                        f"[{NarrativeFailureCategory.narrative_style.value}] "
                        f"Weak chapter ending detected ({weak_count} weak pattern(s))."
                    ),
                    evidence=f'"...{ending[-80:]}"',
                    location_ref="document:ending",
                    repair_hint="Replace weak ending with a hook, question, or unresolved tension.",
                )
            )

        if hook_count == 0:
            issues.append(
                EvalIssue(
                    issue_id=_generate_id("CHPE"),
                    family=EvalFamily.chapter_effectiveness,
                    severity=EvalSeverity.low,
                    description=(
                        f"[{NarrativeFailureCategory.narrative_style.value}] "
                        f"Chapter ending lacks hook indicators."
                    ),
                    evidence=f'"...{ending[-80:]}"',
                    location_ref="document:ending",
                    repair_hint=(
                        "Add a question, cliffhanger, or unresolved tension "
                        "to the chapter ending."
                    ),
                )
            )

        # Score: hooks give up to 0.6, absence of weak patterns gives up to 0.4
        hook_score = min(hook_count / 3.0, 1.0) * 0.6
        weak_score = (1.0 - min(weak_count / 2.0, 1.0)) * 0.4
        score = hook_score + weak_score
        return self._build_result(target_id, score, issues)


class PlanAdherenceEvaluator(Evaluator):
    """Checks that draft content follows the scene/chapter plan."""

    family = EvalFamily.plan_following
    evaluator_id = "plan_adherence"

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        plan_beats: list[dict] = context.get("plan_beats", [])

        if not plan_beats:
            return self._build_result(target_id, 1.0, [])

        content_lower = content.lower()
        beats_met = 0
        total_beats = len(plan_beats)

        for beat in plan_beats:
            beat_desc = beat["beat"]
            keywords = beat.get("keywords", [])
            if not keywords:
                beats_met += 1
                continue
            matched = sum(1 for kw in keywords if kw.lower() in content_lower)
            fraction = matched / len(keywords)
            if fraction >= 0.5:
                beats_met += 1
            else:
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("PLNA"),
                        family=EvalFamily.plan_following,
                        severity=EvalSeverity.medium if fraction > 0 else EvalSeverity.high,
                        description=(
                            f"[{NarrativeFailureCategory.inter_agent_coordination.value}] "
                            f"Plan beat not met: '{beat_desc}' "
                            f"({fraction:.0%} keyword coverage)."
                        ),
                        evidence=(
                            f"Matched {matched}/{len(keywords)} keywords. "
                            "Missing: "
                            f"{[k for k in keywords if k.lower() not in content_lower][:5]}"
                        ),
                        location_ref="document:global",
                        repair_hint=(
                            f"Revise content to address beat: '{beat_desc}'. "
                            f"Include: {', '.join(keywords[:3])}."
                        ),
                    )
                )

        score = beats_met / max(total_beats, 1)
        return self._build_result(target_id, score, issues)


class ClicheSmooothingEvaluator(Evaluator):
    """Detects semantic-space collapse / cliché smoothing in prose."""

    family = EvalFamily.novelty_cliche
    evaluator_id = "cliche_smoothing"

    _CLICHES = [
        "dark and stormy night",
        "heart skipped a beat",
        "blood ran cold",
        "time stood still",
        "breath caught in her throat",
        "silence was deafening",
        "eyes widened in shock",
        "a chill ran down",
        "butterflies in stomach",
        "light at the end of the tunnel",
        "tip of the iceberg",
        "crystal clear",
        "in the blink of an eye",
        "better late than never",
        "last but not least",
        "it was a matter of time",
        "send shivers down",
        "took a deep breath",
        "let out a sigh",
        "heart pounded in",
    ]

    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        issues: list[EvalIssue] = []
        content_lower = content.lower()
        cliche_count = 0

        for cliche in self._CLICHES:
            pattern = re.compile(re.escape(cliche))
            for match in pattern.finditer(content_lower):
                cliche_count += 1
                start = max(0, match.start() - 20)
                end = min(len(content), match.end() + 20)
                span = content[start:end]
                issues.append(
                    EvalIssue(
                        issue_id=_generate_id("CLCH"),
                        family=EvalFamily.novelty_cliche,
                        severity=_severity_for_ratio(cliche_count * 0.1),
                        description=(
                            f"[{NarrativeFailureCategory.semantic_collapse_cliche.value}] "
                            f"Cliché detected: '{cliche}'."
                        ),
                        evidence=f'"...{span}..."',
                        location_ref=f"char:{match.start()}-{match.end()}",
                        repair_hint=f"Replace cliché '{cliche}' with original phrasing.",
                    )
                )

        score = max(0.0, 1.0 - cliche_count * 0.1)
        return self._build_result(target_id, score, issues)


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------


class EvaluatorRegistry:
    """Manages evaluator instances, indexed by ID and family."""

    def __init__(self) -> None:
        self._by_id: dict[str, Evaluator] = {}
        self._by_family: dict[EvalFamily, list[Evaluator]] = {}

    def register(self, evaluator: Evaluator) -> None:
        self._by_id[evaluator.evaluator_id] = evaluator
        self._by_family.setdefault(evaluator.family, []).append(evaluator)

    def get(self, evaluator_id: str) -> Evaluator:
        if evaluator_id not in self._by_id:
            raise KeyError(f"Evaluator '{evaluator_id}' not found in registry.")
        return self._by_id[evaluator_id]

    def get_by_family(self, family: EvalFamily) -> list[Evaluator]:
        return list(self._by_family.get(family, []))

    def list_evaluators(self) -> list[str]:
        return sorted(self._by_id.keys())

    @classmethod
    def create_default_registry(cls) -> EvaluatorRegistry:
        registry = cls()
        registry.register(PovConsistencyEvaluator())
        registry.register(RepetitionEvaluator())
        registry.register(ContradictionDetector())
        registry.register(ContinuityIntegrityEvaluator())
        registry.register(PacingEvaluator())
        registry.register(StyleDriftEvaluator())
        registry.register(ObligationFulfillmentEvaluator())
        registry.register(PlanFollowingEvaluator())
        registry.register(TimelineConsistencyEvaluator())
        registry.register(CharacterKnowledgeEvaluator())
        registry.register(ObjectCustodyEvaluator())
        registry.register(WorldRuleEvaluator())
        registry.register(SetupPayoffEvaluator())
        registry.register(RevealTimingEvaluator())
        registry.register(ChapterEndingEvaluator())
        registry.register(PlanAdherenceEvaluator())
        registry.register(ClicheSmooothingEvaluator())
        return registry


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------


class EvalHarness:
    """Runs evaluation pipelines across registered evaluators."""

    def __init__(self, registry: EvaluatorRegistry) -> None:
        self.registry = registry

    def evaluate_target(
        self,
        target_id: str,
        content: str,
        context: dict,
        families: list[EvalFamily] | None = None,
    ) -> EvalReport:
        evaluators: list[Evaluator] = []
        if families is not None:
            for fam in families:
                evaluators.extend(self.registry.get_by_family(fam))
        else:
            for eid in self.registry.list_evaluators():
                evaluators.append(self.registry.get(eid))

        results: list[EvalResult] = []
        for ev in evaluators:
            result = ev.evaluate(target_id, content, context)
            results.append(result)

        return self._aggregate_report(target_id, results)

    def run_benchmark(
        self,
        scenarios: list[BenchmarkScenario],
        provider_id: str = "mock",
    ) -> BenchmarkRun:
        reports: list[EvalReport] = []
        passed = 0
        failed = 0

        for scenario in scenarios:
            fixture_content, fixture_context = BenchmarkFixtures.load_fixture(scenario)
            families_to_test = [
                EvalFamily(f)
                for f in scenario.expected_families
                if f in {e.value for e in EvalFamily}
            ]
            report = self.evaluate_target(
                target_id=scenario.scenario_id,
                content=fixture_content,
                context=fixture_context,
                families=families_to_test if families_to_test else None,
            )
            reports.append(report)
            if report.overall_passed:
                passed += 1
            else:
                failed += 1

        aggregate_score = sum(r.overall_score for r in reports) / len(reports) if reports else 1.0

        return BenchmarkRun(
            metadata=_make_metadata(
                artifact_type="benchmark_run",
                summary=f"Benchmark run with {len(scenarios)} scenarios",
                prefix="BENCH",
            ),
            scenario_ids=[s.scenario_id for s in scenarios],
            provider_id=provider_id,
            results=reports,
            aggregate_score=round(aggregate_score, 4),
            passed_count=passed,
            failed_count=failed,
        )

    @staticmethod
    def _aggregate_report(target_id: str, results: list[EvalResult]) -> EvalReport:
        overall_score = sum(r.score for r in results) / len(results) if results else 1.0
        overall_passed = all(r.passed for r in results) if results else True

        severity_counts: dict[str, int] = {s.value: 0 for s in EvalSeverity}
        all_issues: list[EvalIssue] = []
        for r in results:
            for issue in r.issues:
                severity_counts[issue.severity.value] = (
                    severity_counts.get(issue.severity.value, 0) + 1
                )
                all_issues.append(issue)

        recommendations: list[str] = []
        seen_hints: set[str] = set()
        critical_and_high = [
            i for i in all_issues if i.severity in (EvalSeverity.critical, EvalSeverity.high)
        ]
        for issue in critical_and_high:
            if issue.repair_hint not in seen_hints:
                recommendations.append(f"[{issue.family.value}] {issue.repair_hint}")
                seen_hints.add(issue.repair_hint)

        return EvalReport(
            metadata=_make_metadata(
                artifact_type="eval_report",
                summary=f"Evaluation report for {target_id}",
                prefix="ERPT",
            ),
            run_id=_generate_id("RUN"),
            target_id=target_id,
            evaluator_results=results,
            overall_score=round(max(0.0, min(1.0, overall_score)), 4),
            overall_passed=overall_passed,
            issue_count_by_severity=severity_counts,
            repair_recommendations=recommendations,
        )


# ---------------------------------------------------------------------------
# Benchmark Fixtures
# ---------------------------------------------------------------------------


class BenchmarkFixtures:
    """Provides predefined benchmark scenarios and their fixture content."""

    @classmethod
    def contradiction_stress(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Contradiction Stress",
            description="Text containing deliberate factual contradictions.",
            stress_type="contradiction",
            fixture_path="inline:contradiction_stress",
            expected_issues=["negation_of_established_fact"],
            expected_families=["contradiction_detection"],
        )

    @classmethod
    def pov_violation_stress(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="POV Violation Stress",
            description="Text with point-of-view shifts between first and third person.",
            stress_type="pov_violation",
            fixture_path="inline:pov_violation_stress",
            expected_issues=["pov_pronoun_shift"],
            expected_families=["pov_consistency"],
        )

    @classmethod
    def repetition_stress(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Repetition Stress",
            description="Text with excessive phrase repetition.",
            stress_type="repetition",
            fixture_path="inline:repetition_stress",
            expected_issues=["ngram_repetition"],
            expected_families=["repetition"],
        )

    @classmethod
    def pacing_stress(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Pacing Stress",
            description="Text with poor pacing: consecutive long paragraphs and no dialogue.",
            stress_type="pacing",
            fixture_path="inline:pacing_stress",
            expected_issues=["consecutive_long_paragraphs", "low_dialogue_ratio"],
            expected_families=["pacing"],
        )

    @classmethod
    def timeline_drift_stress(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Timeline Drift Stress",
            description="Text with timeline ordering inconsistencies.",
            stress_type="timeline_drift",
            fixture_path="inline:timeline_drift_stress",
            expected_issues=["timeline_order_violation"],
            expected_families=["continuity_integrity"],
        )

    @classmethod
    def timeline_contradiction_scenario(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Timeline Contradiction",
            description="Text with temporal markers that contradict each other.",
            stress_type="timeline_contradiction",
            fixture_path="inline:timeline_contradiction",
            expected_issues=["timeline_contradiction"],
            expected_families=["narrative_consistency"],
        )

    @classmethod
    def dropped_setup_payoff_scenario(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Dropped Setup Payoff",
            description="Content that sets up things but never pays them off.",
            stress_type="dropped_setup_payoff",
            fixture_path="inline:dropped_setup_payoff",
            expected_issues=["missing_payoff"],
            expected_families=["arc_progression"],
        )

    @classmethod
    def location_impossibility_scenario(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Location Impossibility",
            description="Content with world rule violations.",
            stress_type="location_impossibility",
            fixture_path="inline:location_impossibility",
            expected_issues=["world_rule_violation"],
            expected_families=["continuity_integrity"],
        )

    @classmethod
    def style_flattening_scenario(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Style Flattening",
            description="Content full of clichés exhibiting semantic collapse.",
            stress_type="style_flattening",
            fixture_path="inline:style_flattening",
            expected_issues=["cliche_density"],
            expected_families=["novelty_cliche"],
        )

    @classmethod
    def reveal_timing_failure_scenario(cls) -> BenchmarkScenario:
        return BenchmarkScenario(
            scenario_id=_generate_id("BSCN"),
            name="Reveal Timing Failure",
            description="Content where reveals happen too early.",
            stress_type="reveal_timing_failure",
            fixture_path="inline:reveal_timing_failure",
            expected_issues=["premature_reveal"],
            expected_families=["reveal_timing"],
        )

    @classmethod
    def all_scenarios(cls) -> list[BenchmarkScenario]:
        return [
            cls.contradiction_stress(),
            cls.pov_violation_stress(),
            cls.repetition_stress(),
            cls.pacing_stress(),
            cls.timeline_drift_stress(),
            cls.timeline_contradiction_scenario(),
            cls.dropped_setup_payoff_scenario(),
            cls.location_impossibility_scenario(),
            cls.style_flattening_scenario(),
            cls.reveal_timing_failure_scenario(),
        ]

    @classmethod
    def load_fixture(cls, scenario: BenchmarkScenario) -> tuple[str, dict]:
        """Return (content, context) for a given benchmark scenario."""
        loaders = {
            "inline:contradiction_stress": cls._fixture_contradiction,
            "inline:pov_violation_stress": cls._fixture_pov_violation,
            "inline:repetition_stress": cls._fixture_repetition,
            "inline:pacing_stress": cls._fixture_pacing,
            "inline:timeline_drift_stress": cls._fixture_timeline_drift,
            "inline:timeline_contradiction": cls._fixture_timeline_contradiction,
            "inline:dropped_setup_payoff": cls._fixture_dropped_setup_payoff,
            "inline:location_impossibility": cls._fixture_location_impossibility,
            "inline:style_flattening": cls._fixture_style_flattening,
            "inline:reveal_timing_failure": cls._fixture_reveal_timing_failure,
        }
        loader = loaders.get(scenario.fixture_path)
        if loader is None:
            return ("No fixture content available.", {})
        return loader()

    @staticmethod
    def _fixture_contradiction() -> tuple[str, dict]:
        content = (
            "Alice had brilliant red hair that cascaded over her shoulders. "
            "She walked into the room with confidence, her green eyes scanning "
            "the crowd. Bob was tall, standing well over six feet.\n\n"
            "Later that evening, Alice was not red-haired at all; her dark "
            "brown locks framed her face. Bob, who was short and stocky, "
            "struggled to see over the crowd."
        )
        context = {
            "facts": [
                {"entity": "Alice", "attribute": "hair_color", "value": "red"},
                {"entity": "Bob", "attribute": "height", "value": "tall"},
            ]
        }
        return content, context

    @staticmethod
    def _fixture_pov_violation() -> tuple[str, dict]:
        content = (
            "I walked down the long corridor, my footsteps echoing against "
            "the stone walls. My heart was pounding as I approached the door. "
            "I reached for the handle and pulled it open.\n\n"
            "She stepped into the room and looked around. Her eyes adjusted "
            "to the dim light. She could smell the musty air. He was standing "
            "in the corner, watching her intently.\n\n"
            "I knew I had to confront him. My hands were trembling but I "
            "steeled myself. He looked at me with those cold eyes and she "
            "felt a chill run down her spine. I spoke first."
        )
        return content, {}

    @staticmethod
    def _fixture_repetition() -> tuple[str, dict]:
        content = (
            "The dark and stormy night was upon them. They walked through "
            "the dark and stormy night with determination. Even as the dark "
            "and stormy night closed in, they pressed forward through the "
            "dark and stormy night.\n\n"
            "She looked at the ancient map carefully. The ancient map showed "
            "a path through the mountains. According to the ancient map they "
            "needed to head north. The ancient map was their only guide.\n\n"
            "He felt a sense of dread wash over him. A sense of dread filled "
            "the room. Everyone shared that sense of dread as they continued. "
            "The sense of dread would not leave them alone."
        )
        return content, {}

    @staticmethod
    def _fixture_pacing() -> tuple[str, dict]:
        long_para = (
            "The castle stood on the hill overlooking the vast expanse of the valley below "
            "where rivers wound through meadows and forests stretched to the horizon in every "
            "direction and the clouds hung low casting shadows over the entire landscape that "
            "shifted and changed with every passing moment as the wind carried the scent of "
            "wildflowers and rain across the fields where farmers worked tirelessly tending "
            "their crops and livestock while children played along the riverbanks and old men "
            "sat on porches watching the world go by remembering days long past when they too "
            "had been young and full of energy and the world had seemed like an endless "
            "adventure waiting to be explored with every step leading to some new discovery "
            "or revelation that would change everything they thought they knew about life "
            "and the nature of existence itself which was a question that philosophers had "
            "pondered for millennia without ever arriving at a satisfactory answer that "
            "could explain the fundamental mystery of why anything existed at all rather "
            "than nothing which was perhaps the deepest question any conscious being could "
            "ask and one that might never be fully answered no matter how long civilization "
            "persisted and how many great minds turned their attention to solving it once "
            "and for all which seemed unlikely given the inherent limitations of human "
            "understanding and the vastness of the cosmos that stretched beyond comprehension "
            "in every direction simultaneously making even the most ambitious attempts at "
            "understanding seem hopelessly inadequate in the face of such overwhelming "
            "immensity and complexity that defied all attempts at categorization or "
            "simplification no matter how clever or sophisticated the approach might be. "
        )
        content = f"{long_para}\n\n{long_para}\n\n{long_para}\n\n{long_para}"
        return content, {}

    @staticmethod
    def _fixture_timeline_drift() -> tuple[str, dict]:
        content = (
            "The kingdom celebrated the coronation of the new queen with great festivities. "
            "Flags flew from every tower and music filled the streets.\n\n"
            "Years earlier, the old king had died peacefully in his sleep. The entire "
            "kingdom mourned his passing for forty days.\n\n"
            "Before the king's death, a great war had ravaged the land. Villages were "
            "burned and thousands perished in the fighting.\n\n"
            "After the war ended, there was a brief period of peace during which the "
            "kingdom slowly rebuilt. Trade routes were reopened."
        )
        context = {
            "entities": ["queen", "king"],
            "timeline": [
                {"event": "great war", "order": 1},
                {"event": "war ended", "order": 2},
                {"event": "king had died", "order": 3},
                {"event": "coronation", "order": 4},
            ],
        }
        return content, context

    @staticmethod
    def _fixture_timeline_contradiction() -> tuple[str, dict]:
        content = (
            "That evening the travelers gathered around the fire and shared stories "
            "of the road. The flames crackled as the stars appeared overhead.\n\n"
            "That morning they had set out from the inn at first light. "
            "The innkeeper had warned them about bandits on the northern road.\n\n"
            "That night she finally fell asleep under the oak tree. "
            "That morning she was already riding hard toward the coast.\n\n"
            "At dusk the village elders greeted her. That same morning "
            "she had not yet departed from the capital."
        )
        return content, {}

    @staticmethod
    def _fixture_dropped_setup_payoff() -> tuple[str, dict]:
        content = (
            "The old wizard handed her a mysterious sealed letter. 'Do not open this "
            "until you reach the Crystal Tower,' he warned. She tucked it safely "
            "into her satchel and set off.\n\n"
            "Along the way she discovered a strange glowing stone embedded in the "
            "hillside. It pulsed with an eerie green light that matched nothing "
            "she had seen before.\n\n"
            "She arrived at the Crystal Tower after three days of travel. The tower "
            "was magnificent, its spires reaching into the clouds. She entered and "
            "spoke with the guardian, who directed her to the upper chamber.\n\n"
            "In the upper chamber she found the ancient tome she had been seeking. "
            "She copied the passage she needed and left the tower before nightfall."
        )
        context = {
            "setups": [
                {
                    "setup_id": "sealed_letter",
                    "description": "The sealed letter from the wizard",
                    "payoff_keywords": ["opened the letter", "read the letter", "unsealed"],
                },
                {
                    "setup_id": "glowing_stone",
                    "description": "The mysterious glowing stone",
                    "payoff_keywords": [
                        "glowing stone revealed",
                        "stone's power",
                        "stone activated",
                    ],
                },
            ]
        }
        return content, context

    @staticmethod
    def _fixture_location_impossibility() -> tuple[str, dict]:
        content = (
            "In this world, magic had been forbidden since the Great Purge three "
            "centuries ago. Anyone caught practising the old arts was exiled to "
            "the Wastes beyond the mountains.\n\n"
            "Elena raised her hand and cast a fireball at the approaching soldiers. "
            "The flames engulfed the front rank, sending them scattering. She then "
            "summoned a shield of pure energy to protect her companions.\n\n"
            "Meanwhile, across the city, Thomas used a teleportation spell to "
            "escape the guards. He materialized in the market square, startling "
            "the merchants and their customers."
        )
        context = {
            "world_rules": [
                {
                    "rule": "Magic is forbidden and impossible after the Great Purge",
                    "forbidden_phrases": [
                        "cast a fireball",
                        "summoned a shield",
                        "teleportation spell",
                    ],
                }
            ]
        }
        return content, context

    @staticmethod
    def _fixture_style_flattening() -> tuple[str, dict]:
        content = (
            "It was a dark and stormy night when she arrived at the old mansion. "
            "Her heart skipped a beat as she saw the shadow in the window. "
            "Her blood ran cold and time stood still.\n\n"
            "She took a deep breath and stepped inside. Her breath caught in her "
            "throat as the silence was deafening. Her eyes widened in shock at "
            "the scene before her. A chill ran down her spine.\n\n"
            "It was crystal clear that something terrible had happened here. "
            "In the blink of an eye she understood everything. She let out a sigh "
            "and took a deep breath before proceeding further into the darkness."
        )
        return content, {}

    @staticmethod
    def _fixture_reveal_timing_failure() -> tuple[str, dict]:
        content = (
            "The detective examined the crime scene carefully. The murderer was "
            "obviously Colonel Ashford, whose monogrammed handkerchief lay beside "
            "the victim. The colonel's betrayal was complete and undeniable.\n\n"
            "Inspector Graves arrived and began his investigation. He interviewed "
            "the household staff one by one, searching for clues and motives.\n\n"
            "Over the following days, the inspector uncovered a web of lies and "
            "deceit among the manor's residents. Each person had something to hide.\n\n"
            "Finally, after weeks of investigation, Inspector Graves gathered "
            "everyone in the drawing room to announce his findings."
        )
        context = {
            "reveals": [
                {
                    "reveal_id": "killer_identity",
                    "keywords": ["colonel ashford", "murderer"],
                    "earliest_position": 0.7,
                },
                {
                    "reveal_id": "betrayal_motive",
                    "keywords": ["betrayal"],
                    "earliest_position": 0.5,
                },
            ]
        }
        return content, context
