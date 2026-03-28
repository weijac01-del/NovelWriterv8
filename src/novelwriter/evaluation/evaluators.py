"""Concrete evaluator implementations for the evaluation subsystem.

Each evaluator uses rule-based heuristics (no AI calls) to assess
narrative artifacts against quality criteria.
"""

from __future__ import annotations

import re
import uuid
from datetime import UTC, datetime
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
        entries: list[dict[str, Any]] = artifacts.get(
            "ledger_entries", []
        )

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
                    findings.append(EvaluationFinding(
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
                            f"Update text to reflect '{name}' "
                            f"state as '{expected_state}'."
                        ),
                    ))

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
                f"Checked {len(entries)} ledger entries; "
                f"found {issue_count} continuity breaks."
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
                findings.append(EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title=(
                        f"Contradiction: {entity}"
                    ),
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
                    recommendation=(
                        f"Resolve contradiction for "
                        f"'{entity}'."
                    ),
                ))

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
                f"Checked {len(facts)} facts; "
                f"found {issue_count} contradictions."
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

        sentences = [
            s.strip() for s in re.split(r"[.!?]+", text) if s.strip()
        ]
        findings: list[EvaluationFinding] = []
        deductions = 0.0

        if sentences:
            avg_len = sum(
                len(s.split()) for s in sentences
            ) / len(sentences)

            max_avg = ctx.get("max_avg_sentence_length", 30)
            min_avg = ctx.get("min_avg_sentence_length", 5)
            if avg_len > max_avg:
                deductions += 0.2
                findings.append(EvaluationFinding(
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
                ))
            elif avg_len < min_avg:
                deductions += 0.15
                findings.append(EvaluationFinding(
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
                ))

        target_tone = ctx.get("target_tone")
        if target_tone and target_tone.lower() not in text.lower():
            deductions += 0.1
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id=self.evaluator_id,
                category=self.category,
                title="Tone keyword missing",
                description=(
                    f"Target tone '{target_tone}' not "
                    f"reflected in text."
                ),
                severity=Severity.info,
                evidence=[f"Target tone: {target_tone}"],
                recommendation=(
                    f"Adjust prose tone toward "
                    f"'{target_tone}'."
                ),
            ))

        score = round(max(0.0, 1.0 - deductions), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.7,
            findings=findings,
            evidence_summary=(
                f"Style check: {len(findings)} issues, "
                f"score {score}."
            ),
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
        paragraphs = [
            p.strip() for p in text.split("\n\n") if p.strip()
        ]
        findings: list[EvaluationFinding] = []
        deductions = 0.0

        if len(paragraphs) >= 2:
            lengths = [len(p.split()) for p in paragraphs]
            mean_len = sum(lengths) / len(lengths)
            variance = sum(
                (pl - mean_len) ** 2 for pl in lengths
            ) / len(lengths)

            if mean_len > 0 and variance / (mean_len ** 2) > 2.0:
                deductions += 0.2
                findings.append(EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="High paragraph-length variance",
                    description=(
                        "Paragraph lengths vary excessively, "
                        "suggesting uneven pacing."
                    ),
                    severity=Severity.medium,
                    evidence=[
                        f"Mean paragraph length: "
                        f"{mean_len:.0f} words",
                        f"Variance: {variance:.0f}",
                    ],
                    recommendation=(
                        "Balance paragraph lengths for "
                        "smoother pacing."
                    ),
                ))

        # Dialogue ratio: lines containing quotes
        lines = text.split("\n")
        dialogue_lines = sum(
            1 for ln in lines if '"' in ln or "\u201c" in ln
        )
        total_lines = max(len(lines), 1)
        dialogue_ratio = dialogue_lines / total_lines
        if dialogue_ratio > 0.7:
            deductions += 0.15
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id=self.evaluator_id,
                category=self.category,
                title="Excessive dialogue",
                description=(
                    f"Dialogue ratio {dialogue_ratio:.0%} "
                    f"is very high."
                ),
                severity=Severity.low,
                evidence=[
                    f"Dialogue ratio: {dialogue_ratio:.0%}",
                ],
                recommendation=(
                    "Add more narrative/description "
                    "between dialogue."
                ),
            ))
        elif dialogue_ratio == 0.0 and len(text.split()) > 100:
            deductions += 0.1
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id=self.evaluator_id,
                category=self.category,
                title="No dialogue detected",
                description=(
                    "Extended passage with no dialogue "
                    "may feel monotonous."
                ),
                severity=Severity.info,
                evidence=["Dialogue ratio: 0%"],
                recommendation="Consider adding dialogue.",
            ))

        # Scene transition density (heuristic: "---" or "***")
        transition_count = len(re.findall(
            r"^[\s]*(?:---|\*\*\*)[\s]*$", text, re.MULTILINE
        ))
        word_count = len(text.split())
        if word_count > 500 and transition_count == 0:
            deductions += 0.05
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id=self.evaluator_id,
                category=self.category,
                title="No scene transitions",
                description=(
                    "Long text with no scene breaks."
                ),
                severity=Severity.info,
                evidence=[
                    f"Words: {word_count}, transitions: 0",
                ],
                recommendation=(
                    "Consider adding scene breaks."
                ),
            ))

        score = round(max(0.0, 1.0 - deductions), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(
                f"Pacing check: {len(findings)} issues, "
                f"score {score}."
            ),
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
                findings.append(EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title=f"Missing field: {field}",
                    description=(
                        f"Required field '{field}' is empty "
                        f"or missing."
                    ),
                    severity=Severity.high,
                    evidence=[f"Field '{field}' not populated"],
                    location=field,
                    recommendation=f"Populate '{field}'.",
                ))

        total = max(len(required), 1)
        missing = len(findings)
        score = round(max(0.0, 1.0 - (missing / total)), 3)
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=missing == 0,
            findings=findings,
            evidence_summary=(
                f"Checked {len(required)} required fields; "
                f"{missing} missing."
            ),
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
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id=self.evaluator_id,
                category=self.category,
                title="No changes detected",
                description="Revised text is identical to original.",
                severity=Severity.critical,
                evidence=["original == revised"],
                recommendation="Apply actual revisions.",
            ))

        # Check for significant length regression
        orig_len = len(original.split())
        rev_len = len(revised.split())
        if orig_len > 0:
            ratio = rev_len / orig_len
            if ratio < 0.5:
                findings.append(EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Significant content loss",
                    description=(
                        f"Revised text is {ratio:.0%} the "
                        f"length of original."
                    ),
                    severity=Severity.high,
                    evidence=[
                        f"Original: {orig_len} words",
                        f"Revised: {rev_len} words",
                    ],
                    recommendation=(
                        "Ensure revisions don't remove "
                        "too much content."
                    ),
                ))

        # Check each issue is plausibly addressed (keyword heuristic –
        # intentionally low-confidence; serves as a triage signal, not
        # a definitive judgement).
        revised_lower = revised.lower()
        unaddressed = 0
        for issue in issues:
            keywords = [
                w.lower() for w in issue.split()
                if len(w) > 3
            ]
            if keywords and not any(
                kw in revised_lower for kw in keywords
            ):
                unaddressed += 1
                findings.append(EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id=self.evaluator_id,
                    category=self.category,
                    title="Issue may be unaddressed",
                    description=(
                        f"Issue '{issue}' may not have been "
                        f"addressed in revision."
                    ),
                    severity=Severity.medium,
                    evidence=[f"Issue: {issue}"],
                    recommendation=(
                        f"Verify that '{issue}' is resolved."
                    ),
                    confidence=0.5,
                ))

        total_checks = max(len(issues) + 2, 1)
        issue_count = len(findings)
        score = round(
            max(0.0, 1.0 - (issue_count / total_checks)), 3
        )
        return EvaluationResult(
            evaluator_id=self.evaluator_id,
            category=self.category,
            score=score,
            passed=score >= 0.6,
            findings=findings,
            evidence_summary=(
                f"Revision delta: {issue_count} issues in "
                f"{total_checks} checks."
            ),
            evaluated_at=_now_iso(),
        )
