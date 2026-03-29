"""Editorial Intelligence and Automation — production-ready editorial analysis.

Provides governed, traceable editorial intelligence that runs as a
post-QA / post-revision enhancement layer in the Golden Path pipeline.
Generates structured editorial briefs, style consistency analysis,
narrative intelligence reports, and maintains a governed decision log
for all automated editorial actions.

This module is the canonical entry-point for the Editorial Intelligence
workstream.  It integrates with the existing ``AIExecutor``,
``QAEvaluator``, ``PipelineAnalytics``, and ``editorial.py`` control
plane, adding production-grade intelligence generation on top.
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from novelwriter.ai.executor import AIExecutor
from novelwriter.ai.models import AILayerConfig, StageConfig

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Number of characters to sample from each chapter for style analysis
STYLE_ANALYSIS_SAMPLE_LENGTH = 500

# Number of characters to sample from each chapter for narrative analysis
NARRATIVE_ANALYSIS_SAMPLE_LENGTH = 300

# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class EditorialSeverity(str, Enum):
    """Severity level for editorial findings."""

    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"


class EditorialCategory(str, Enum):
    """Category of editorial intelligence finding."""

    style_consistency = "style_consistency"
    pacing = "pacing"
    character_depth = "character_depth"
    dialogue_quality = "dialogue_quality"
    continuity = "continuity"
    structure = "structure"
    voice = "voice"
    tension_arc = "tension_arc"
    theme_coherence = "theme_coherence"
    reader_engagement = "reader_engagement"


class DecisionType(str, Enum):
    """Type of automated editorial decision."""

    recommendation = "recommendation"
    auto_applied = "auto_applied"
    gated = "gated"
    deferred = "deferred"


class GateVerdict(str, Enum):
    """Verdict from the editorial gatekeeper."""

    approved = "approved"
    blocked = "blocked"
    conditional = "conditional"


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


class EditorialFinding(BaseModel):
    """A single editorial intelligence finding."""

    model_config = ConfigDict(extra="forbid")

    finding_id: str = Field(description="Unique finding identifier.")
    category: EditorialCategory = Field(description="Finding category.")
    severity: EditorialSeverity = Field(description="Finding severity.")
    title: str = Field(description="Short finding title.")
    description: str = Field(description="Detailed finding description.")
    evidence: str = Field(default="", description="Supporting evidence from the text.")
    location: str = Field(default="", description="Location reference (chapter, scene, etc).")
    recommendation: str = Field(default="", description="Actionable recommendation.")


class StyleConsistencyScore(BaseModel):
    """Style consistency analysis result for a chapter or full manuscript."""

    model_config = ConfigDict(extra="forbid")

    target_id: str = Field(description="Chapter or manuscript identifier.")
    overall_score: float = Field(ge=0.0, le=1.0, description="0–1 consistency score.")
    voice_consistency: float = Field(ge=0.0, le=1.0, description="Voice consistency score.")
    tone_consistency: float = Field(ge=0.0, le=1.0, description="Tone consistency score.")
    pacing_consistency: float = Field(ge=0.0, le=1.0, description="Pacing consistency score.")
    diction_consistency: float = Field(ge=0.0, le=1.0, description="Diction level consistency.")
    findings: list[EditorialFinding] = Field(default_factory=list)


class EditorialBrief(BaseModel):
    """Structured editorial intelligence brief for a pipeline run.

    This is the primary output of the editorial intelligence engine — a
    governed, traceable document summarizing the editorial state of the
    manuscript with actionable intelligence.
    """

    model_config = ConfigDict(extra="forbid")

    brief_id: str = Field(description="Unique brief identifier.")
    run_id: str = Field(description="Pipeline run this brief was generated for.")
    generated_at: str = Field(
        default_factory=lambda: datetime.now(tz=UTC).isoformat(),
        description="ISO 8601 generation timestamp.",
    )
    manuscript_title: str = Field(default="", description="Manuscript title.")
    overall_quality_score: float = Field(
        ge=0.0, le=1.0, description="Aggregate quality score."
    )
    strengths: list[str] = Field(default_factory=list, description="Key manuscript strengths.")
    weaknesses: list[str] = Field(default_factory=list, description="Key manuscript weaknesses.")
    recommendations: list[str] = Field(
        default_factory=list, description="Prioritized editorial recommendations."
    )
    style_score: StyleConsistencyScore | None = Field(
        default=None, description="Style consistency analysis."
    )
    findings: list[EditorialFinding] = Field(
        default_factory=list, description="All editorial findings."
    )
    qa_summary: dict[str, Any] = Field(
        default_factory=dict, description="Summarized QA results."
    )
    revision_summary: dict[str, Any] = Field(
        default_factory=dict, description="Summarized revision results."
    )
    word_count: int = Field(default=0, description="Total manuscript word count.")
    chapter_count: int = Field(default=0, description="Number of chapters.")
    governance_metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Governance and traceability metadata.",
    )


class EditorialDecision(BaseModel):
    """A single governed editorial automation decision."""

    model_config = ConfigDict(extra="forbid")

    decision_id: str = Field(description="Unique decision identifier.")
    run_id: str = Field(description="Pipeline run context.")
    timestamp: str = Field(
        default_factory=lambda: datetime.now(tz=UTC).isoformat(),
    )
    decision_type: DecisionType = Field(description="Type of decision.")
    category: EditorialCategory = Field(description="Editorial category.")
    action: str = Field(description="Description of the action taken or recommended.")
    rationale: str = Field(description="Reasoning behind the decision.")
    gate_verdict: GateVerdict = Field(
        default=GateVerdict.approved,
        description="Governance gate result.",
    )
    evidence: list[str] = Field(default_factory=list, description="Supporting evidence.")
    affected_targets: list[str] = Field(
        default_factory=list,
        description="Chapters/scenes affected by this decision.",
    )


class NarrativeIntelligenceReport(BaseModel):
    """Aggregated narrative intelligence combining QA, continuity, and editorial signals."""

    model_config = ConfigDict(extra="forbid")

    report_id: str = Field(description="Unique report identifier.")
    run_id: str = Field(description="Pipeline run this report covers.")
    generated_at: str = Field(
        default_factory=lambda: datetime.now(tz=UTC).isoformat(),
    )
    narrative_health_score: float = Field(
        ge=0.0, le=1.0, description="Aggregate narrative health score."
    )
    continuity_score: float = Field(ge=0.0, le=1.0, description="Continuity quality score.")
    engagement_score: float = Field(ge=0.0, le=1.0, description="Reader engagement score.")
    structure_score: float = Field(ge=0.0, le=1.0, description="Structural quality score.")
    character_depth_score: float = Field(ge=0.0, le=1.0, description="Character depth score.")
    tension_arc_analysis: dict[str, Any] = Field(
        default_factory=dict, description="Tension arc analysis across chapters."
    )
    theme_tracking: dict[str, Any] = Field(
        default_factory=dict, description="Theme presence and evolution tracking."
    )
    pacing_analysis: dict[str, Any] = Field(
        default_factory=dict, description="Pacing analysis per chapter."
    )
    editorial_findings: list[EditorialFinding] = Field(default_factory=list)
    decisions: list[EditorialDecision] = Field(default_factory=list)


class GatekeeperPolicy(BaseModel):
    """Policy definition for the editorial gatekeeper."""

    model_config = ConfigDict(extra="forbid")

    policy_id: str = Field(default="default", description="Policy identifier.")
    require_spec_lock: bool = Field(
        default=True,
        description="Require spec lock before editorial automation.",
    )
    require_qa_pass: bool = Field(
        default=False,
        description="Require QA pass before generating editorial brief.",
    )
    max_auto_decisions: int = Field(
        default=10,
        description="Maximum number of auto-applied decisions per run.",
    )
    blocked_categories: list[str] = Field(
        default_factory=list,
        description="Categories where auto-apply is never allowed.",
    )
    min_confidence_for_auto: float = Field(
        default=0.8,
        ge=0.0,
        le=1.0,
        description="Minimum confidence score for auto-applied decisions.",
    )


# ---------------------------------------------------------------------------
# EditorialDecisionLog
# ---------------------------------------------------------------------------


class EditorialDecisionLog:
    """Governed, append-only log of all editorial automation decisions.

    Every editorial decision — whether a recommendation, auto-applied fix,
    or gated action — is recorded here for full traceability.
    """

    def __init__(self) -> None:
        self._decisions: list[EditorialDecision] = []

    @property
    def decisions(self) -> list[EditorialDecision]:
        """Return a copy of all logged decisions."""
        return list(self._decisions)

    def log(self, decision: EditorialDecision) -> None:
        """Append a decision to the log."""
        self._decisions.append(decision)

    def get_by_run(self, run_id: str) -> list[EditorialDecision]:
        """Get all decisions for a specific run."""
        return [d for d in self._decisions if d.run_id == run_id]

    def get_by_category(self, category: EditorialCategory) -> list[EditorialDecision]:
        """Get all decisions in a specific category."""
        return [d for d in self._decisions if d.category == category]

    def get_auto_applied(self, run_id: str = "") -> list[EditorialDecision]:
        """Get all auto-applied decisions, optionally filtered by run."""
        return [
            d for d in self._decisions
            if d.decision_type == DecisionType.auto_applied
            and (not run_id or d.run_id == run_id)
        ]

    def count_auto_applied(self, run_id: str) -> int:
        """Count auto-applied decisions for a specific run."""
        return len(self.get_auto_applied(run_id))

    def to_dict_list(self) -> list[dict[str, Any]]:
        """Serialize all decisions for persistence."""
        return [d.model_dump() for d in self._decisions]

    def persist(self, output_path: Path) -> Path:
        """Write the decision log to disk as JSON."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(self.to_dict_list(), indent=2, default=str),
            encoding="utf-8",
        )
        return output_path


# ---------------------------------------------------------------------------
# EditorialGatekeeper
# ---------------------------------------------------------------------------


class EditorialGatekeeper:
    """Policy engine that validates editorial automation against governance rules.

    The gatekeeper ensures that no automated editorial action violates
    the pipeline's governance model: spec-lock requirements, QA gates,
    auto-decision limits, and category-level restrictions.
    """

    def __init__(self, policy: GatekeeperPolicy | None = None) -> None:
        self._policy = policy or GatekeeperPolicy()

    @property
    def policy(self) -> GatekeeperPolicy:
        return self._policy

    def check_preconditions(
        self,
        *,
        spec_locked: bool = False,
        qa_passed: bool = False,
        auto_count: int = 0,
    ) -> tuple[GateVerdict, str]:
        """Check whether editorial automation is allowed to proceed.

        Returns (verdict, reason) tuple.
        """
        if self._policy.require_spec_lock and not spec_locked:
            return GateVerdict.blocked, "Spec must be locked before editorial automation."

        if self._policy.require_qa_pass and not qa_passed:
            return GateVerdict.blocked, "QA must pass before editorial automation."

        if auto_count >= self._policy.max_auto_decisions:
            return (
                GateVerdict.conditional,
                f"Auto-decision limit reached ({auto_count}/{self._policy.max_auto_decisions}). "
                f"Further decisions require manual approval.",
            )

        return GateVerdict.approved, "All preconditions met."

    def evaluate_decision(
        self,
        *,
        category: EditorialCategory,
        confidence: float,
        spec_locked: bool = True,
        qa_passed: bool = False,
        current_auto_count: int = 0,
    ) -> tuple[DecisionType, GateVerdict, str]:
        """Evaluate whether a specific editorial decision can be auto-applied.

        Returns (decision_type, verdict, rationale).
        """
        # Check preconditions first
        verdict, reason = self.check_preconditions(
            spec_locked=spec_locked,
            qa_passed=qa_passed,
            auto_count=current_auto_count,
        )
        if verdict == GateVerdict.blocked:
            return DecisionType.gated, verdict, reason

        # Check category restrictions
        if category.value in self._policy.blocked_categories:
            return (
                DecisionType.recommendation,
                GateVerdict.conditional,
                f"Category '{category.value}' is restricted to recommendation-only.",
            )

        # Check confidence threshold
        if confidence < self._policy.min_confidence_for_auto:
            return (
                DecisionType.recommendation,
                GateVerdict.conditional,
                f"Confidence {confidence:.2f} below auto-apply threshold "
                f"{self._policy.min_confidence_for_auto:.2f}.",
            )

        # Check auto-count limits
        if current_auto_count >= self._policy.max_auto_decisions:
            return (
                DecisionType.deferred,
                GateVerdict.conditional,
                f"Auto-decision limit reached ({current_auto_count}).",
            )

        return DecisionType.auto_applied, GateVerdict.approved, "Approved for auto-apply."


# ---------------------------------------------------------------------------
# StyleConsistencyAnalyzer
# ---------------------------------------------------------------------------


class StyleConsistencyAnalyzer:
    """Analyzes style consistency across chapters using AI inference.

    Uses the ``AIExecutor`` to run style-consistency prompts against
    chapter text and produces structured ``StyleConsistencyScore`` results.
    """

    def __init__(self, executor: AIExecutor) -> None:
        self._executor = executor

    def analyze_chapters(
        self,
        chapters: list[dict[str, str]],
        style_guide: str = "",
        *,
        run_id: str = "",
    ) -> StyleConsistencyScore:
        """Analyze style consistency across multiple chapters.

        Parameters
        ----------
        chapters:
            List of dicts with at minimum ``chapter_number`` and ``text`` keys.
        style_guide:
            The style guide / parameter set to evaluate against.
        run_id:
            Pipeline run identifier for tracing.

        Returns
        -------
        StyleConsistencyScore with per-dimension analysis.
        """
        if not chapters:
            return StyleConsistencyScore(
                target_id="manuscript",
                overall_score=0.0,
                voice_consistency=0.0,
                tone_consistency=0.0,
                pacing_consistency=0.0,
                diction_consistency=0.0,
            )

        # Build a summary of chapter styles for analysis
        chapter_summaries = []
        for ch in chapters:
            num = ch.get("chapter_number", "?")
            text = ch.get("text", "")
            word_count = len(text.split())
            sample = text[:STYLE_ANALYSIS_SAMPLE_LENGTH] if text else "(empty)"
            chapter_summaries.append(
                f"Chapter {num} ({word_count} words): {sample}..."
            )

        chapters_text = "\n\n".join(chapter_summaries)

        record = self._executor.run_stage(
            stage_config=StageConfig(
                stage_name="editorial_style_analysis",
                model_id=self._executor.config.default_model,
                prompt_id="editorial_style_analysis",
                temperature=0.3,
                max_tokens=2048,
                output_parser="json",
            ),
            variables={
                "chapters_text": chapters_text,
                "style_guide": style_guide or "No specific style guide provided.",
                "chapter_count": str(len(chapters)),
            },
            run_id=run_id,
        )

        return self._parse_style_result(record.output_payload, record.parsed_result)

    def _parse_style_result(
        self, raw_text: str, parsed: dict[str, Any] | None
    ) -> StyleConsistencyScore:
        """Parse AI output into a StyleConsistencyScore."""
        data = parsed
        if data is None:
            try:
                data = json.loads(raw_text)
            except (json.JSONDecodeError, TypeError):
                data = {}

        findings: list[EditorialFinding] = []
        raw_findings = data.get("findings", []) if isinstance(data, dict) else []
        for i, f in enumerate(raw_findings):
            if isinstance(f, dict):
                findings.append(
                    EditorialFinding(
                        finding_id=f.get("finding_id", f"style-{i}"),
                        category=EditorialCategory.style_consistency,
                        severity=EditorialSeverity(
                            f.get("severity", "info")
                        ),
                        title=f.get("title", "Style finding"),
                        description=f.get("description", ""),
                        evidence=f.get("evidence", ""),
                        location=f.get("location", ""),
                        recommendation=f.get("recommendation", ""),
                    )
                )

        if isinstance(data, dict):
            return StyleConsistencyScore(
                target_id="manuscript",
                overall_score=float(data.get("overall_score", 0.75)),
                voice_consistency=float(data.get("voice_consistency", 0.75)),
                tone_consistency=float(data.get("tone_consistency", 0.75)),
                pacing_consistency=float(data.get("pacing_consistency", 0.75)),
                diction_consistency=float(data.get("diction_consistency", 0.75)),
                findings=findings,
            )

        return StyleConsistencyScore(
            target_id="manuscript",
            overall_score=0.75,
            voice_consistency=0.75,
            tone_consistency=0.75,
            pacing_consistency=0.75,
            diction_consistency=0.75,
        )


# ---------------------------------------------------------------------------
# EditorialIntelligenceEngine
# ---------------------------------------------------------------------------


class EditorialIntelligenceEngine:
    """Main orchestrator for editorial intelligence generation.

    This is the primary entry-point for the Editorial Intelligence workstream.
    It coordinates style analysis, narrative intelligence, and editorial brief
    generation, with full governance through the ``EditorialGatekeeper`` and
    traceability through the ``EditorialDecisionLog``.

    Usage::

        engine = EditorialIntelligenceEngine(executor=executor)
        brief = engine.generate_brief(
            run_id="run-001",
            chapters=[{"chapter_number": "1", "text": "..."}],
            spec_locked=True,
        )
    """

    def __init__(
        self,
        executor: AIExecutor | None = None,
        *,
        gatekeeper: EditorialGatekeeper | None = None,
        decision_log: EditorialDecisionLog | None = None,
        policy: GatekeeperPolicy | None = None,
    ) -> None:
        self._executor = executor or AIExecutor(AILayerConfig())
        self._gatekeeper = gatekeeper or EditorialGatekeeper(policy)
        self._decision_log = decision_log or EditorialDecisionLog()
        self._style_analyzer = StyleConsistencyAnalyzer(self._executor)
        self._briefs: list[EditorialBrief] = []

    @property
    def executor(self) -> AIExecutor:
        return self._executor

    @property
    def gatekeeper(self) -> EditorialGatekeeper:
        return self._gatekeeper

    @property
    def decision_log(self) -> EditorialDecisionLog:
        return self._decision_log

    @property
    def briefs(self) -> list[EditorialBrief]:
        return list(self._briefs)

    def generate_brief(
        self,
        *,
        run_id: str = "",
        chapters: list[dict[str, str]] | None = None,
        spec_locked: bool = True,
        qa_passed: bool = False,
        qa_results: dict[str, Any] | None = None,
        revision_results: dict[str, Any] | None = None,
        manuscript_title: str = "",
        style_guide: str = "",
    ) -> EditorialBrief:
        """Generate a full editorial intelligence brief for a pipeline run.

        Parameters
        ----------
        run_id:
            Pipeline run identifier.
        chapters:
            List of chapter dicts with ``chapter_number`` and ``text``.
        spec_locked:
            Whether the spec is locked (governance gate).
        qa_passed:
            Whether QA has passed.
        qa_results:
            Summarized QA results dict.
        revision_results:
            Summarized revision results dict.
        manuscript_title:
            Title of the manuscript.
        style_guide:
            Style guide parameters.

        Returns
        -------
        EditorialBrief with full intelligence output.
        """
        run_id = run_id or f"run-{uuid.uuid4().hex[:8]}"
        brief_id = f"brief-{uuid.uuid4().hex[:8]}"
        chapters = chapters or []

        # Check governance gates
        verdict, reason = self._gatekeeper.check_preconditions(
            spec_locked=spec_locked,
            qa_passed=qa_passed,
        )

        governance_metadata: dict[str, Any] = {
            "gate_verdict": verdict.value,
            "gate_reason": reason,
            "spec_locked": spec_locked,
            "qa_passed": qa_passed,
            "generated_by": "EditorialIntelligenceEngine",
            "version": "1.0.0",
        }

        if verdict == GateVerdict.blocked:
            # Return a minimal brief with governance block
            brief = EditorialBrief(
                brief_id=brief_id,
                run_id=run_id,
                manuscript_title=manuscript_title,
                overall_quality_score=0.0,
                governance_metadata=governance_metadata,
            )
            self._briefs.append(brief)
            return brief

        # Compute word and chapter counts
        total_words = sum(len(ch.get("text", "").split()) for ch in chapters)
        chapter_count = len(chapters)

        # Run style analysis
        style_score = self._style_analyzer.analyze_chapters(
            chapters, style_guide, run_id=run_id
        )

        # Generate narrative analysis via AI
        narrative_result = self._run_narrative_analysis(
            chapters=chapters,
            qa_results=qa_results or {},
            revision_results=revision_results or {},
            style_score=style_score,
            run_id=run_id,
        )

        # Build findings from all sources
        all_findings = list(style_score.findings)
        all_findings.extend(narrative_result.get("findings", []))

        # Generate editorial decisions (logged to decision_log as side effect)
        self._generate_decisions(
            findings=all_findings,
            run_id=run_id,
            spec_locked=spec_locked,
            qa_passed=qa_passed,
        )

        # Compute overall quality score
        scores = [
            style_score.overall_score,
            narrative_result.get("engagement_score", 0.75),
            narrative_result.get("structure_score", 0.75),
            narrative_result.get("character_depth_score", 0.75),
        ]
        overall_score = sum(scores) / len(scores) if scores else 0.0

        brief = EditorialBrief(
            brief_id=brief_id,
            run_id=run_id,
            manuscript_title=manuscript_title,
            overall_quality_score=round(overall_score, 4),
            strengths=narrative_result.get("strengths", []),
            weaknesses=narrative_result.get("weaknesses", []),
            recommendations=narrative_result.get("recommendations", []),
            style_score=style_score,
            findings=all_findings,
            qa_summary=qa_results or {},
            revision_summary=revision_results or {},
            word_count=total_words,
            chapter_count=chapter_count,
            governance_metadata=governance_metadata,
        )

        self._briefs.append(brief)
        return brief

    def generate_narrative_report(
        self,
        *,
        run_id: str = "",
        chapters: list[dict[str, str]] | None = None,
        qa_results: dict[str, Any] | None = None,
        spec_locked: bool = True,
    ) -> NarrativeIntelligenceReport:
        """Generate a narrative intelligence report.

        Aggregates QA, continuity, and editorial signals into a structured
        report with scores across multiple narrative dimensions.
        """
        run_id = run_id or f"run-{uuid.uuid4().hex[:8]}"
        report_id = f"narr-{uuid.uuid4().hex[:8]}"
        chapters = chapters or []

        # Check governance
        verdict, _ = self._gatekeeper.check_preconditions(spec_locked=spec_locked)
        if verdict == GateVerdict.blocked:
            return NarrativeIntelligenceReport(
                report_id=report_id,
                run_id=run_id,
                narrative_health_score=0.0,
                continuity_score=0.0,
                engagement_score=0.0,
                structure_score=0.0,
                character_depth_score=0.0,
            )

        # Run narrative analysis
        analysis = self._run_narrative_analysis(
            chapters=chapters,
            qa_results=qa_results or {},
            revision_results={},
            style_score=None,
            run_id=run_id,
        )

        # Build findings
        findings: list[EditorialFinding] = analysis.get("findings", [])

        # Generate decisions
        decisions = self._generate_decisions(
            findings=findings,
            run_id=run_id,
            spec_locked=spec_locked,
        )

        continuity_score = float(analysis.get("continuity_score", 0.75))
        engagement_score = float(analysis.get("engagement_score", 0.75))
        structure_score = float(analysis.get("structure_score", 0.75))
        character_depth = float(analysis.get("character_depth_score", 0.75))

        health_score = (
            continuity_score * 0.25
            + engagement_score * 0.25
            + structure_score * 0.25
            + character_depth * 0.25
        )

        return NarrativeIntelligenceReport(
            report_id=report_id,
            run_id=run_id,
            narrative_health_score=round(health_score, 4),
            continuity_score=continuity_score,
            engagement_score=engagement_score,
            structure_score=structure_score,
            character_depth_score=character_depth,
            tension_arc_analysis=analysis.get("tension_arc", {}),
            theme_tracking=analysis.get("theme_tracking", {}),
            pacing_analysis=analysis.get("pacing_analysis", {}),
            editorial_findings=findings,
            decisions=decisions,
        )

    def persist_brief(self, brief: EditorialBrief, output_dir: Path) -> Path:
        """Persist an editorial brief to disk as JSON."""
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"{brief.brief_id}.json"
        path.write_text(
            brief.model_dump_json(indent=2),
            encoding="utf-8",
        )
        return path

    def persist_report(
        self, report: NarrativeIntelligenceReport, output_dir: Path
    ) -> Path:
        """Persist a narrative intelligence report to disk."""
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"{report.report_id}.json"
        path.write_text(
            report.model_dump_json(indent=2),
            encoding="utf-8",
        )
        return path

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _run_narrative_analysis(
        self,
        *,
        chapters: list[dict[str, str]],
        qa_results: dict[str, Any],
        revision_results: dict[str, Any],
        style_score: StyleConsistencyScore | None,
        run_id: str,
    ) -> dict[str, Any]:
        """Run AI-powered narrative analysis and return parsed results."""
        # Build chapter summaries
        summaries = []
        for ch in chapters:
            num = ch.get("chapter_number", "?")
            text = ch.get("text", "")
            word_count = len(text.split())
            sample = text[:NARRATIVE_ANALYSIS_SAMPLE_LENGTH] if text else "(empty)"
            summaries.append(f"Chapter {num} ({word_count} words): {sample}")

        chapters_summary = "\n".join(summaries) if summaries else "No chapters provided."

        qa_text = json.dumps(qa_results, default=str) if qa_results else "No QA data."
        revision_text = (
            json.dumps(revision_results, default=str) if revision_results else "No revision data."
        )
        style_text = (
            json.dumps(style_score.model_dump(), default=str)
            if style_score
            else "No style analysis."
        )

        record = self._executor.run_stage(
            stage_config=StageConfig(
                stage_name="editorial_narrative_analysis",
                model_id=self._executor.config.default_model,
                prompt_id="editorial_narrative_analysis",
                temperature=0.3,
                max_tokens=3072,
                output_parser="json",
            ),
            variables={
                "chapters_summary": chapters_summary,
                "qa_results": qa_text,
                "revision_results": revision_text,
                "style_analysis": style_text,
                "chapter_count": str(len(chapters)),
            },
            run_id=run_id,
        )

        return self._parse_narrative_result(record.output_payload, record.parsed_result)

    def _parse_narrative_result(
        self, raw_text: str, parsed: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Parse narrative analysis AI output into structured data."""
        data = parsed
        if data is None:
            try:
                data = json.loads(raw_text)
            except (json.JSONDecodeError, TypeError):
                data = {}

        if not isinstance(data, dict):
            data = {}

        # Parse findings from raw data
        findings: list[EditorialFinding] = []
        raw_findings = data.get("findings", [])
        for i, f in enumerate(raw_findings):
            if isinstance(f, dict):
                try:
                    cat = EditorialCategory(f.get("category", "structure"))
                except ValueError:
                    cat = EditorialCategory.structure
                try:
                    sev = EditorialSeverity(f.get("severity", "info"))
                except ValueError:
                    sev = EditorialSeverity.info
                findings.append(
                    EditorialFinding(
                        finding_id=f.get("finding_id", f"narr-{i}"),
                        category=cat,
                        severity=sev,
                        title=f.get("title", "Narrative finding"),
                        description=f.get("description", ""),
                        evidence=f.get("evidence", ""),
                        location=f.get("location", ""),
                        recommendation=f.get("recommendation", ""),
                    )
                )

        result = dict(data)
        result["findings"] = findings
        return result

    def _generate_decisions(
        self,
        *,
        findings: list[EditorialFinding],
        run_id: str,
        spec_locked: bool = True,
        qa_passed: bool = False,
    ) -> list[EditorialDecision]:
        """Generate governed editorial decisions from findings."""
        decisions: list[EditorialDecision] = []
        current_auto_count = self._decision_log.count_auto_applied(run_id)

        for finding in findings:
            # Map finding severity to confidence
            confidence_map = {
                EditorialSeverity.critical: 0.95,
                EditorialSeverity.high: 0.85,
                EditorialSeverity.medium: 0.70,
                EditorialSeverity.low: 0.55,
                EditorialSeverity.info: 0.40,
            }
            confidence = confidence_map.get(finding.severity, 0.5)

            decision_type, verdict, rationale = self._gatekeeper.evaluate_decision(
                category=finding.category,
                confidence=confidence,
                spec_locked=spec_locked,
                qa_passed=qa_passed,
                current_auto_count=current_auto_count,
            )

            decision = EditorialDecision(
                decision_id=f"dec-{uuid.uuid4().hex[:8]}",
                run_id=run_id,
                decision_type=decision_type,
                category=finding.category,
                action=finding.recommendation or f"Address: {finding.title}",
                rationale=rationale,
                gate_verdict=verdict,
                evidence=[finding.evidence] if finding.evidence else [],
                affected_targets=[finding.location] if finding.location else [],
            )

            self._decision_log.log(decision)
            decisions.append(decision)

            if decision_type == DecisionType.auto_applied:
                current_auto_count += 1

        return decisions


# ---------------------------------------------------------------------------
# Narrative Graph Loader (WS-8B)
# ---------------------------------------------------------------------------

_NARRATIVE_GRAPH_PATH = (
    Path(__file__).resolve().parents[2]
    / "libraries"
    / "editorial_packs"
    / "narrative_graph"
    / "NG-INTERACTION-MOTIFS-V1.json"
)


def load_narrative_graph() -> dict:
    """Load narrative interaction-motif graph for narrative analysis.

    Returns the parsed JSON dict, or an empty dict if the file
    is missing or cannot be read.
    """
    if not _NARRATIVE_GRAPH_PATH.exists():
        logger.warning(
            "Narrative graph not found at %s — returning empty dict.",
            _NARRATIVE_GRAPH_PATH,
        )
        return {}
    try:
        with open(_NARRATIVE_GRAPH_PATH, encoding="utf-8") as fh:
            return json.load(fh)
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Failed to load narrative graph: %s", exc)
        return {}
