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
from datetime import date, datetime, timezone
from typing import Optional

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


def _generate_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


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
    def evaluate(self, target_id: str, content: str, context: dict) -> EvalResult:
        ...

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
    _THIRD_PERSON = re.compile(r"\b(he|she|they|him|her|them|his|hers|their|theirs)\b", re.IGNORECASE)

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
                            repair_hint="Rewrite this paragraph using a single consistent point of view.",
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

        patterns.append((
            re.compile(rf"{entity_re}\S*\s+.*{negation_words}\s+.*{value_re}"),
            f"Possible negation of {entity}'s {attribute} being \"{value}\".",
        ))

        patterns.append((
            re.compile(rf"{entity_re}\S*\s+.*{value_re}.*{negation_words}"),
            f"Possible negation of {entity}'s {attribute} being \"{value}\".",
        ))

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
                    repair_hint=f'Ensure that "{entity}" is mentioned or referenced in this section.',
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
                            evidence=f"Paragraph lengths: {para_lengths[max(0, idx - consecutive_long + 1):idx + 1]}",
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
            variance = sum((l - mean_len) ** 2 for l in para_lengths) / len(para_lengths)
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
                        evidence=f"Mean paragraph length={mean_len:.0f} words, std_dev={std_dev:.1f}",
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
                    evidence=f"Dialogue segments={dialogue_lines}, Total sentences~{total_sentences}",
                    location_ref="document:global",
                    repair_hint="Add dialogue to break up exposition and improve pacing.",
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
                    evidence=f"Dialogue segments={dialogue_lines}, Total sentences~{total_sentences}",
                    location_ref="document:global",
                    repair_hint="Add narrative prose and description between dialogue segments.",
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
                        evidence=f"Overall mean={overall_mean:.1f}, Window means={[round(m, 1) for m in window_means]}",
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
                            repair_hint="Smooth out vocabulary level to maintain a consistent voice.",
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
        families: Optional[list[EvalFamily]] = None,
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

        aggregate_score = (
            sum(r.overall_score for r in reports) / len(reports) if reports else 1.0
        )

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
        overall_score = (
            sum(r.score for r in results) / len(results) if results else 1.0
        )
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
    def all_scenarios(cls) -> list[BenchmarkScenario]:
        return [
            cls.contradiction_stress(),
            cls.pov_violation_stress(),
            cls.repetition_stress(),
            cls.pacing_stress(),
            cls.timeline_drift_stress(),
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
