"""Cross-artifact consistency checks."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from novelwriter.evaluation.models import (
    EvaluationFinding,
    EvaluationResult,
    Severity,
)


def _make_id() -> str:
    return uuid.uuid4().hex[:12]


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


class CrossArtifactChecker:
    """Performs cross-artifact consistency evaluations."""

    # -- scene vs spec -------------------------------------------

    def check_scene_vs_spec(
        self,
        scene: dict[str, Any],
        spec: dict[str, Any],
    ) -> EvaluationResult:
        """Check a scene packet against novel-spec constraints.

        *scene* should have keys like ``text``, ``pov``, ``setting``.
        *spec* should have keys like ``characters``, ``settings``,
        ``style_controls``.
        """
        findings: list[EvaluationFinding] = []

        # POV character check
        scene_pov = scene.get("pov", "")
        spec_chars = [
            c.get("name", "") for c in spec.get("characters", [])
        ]
        if scene_pov and spec_chars and scene_pov not in spec_chars:
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id="cross_artifact_checker",
                category="continuity",
                title="Unknown POV character",
                description=(
                    f"Scene POV '{scene_pov}' not found "
                    f"in spec characters."
                ),
                severity=Severity.high,
                evidence=[
                    f"Scene POV: {scene_pov}",
                    f"Spec characters: {spec_chars}",
                ],
                recommendation=(
                    "Use a character from the spec as POV."
                ),
            ))

        # Setting check
        scene_setting = scene.get("setting", "")
        spec_settings = spec.get("settings", [])
        if (
            scene_setting
            and spec_settings
            and scene_setting not in spec_settings
        ):
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id="cross_artifact_checker",
                category="continuity",
                title="Unknown setting",
                description=(
                    f"Scene setting '{scene_setting}' not in "
                    f"spec settings."
                ),
                severity=Severity.medium,
                evidence=[
                    f"Scene setting: {scene_setting}",
                    f"Spec settings: {spec_settings}",
                ],
                recommendation=(
                    "Use a setting from the spec."
                ),
            ))

        # Word-count constraint
        text = scene.get("text", "")
        word_count = len(text.split()) if text else 0
        max_words = spec.get("max_scene_words", 0)
        if max_words and word_count > max_words:
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id="cross_artifact_checker",
                category="completeness",
                title="Scene exceeds word limit",
                description=(
                    f"Scene has {word_count} words, "
                    f"exceeding max of {max_words}."
                ),
                severity=Severity.medium,
                evidence=[
                    f"Word count: {word_count}",
                    f"Max: {max_words}",
                ],
                recommendation="Trim scene text.",
            ))

        score = max(0.0, 1.0 - len(findings) * 0.2)
        return EvaluationResult(
            evaluator_id="cross_artifact_checker",
            category="continuity",
            score=round(score, 3),
            passed=len(findings) == 0,
            findings=findings,
            evidence_summary=(
                f"Scene-vs-spec: {len(findings)} issues."
            ),
            evaluated_at=_now_iso(),
        )

    # -- chapter vs ledger ---------------------------------------

    def check_chapter_vs_ledger(
        self,
        chapter_text: str,
        ledger_entries: list[dict[str, Any]],
    ) -> EvaluationResult:
        """Check chapter text against continuity-ledger entries.

        Each *ledger_entries* dict should have ``name``, ``state``,
        and optionally ``contradicted_state``.
        """
        findings: list[EvaluationFinding] = []
        text_lower = chapter_text.lower()

        for entry in ledger_entries:
            name = entry.get("name", "")
            state = entry.get("state", "")
            contradicted = entry.get("contradicted_state", "")
            if not name:
                continue
            if name.lower() not in text_lower:
                continue
            if contradicted and contradicted.lower() in text_lower:
                findings.append(EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id="cross_artifact_checker",
                    category="continuity",
                    title=f"Ledger conflict: {name}",
                    description=(
                        f"Chapter text mentions '{name}' "
                        f"with contradicted state "
                        f"'{contradicted}'; expected "
                        f"'{state}'."
                    ),
                    severity=Severity.high,
                    evidence=[
                        f"Expected: {state}",
                        f"Found: {contradicted}",
                    ],
                    location=name,
                    recommendation=(
                        f"Update chapter to reflect "
                        f"'{name}' as '{state}'."
                    ),
                ))

        total = max(len(ledger_entries), 1)
        issue_count = len(findings)
        score = max(0.0, 1.0 - (issue_count / total))
        return EvaluationResult(
            evaluator_id="cross_artifact_checker",
            category="continuity",
            score=round(score, 3),
            passed=issue_count == 0,
            findings=findings,
            evidence_summary=(
                f"Chapter-vs-ledger: {issue_count} "
                f"conflicts in {len(ledger_entries)} entries."
            ),
            evaluated_at=_now_iso(),
        )

    # -- revision vs parent --------------------------------------

    def check_revision_vs_parent(
        self,
        revision: dict[str, Any],
        parent: dict[str, Any],
    ) -> EvaluationResult:
        """Check that a revision artifact improves on its parent.

        Both *revision* and *parent* should have keys ``text`` and
        optionally ``issues`` (list of issue descriptions).
        """
        findings: list[EvaluationFinding] = []
        rev_text: str = revision.get("text", "")
        par_text: str = parent.get("text", "")

        if rev_text == par_text:
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id="cross_artifact_checker",
                category="revision_delta",
                title="No change in revision",
                description="Revision text is identical to parent.",
                severity=Severity.critical,
                evidence=["revision.text == parent.text"],
                recommendation="Apply meaningful revisions.",
            ))

        par_len = len(par_text.split())
        rev_len = len(rev_text.split())
        if par_len > 0 and rev_len / par_len < 0.5:
            findings.append(EvaluationFinding(
                finding_id=_make_id(),
                evaluator_id="cross_artifact_checker",
                category="revision_delta",
                title="Excessive content loss",
                description=(
                    f"Revision is {rev_len / par_len:.0%} "
                    f"of parent length."
                ),
                severity=Severity.high,
                evidence=[
                    f"Parent: {par_len} words",
                    f"Revision: {rev_len} words",
                ],
                recommendation="Preserve more content.",
            ))

        # Check parent issues addressed
        parent_issues: list[str] = parent.get("issues", [])
        rev_lower = rev_text.lower()
        for issue in parent_issues:
            keywords = [
                w.lower() for w in issue.split() if len(w) > 3
            ]
            if keywords and not any(
                kw in rev_lower for kw in keywords
            ):
                findings.append(EvaluationFinding(
                    finding_id=_make_id(),
                    evaluator_id="cross_artifact_checker",
                    category="revision_delta",
                    title="Issue possibly unaddressed",
                    description=(
                        f"Parent issue '{issue}' may "
                        f"not be addressed."
                    ),
                    severity=Severity.medium,
                    evidence=[f"Issue: {issue}"],
                    recommendation=(
                        f"Ensure '{issue}' is resolved."
                    ),
                    confidence=0.5,
                ))

        total_checks = max(len(parent_issues) + 2, 1)
        score = max(
            0.0, 1.0 - (len(findings) / total_checks)
        )
        return EvaluationResult(
            evaluator_id="cross_artifact_checker",
            category="revision_delta",
            score=round(score, 3),
            passed=len(findings) == 0,
            findings=findings,
            evidence_summary=(
                f"Revision-vs-parent: "
                f"{len(findings)} issues."
            ),
            evaluated_at=_now_iso(),
        )
