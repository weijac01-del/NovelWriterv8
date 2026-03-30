"""Concrete evaluator implementations for the evaluation subsystem.

Each evaluator uses rule-based heuristics (no AI calls) to assess
narrative artifacts against quality criteria.
"""

from __future__ import annotations

import json
import logging
import re
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from novelwriter.evaluation.models import (
    EvaluationFinding,
    EvaluationResult,
    Severity,
)
from novelwriter.evaluation.registry import EvaluatorBase


def _make_id() -> str:
    return uuid.uuid4().hex[:12]


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


# ------------------------------------------------------------------
# ContinuityEvaluator
# ------------------------------------------------------------------


class ContinuityEvaluator(EvaluatorBase):
    """Checks text against a continuity ledger for entity consistency.

    Expects artifacts:
      - ``text``: narrative text to check
      - ``ledger_entries``: list of dicts with keys ``name`` and ``state``
    """

    @property
    def evaluator_id(self) -> str:
        return "continuity_evaluator"

    @property
    def category(self) -> str:
        return "continuity"

    @property
    def required_inputs(self) -> list[str]:
        return ["text", "ledger_entries"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")
        entries: list[dict[str, Any]] = artifacts.get("ledger_entries", [])

        findings: list[EvaluationFinding] = []
        for entry in entries:
            name = entry.get("name", "")
            expected_state = entry.get("state", "")
            if not name or not expected_state:
                continue
            # Check if entity is mentioned in text
            pattern = re.compile(re.escape(name), re.IGNORECASE)
            if pattern.search(text):
                contradicted = entry.get("contradicted_state", "")
                if contradicted and contradicted.lower() in text.lower():
                    findings.append(
                        EvaluationFinding(
                            finding_id=_make_id(),
                            evaluator_id=self.evaluator_id,
                            category=self.category,
                            title=f"Continuity break: {name}",
                            description=(
                                f"Entity '{name}' expected state "
                                f"'{expected_state}' but text contains "
                                f"contradicted state '{contradicted}'."
                            ),
                            severity=Severity.high,
                            evidence=[
                                f"Expected: {expected_state}",
                                f"Found contradicted: {contradicted}",
                            ],
                            location=name,
                            recommendation=(
                                f"Update text to reflect '{name}' " f"state as '{expected_state}'."
                            ),
                        )
                    )

        total = max(len(entries), 1)
        issue_count = len(findings)
        score = max(0.0, 1.0 - (issue_count / total))
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=round(score, 3),
            passed=issue_count == 0,
            findings=findings,
            evidence_summary=(
                f"Checked {len(entries)} ledger entries; " f"found {issue_count} continuity breaks."
            ),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# ContradictionDetector
# ------------------------------------------------------------------


class ContradictionDetector(EvaluatorBase):
    """Detects internal contradictions and contradictions with facts.

    Expects artifacts:
      - ``text``: narrative text to check
      - ``facts``: list of dicts with ``entity`` and ``attribute``
        and ``value`` keys describing established facts
    """

    @property
    def evaluator_id(self) -> str:
        return "contradiction_detector"

    @property
    def category(self) -> str:
        return "contradiction"

    @property
    def required_inputs(self) -> list[str]:
        return ["text", "facts"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")
        facts: list[dict[str, Any]] = artifacts.get("facts", [])
        text_lower = text.lower()

        findings: list[EvaluationFinding] = []
        for fact in facts:
            entity = fact.get("entity", "")
            value = fact.get("value", "")
            negated = fact.get("negated_value", "")
            if not entity:
                continue
            if entity.lower() not in text_lower:
                continue
            if negated and negated.lower() in text_lower:
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title=(f"Contradiction: {entity}"),
                        description=(
                            f"Fact states '{entity}' has "
                            f"'{value}', but text contains "
                            f"contradictory '{negated}'."
                        ),
                        severity=Severity.high,
                        evidence=[
                            f"Established: {value}",
                            f"Contradictory: {negated}",
                        ],
                        location=entity,
                        recommendation=(f"Resolve contradiction for " f"'{entity}'."),
                    )
                )

        total = max(len(facts), 1)
        issue_count = len(findings)
        score = max(0.0, 1.0 - (issue_count / total))
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=round(score, 3),
            passed=issue_count == 0,
            findings=findings,
            evidence_summary=(
                f"Checked {len(facts)} facts; " f"found {issue_count} contradictions."
            ),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# StyleFitEvaluator
# ------------------------------------------------------------------


class StyleFitEvaluator(EvaluatorBase):
    """Evaluates whether text matches declared style parameters.

    Expects artifacts:
      - ``text``: narrative text
    Context may include:
      - ``target_tone``: expected tone keyword
      - ``max_avg_sentence_length``: upper bound on average words/sentence
      - ``min_avg_sentence_length``: lower bound on average words/sentence
    """

    @property
    def evaluator_id(self) -> str:
        return "style_fit_evaluator"

    @property
    def category(self) -> str:
        return "style_fit"

    @property
    def required_inputs(self) -> list[str]:
        return ["text"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")
        ctx = context or {}

        sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
        findings: list[EvaluationFinding] = []
        deductions = 0.0

        if sentences:
            avg_len = sum(len(s.split()) for s in sentences) / len(sentences)

            max_avg = ctx.get("max_avg_sentence_length", 30)
            min_avg = ctx.get("min_avg_sentence_length", 5)
            if avg_len > max_avg:
                deductions += 0.2
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Sentences too long",
                        description=(
                            f"Average sentence length {avg_len:.1f} "
                            f"words exceeds target max of {max_avg}."
                        ),
                        severity=Severity.medium,
                        evidence=[
                            f"Avg sentence length: {avg_len:.1f}",
                        ],
                        recommendation="Shorten sentences.",
                    )
                )
            elif avg_len < min_avg:
                deductions += 0.15
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Sentences too short",
                        description=(
                            f"Average sentence length {avg_len:.1f} "
                            f"words below target min of {min_avg}."
                        ),
                        severity=Severity.low,
                        evidence=[
                            f"Avg sentence length: {avg_len:.1f}",
                        ],
                        recommendation="Vary sentence structure.",
                    )
                )

        target_tone = ctx.get("target_tone")
        if target_tone and target_tone.lower() not in text.lower():
            deductions += 0.1
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Tone keyword missing",
                    description=(f"Target tone '{target_tone}' not " f"reflected in text."),
                    severity=Severity.info,
                    evidence=[f"Target tone: {target_tone}"],
                    recommendation=(f"Adjust prose tone toward " f"'{target_tone}'."),
                )
            )

        score = round(max(0.0, 1.0 - deductions), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.7,
            findings=findings,
            evidence_summary=(f"Style check: {len(findings)} issues, " f"score {score}."),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# PacingEvaluator
# ------------------------------------------------------------------


class PacingEvaluator(EvaluatorBase):
    """Analyses pacing via paragraph variance, dialogue ratio, and
    scene transition density.

    Expects artifacts:
      - ``text``: narrative text
    """

    @property
    def evaluator_id(self) -> str:
        return "pacing_evaluator"

    @property
    def category(self) -> str:
        return "pacing"

    @property
    def required_inputs(self) -> list[str]:
        return ["text"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        findings: list[EvaluationFinding] = []
        deductions = 0.0

        if len(paragraphs) >= 2:
            lengths = [len(p.split()) for p in paragraphs]
            mean_len = sum(lengths) / len(lengths)
            variance = sum((pl - mean_len) ** 2 for pl in lengths) / len(lengths)

            if mean_len > 0 and variance / (mean_len**2) > 2.0:
                deductions += 0.2
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="High paragraph-length variance",
                        description=(
                            "Paragraph lengths vary excessively, " "suggesting uneven pacing."
                        ),
                        severity=Severity.medium,
                        evidence=[
                            f"Mean paragraph length: " f"{mean_len:.0f} words",
                            f"Variance: {variance:.0f}",
                        ],
                        recommendation=("Balance paragraph lengths for " "smoother pacing."),
                    )
                )

        # Dialogue ratio: lines containing quotes
        lines = text.split("\n")
        dialogue_lines = sum(1 for ln in lines if '"' in ln or "\u201c" in ln)
        total_lines = max(len(lines), 1)
        dialogue_ratio = dialogue_lines / total_lines
        if dialogue_ratio > 0.7:
            deductions += 0.15
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Excessive dialogue",
                    description=(f"Dialogue ratio {dialogue_ratio:.0%} " f"is very high."),
                    severity=Severity.low,
                    evidence=[
                        f"Dialogue ratio: {dialogue_ratio:.0%}",
                    ],
                    recommendation=("Add more narrative/description " "between dialogue."),
                )
            )
        elif dialogue_ratio == 0.0 and len(text.split()) > 100:
            deductions += 0.1
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="No dialogue detected",
                    description=("Extended passage with no dialogue " "may feel monotonous."),
                    severity=Severity.info,
                    evidence=["Dialogue ratio: 0%"],
                    recommendation="Consider adding dialogue.",
                )
            )

        # Scene transition density (heuristic: "---" or "***")
        transition_count = len(re.findall(r"^[\s]*(?:---|\*\*\*)[\s]*$", text, re.MULTILINE))
        word_count = len(text.split())
        if word_count > 500 and transition_count == 0:
            deductions += 0.05
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="No scene transitions",
                    description=("Long text with no scene breaks."),
                    severity=Severity.info,
                    evidence=[
                        f"Words: {word_count}, transitions: 0",
                    ],
                    recommendation=("Consider adding scene breaks."),
                )
            )

        score = round(max(0.0, 1.0 - deductions), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(f"Pacing check: {len(findings)} issues, " f"score {score}."),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# CompletenessEvaluator
# ------------------------------------------------------------------


class CompletenessEvaluator(EvaluatorBase):
    """Checks that an artifact has all required fields populated.

    Expects artifacts:
      - ``artifact``: dict representing the artifact
      - ``required_fields``: list of field name strings
    """

    @property
    def evaluator_id(self) -> str:
        return "completeness_evaluator"

    @property
    def category(self) -> str:
        return "completeness"

    @property
    def required_inputs(self) -> list[str]:
        return ["artifact", "required_fields"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        artifact: dict[str, Any] = artifacts.get("artifact", {})
        required: list[str] = artifacts.get("required_fields", [])

        findings: list[EvaluationFinding] = []
        for field in required:
            value = artifact.get(field)
            if value is None or value == "" or value == []:
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title=f"Missing field: {field}",
                        description=(f"Required field '{field}' is empty " f"or missing."),
                        severity=Severity.high,
                        evidence=[f"Field '{field}' not populated"],
                        location=field,
                        recommendation=f"Populate '{field}'.",
                    )
                )

        total = max(len(required), 1)
        missing = len(findings)
        score = round(max(0.0, 1.0 - (missing / total)), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=missing == 0,
            findings=findings,
            evidence_summary=(f"Checked {len(required)} required fields; " f"{missing} missing."),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# RevisionDeltaEvaluator
# ------------------------------------------------------------------


class RevisionDeltaEvaluator(EvaluatorBase):
    """Compares original and revised text to assess revision quality.

    Expects artifacts:
      - ``original``: original text
      - ``revised``: revised text
      - ``issues_to_fix``: list of issue description strings
    """

    @property
    def evaluator_id(self) -> str:
        return "revision_delta_evaluator"

    @property
    def category(self) -> str:
        return "revision_delta"

    @property
    def required_inputs(self) -> list[str]:
        return ["original", "revised", "issues_to_fix"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        original: str = artifacts.get("original", "")
        revised: str = artifacts.get("revised", "")
        issues: list[str] = artifacts.get("issues_to_fix", [])

        findings: list[EvaluationFinding] = []

        # Check that text actually changed
        if original == revised:
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="No changes detected",
                    description="Revised text is identical to original.",
                    severity=Severity.critical,
                    evidence=["original == revised"],
                    recommendation="Apply actual revisions.",
                )
            )

        # Check for significant length regression
        orig_len = len(original.split())
        rev_len = len(revised.split())
        if orig_len > 0:
            ratio = rev_len / orig_len
            if ratio < 0.5:
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Significant content loss",
                        description=(f"Revised text is {ratio:.0%} the " f"length of original."),
                        severity=Severity.high,
                        evidence=[
                            f"Original: {orig_len} words",
                            f"Revised: {rev_len} words",
                        ],
                        recommendation=("Ensure revisions don't remove " "too much content."),
                    )
                )

        # Check each issue is plausibly addressed (keyword heuristic –
        # intentionally low-confidence; serves as a triage signal, not
        # a definitive judgement).
        revised_lower = revised.lower()
        unaddressed = 0
        for issue in issues:
            keywords = [w.lower() for w in issue.split() if len(w) > 3]
            if keywords and not any(kw in revised_lower for kw in keywords):
                unaddressed += 1
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Issue may be unaddressed",
                        description=(
                            f"Issue '{issue}' may not have been " f"addressed in revision."
                        ),
                        severity=Severity.medium,
                        evidence=[f"Issue: {issue}"],
                        recommendation=(f"Verify that '{issue}' is resolved."),
                        confidence=0.5,
                    )
                )

        # Check if issue keywords still appear in revised text
        # (issue was not actually resolved, just text changed around it)
        still_present = 0
        for issue in issues:
            keywords = [
                re.sub(r"[^\w]", "", w).lower()
                for w in issue.split()
                if len(re.sub(r"[^\w]", "", w)) > 3
            ]
            if keywords and all(kw in revised_lower for kw in keywords):
                still_present += 1
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Issue keywords still present",
                        description=(
                            f"Issue '{issue}' keywords still appear in "
                            f"revised text — problem may not be resolved."
                        ),
                        severity=Severity.medium,
                        evidence=[f"Issue: {issue}"],
                        recommendation=(
                            f"Verify that the root cause of '{issue}' "
                            f"was addressed, not just surrounding text."
                        ),
                        confidence=0.6,
                    )
                )

        # Regression check: look for new potential problems introduced
        # Heuristic: detect placeholder/TODO markers or significant
        # repetition that wasn't in the original.
        regression_patterns = [
            re.compile(r"\[TODO\]", re.IGNORECASE),
            re.compile(r"\[INSERT", re.IGNORECASE),
            re.compile(r"\[TBD\]", re.IGNORECASE),
            re.compile(r"\[PLACEHOLDER", re.IGNORECASE),
        ]
        for pat in regression_patterns:
            orig_hits = len(pat.findall(original))
            rev_hits = len(pat.findall(revised))
            if rev_hits > orig_hits:
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Regression: new placeholder introduced",
                        description=(
                            f"Revision introduced new placeholder "
                            f"marker(s) matching '{pat.pattern}'."
                        ),
                        severity=Severity.high,
                        evidence=[
                            f"Original occurrences: {orig_hits}",
                            f"Revised occurrences: {rev_hits}",
                        ],
                        recommendation=(
                            "Remove placeholder markers introduced " "during revision."
                        ),
                        confidence=0.9,
                    )
                )

        # Regression: check for significant new repetition
        rev_sentences = [s.strip().lower() for s in re.split(r"[.!?]+", revised) if s.strip()]
        orig_sentences_set = {s.strip().lower() for s in re.split(r"[.!?]+", original) if s.strip()}
        rev_seen: dict[str, int] = {}
        for s in rev_sentences:
            if len(s.split()) >= 3 and s not in orig_sentences_set:
                rev_seen[s] = rev_seen.get(s, 0) + 1
        new_repetitions = {k: v for k, v in rev_seen.items() if v >= 3}
        if new_repetitions:
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Regression: new repetition introduced",
                    description=(
                        f"Revision introduced {len(new_repetitions)} " f"new repeated sentence(s)."
                    ),
                    severity=Severity.medium,
                    evidence=[f"'{k}' (×{v})" for k, v in list(new_repetitions.items())[:3]],
                    recommendation=(
                        "Remove or vary repeated sentences " "introduced during revision."
                    ),
                    confidence=0.7,
                )
            )

        total_checks = max(len(issues) + 2, 1)
        issue_count = len(findings)
        score = round(max(0.0, 1.0 - (issue_count / total_checks)), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(
                f"Revision delta: {issue_count} issues in " f"{total_checks} checks."
            ),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# PlanSpecificityEvaluator
# ------------------------------------------------------------------


class PlanSpecificityEvaluator(EvaluatorBase):
    """Flags generic or placeholder chapter/scene plans.

    Expects artifacts:
      - ``plan_text``: the chapter or scene plan text
      - ``chapter_count``: number of planned chapters (int)
    Context may include:
      - ``character_names``: list of character name strings
    """

    _VAGUE_PHRASES: list[str] = [
        "introduces conflict",
        "resolves tension",
        "builds suspense",
        "raises the stakes",
        "deepens the mystery",
        "moves the plot forward",
        "character development occurs",
        "tension escalates",
        "things come to a head",
        "everything changes",
        "conflict arises",
        "stakes are raised",
        "something unexpected happens",
        "a revelation occurs",
        "emotions run high",
    ]

    @property
    def evaluator_id(self) -> str:
        return "plan_specificity_evaluator"

    @property
    def category(self) -> str:
        return "plan_specificity"

    @property
    def required_inputs(self) -> list[str]:
        return ["plan_text", "chapter_count"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        plan_text: str = artifacts.get("plan_text", "")
        chapter_count: int = artifacts.get("chapter_count", 1)
        ctx = context or {}
        character_names: list[str] = ctx.get("character_names", [])

        findings: list[EvaluationFinding] = []
        plan_lower = plan_text.lower()

        # Check 1: vague language
        vague_hits: list[str] = []
        for phrase in self._VAGUE_PHRASES:
            if phrase in plan_lower:
                vague_hits.append(phrase)

        if vague_hits:
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Vague planning language detected",
                    description=(
                        f"Plan contains {len(vague_hits)} generic phrase(s) "
                        f"that lack specificity."
                    ),
                    severity=Severity.medium,
                    evidence=[f"Vague phrase: '{p}'" for p in vague_hits[:5]],
                    recommendation=(
                        "Replace generic phrases with concrete plot events, "
                        "character actions, and scene-level beats."
                    ),
                )
            )

        # Check 2: missing scene-level beats
        scene_indicators = [
            "scene",
            "beat",
            "opening scene",
            "closing scene",
            "scene 1",
            "scene 2",
            "int.",
            "ext.",
        ]
        has_scene_beats = any(ind in plan_lower for ind in scene_indicators)
        if chapter_count > 0 and not has_scene_beats:
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Missing scene-level beats",
                    description=(
                        "Plan does not contain scene-level breakdowns. "
                        "Each chapter should specify individual scene beats."
                    ),
                    severity=Severity.high,
                    evidence=[
                        f"Chapter count: {chapter_count}",
                        "No scene/beat indicators found in plan text",
                    ],
                    recommendation=(
                        "Add scene-level beats for each chapter specifying "
                        "location, characters present, and key actions."
                    ),
                )
            )

        # Check 3: missing character arc references
        if character_names:
            missing_chars: list[str] = []
            for name in character_names:
                if name.lower() not in plan_lower:
                    missing_chars.append(name)

            if missing_chars:
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Missing character arc references",
                        description=(
                            f"{len(missing_chars)} character(s) not referenced "
                            f"in the plan text."
                        ),
                        severity=Severity.medium,
                        evidence=[f"Missing: {name}" for name in missing_chars[:5]],
                        recommendation=(
                            "Reference each major character's arc progression "
                            "in the plan to ensure narrative coherence."
                        ),
                    )
                )

        total_checks = 3
        issue_count = len(findings)
        score = round(max(0.0, 1.0 - (issue_count / total_checks)), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(
                f"Plan specificity: {issue_count} issues in "
                f"{total_checks} checks, score {score}."
            ),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# PlaceholderDetector
# ------------------------------------------------------------------


class PlaceholderDetector(EvaluatorBase):
    """Detects placeholder content, filler text, and scaffolding in drafts.

    Expects artifacts:
      - ``text``: draft narrative text
    """

    _PLACEHOLDER_PATTERNS: list[re.Pattern[str]] = [
        re.compile(r"\[TODO\]", re.IGNORECASE),
        re.compile(r"\[INSERT", re.IGNORECASE),
        re.compile(r"\[TBD\]", re.IGNORECASE),
        re.compile(r"\[PLACEHOLDER", re.IGNORECASE),
        re.compile(r"\[FIXME", re.IGNORECASE),
        re.compile(r"\[FILL\s+IN", re.IGNORECASE),
        re.compile(r"Lorem\s+ipsum", re.IGNORECASE),
    ]

    _FILLER_PHRASES: list[str] = [
        "and so on and so forth",
        "etc etc",
        "blah blah",
        "yadda yadda",
        "more stuff happens here",
        "continue the story here",
        "something something",
        "insert description here",
        "add dialogue here",
        "flesh this out later",
        "expand this section",
        "need to write this part",
    ]

    _SCAFFOLDING_PATTERNS: list[re.Pattern[str]] = [
        re.compile(r"<\s*scene\s+description\s*>", re.IGNORECASE),
        re.compile(r"<\s*dialogue\s*>", re.IGNORECASE),
        re.compile(r"<\s*action\s+sequence\s*>", re.IGNORECASE),
        re.compile(r"<\s*transition\s*>", re.IGNORECASE),
        re.compile(r"#\s*TODO\b", re.IGNORECASE),
        re.compile(r"CHAPTER\s+\d+\s+GOES\s+HERE", re.IGNORECASE),
    ]

    @property
    def evaluator_id(self) -> str:
        return "placeholder_detector"

    @property
    def category(self) -> str:
        return "placeholder_detection"

    @property
    def required_inputs(self) -> list[str]:
        return ["text"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")
        text_lower = text.lower()

        findings: list[EvaluationFinding] = []

        # Check 1: explicit placeholder markers
        placeholder_hits: list[str] = []
        for pat in self._PLACEHOLDER_PATTERNS:
            matches = pat.findall(text)
            placeholder_hits.extend(matches)

        if placeholder_hits:
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Placeholder markers detected",
                    description=(
                        f"Found {len(placeholder_hits)} placeholder marker(s) " f"in draft text."
                    ),
                    severity=Severity.critical,
                    evidence=[f"Marker: '{h}'" for h in placeholder_hits[:5]],
                    recommendation=(
                        "Replace all placeholder markers with actual "
                        "narrative content before finalising the draft."
                    ),
                )
            )

        # Check 2: filler phrases
        filler_hits: list[str] = []
        for phrase in self._FILLER_PHRASES:
            if phrase in text_lower:
                filler_hits.append(phrase)

        if filler_hits:
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Filler phrases detected",
                    description=(
                        f"Found {len(filler_hits)} filler phrase(s) "
                        f"indicating incomplete writing."
                    ),
                    severity=Severity.high,
                    evidence=[f"Filler: '{p}'" for p in filler_hits[:5]],
                    recommendation=("Replace filler phrases with developed prose."),
                )
            )

        # Check 3: generic scaffolding text
        scaffolding_hits: list[str] = []
        for pat in self._SCAFFOLDING_PATTERNS:
            matches = pat.findall(text)
            scaffolding_hits.extend(matches)

        if scaffolding_hits:
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Scaffolding text detected",
                    description=(
                        f"Found {len(scaffolding_hits)} scaffolding " f"pattern(s) in draft."
                    ),
                    severity=Severity.high,
                    evidence=[f"Scaffolding: '{s}'" for s in scaffolding_hits[:5]],
                    recommendation=("Replace scaffolding tags with actual narrative " "content."),
                )
            )

        # Check 4: repetitive filler (same sentence repeated 3+ times)
        sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
        seen: dict[str, int] = {}
        for sentence in sentences:
            key = sentence.lower().strip()
            if len(key.split()) >= 3:
                seen[key] = seen.get(key, 0) + 1

        repetitions = {k: v for k, v in seen.items() if v >= 3}
        if repetitions:
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Repetitive filler detected",
                    description=(
                        f"Found {len(repetitions)} sentence(s) repeated " f"3 or more times."
                    ),
                    severity=Severity.medium,
                    evidence=[f"'{k}' (×{v})" for k, v in list(repetitions.items())[:5]],
                    recommendation=(
                        "Remove or vary repeated sentences to ensure "
                        "the draft contains genuine narrative progression."
                    ),
                )
            )

        total_checks = 4
        issue_count = len(findings)
        score = round(max(0.0, 1.0 - (issue_count / total_checks)), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.75,
            findings=findings,
            evidence_summary=(
                f"Placeholder detection: {issue_count} issues in "
                f"{total_checks} checks, score {score}."
            ),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# NarrativeVoiceEvaluator
# ------------------------------------------------------------------


class NarrativeVoiceEvaluator(EvaluatorBase):
    """Detects POV breaks, inconsistent narrative distance, and tense shifts.

    Expects artifacts:
      - ``text``: chapter/scene text
    """

    _FIRST_PERSON = re.compile(r"\bI\b|\bmy\b|\bme\b|\bmyself\b|\bmine\b", re.IGNORECASE)
    _THIRD_PERSON = re.compile(
        r"\b(?:he|she|they|his|her|their|him|them|himself|herself|themselves)\b",
        re.IGNORECASE,
    )
    _PAST_TENSE_MARKERS = re.compile(
        r"\b(?:was|were|had|did|said|went|came|took|made|knew|thought|felt)\b",
        re.IGNORECASE,
    )
    _PRESENT_TENSE_MARKERS = re.compile(
        r"\b(?:is|are|has|does|says|goes|comes|takes|makes|knows|thinks|feels)\b",
        re.IGNORECASE,
    )

    @property
    def evaluator_id(self) -> str:
        return "narrative_voice_evaluator"

    @property
    def category(self) -> str:
        return "narrative_voice"

    @property
    def required_inputs(self) -> list[str]:
        return ["text"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")
        findings: list[EvaluationFinding] = []
        deductions = 0.0

        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

        # --- Check 1: POV pronoun mixing ---
        first_person_paras = 0
        third_person_paras = 0
        for para in paragraphs:
            # Skip dialogue lines (inside quotes)
            non_dialogue = re.sub(r'["\u201c\u201d][^"\u201c\u201d]*["\u201c\u201d]', "", para)
            fp = len(self._FIRST_PERSON.findall(non_dialogue))
            tp = len(self._THIRD_PERSON.findall(non_dialogue))
            if fp > tp and fp >= 2:
                first_person_paras += 1
            elif tp > fp and tp >= 2:
                third_person_paras += 1

        if first_person_paras > 0 and third_person_paras > 0:
            deductions += 0.3
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="POV pronoun mixing detected",
                    description=(
                        f"Text mixes first-person ({first_person_paras} paragraphs) "
                        f"and third-person ({third_person_paras} paragraphs) narration."
                    ),
                    severity=Severity.high,
                    evidence=[
                        f"First-person paragraphs: {first_person_paras}",
                        f"Third-person paragraphs: {third_person_paras}",
                    ],
                    recommendation=(
                        "Maintain a consistent narrative POV throughout. "
                        "Choose either first-person or third-person and revise "
                        "inconsistent passages."
                    ),
                )
            )

        # --- Check 2: tense shifts ---
        past_paras = 0
        present_paras = 0
        for para in paragraphs:
            non_dialogue = re.sub(r'["\u201c\u201d][^"\u201c\u201d]*["\u201c\u201d]', "", para)
            past_count = len(self._PAST_TENSE_MARKERS.findall(non_dialogue))
            present_count = len(self._PRESENT_TENSE_MARKERS.findall(non_dialogue))
            if past_count > present_count and past_count >= 2:
                past_paras += 1
            elif present_count > past_count and present_count >= 2:
                present_paras += 1

        if past_paras > 0 and present_paras > 0:
            total_tense = past_paras + present_paras
            minority = min(past_paras, present_paras)
            if minority / total_tense > 0.2:
                deductions += 0.25
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Tense shift detected",
                        description=(
                            f"Text mixes past tense ({past_paras} paragraphs) "
                            f"and present tense ({present_paras} paragraphs)."
                        ),
                        severity=Severity.medium,
                        evidence=[
                            f"Past-tense paragraphs: {past_paras}",
                            f"Present-tense paragraphs: {present_paras}",
                        ],
                        recommendation=(
                            "Maintain consistent tense throughout the narrative. "
                            "Revise paragraphs that break from the dominant tense."
                        ),
                    )
                )

        # --- Check 3: narrative distance shifts ---
        close_markers = re.compile(
            r"\b(?:felt|thought|wondered|sensed|realized|noticed|heart pounded"
            r"|stomach churned|breath caught)\b",
            re.IGNORECASE,
        )
        distant_markers = re.compile(
            r"\b(?:it was known|everyone knew|the town|in general"
            r"|over the years|historically|it had always been)\b",
            re.IGNORECASE,
        )
        close_paras = sum(1 for p in paragraphs if len(close_markers.findall(p)) >= 2)
        distant_paras = sum(1 for p in paragraphs if len(distant_markers.findall(p)) >= 2)
        if close_paras > 0 and distant_paras > 0:
            deductions += 0.15
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Narrative distance shift detected",
                    description=(
                        f"Text shifts between close narration ({close_paras} "
                        f"paragraphs) and distant narration ({distant_paras} "
                        f"paragraphs)."
                    ),
                    severity=Severity.low,
                    evidence=[
                        f"Close narration paragraphs: {close_paras}",
                        f"Distant narration paragraphs: {distant_paras}",
                    ],
                    recommendation=(
                        "Maintain consistent narrative distance. "
                        "If intentional, add clear transitions between "
                        "close and distant passages."
                    ),
                )
            )

        score = round(max(0.0, 1.0 - deductions), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(f"Narrative voice check: {len(findings)} issues, " f"score {score}."),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# EmotionalArcEvaluator
# ------------------------------------------------------------------


class EmotionalArcEvaluator(EvaluatorBase):
    """Flags chapters with flat emotional progression.

    Expects artifacts:
      - ``text``: chapter/scene text
    """

    _HIGH_INTENSITY = re.compile(
        r"\b(?:screamed|sobbed|fury|rage|ecstasy|terror|agony|desperate"
        r"|shattered|exploded|panic|thrilled|devastated|triumph)\b",
        re.IGNORECASE,
    )
    _MODERATE_INTENSITY = re.compile(
        r"\b(?:worried|anxious|excited|angry|sad|happy|frustrated"
        r"|relieved|surprised|hurt|proud|ashamed|jealous|hopeful)\b",
        re.IGNORECASE,
    )
    _LOW_INTENSITY = re.compile(
        r"\b(?:calm|quiet|still|peaceful|content|mild|gentle"
        r"|indifferent|bored|comfortable|uneventful|routine)\b",
        re.IGNORECASE,
    )

    @property
    def evaluator_id(self) -> str:
        return "emotional_arc_evaluator"

    @property
    def category(self) -> str:
        return "emotional_arc"

    @property
    def required_inputs(self) -> list[str]:
        return ["text"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")
        findings: list[EvaluationFinding] = []
        deductions = 0.0

        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        if len(paragraphs) < 2:
            return EvaluationResult(
                evaluator_id=self.evaluator_id,
                category=self.category,
                score=1.0,
                passed=True,
                findings=[],
                evidence_summary="Too few paragraphs to assess emotional arc.",
                evaluated_at=_now_iso(),
            )

        # Score each paragraph on emotional intensity (0-2)
        intensities: list[int] = []
        for para in paragraphs:
            high = len(self._HIGH_INTENSITY.findall(para))
            moderate = len(self._MODERATE_INTENSITY.findall(para))
            if high >= 1:
                intensities.append(2)
            elif moderate >= 1:
                intensities.append(1)
            else:
                intensities.append(0)

        # --- Check 1: no emotional variation ---
        unique_levels = set(intensities)
        if len(unique_levels) <= 1:
            deductions += 0.3
            level_name = {0: "low/neutral", 1: "moderate", 2: "high"}.get(intensities[0], "unknown")
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Flat emotional progression",
                    description=(
                        f"All {len(paragraphs)} paragraphs have the same "
                        f"emotional intensity level ({level_name}). "
                        f"Effective narrative requires emotional variation."
                    ),
                    severity=Severity.medium,
                    evidence=[
                        f"Intensity levels: {intensities}",
                        f"Unique levels: {len(unique_levels)}",
                    ],
                    recommendation=(
                        "Vary emotional intensity across the chapter. "
                        "Build from lower intensity toward climactic moments, "
                        "then provide release."
                    ),
                )
            )

        # --- Check 2: no climactic moment ---
        has_climax = any(i == 2 for i in intensities)
        if not has_climax and len(paragraphs) >= 3:
            deductions += 0.2
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="No climactic moment detected",
                    description=(
                        "Text lacks high-intensity emotional markers. "
                        "Chapters typically benefit from at least one "
                        "emotionally charged moment."
                    ),
                    severity=Severity.medium,
                    evidence=[
                        f"Max intensity level: {max(intensities)}",
                        f"Paragraphs analyzed: {len(paragraphs)}",
                    ],
                    recommendation=(
                        "Add at least one high-intensity emotional beat "
                        "to create a compelling chapter arc."
                    ),
                )
            )

        # --- Check 3: no emotional markers at all ---
        total_markers = (
            len(self._HIGH_INTENSITY.findall(text))
            + len(self._MODERATE_INTENSITY.findall(text))
            + len(self._LOW_INTENSITY.findall(text))
        )
        word_count = len(text.split())
        if word_count > 200 and total_markers == 0:
            deductions += 0.25
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="No emotional markers detected",
                    description=(
                        f"Text ({word_count} words) contains no recognized "
                        f"emotional intensity markers. The prose may lack "
                        f"emotional engagement."
                    ),
                    severity=Severity.high,
                    evidence=[
                        f"Word count: {word_count}",
                        "Emotional markers found: 0",
                    ],
                    recommendation=(
                        "Add emotional language to convey character "
                        "feelings and reader engagement."
                    ),
                )
            )

        score = round(max(0.0, 1.0 - deductions), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(f"Emotional arc check: {len(findings)} issues, " f"score {score}."),
            evaluated_at=_now_iso(),
        )


# ------------------------------------------------------------------
# DialogueQualityEvaluator
# ------------------------------------------------------------------


class DialogueQualityEvaluator(EvaluatorBase):
    """Detects talking heads, exposition dumping in dialogue, and
    other dialogue quality issues.

    Expects artifacts:
      - ``text``: chapter/scene text
    """

    _DIALOGUE_LINE = re.compile(r'["\u201c]([^"\u201d]*)["\u201d]')
    _SAID_PATTERN = re.compile(
        r"\b(?:said|asked|replied|answered|whispered|shouted|muttered|exclaimed)\b",
        re.IGNORECASE,
    )
    _ACTION_BEAT = re.compile(
        r"\b(?:walked|turned|looked|smiled|frowned|nodded|shook|gestured"
        r"|leaned|stood|sat|reached|picked|grabbed|dropped|paced)\b",
        re.IGNORECASE,
    )

    # A single speech exceeding this word count is flagged as potential
    # exposition dump — 50 words approximates a ~3-sentence monologue.
    _EXPOSITION_WORD_THRESHOLD: int = 50

    # This many consecutive dialogue-only lines (no action beats)
    # signals a "talking heads" scene lacking physical grounding.
    _TALKING_HEADS_LINE_THRESHOLD: int = 6

    # Dialogue is considered excessively unattributed when more than
    # this ratio of lines lack tags/actions AND at least the minimum
    # count is reached.
    _UNATTRIBUTED_RATIO_THRESHOLD: float = 0.7
    _UNATTRIBUTED_MIN_COUNT: int = 4

    @property
    def evaluator_id(self) -> str:
        return "dialogue_quality_evaluator"

    @property
    def category(self) -> str:
        return "dialogue_quality"

    @property
    def required_inputs(self) -> list[str]:
        return ["text"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")
        findings: list[EvaluationFinding] = []
        deductions = 0.0

        lines = text.split("\n")
        dialogue_matches = self._DIALOGUE_LINE.findall(text)
        total_dialogue_count = len(dialogue_matches)

        if total_dialogue_count == 0:
            return EvaluationResult(
                evaluator_id=self.evaluator_id,
                category=self.category,
                score=1.0,
                passed=True,
                findings=[],
                evidence_summary="No dialogue found to evaluate.",
                evaluated_at=_now_iso(),
            )

        # --- Check 1: exposition dumping (long dialogue speeches) ---
        long_speeches = [
            d for d in dialogue_matches if len(d.split()) > self._EXPOSITION_WORD_THRESHOLD
        ]
        if long_speeches:
            deductions += 0.15 * min(len(long_speeches), 3)
            snippets = [f"'{s[:60]}...'" for s in long_speeches[:3]]
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Exposition dumping in dialogue",
                    description=(
                        f"Found {len(long_speeches)} dialogue speech(es) "
                        f"exceeding 50 words. Long speeches often indicate "
                        f"exposition delivered through dialogue."
                    ),
                    severity=Severity.medium,
                    evidence=snippets,
                    recommendation=(
                        "Break long speeches into shorter exchanges. "
                        "Convert exposition to narrative or show through "
                        "action and scene details."
                    ),
                )
            )

        # --- Check 2: talking heads (dialogue without action beats) ---
        consecutive_dialogue = 0
        max_consecutive = 0
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            has_dialogue = bool(self._DIALOGUE_LINE.search(stripped))
            has_action = bool(self._ACTION_BEAT.search(stripped))
            if has_dialogue and not has_action:
                consecutive_dialogue += 1
                max_consecutive = max(max_consecutive, consecutive_dialogue)
            else:
                consecutive_dialogue = 0

        if max_consecutive >= self._TALKING_HEADS_LINE_THRESHOLD:
            deductions += 0.25
            findings.append(
                EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Talking heads detected",
                    description=(
                        f"Found {max_consecutive} consecutive dialogue lines "
                        f"without action beats or scene grounding. "
                        f"Dialogue should be anchored in physical reality."
                    ),
                    severity=Severity.high,
                    evidence=[
                        f"Max consecutive dialogue-only lines: {max_consecutive}",
                    ],
                    recommendation=(
                        "Add action beats, body language, and scene "
                        "details between dialogue lines to ground the "
                        "conversation in the physical scene."
                    ),
                )
            )

        # --- Check 3: excessive unattributed dialogue ---
        dialogue_lines_total = 0
        unattributed = 0
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            if self._DIALOGUE_LINE.search(stripped):
                dialogue_lines_total += 1
                has_tag = bool(self._SAID_PATTERN.search(stripped))
                has_action = bool(self._ACTION_BEAT.search(stripped))
                if not has_tag and not has_action:
                    unattributed += 1

        if dialogue_lines_total > 0:
            unattr_ratio = unattributed / dialogue_lines_total
            if (
                unattr_ratio > self._UNATTRIBUTED_RATIO_THRESHOLD
                and unattributed >= self._UNATTRIBUTED_MIN_COUNT
            ):
                deductions += 0.15
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Excessive unattributed dialogue",
                        description=(
                            f"{unattributed}/{dialogue_lines_total} dialogue "
                            f"lines ({unattr_ratio:.0%}) lack attribution or "
                            f"action beats."
                        ),
                        severity=Severity.medium,
                        evidence=[
                            f"Unattributed: {unattributed}",
                            f"Total dialogue lines: {dialogue_lines_total}",
                        ],
                        recommendation=(
                            "Add dialogue tags or action beats to clarify "
                            "who is speaking, especially in multi-character "
                            "scenes."
                        ),
                    )
                )

        score = round(max(0.0, 1.0 - deductions), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(
                f"Dialogue quality check: {len(findings)} issues, " f"score {score}."
            ),
            evaluated_at=_now_iso(),
        )


_evaluator_logger = logging.getLogger(__name__)

# Path to the project root (two levels up from this file: src/novelwriter/evaluation/)
_PROJECT_ROOT = Path(__file__).resolve().parents[3]


# ------------------------------------------------------------------
# EditorialRuleEvaluator
# ------------------------------------------------------------------


class EditorialRuleEvaluator(EvaluatorBase):
    """Enforces editorial rules from the semantic-gating rule pack during QA.

    Loads ``ERP-SEMANTIC-GATING-V1.json`` and checks text against its
    diagnostic questions / goal to detect generic abstraction drift.
    """

    _RULE_PACK_PATH = (
        _PROJECT_ROOT
        / "libraries"
        / "editorial_packs"
        / "editorial_rule_pack"
        / "ERP-SEMANTIC-GATING-V1.json"
    )

    def __init__(self) -> None:
        self._rules: dict[str, Any] = {}
        self._load_rules()

    def _load_rules(self) -> None:
        if not self._RULE_PACK_PATH.exists():
            _evaluator_logger.warning(
                "Editorial rule pack not found at %s — evaluator will return passing result.",
                self._RULE_PACK_PATH,
            )
            return
        try:
            with open(self._RULE_PACK_PATH, encoding="utf-8") as fh:
                self._rules = json.load(fh)
        except (json.JSONDecodeError, OSError) as exc:
            _evaluator_logger.warning(
                "Failed to load editorial rule pack: %s",
                exc,
            )

    # -- abstract property implementations --

    @property
    def evaluator_id(self) -> str:
        return "editorial_rule_evaluator"

    @property
    def category(self) -> str:
        return "editorial_rules"

    @property
    def required_inputs(self) -> list[str]:
        return ["text"]

    @property
    def output_schema_name(self) -> str:
        return "EvaluationResult"

    # -- evaluation --

    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        text: str = artifacts.get("text", "")

        # If rules failed to load, return a passing result.
        if not self._rules:
            return EvaluationResult(
                evaluator_id=self.evaluator_id,
                category=self.category,
                score=1.0,
                passed=True,
                findings=[],
                evidence_summary="Editorial rule pack not loaded — skipped.",
                evaluated_at=_now_iso(),
            )

        findings: list[EvaluationFinding] = []
        deductions = 0.0

        # Check diagnostic questions — each question describes a quality
        # the draft *should* have.  We look for generic-abstraction
        # anti-patterns that suggest the answer is "no".
        diagnostic_questions: list[str] = self._rules.get("diagnostic_questions", [])
        goal: str = self._rules.get("goal", "")

        # Generic-abstraction anti-patterns that violate semantic fidelity.
        generic_patterns = [
            r"\bthe (?:institution|organisation|organization|facility|building)\b",
            r"\bthe (?:artifact|object|item|thing|document)\b",
            r"\bthe (?:conflict|problem|issue|situation)\b",
            r"\bsome (?:kind|sort|type) of\b",
            r"\bvarious (?:things|items|issues|matters)\b",
        ]

        for pat_str in generic_patterns:
            pat = re.compile(pat_str, re.IGNORECASE)
            matches = pat.findall(text)
            if matches:
                deductions += 0.1 * len(matches)
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Generic abstraction detected",
                        description=(
                            f"Pattern '{pat_str}' matched {len(matches)} time(s). " f"Goal: {goal}"
                        ),
                        severity=Severity.medium,
                        evidence=[f"Matches: {matches[:5]}"],
                        recommendation=(
                            "Replace generic references with spec-specific "
                            "named entities, institutions, and objects."
                        ),
                    )
                )

        # Check for placeholder-style named-anchor loss.
        placeholder_patterns = [
            r"\[NAME\]",
            r"\[LOCATION\]",
            r"\[INSTITUTION\]",
            r"\[OBJECT\]",
        ]
        for pat_str in placeholder_patterns:
            pat = re.compile(pat_str, re.IGNORECASE)
            matches = pat.findall(text)
            if matches:
                deductions += 0.15 * len(matches)
                findings.append(
                    EvaluationFinding(
                        finding_id=_make_id(),
                        evaluator_id=self.evaluator_id,
                        category=self.category,
                        title="Named-anchor placeholder found",
                        description=(
                            f"Placeholder '{pat_str}' found {len(matches)} time(s). "
                            f"Draft should use concrete names from the spec."
                        ),
                        severity=Severity.high,
                        evidence=[f"Matches: {matches[:5]}"],
                        recommendation=(
                            "Replace placeholder brackets with the specific "
                            "named entities defined in the novel spec."
                        ),
                    )
                )

        score = round(max(0.0, 1.0 - deductions), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(
                f"Editorial rule check ({len(diagnostic_questions)} diagnostic questions): "
                f"{len(findings)} issues, score {score}."
            ),
            evaluated_at=_now_iso(),
        )
