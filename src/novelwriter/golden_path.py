"""MVP Golden Path — canonical end-to-end pipeline for NovelWriter.

This module implements the one true backend path that proves
the product is real: seed → normalize → concept → evaluate →
spec → validate → lock → plan → draft → continuity → QA → export.

Usage::

    from novelwriter.golden_path import GoldenPathRunner, GoldenPathInput

    result = GoldenPathRunner().run(GoldenPathInput(seed_idea="A cartographer who ..."))

Every stage produces real, inspectable artifacts.
"""

from __future__ import annotations

import json
import logging
import os
import secrets
from collections.abc import Callable
from datetime import UTC, date, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from novelwriter.ai import AIExecutor
from novelwriter.ai.models import AILayerConfig, AIMode, StageConfig
from novelwriter.artifacts import EvalReport
from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    ChapterDraft,
    ChapterOutline,
    ChapterPlan,
    CharacterProfile,
    CommercialPositioning,
    ConceptPacket,
    ContinuityEntity,
    ContinuityLedger,
    ContinuityPlan,
    DraftBundle,
    ExportBundle,
    NovelSpec,
    PlanningArtifact,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
    QaCheckResult,
    QaResults,
    ResearchPacket,
    ResearchSource,
    RevisionLog,
    SeedPacket,
    SettingPlan,
    SetupPayoff,
    StoryArchitecture,
    StyleControls,
    TimelineEvent,
    TropeBundle,
)
from novelwriter.pipeline_analytics import PipelineAnalytics
from novelwriter.semantic_overrides import fallback_characters, fallback_setting, fallback_themes

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _today() -> date:
    return date.today()


def _now_iso() -> str:
    return datetime.now(tz=UTC).isoformat()


def _metadata(
    prefix: str,
    artifact_type: str,
    summary: str,
    *,
    status: ArtifactStatus = ArtifactStatus.active,
    depends_on: list[str] | None = None,
    tags: list[str] | None = None,
    source: ProvenanceSource = ProvenanceSource.generated,
) -> BaseMetadata:
    today = _today()
    return BaseMetadata(
        id=_make_id(prefix),
        type=artifact_type,
        status=status,
        version="v1.0",
        created=today,
        updated=today,
        depends_on=depends_on or [],
        tags=tags or [artifact_type],
        provenance=Provenance(source=source, rights=ProvenanceRights.owned),
        summary=summary,
    )


def _require_child_doc(child_docs: dict[str, Any] | None, key: str) -> Any | None:
    """Return a child document by key.

    Runtime rule:
    - If *child_docs* is absent/empty, caller is in legacy mode and may read inline spec fields.
    - If *child_docs* is present, the requested document must exist; no inline fallback.
    """
    if not child_docs:
        return None
    if key not in child_docs or child_docs[key] is None:
        raise ValueError(
            f"Missing required child document '{key}' for governed runtime. "
            "Inline spec fallback is not permitted once child documents exist."
        )
    return child_docs[key]


def _is_child_governed_spec(spec: NovelSpec) -> bool:
    """Return True when the spec declares any authoritative child documents."""
    return bool(spec.child_document_summaries)


def _require_governed_child_docs(
    spec: NovelSpec,
    child_docs: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """Fail closed when a child-governed spec is executed without child docs."""
    if _is_child_governed_spec(spec) and not child_docs:
        raise RuntimeError(
            "Child-governed Blueprint cannot execute without child-document inputs. "
            "Inline shell fields are not runtime authority."
        )
    return child_docs


def _ensure_governed_runtime_docs(child_docs: dict[str, Any]) -> dict[str, Any]:
    """Validate that core governed-runtime child documents are all present."""
    required = (
        "market_positioning",
        "story_structure",
        "character_document",
        "world_setting",
        "chapter_outline_document",
    )
    missing = [doc for doc in required if doc not in child_docs or child_docs[doc] is None]
    if missing:
        raise RuntimeError(
            "Blueprint migration incomplete: missing required child documents: "
            + ", ".join(missing)
            + ". Governed runtime will not continue in a half-migrated authority state."
        )
    return child_docs


# ---------------------------------------------------------------------------
# Style presets
# ---------------------------------------------------------------------------


class StylePreset(StrEnum):
    """Pre-configured style palettes for quick selection."""

    literary = "literary"
    thriller = "thriller"
    romance = "romance"
    fantasy = "fantasy"
    scifi = "scifi"
    default = "default"


_STYLE_PARAMS: dict[str, dict[str, float]] = {
    "literary": {
        "tone": 0.3,
        "diction": 0.7,
        "rhythm": 0.6,
        "narration_distance": 0.4,
        "content_intensity": 0.3,
    },
    "thriller": {
        "tone": 0.5,
        "diction": 0.4,
        "rhythm": 0.8,
        "narration_distance": 0.6,
        "content_intensity": 0.7,
    },
    "romance": {
        "tone": 0.3,
        "diction": 0.5,
        "rhythm": 0.5,
        "narration_distance": 0.3,
        "content_intensity": 0.4,
    },
    "fantasy": {
        "tone": 0.4,
        "diction": 0.6,
        "rhythm": 0.5,
        "narration_distance": 0.5,
        "content_intensity": 0.5,
    },
    "scifi": {
        "tone": 0.5,
        "diction": 0.6,
        "rhythm": 0.7,
        "narration_distance": 0.6,
        "content_intensity": 0.5,
    },
    "default": {
        "tone": 0.5,
        "diction": 0.5,
        "rhythm": 0.5,
        "narration_distance": 0.5,
        "content_intensity": 0.5,
    },
}


# ---------------------------------------------------------------------------
# Golden Path Input contract
# ---------------------------------------------------------------------------


class GoldenPathInput(BaseModel):
    """The minimum required user inputs for the MVP Golden Path.

    Only ``seed_idea`` is required.  Everything else has sensible defaults.
    """

    model_config = ConfigDict(extra="forbid")

    seed_idea: str = Field(
        min_length=10,
        description="Core story idea / premise (minimum 10 characters).",
    )
    title: str = Field(
        default="Untitled Novel",
        description="Working title for the project.",
    )
    inspiration_text: str = Field(
        default="",
        description="Optional research or inspiration notes (free text).",
    )
    genre: str = Field(
        default="Literary Fiction",
        description="Primary genre label.",
    )
    style_preset: StylePreset = Field(
        default=StylePreset.default,
        description="Quick-select style palette.",
    )
    target_word_count: int = Field(
        default=60000,
        ge=10000,
        le=200000,
        description="Total target word count for the novel.",
    )
    chapter_count: int = Field(
        default=12,
        ge=3,
        le=60,
        description="Number of chapters.",
    )
    use_ai_spec_builder: bool = Field(
        default=False,
        description="Use the AI-driven spec builder instead of procedural generation.",
    )
    use_ai_drafting: bool = Field(
        default=False,
        description="Use AI-driven chapter drafting instead of procedural template generation.",
    )
    enable_revision: bool = Field(
        default=False,
        description="Enable automated multi-pass revision when QA fails.",
    )
    max_revision_cycles: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Maximum number of revision cycles (1-10).",
    )
    enable_enhanced_qa: bool = Field(
        default=False,
        description="Use full EvalHarness-backed QA gate with 17 narrative evaluators.",
    )
    narrative_pass_threshold: float = Field(
        default=0.6,
        ge=0.0,
        le=1.0,
        description="Minimum narrative quality score (0.0-1.0) for enhanced QA to pass.",
    )


# ---------------------------------------------------------------------------
# Stage result models
# ---------------------------------------------------------------------------


class StageStatus(StrEnum):
    success = "success"
    failed = "failed"


class StageResult(BaseModel):
    """Result of a single pipeline stage."""

    model_config = ConfigDict(extra="forbid")

    stage: str
    status: StageStatus
    artifact_ids: list[str] = Field(default_factory=list)
    summary: str = ""
    error: str | None = None
    duration_ms: int = 0


class ConceptCandidate(BaseModel):
    """A candidate concept with evaluation scores."""

    model_config = ConfigDict(extra="forbid")

    concept: ConceptPacket
    scores: dict[str, float] = Field(default_factory=dict)
    total_score: float = 0.0
    selection_reason: str = ""


class GoldenPathResult(BaseModel):
    """Complete result of a Golden Path run."""

    model_config = ConfigDict(extra="forbid")

    run_id: str
    input: GoldenPathInput
    stages: list[StageResult]
    seed_packet_id: str | None = None
    research_packet_id: str | None = None
    concept_candidates: list[ConceptCandidate] = Field(default_factory=list)
    selected_concept_id: str | None = None
    spec_id: str | None = None
    spec_locked: bool = False
    planning: PlanningArtifact | None = None
    draft: DraftBundle | None = None
    continuity_ledger_id: str | None = None
    qa_results_id: str | None = None
    qa_passed: bool | None = None
    revision_log: RevisionLog | None = None
    revision_applied: bool = False
    export: ExportBundle | None = None
    success: bool = False
    error: str | None = None
    analytics_degraded: bool = Field(
        default=False,
        description="True if analytics recording failed or degraded during the run.",
    )
    analytics_error: str | None = Field(
        default=None,
        description="Error message from analytics recording if it failed.",
    )


class PreparedConceptRun(BaseModel):
    """Paused Golden Path state after concept evaluation, before human greenlight."""

    model_config = ConfigDict(extra="forbid")

    run_id: str
    input: GoldenPathInput
    stages: list[StageResult]
    seed: SeedPacket
    research: ResearchPacket
    concept_candidates: list[ConceptCandidate]
    auto_selected_concept_id: str | None = None
    seed_fidelity_trace: dict[str, Any] = Field(default_factory=dict)


class PreparedSpecRun(BaseModel):
    """Paused Golden Path state after spec build/validation, before user review + lock.

    This is the second human decision gate in the Golden Path.  The user
    reviews the generated spec, optionally edits it, and then explicitly
    locks it to proceed with planning/drafting.
    """

    model_config = ConfigDict(extra="forbid")

    run_id: str
    input: GoldenPathInput
    stages: list[StageResult]
    seed: SeedPacket
    research: ResearchPacket
    concept_candidates: list[ConceptCandidate]
    selected_concept_id: str
    spec: NovelSpec
    spec_valid: bool
    spec_issues: list[str] = Field(default_factory=list)
    # Optional project identity.  When set, the export gate checks governance
    # readiness against this project.  Never substituted from run_id.
    project_id: str | None = None


# ---------------------------------------------------------------------------
# Stage implementations
# ---------------------------------------------------------------------------


class InputNormalizer:
    """Stage 1-2: Accept user input and normalize into structured packets."""

    def normalize(self, user_input: GoldenPathInput) -> tuple[SeedPacket, ResearchPacket]:
        """Convert raw user input into a SeedPacket and ResearchPacket."""
        # Extract themes from the seed idea (simple heuristic)
        themes = self._extract_themes(user_input.seed_idea)
        characters = self._extract_characters(user_input.seed_idea)
        setting = self._extract_setting(user_input.seed_idea, user_input.genre)

        seed = SeedPacket(
            metadata=_metadata(
                "PKT",
                "seed_packet",
                f"Seed packet for '{user_input.title}'",
                source=ProvenanceSource.user,
            ),
            title=user_input.title,
            premise=user_input.seed_idea,
            content_summary=user_input.seed_idea[:200],
            themes=themes,
            characters=characters,
            setting=setting,
            source_notes="Golden Path input normalization.",
            extraction_notes=f"Auto-extracted from seed idea. Genre: {user_input.genre}.",
        )

        # Build research packet from inspiration text or provide defaults
        if user_input.inspiration_text.strip():
            sources = [
                ResearchSource(
                    title="User Inspiration Notes",
                    source_type="user_input",
                    citation="User-provided inspiration text",
                    notes=user_input.inspiration_text[:500],
                )
            ]
            findings = [user_input.inspiration_text[:300]]
        else:
            sources = [
                ResearchSource(
                    title="Genre Conventions",
                    source_type="internal",
                    citation="NovelWriter genre database",
                    notes=f"Standard conventions for {user_input.genre}.",
                )
            ]
            findings = [f"Standard {user_input.genre} conventions apply."]

        research = ResearchPacket(
            metadata=_metadata(
                "PKT",
                "research_packet",
                f"Research packet for '{user_input.title}'",
                depends_on=[seed.metadata.id],
                source=ProvenanceSource.generated,
            ),
            research_questions=[
                f"What are the key conventions of {user_input.genre}?",
                f"What makes a compelling premise around: {user_input.seed_idea[:80]}?",
            ],
            sources=sources,
            key_findings=findings,
            citations=[s.citation for s in sources],
        )

        return seed, research

    @staticmethod
    def _extract_themes(seed_idea: str) -> list[str]:
        """Simple keyword-based theme extraction."""
        theme_keywords = {
            "love": "love",
            "war": "conflict",
            "death": "mortality",
            "power": "power",
            "family": "family",
            "betrayal": "betrayal",
            "discover": "discovery",
            "secret": "secrets",
            "time": "time",
            "memory": "memory",
            "identity": "identity",
            "survival": "survival",
            "trust": "trust",
            "fear": "fear",
            "hope": "hope",
            "isolation": "isolation",
            "freedom": "freedom",
            "justice": "justice",
            "revenge": "revenge",
            "loss": "loss",
        }
        lower = seed_idea.lower()
        themes = [v for k, v in theme_keywords.items() if k in lower]
        return themes if themes else fallback_themes(seed_idea)

    @staticmethod
    def _extract_characters(seed_idea: str) -> list[str]:
        """Extract likely character references from the seed idea."""
        # Look for proper nouns or role references
        role_words = [
            "detective",
            "scientist",
            "artist",
            "teacher",
            "doctor",
            "soldier",
            "captain",
            "queen",
            "king",
            "prince",
            "princess",
            "wizard",
            "thief",
            "merchant",
            "farmer",
            "writer",
            "cartographer",
            "explorer",
            "pilot",
            "engineer",
            "professor",
            "child",
            "orphan",
            "stranger",
            "woman",
            "man",
            "girl",
            "boy",
            "mother",
            "father",
        ]
        lower = seed_idea.lower()
        found = [w.title() for w in role_words if w in lower]
        return found if found else fallback_characters(seed_idea)

    @staticmethod
    def _extract_setting(seed_idea: str, genre: str) -> str:
        """Derive a setting description from the seed and genre."""
        setting_words = {
            "city": "Urban cityscape",
            "forest": "Dense forest landscape",
            "ocean": "Maritime setting",
            "space": "Deep space",
            "island": "Island locale",
            "mountain": "Mountainous terrain",
            "desert": "Desert landscape",
            "village": "Small village",
            "castle": "Castle and surrounding lands",
            "school": "Academic institution",
            "hospital": "Medical facility",
            "lighthouse": "Coastal lighthouse",
        }
        lower = seed_idea.lower()
        for k, v in setting_words.items():
            if k in lower:
                return v
        return fallback_setting(seed_idea, genre)


class ConceptGenerator:
    """Stage 3: Generate concept candidates from seed and research."""

    def generate(
        self, seed: SeedPacket, research: ResearchPacket, genre: str, count: int = 3
    ) -> list[ConceptPacket]:
        """Produce *count* concept candidates from the seed and research."""
        concepts: list[ConceptPacket] = []

        variations = self._make_variations(seed, research, genre, count)

        for i, var in enumerate(variations):
            concept = ConceptPacket(
                metadata=_metadata(
                    "CPT",
                    "concept_packet",
                    f"Concept candidate {i + 1}: {var['angle']}",
                    depends_on=[seed.metadata.id, research.metadata.id],
                ),
                logline=var["logline"],
                pitch=var["pitch"],
                target_audience=var["audience"],
                reader_promise=var["promise"],
                trope_bundle=TropeBundle(
                    must=var["tropes_must"],
                    prefer=var["tropes_prefer"],
                    avoid=var["tropes_avoid"],
                ),
                differentiation=var["differentiation"],
                recommended_style_palette_id=_make_id("STYLE"),
                risk_flags=var["risk_flags"],
            )
            concepts.append(concept)

        return concepts

    @staticmethod
    def _make_variations(
        seed: SeedPacket, research: ResearchPacket, genre: str, count: int
    ) -> list[dict[str, Any]]:
        """Create distinct concept variations from the seed material."""
        premise = seed.premise
        themes = seed.themes
        characters = seed.characters
        setting = seed.setting
        findings = research.key_findings

        # Generate three distinct angles
        angles = [
            {
                "angle": "Character-driven",
                "logline": (
                    f"When {characters[0] if characters else 'a protagonist'} "
                    f"confronts an impossible choice, the truth about "
                    f"{themes[0] if themes else 'their world'} threatens everything "
                    f"they thought they knew."
                ),
                "pitch": (
                    f"A {genre.lower()} exploration of {', '.join(themes[:2])} "
                    f"set in {setting}. {premise[:100]}"
                ),
                "audience": f"Adult {genre.lower()} readers",
                "promise": (
                    "A deeply personal story about "
                    f"{themes[0] if themes else 'seed-linked consequences'}"
                    " that will keep you thinking long after the last page."
                ),
                "tropes_must": [f"{genre.lower()} conventions"],
                "tropes_prefer": ["unreliable narrator", "ticking clock"],
                "tropes_avoid": ["deus ex machina"],
                "differentiation": (
                    f"Focus on inner conflict and "
                    f"{themes[0] if themes else 'character growth'}."
                ),
                "risk_flags": [],
            },
            {
                "angle": "Plot-driven",
                "logline": (
                    f"In {setting}, a chain of escalating events forces "
                    f"{characters[0] if characters else 'an unlikely hero'} to "
                    f"uncover a secret that could change everything."
                ),
                "pitch": (
                    f"A tightly-plotted {genre.lower()} with relentless momentum. "
                    f"{findings[0][:100] if findings else 'High-concept premise.'}"
                ),
                "audience": f"Mainstream {genre.lower()} enthusiasts",
                "promise": "A page-turner that keeps you guessing until the final twist.",
                "tropes_must": ["escalating stakes"],
                "tropes_prefer": ["red herring", "dual timeline"],
                "tropes_avoid": ["info dump", "Mary Sue"],
                "differentiation": "Breakneck pacing with earned reveals.",
                "risk_flags": ["complexity management"],
            },
            {
                "angle": "Theme-driven",
                "logline": (
                    "A meditation on "
                    + (
                        " and ".join(themes[:2])
                        if len(themes) >= 2
                        else themes[0] if themes else "the seed-linked core conflict"
                    )
                    + ", told through the lens of "
                    f"{characters[0] if characters else 'a memorable protagonist'}'s "
                    f"journey in {setting}."
                ),
                "pitch": (
                    f"Literary {genre.lower()} that explores what it means to "
                    f"live with {themes[0] if themes else 'uncertainty'}. "
                    f"Atmospheric, resonant, and emotionally precise."
                ),
                "audience": f"Literary {genre.lower()} readers, book-club audiences",
                "promise": (
                    f"A story that illuminates {themes[0] if themes else 'the human experience'} "
                    "with unforgettable clarity."
                ),
                "tropes_must": ["thematic resonance"],
                "tropes_prefer": ["symbolic imagery", "parallel narratives"],
                "tropes_avoid": ["gratuitous shock"],
                "differentiation": "Thematic depth over plot mechanics.",
                "risk_flags": ["pacing risk for commercial audiences"],
            },
        ]
        return angles[:count]


class ConceptEvaluator:
    """Stage 4: Evaluate and shortlist concepts, selecting the best one."""

    # Scoring dimensions and their weights
    DIMENSIONS = {
        "premise_clarity": 0.25,
        "audience_fit": 0.20,
        "differentiation": 0.20,
        "execution_feasibility": 0.20,
        "risk_profile": 0.15,
    }

    # Scoring thresholds
    MIN_LOGLINE_LENGTH = 20
    IDEAL_LOGLINE_LENGTH = 120
    MIN_CLARITY_SCORE = 0.3
    MIN_AUDIENCE_LENGTH = 10
    HIGH_AUDIENCE_SCORE = 0.8
    LOW_AUDIENCE_SCORE = 0.5
    MIN_DIFF_LENGTH = 10
    IDEAL_DIFF_LENGTH = 80
    MIN_DIFF_SCORE = 0.3
    RISK_PENALTY = 0.2
    MIN_FEASIBILITY_SCORE = 0.3
    BASE_RISK_SCORE = 0.5
    AVOID_BONUS = 0.15

    def evaluate(self, candidates: list[ConceptPacket]) -> list[ConceptCandidate]:
        """Score all candidates and return them ranked best-first."""
        scored: list[ConceptCandidate] = []

        for concept in candidates:
            scores = self._score(concept)
            total = sum(scores[dim] * weight for dim, weight in self.DIMENSIONS.items())
            scored.append(
                ConceptCandidate(
                    concept=concept,
                    scores=scores,
                    total_score=round(total, 3),
                    selection_reason="",
                )
            )

        # Sort descending by total score
        scored.sort(key=lambda c: c.total_score, reverse=True)

        # Tag the winner
        if scored:
            scored[0] = scored[0].model_copy(
                update={"selection_reason": "Highest composite score across all dimensions."}
            )

        return scored

    def select(self, ranked: list[ConceptCandidate]) -> ConceptCandidate:
        """Deterministically select the best concept."""
        if not ranked:
            raise ValueError("No concept candidates to select from.")
        return ranked[0]

    def _score(self, concept: ConceptPacket) -> dict[str, float]:
        """Rule-based scoring of a concept across all dimensions."""
        scores: dict[str, float] = {}

        # Premise clarity: logline length and structure
        logline_len = len(concept.logline)
        scores["premise_clarity"] = (
            min(1.0, logline_len / self.IDEAL_LOGLINE_LENGTH)
            if logline_len > self.MIN_LOGLINE_LENGTH
            else self.MIN_CLARITY_SCORE
        )

        # Audience fit: target audience specificity
        audience_len = len(concept.target_audience)
        scores["audience_fit"] = (
            self.HIGH_AUDIENCE_SCORE
            if audience_len > self.MIN_AUDIENCE_LENGTH
            else self.LOW_AUDIENCE_SCORE
        )

        # Differentiation: length and specificity
        diff_len = len(concept.differentiation)
        scores["differentiation"] = (
            min(1.0, diff_len / self.IDEAL_DIFF_LENGTH)
            if diff_len > self.MIN_DIFF_LENGTH
            else self.MIN_DIFF_SCORE
        )

        # Execution feasibility: inversely related to risk flags
        risk_count = len(concept.risk_flags)
        scores["execution_feasibility"] = max(
            self.MIN_FEASIBILITY_SCORE,
            1.0 - (risk_count * self.RISK_PENALTY),
        )

        # Risk profile: based on trope avoid list size
        avoid_count = len(concept.trope_bundle.avoid)
        scores["risk_profile"] = min(1.0, self.BASE_RISK_SCORE + avoid_count * self.AVOID_BONUS)

        return {k: round(v, 3) for k, v in scores.items()}


class SpecGenerator:
    """Stage 6: Generate a full NovelSpec from the selected concept."""

    def generate(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
        user_input: GoldenPathInput,
    ) -> NovelSpec:
        """Build a complete NovelSpec from the concept and original input."""
        chapter_count = user_input.chapter_count
        target_words = user_input.target_word_count
        genre = user_input.genre
        style_params = _STYLE_PARAMS.get(user_input.style_preset.value, _STYLE_PARAMS["default"])

        # Build character profiles from seed characters
        characters = []
        roles = ["protagonist", "antagonist", "ally", "mentor", "catalyst"]
        for i, char_name in enumerate(seed.characters[:5]):
            characters.append(
                CharacterProfile(
                    character_id=_make_id("CHAR"),
                    name=char_name,
                    role=roles[i] if i < len(roles) else "supporting",
                    wants=(
                        "Central desire tied to "
                        f"{seed.themes[0] if seed.themes else 'the story'}"
                    ),
                    needs=(
                        "What they truly need: acceptance of "
                        f"{seed.themes[-1] if seed.themes else 'change'}"
                    ),
                    wound=(
                        "Past trauma related to " f"{seed.themes[0] if seed.themes else 'loss'}"
                    ),
                    arc=(
                        "Transformation from resistance to embracing "
                        f"{seed.themes[0] if seed.themes else 'truth'}"
                    ),
                )
            )

        # If no characters, provide a default protagonist
        if not characters:
            characters.append(
                CharacterProfile(
                    character_id=_make_id("CHAR"),
                    name=fallback_characters(seed.premise)[0],
                    role="protagonist",
                    wants="To resolve the central conflict",
                    needs="To understand themselves",
                    wound="A past they cannot escape",
                    arc="From denial to acceptance",
                )
            )

        # Generate act summaries from the story architecture
        prot_name = characters[0].name
        theme0 = seed.themes[0] if seed.themes else "the central conflict"
        act_summaries = [
            (
                f"Act 1 (Chapters 1-{chapter_count // 3}): "
                f"Setup — introduce {prot_name} in {seed.setting}. "
                f"Establish the premise: {seed.premise[:80]}."
            ),
            (
                f"Act 2 (Chapters {chapter_count // 3 + 1}"
                f"-{2 * chapter_count // 3}): Confrontation — "
                f"escalating stakes around {theme0}. "
                "Midpoint reversal changes everything."
            ),
            (
                f"Act 3 (Chapters {2 * chapter_count // 3 + 1}"
                f"-{chapter_count}): Resolution — "
                f"climax and denouement. {prot_name}'s arc completes."
            ),
        ]

        # Chapter targets
        chapter_targets = []
        for i in range(1, chapter_count + 1):
            if i == 1:
                chapter_targets.append(
                    f"Ch{i}: Hook — open with tension, introduce world and protagonist"
                )
            elif i <= chapter_count // 3:
                chapter_targets.append(f"Ch{i}: Setup — deepen character and stakes")
            elif i == chapter_count // 2:
                chapter_targets.append(f"Ch{i}: Midpoint — major reversal or revelation")
            elif i <= 2 * chapter_count // 3:
                chapter_targets.append(f"Ch{i}: Escalation — rising stakes, complications")
            elif i == chapter_count - 1:
                chapter_targets.append(f"Ch{i}: Climax — maximum tension and resolution")
            elif i == chapter_count:
                chapter_targets.append(f"Ch{i}: Denouement — emotional landing, loose ends")
            else:
                chapter_targets.append(f"Ch{i}: Deepening — advance subplots and tension")

        spec = NovelSpec(
            metadata=_metadata(
                "SPEC",
                "novel_spec",
                f"Novel Spec for '{user_input.title}'",
                depends_on=[concept.metadata.id],
                status=ArtifactStatus.draft,
            ),
            lock_status="unlocked",
            commercial_positioning=CommercialPositioning(
                genre=genre,
                subgenre=concept.trope_bundle.must[0] if concept.trope_bundle.must else genre,
                audience_segment=concept.target_audience,
                promise_statement=concept.reader_promise,
                trope_bundle=concept.trope_bundle,
                comps_shape=[f"Comp in {genre} space"],
                series_strategy="Standalone",
            ),
            story_architecture=StoryArchitecture(
                beat_model="3-act",
                act_summaries=act_summaries,
                midpoint_turn=(f"A revelation about {theme0} changes everything."),
                climax_design=(
                    f"{prot_name} faces the ultimate test of "
                    f"{seed.themes[0] if seed.themes else 'resolve'}."
                ),
                theme_statement=(
                    "A story about "
                    + (
                        " and ".join(seed.themes[:2])
                        if seed.themes
                        else "the seed-linked core conflict"
                    )
                    + "."
                ),
                twist_budget=2,
            ),
            characters=characters,
            setting_plan=SettingPlan(
                setting_overview=seed.setting,
                rules=[f"Consistent with {genre} conventions", "Internal logic must hold"],
                locations=[seed.setting, "Secondary location"],
            ),
            chapter_plan=ChapterPlan(
                chapter_count=chapter_count,
                target_word_count=target_words,
                chapter_targets=chapter_targets,
                pov_plan="Single POV" if len(characters) <= 2 else "Multiple POV",
                cliffhanger_cadence="Every 3 chapters",
            ),
            style_controls=StyleControls(
                palette_id=concept.recommended_style_palette_id,
                tone=style_params["tone"],
                diction=style_params["diction"],
                rhythm=style_params["rhythm"],
                narration_distance=style_params["narration_distance"],
                content_intensity=style_params["content_intensity"],
                banned_moves=["purple prose", "author mimicry"],
            ),
            continuity_plan=ContinuityPlan(
                canonical_facts=[
                    f"Story set in {seed.setting}",
                    f"Protagonist is {characters[0].name}" if characters else "Lead character TBD",
                ],
                setup_payoff_pairs=[f"{seed.themes[0] if seed.themes else 'mystery'} setup/payoff"],
                unresolved_threads=[
                    f"What drives {characters[0].name}?" if characters else "Central question"
                ],
            ),
            qa_expectations=[
                "No POV inconsistencies",
                "Continuity must hold across all chapters",
                f"Style controls respected (tone={style_params['tone']})",
                "No unresolved setups without payoffs",
            ],
        )

        return spec


class SpecValidator:
    """Stage 7: Validate a NovelSpec for completeness and coherence."""

    def validate(self, spec: NovelSpec) -> tuple[bool, list[str]]:
        """Return (is_valid, list_of_issues).  Empty issues list means valid."""
        issues: list[str] = []

        # Structural completeness
        if not spec.characters:
            issues.append("Spec has no characters defined.")
        if spec.chapter_plan.chapter_count < 3:
            issues.append("Spec requires at least 3 chapters.")
        if spec.chapter_plan.target_word_count < 10000:
            issues.append("Target word count is below minimum (10000).")
        if not spec.story_architecture.act_summaries:
            issues.append("No act summaries defined.")
        if not spec.commercial_positioning.genre:
            issues.append("Genre is missing.")

        # Coherence checks
        if len(spec.chapter_plan.chapter_targets) != spec.chapter_plan.chapter_count:
            issues.append(
                f"Chapter targets count ({len(spec.chapter_plan.chapter_targets)}) "
                f"does not match chapter count ({spec.chapter_plan.chapter_count})."
            )
        if not spec.continuity_plan.canonical_facts:
            issues.append("No canonical facts in continuity plan.")
        if not spec.qa_expectations:
            issues.append("No QA expectations defined.")

        # Character completeness
        for char in spec.characters:
            if not char.name or not char.role:
                issues.append(f"Character {char.character_id} is missing name or role.")

        return len(issues) == 0, issues


class SpecLocker:
    """Stage 8: Lock a validated spec — the critical control point."""

    def lock(self, spec: NovelSpec) -> NovelSpec:
        """Lock the spec, transitioning it from draft/unlocked to locked.

        Raises ValueError if the spec is already locked.
        """
        if spec.lock_status == "locked":
            raise ValueError(f"Spec {spec.metadata.id} is already locked.")

        locked = spec.model_copy(
            update={
                "lock_status": "locked",
                "metadata": spec.metadata.model_copy(
                    update={
                        "status": ArtifactStatus.locked,
                        "updated": _today(),
                    }
                ),
            },
        )
        return locked


class PlanningEngine:
    """Stage 9: Derive planning artifacts from a locked spec."""

    def plan(
        self,
        spec: NovelSpec,
        child_docs: dict[str, Any] | None = None,
    ) -> PlanningArtifact:
        """Generate chapter outlines and narrative beats from the locked spec.

        When *child_docs* is provided (Phase 5 runtime), substantive fields
        are read from extracted child documents rather than inline spec fields.
        Inline spec fields remain as the backward-compat fallback for legacy runs.
        """
        if spec.lock_status != "locked":
            raise ValueError("Cannot plan from an unlocked spec.")

        child_docs = _require_governed_child_docs(spec, child_docs)
        # Resolve runtime sources — child docs are authoritative for new runs.
        _child_outline = _require_child_doc(child_docs, "chapter_outline_document")
        _child_chars = _require_child_doc(child_docs, "character_document")
        _child_world = _require_child_doc(child_docs, "world_setting")

        chapter_count = (
            _child_outline.chapter_count
            if _child_outline is not None
            else spec.chapter_plan.chapter_count
        )
        target_words = (
            _child_outline.target_word_count
            if _child_outline is not None
            else spec.chapter_plan.target_word_count
        )
        chapter_targets = (
            _child_outline.chapter_targets
            if _child_outline is not None
            else spec.chapter_plan.chapter_targets
        )
        characters = _child_chars.characters if _child_chars is not None else spec.characters
        setting_overview = (
            _child_world.setting_overview
            if _child_world is not None
            else spec.setting_plan.setting_overview
        )

        words_per_chapter = target_words // chapter_count
        protagonist = characters[0] if characters else None
        pov_name = protagonist.name if protagonist else "Narrator"

        outlines: list[ChapterOutline] = []
        narrative_beats: list[str] = []

        for i in range(chapter_count):
            ch_num = i + 1
            ch_id = _make_id("CH")

            # Determine which act this chapter belongs to
            if ch_num <= chapter_count // 3:
                act = "Act 1"
                emotional_arc = "building tension"
            elif ch_num <= 2 * chapter_count // 3:
                act = "Act 2"
                emotional_arc = "escalating conflict"
            else:
                act = "Act 3"
                emotional_arc = "resolution"

            # Get the chapter target if available
            target_text = (
                chapter_targets[i]
                if i < len(chapter_targets)
                else f"Ch{ch_num}: Continue narrative"
            )

            outline = ChapterOutline(
                chapter_id=ch_id,
                chapter_number=ch_num,
                title=f"Chapter {ch_num}",
                summary=f"{act} — {target_text}. "
                f"{'Introduce' if ch_num == 1 else 'Continue'} "
                f"{pov_name}'s journey through {setting_overview}.",
                pov_character=pov_name,
                word_count_target=words_per_chapter,
                key_events=[
                    f"Event {ch_num}.1: "
                    f"{'Opening hook' if ch_num == 1 else 'Scene progression'}",
                    f"Event {ch_num}.2: Character moment for {pov_name}",
                    f"Event {ch_num}.3: "
                    f"{'Cliffhanger' if ch_num % 3 == 0 else 'Transition to next chapter'}",
                ],
                emotional_arc=emotional_arc,
            )
            outlines.append(outline)
            narrative_beats.append(f"Beat {ch_num}: {act} — {emotional_arc} — {target_text}")

        arc_summary = (
            f"Three-act structure spanning {chapter_count} chapters. "
            f"Act 1 establishes {pov_name} and the premise. "
            f"Act 2 escalates through midpoint reversal. "
            f"Act 3 resolves through climax and denouement."
        )

        return PlanningArtifact(
            spec_id=spec.metadata.id,
            chapter_outlines=outlines,
            total_planned_words=target_words,
            arc_summary=arc_summary,
            narrative_beats=narrative_beats,
        )


class DraftingEngine:
    """Stage 10: Generate actual narrative content from planning artifacts."""

    def __init__(self) -> None:
        self.last_generation_mode = "template"
        self.last_requested_mode = "template"
        self.last_provider_mode = "disabled"
        self.last_template_fallback_chapters = 0

    def draft(
        self,
        spec: NovelSpec,
        planning: PlanningArtifact,
        *,
        use_ai_drafting: bool = False,
        run_id: str = "",
        child_docs: dict[str, Any] | None = None,
    ) -> DraftBundle:
        """Produce draft text for every chapter in the plan.

        When *child_docs* is provided (Phase 5 runtime), substantive fields
        are read from extracted child documents rather than inline spec fields.
        """
        if spec.lock_status != "locked":
            raise ValueError("Cannot draft from an unlocked spec.")

        child_docs = _require_governed_child_docs(spec, child_docs)
        _child_chars = _require_child_doc(child_docs, "character_document")
        _child_world = _require_child_doc(child_docs, "world_setting")

        characters = _child_chars.characters if _child_chars is not None else spec.characters
        setting = (
            _child_world.setting_overview
            if _child_world is not None
            else spec.setting_plan.setting_overview
        )

        chapters: list[ChapterDraft] = []
        protagonist = characters[0] if characters else None
        pov_name = protagonist.name if protagonist else "the protagonist"
        previous_context = ""
        ai_used = False
        template_fallback_chapters = 0
        self.last_requested_mode = "ai" if use_ai_drafting else "template"
        self.last_provider_mode = "disabled"

        for outline in planning.chapter_outlines:
            text = (
                self._generate_ai_chapter_text(
                    outline,
                    spec,
                    previous_context=previous_context,
                    run_id=run_id,
                    child_docs=child_docs,
                )
                if use_ai_drafting
                else None
            )
            if text:
                ai_used = True
            else:
                if use_ai_drafting:
                    template_fallback_chapters += 1
                text = self._generate_chapter_text(
                    outline, spec, pov_name, setting, child_docs=child_docs
                )
            chapters.append(
                ChapterDraft(
                    chapter_id=outline.chapter_id,
                    chapter_number=outline.chapter_number,
                    title=outline.title,
                    draft_text=text,
                    word_count=len(text.split()),
                )
            )
            previous_context = "\n\n".join(
                [
                    f"Chapter {outline.chapter_number}: {outline.title}",
                    outline.summary,
                    text[:1200],
                ]
            )

        total_words = sum(ch.word_count for ch in chapters)
        self.last_template_fallback_chapters = template_fallback_chapters
        if use_ai_drafting and ai_used and template_fallback_chapters == 0:
            self.last_generation_mode = "ai"
        elif use_ai_drafting and ai_used and template_fallback_chapters > 0:
            self.last_generation_mode = "ai_with_template_fallback"
        elif use_ai_drafting:
            self.last_generation_mode = "template_fallback_only"
        else:
            self.last_generation_mode = "template"
        return DraftBundle(
            spec_id=spec.metadata.id,
            chapters=chapters,
            total_word_count=total_words,
        )

    def _generate_ai_chapter_text(
        self,
        outline: ChapterOutline,
        spec: NovelSpec,
        *,
        previous_context: str,
        run_id: str,
        child_docs: dict[str, Any] | None = None,
    ) -> str | None:
        _child_outline = _require_child_doc(child_docs, "chapter_outline_document")
        total_chapters = (
            _child_outline.chapter_count
            if _child_outline is not None
            else spec.chapter_plan.chapter_count
        )
        mode = (
            AIMode.real
            if os.getenv("GITHUB_MODELS_TOKEN") or os.getenv("GITHUB_TOKEN")
            else AIMode.mock
        )
        self.last_provider_mode = mode.value
        executor = AIExecutor(
            AILayerConfig(
                mode=mode,
                persist_records=False,
            )
        )
        stage_config = StageConfig(
            stage_name="drafting",
            model_id="gpt-4o-mini",
            prompt_id="drafting",
        )
        record = executor.run_stage(
            stage_config=stage_config,
            variables={
                "chapter_outline": self._chapter_outline_prompt(outline),
                "previous_context": previous_context or "No previous chapters yet.",
                "style_guide": self._style_guide_prompt(spec, child_docs=child_docs),
                "chapter_number": str(outline.chapter_number),
                "total_chapters": str(total_chapters),
            },
            run_id=run_id,
        )
        text = record.output_payload.strip()
        if not text:
            return None
        return text

    @staticmethod
    def _chapter_outline_prompt(outline: ChapterOutline) -> str:
        key_events = ", ".join(outline.key_events) if outline.key_events else "None specified"
        return "\n".join(
            [
                f"Title: {outline.title}",
                f"Summary: {outline.summary}",
                f"POV: {outline.pov_character}",
                f"Target words: {outline.word_count_target}",
                f"Emotional arc: {outline.emotional_arc}",
                f"Key events: {key_events}",
            ]
        )

    @staticmethod
    def _style_guide_prompt(
        spec: NovelSpec,
        child_docs: dict[str, Any] | None = None,
    ) -> str:
        _child_mkt = _require_child_doc(child_docs, "market_positioning")
        _child_struct = _require_child_doc(child_docs, "story_structure")
        _child_world = _require_child_doc(child_docs, "world_setting")

        genre = _child_mkt.genre if _child_mkt is not None else spec.commercial_positioning.genre
        audience = (
            _child_mkt.audience_segment
            if _child_mkt is not None
            else spec.commercial_positioning.audience_segment
        )
        theme = (
            _child_struct.theme_statement
            if _child_struct is not None
            else spec.story_architecture.theme_statement
        )
        setting_overview = (
            _child_world.setting_overview
            if _child_world is not None
            else spec.setting_plan.setting_overview
        )

        runtime_controls = spec.runtime_controls
        return "\n".join(
            [
                f"Genre: {genre}",
                f"Audience: {audience}",
                f"Theme: {theme}",
                f"Setting: {setting_overview}",
                "Style preset ID: "
                f"{(runtime_controls.style_preset_id if runtime_controls else None) or 'default'}",
                f"Style palette ID: {spec.style_controls.palette_id}",
                f"Tone: {spec.style_controls.tone}",
                f"Diction: {spec.style_controls.diction}",
                f"Rhythm: {spec.style_controls.rhythm}",
                f"Narration distance: {spec.style_controls.narration_distance}",
                f"Content intensity: {spec.style_controls.content_intensity}",
                f"Banned moves: {', '.join(spec.style_controls.banned_moves)}",
            ]
        )

    def _generate_chapter_text(
        self,
        outline: ChapterOutline,
        spec: NovelSpec,
        pov_name: str,
        setting: str,
        child_docs: dict[str, Any] | None = None,
    ) -> str:
        """Generate narrative text for a single chapter.

        This produces real narrative content (not placeholders) using
        template-based generation that incorporates spec details.
        """
        ch_num = outline.chapter_number
        _child_outline = _require_child_doc(child_docs, "chapter_outline_document")
        _child_struct = _require_child_doc(child_docs, "story_structure")

        total_chapters = (
            _child_outline.chapter_count
            if _child_outline is not None
            else spec.chapter_plan.chapter_count
        )
        themes = (
            _child_struct.theme_statement
            if _child_struct is not None
            else spec.story_architecture.theme_statement
        )

        # Generate distinct content based on position in the story
        paragraphs: list[str] = []

        if ch_num == 1:
            paragraphs.extend(self._opening_chapter(pov_name, setting, themes, outline))
        elif ch_num == total_chapters:
            paragraphs.extend(self._closing_chapter(pov_name, setting, themes, outline))
        elif ch_num == total_chapters // 2:
            paragraphs.extend(
                self._midpoint_chapter(pov_name, setting, spec, outline, child_docs=child_docs)
            )
        else:
            paragraphs.extend(self._middle_chapter(pov_name, setting, themes, outline, ch_num))

        return "\n\n".join(paragraphs)

    @staticmethod
    def _opening_chapter(
        pov_name: str, setting: str, themes: str, outline: ChapterOutline
    ) -> list[str]:
        return [
            f"The morning {pov_name} arrived at {setting}, the air carried a weight that "
            f"had nothing to do with the weather. Something was about to change — not the "
            f"dramatic upheaval that stories promised, but the quiet kind that rewrites a "
            f"person from the inside out.",
            f"{pov_name} set down the worn leather bag and surveyed the surroundings. "
            f"Every surface told a story of neglect and waiting, as if the place itself had "
            f"been holding its breath for someone to arrive and make sense of things.",
            f'"I\'m here," {pov_name} said to no one in particular. The words sounded '
            f"smaller than expected, absorbed by the silence rather than breaking it.",
            f"There was work to do — the practical kind that keeps a mind from wandering "
            f"into dangerous territory. {pov_name} began with the simplest task: "
            f"making the space livable. But even in the mundane act of unpacking, the "
            f"sense persisted that this place held answers to questions not yet formed.",
            f"Outside, the landscape stretched in every direction with a patience that "
            f"felt almost deliberate. {setting} was not merely a backdrop; it was a "
            f"character in its own right, with moods and secrets and an unsettling "
            f"tendency to reveal things in its own time.",
            f"By evening, {pov_name} had established a fragile order — belongings "
            f"arranged, notes spread across the table, the beginning of a routine that "
            f"might hold against whatever was coming. {themes}. But for now, there was "
            f"only the lamplight and the sound of wind, and the growing certainty that "
            f"the real work had not yet begun.",
        ]

    @staticmethod
    def _closing_chapter(
        pov_name: str, setting: str, themes: str, outline: ChapterOutline
    ) -> list[str]:
        return [
            f"{pov_name} stood at the same threshold where this had all begun, but the "
            f"person standing there now was not the same one who had first crossed it. "
            f"The distance between then and now could not be measured in days or miles.",
            f"Everything that had happened — the revelations, the betrayals, the moments "
            f"of unexpected grace — had left marks that would never fully fade. But they "
            f"were marks of survival, not destruction. {pov_name} understood the difference now.",
            f'"It\'s finished," someone said — perhaps {pov_name}, perhaps the place itself. '
            f"The words carried finality without sadness, like the last note of a song that "
            f"had been worth hearing.",
            f"The truth about {themes.lower()} had turned out to be "
            f"both simpler and more complicated than anyone had expected. It was not a "
            f"riddle to be solved but a reality to be lived with.",
            f"{setting} looked different in the light of understanding. The shadows had "
            f"not disappeared, but they no longer held the same power. They were just "
            f"shadows — evidence of things standing between the light and the ground, "
            f"nothing more.",
            f"{pov_name} picked up the bag — lighter now, or perhaps it was the carrier "
            f"who had grown stronger — and stepped forward. Not into the unknown, not "
            f"into certainty, but into whatever came next. And for the first time, that "
            f"was enough.",
        ]

    @staticmethod
    def _midpoint_chapter(
        pov_name: str,
        setting: str,
        spec: NovelSpec,
        outline: ChapterOutline,
        child_docs: dict[str, Any] | None = None,
    ) -> list[str]:
        _child_struct = _require_child_doc(child_docs, "story_structure")
        midpoint = (
            _child_struct.midpoint_turn
            if _child_struct is not None
            else spec.story_architecture.midpoint_turn
        )
        return [
            f"Later, {pov_name} would try to identify the exact moment everything shifted. "
            f"It wasn't dramatic — no shattering glass, no thunder. Just a quiet "
            f"rearrangement of facts that changed the shape of everything.",
            f"The evidence had been there all along, hidden in plain sight like a pattern "
            f"in wallpaper that only becomes visible at the right angle. {midpoint}",
            f"{pov_name} sat with the knowledge for a long time, feeling it settle into "
            f"place like a key finding its lock. The implications cascaded outward — "
            f"every conversation replayed with new meaning, every decision reframed.",
            f'"How did I not see this?" But even as the question formed, {pov_name} knew '
            f"the answer. Some truths wait for the right moment to reveal themselves, and "
            f"no amount of cleverness can hurry them along.",
            "The choice that lay ahead was not between good and bad — that would have "
            "been simple. It was between two versions of the future, each with its own "
            "costs, its own losses, its own irreversible consequences.",
            f"For the first time since arriving at {setting}, {pov_name} felt the full "
            f"weight of what this journey demanded. Not courage — that was a word for "
            f"stories — but something harder: the willingness to act without knowing "
            f"if the action was right.",
        ]

    @staticmethod
    def _middle_chapter(
        pov_name: str, setting: str, themes: str, outline: ChapterOutline, ch_num: int
    ) -> list[str]:
        return [
            f"Chapter {ch_num} found {pov_name} deeper into the situation than comfort "
            f"allowed. The days had developed a rhythm — not pleasant, but survivable — "
            f"and within that rhythm, small truths kept surfacing like stones in a ploughed field.",
            f"The conversation with the stranger had been replaying in {pov_name}'s mind "
            f"for hours. Not the words themselves — those were ordinary enough — but the "
            f"way they had rearranged things, shifted priorities without meaning to.",
            f'"People see what they expect to see," the stranger had said. "{pov_name}, '
            f"you're no different.\" It had stung because it was true.",
            f"The work continued regardless. {setting} demanded attention and gave nothing "
            f"back — not yet. But {pov_name} was learning to read the silences, to find "
            f"meaning in what was withheld rather than what was offered.",
            "By nightfall, a new piece of the puzzle had emerged. Not a solution — "
            "solutions were for simpler problems — but a clue that pointed toward "
            "something larger, something that connected the scattered fragments into "
            "a pattern that was beginning, however reluctantly, to make sense.",
        ]


class ContinuityUpdater:
    """Stage 11: Update the continuity ledger after drafting."""

    def update(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        child_docs: dict[str, Any] | None = None,
    ) -> ContinuityLedger:
        """Create/update a continuity ledger based on the spec and draft content.

        When *child_docs* is provided (Phase 5 runtime), character and world
        data are read from extracted child documents rather than inline spec fields.
        """
        child_docs = _require_governed_child_docs(spec, child_docs)
        _child_chars = _require_child_doc(child_docs, "character_document")
        _child_world = _require_child_doc(child_docs, "world_setting")

        characters = _child_chars.characters if _child_chars is not None else spec.characters
        locations = (
            _child_world.locations if _child_world is not None else spec.setting_plan.locations
        )
        setting_overview = (
            _child_world.setting_overview
            if _child_world is not None
            else spec.setting_plan.setting_overview
        )

        entities: list[ContinuityEntity] = []

        # Track characters
        for char in characters:
            entities.append(
                ContinuityEntity(
                    entity_id=char.character_id,
                    entity_type="character",
                    name=char.name,
                    details=f"Role: {char.role}. Arc: {char.arc}.",
                )
            )

        # Track key locations (use child_world if available)
        for loc in locations:
            entities.append(
                ContinuityEntity(
                    entity_id=_make_id("LOC"),
                    entity_type="location",
                    name=loc,
                    details=f"Location in {setting_overview}.",
                )
            )

        # Build timeline from chapter drafts
        timeline: list[TimelineEvent] = []
        for chapter in draft.chapters:
            timeline.append(
                TimelineEvent(
                    event_id=_make_id("EVT"),
                    summary=f"Chapter {chapter.chapter_number}: {chapter.title} "
                    f"({chapter.word_count} words drafted)",
                    chapter_ref=chapter.chapter_id,
                )
            )

        # Setup/payoff pairs from spec
        setup_payoffs = [
            SetupPayoff(
                setup=sp.split("/")[0] if "/" in sp else sp,
                payoff=sp.split("/")[1] if "/" in sp else "TBD",
            )
            for sp in spec.continuity_plan.setup_payoff_pairs
        ]

        ledger = ContinuityLedger(
            metadata=_metadata(
                "LEDGER",
                "continuity_ledger",
                f"Continuity ledger for '{spec.metadata.id}'",
                depends_on=[spec.metadata.id],
            ),
            entities=entities,
            timeline=timeline,
            setup_payoff=setup_payoffs,
            unresolved_threads=list(spec.continuity_plan.unresolved_threads),
        )

        return ledger


class QAEvaluator:
    """Stage 12: Run quality assessment on draft + continuity."""

    MIN_WORD_COUNT_RATIO = 0.3
    MAX_WORD_COUNT_RATIO = 2.0
    MIN_CHAPTER_CONTENT_LENGTH = 50

    def evaluate(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        ledger: ContinuityLedger,
        child_docs: dict[str, Any] | None = None,
    ) -> QaResults:
        """Run QA checks and return results.

        When *child_docs* is provided (Phase 5 runtime), substantive constraints
        are validated against extracted child documents rather than inline spec fields.
        """
        child_docs = _require_governed_child_docs(spec, child_docs)
        _child_outline = _require_child_doc(child_docs, "chapter_outline_document")
        _child_chars = _require_child_doc(child_docs, "character_document")

        checks: list[QaCheckResult] = []

        # 1. Word count check
        target = (
            _child_outline.target_word_count
            if _child_outline is not None
            else spec.chapter_plan.target_word_count
        )
        actual = draft.total_word_count
        ratio = actual / target if target > 0 else 0
        wc_ok = self.MIN_WORD_COUNT_RATIO <= ratio <= self.MAX_WORD_COUNT_RATIO
        checks.append(
            QaCheckResult(
                check="Word count target",
                status="pass" if wc_ok else "fail",
                severity="medium",
                notes=f"Target: {target}, Actual: {actual} ({ratio:.1%})",
                remediation="" if wc_ok else "Adjust chapter lengths.",
            )
        )

        # 2. Chapter count check
        expected_chapters = (
            _child_outline.chapter_count
            if _child_outline is not None
            else spec.chapter_plan.chapter_count
        )
        actual_chapters = len(draft.chapters)
        checks.append(
            QaCheckResult(
                check="Chapter count",
                status="pass" if actual_chapters == expected_chapters else "fail",
                severity="high",
                notes=f"Expected: {expected_chapters}, Actual: {actual_chapters}",
                remediation=(
                    "" if actual_chapters == expected_chapters else "Draft missing chapters."
                ),
            )
        )

        # 3. Continuity entity coverage
        characters_src = _child_chars.characters if _child_chars is not None else spec.characters
        spec_chars = {c.name for c in characters_src}
        ledger_chars = {e.name for e in ledger.entities if e.entity_type == "character"}
        missing_chars = spec_chars - ledger_chars
        checks.append(
            QaCheckResult(
                check="Character continuity",
                status="pass" if not missing_chars else "fail",
                severity="high",
                notes=(
                    f"All {len(spec_chars)} characters tracked."
                    if not missing_chars
                    else f"Missing from ledger: {', '.join(missing_chars)}"
                ),
                remediation="" if not missing_chars else "Add missing characters to ledger.",
            )
        )

        # 4. Timeline completeness
        chapters_in_timeline = len(ledger.timeline)
        checks.append(
            QaCheckResult(
                check="Timeline completeness",
                status="pass" if chapters_in_timeline == actual_chapters else "fail",
                severity="medium",
                notes=f"{chapters_in_timeline}/{actual_chapters} chapters have timeline entries.",
                remediation=(
                    ""
                    if chapters_in_timeline == actual_chapters
                    else "Add missing timeline entries."
                ),
            )
        )

        # 5. POV consistency check (simple)
        pov_plan_str = (
            _child_outline.pov_plan if _child_outline is not None else spec.chapter_plan.pov_plan
        )
        pov_plan = pov_plan_str.lower()
        pov_ok = True
        if "single" in pov_plan and characters_src:
            pov_name = characters_src[0].name.lower()
            for ch in draft.chapters:
                # Check if each chapter's text references the POV character
                if pov_name not in ch.draft_text.lower() and ch.chapter_number > 0:
                    pov_ok = False
                    break
        checks.append(
            QaCheckResult(
                check="POV consistency",
                status="pass" if pov_ok else "fail",
                severity="high",
                notes=(
                    f"POV plan: {pov_plan_str}. "
                    f"{'Consistent.' if pov_ok else 'Inconsistency detected.'}"
                ),
                remediation="" if pov_ok else "Review chapters for POV violations.",
            )
        )

        # 6. Draft non-empty check
        empty_chapters = [
            ch
            for ch in draft.chapters
            if len(ch.draft_text.strip()) < self.MIN_CHAPTER_CONTENT_LENGTH
        ]
        checks.append(
            QaCheckResult(
                check="Draft content quality",
                status="pass" if not empty_chapters else "fail",
                severity="high",
                notes=(
                    f"All {actual_chapters} chapters have substantive content."
                    if not empty_chapters
                    else f"{len(empty_chapters)} chapters have insufficient content."
                ),
                remediation="" if not empty_chapters else "Regenerate empty chapters.",
            )
        )

        # 7. Setup/payoff tracking
        unresolved = len(ledger.unresolved_threads)
        checks.append(
            QaCheckResult(
                check="Setup/payoff tracking",
                status=(
                    "pass" if unresolved <= len(spec.continuity_plan.unresolved_threads) else "fail"
                ),
                severity="low",
                notes=f"{unresolved} unresolved thread(s) tracked.",
                remediation="",
            )
        )

        overall = "pass" if all(c.status == "pass" for c in checks) else "fail"

        return QaResults(
            metadata=_metadata(
                "QA",
                "qa_results",
                f"QA results for spec {spec.metadata.id}",
                depends_on=[spec.metadata.id],
            ),
            target_id=spec.metadata.id,
            overall_status=overall,
            checks=checks,
        )


class EnhancedQAGate:
    """Enhanced QA gate that combines structural checks with professional narrative evaluation.

    Wraps the basic QAEvaluator structural checks and augments them with
    the full EvalHarness narrative quality assessment pipeline.
    """

    def __init__(
        self,
        *,
        narrative_pass_threshold: float = 0.6,
        fail_on_narrative: bool = True,
    ) -> None:
        self._basic_evaluator = QAEvaluator()
        self._narrative_pass_threshold = narrative_pass_threshold
        self._fail_on_narrative = fail_on_narrative
        self._registry = EvaluatorRegistry.create_default_registry()
        self._harness = EvalHarness(self._registry)

    def evaluate(
        self,
        spec: NovelSpec,
        draft: DraftBundle,
        ledger: ContinuityLedger,
    ) -> QaResults:
        """Run both structural and narrative evaluation."""
        # Phase 1: Run basic structural checks
        basic_qa = self._basic_evaluator.evaluate(spec, draft, ledger)
        checks = list(basic_qa.checks)

        # Phase 2: Run EvalHarness against full manuscript text
        full_text = "\n\n".join(ch.draft_text for ch in draft.chapters)
        context = self._build_eval_context(spec, ledger)

        report = self._harness.evaluate_target(
            target_id=spec.metadata.id,
            content=full_text,
            context=context,
        )

        # Phase 3: Convert EvalHarness results to QaCheckResults
        narrative_checks = self._convert_eval_report(report)
        checks.extend(narrative_checks)

        # Phase 4: Determine overall status
        structural_pass = all(c.status == "pass" for c in basic_qa.checks)
        narrative_pass = report.overall_score >= self._narrative_pass_threshold

        if self._fail_on_narrative:
            overall = "pass" if (structural_pass and narrative_pass) else "fail"
        else:
            overall = "pass" if structural_pass else "fail"

        return QaResults(
            metadata=_metadata(
                "QA",
                "qa_results",
                f"Enhanced QA for spec {spec.metadata.id} "
                f"(narrative score: {report.overall_score:.2f})",
                depends_on=[spec.metadata.id],
            ),
            target_id=spec.metadata.id,
            overall_status=overall,
            checks=checks,
        )

    @staticmethod
    def _build_eval_context(
        spec: NovelSpec,
        ledger: ContinuityLedger,
    ) -> dict[str, Any]:
        """Build context dict for the EvalHarness evaluators."""
        # Structured facts for ContradictionDetector (expects entity/attribute/value dicts)
        structured_facts: list[dict[str, str]] = []
        for entity in ledger.entities:
            structured_facts.append(
                {
                    "entity": entity.name,
                    "attribute": "description",
                    "value": entity.details,
                }
            )

        obligations: list[dict[str, str]] = []
        for sp in ledger.setup_payoff:
            obligations.append({"setup": sp.setup, "payoff": sp.payoff})

        # Flat string facts for informational context
        canonical_facts = list(spec.continuity_plan.canonical_facts)
        for entity in ledger.entities:
            canonical_facts.append(f"{entity.name}: {entity.details}")

        return {
            "facts": structured_facts,
            "canonical_facts": canonical_facts,
            "obligations": obligations,
            "pov_mode": spec.chapter_plan.pov_plan,
            "entities": [e.name for e in ledger.entities],
            "entity_details": [
                {"name": e.name, "type": e.entity_type, "details": e.details}
                for e in ledger.entities
            ],
            "timeline": [{"event": t.summary, "chapter": t.chapter_ref} for t in ledger.timeline],
        }

    @staticmethod
    def _convert_eval_report(report: EvalReport) -> list[QaCheckResult]:
        """Convert an EvalReport into QaCheckResult entries."""
        results: list[QaCheckResult] = []

        for eval_result in report.evaluator_results:
            severity_map = {
                "critical": "high",
                "high": "high",
                "medium": "medium",
                "low": "low",
                "info": "low",
            }

            # Determine worst severity from issues
            worst_severity = "low"
            if eval_result.issues:
                for issue in eval_result.issues:
                    sev = severity_map.get(issue.severity.value, "low")
                    if sev == "high":
                        worst_severity = "high"
                        break
                    if sev == "medium":
                        worst_severity = "medium"

            issue_summary = ""
            if eval_result.issues:
                top_issues = eval_result.issues[:3]
                issue_summary = "; ".join(i.description for i in top_issues)
                if len(eval_result.issues) > 3:
                    issue_summary += f" (+{len(eval_result.issues) - 3} more)"

            results.append(
                QaCheckResult(
                    check=f"Narrative: {eval_result.family.value}",
                    status="pass" if eval_result.passed else "fail",
                    severity=worst_severity,
                    notes=(
                        f"Score: {eval_result.score:.2f} "
                        f"(threshold: {eval_result.pass_threshold:.2f}). "
                        f"{len(eval_result.issues)} issue(s) found."
                        + (f" {issue_summary}" if issue_summary else "")
                    ),
                    remediation=(
                        ""
                        if eval_result.passed
                        else "; ".join(
                            i.repair_hint for i in eval_result.issues[:3] if i.repair_hint
                        )
                    ),
                )
            )

        # Add overall narrative quality check
        results.append(
            QaCheckResult(
                check="Narrative quality (overall)",
                status="pass" if report.overall_passed else "fail",
                severity="high" if not report.overall_passed else "low",
                notes=(
                    f"Overall narrative score: {report.overall_score:.2f}. "
                    f"Issues by severity: {report.issue_count_by_severity}."
                ),
                remediation=(
                    "" if report.overall_passed else "; ".join(report.repair_recommendations[:5])
                ),
            )
        )

        return results


class ExportBundler:
    """Stage 13: Produce a usable export bundle."""

    def export(
        self,
        user_input: GoldenPathInput,
        spec: NovelSpec,
        draft: DraftBundle,
        qa: QaResults,
        planning: PlanningArtifact,
        ledger: ContinuityLedger,
        output_dir: Path | None = None,
        revision_log: RevisionLog | None = None,
        child_docs: dict[str, Any] | None = None,
    ) -> ExportBundle:
        """Write export files and return an ExportBundle.

        When *child_docs* is provided (Phase 5 runtime), discrete child
        documents are written alongside the spec shell rather than only
        exporting the monolithic spec as substantive authority.
        """
        export_id = _make_id("EXPORT")
        now = _now_iso()
        files_written: list[str] = []

        if output_dir is not None:
            output_dir.mkdir(parents=True, exist_ok=True)

            # 1. Write manuscript (all chapters as markdown)
            manuscript_path = output_dir / "manuscript.md"
            manuscript_lines = [f"# {user_input.title}\n"]
            for ch in draft.chapters:
                manuscript_lines.append(f"\n## {ch.title}\n")
                manuscript_lines.append(ch.draft_text)
                manuscript_lines.append("")
            manuscript_path.write_text("\n".join(manuscript_lines), encoding="utf-8")
            files_written.append(str(manuscript_path))

            # 2. Write spec summary (shell only)
            spec_path = output_dir / "spec.json"
            spec_path.write_text(
                json.dumps(spec.model_dump(mode="json"), indent=2, default=str),
                encoding="utf-8",
            )
            files_written.append(str(spec_path))

            # 2b. Write discrete child documents alongside spec shell (Phase 5)
            if child_docs:
                child_docs_dir = output_dir / "child_documents"
                child_docs_dir.mkdir(parents=True, exist_ok=True)
                for doc_type, doc in child_docs.items():
                    doc_path = child_docs_dir / f"{doc_type}.json"
                    doc_data = doc.model_dump(mode="json") if hasattr(doc, "model_dump") else doc
                    doc_path.write_text(
                        json.dumps(doc_data, indent=2, default=str),
                        encoding="utf-8",
                    )
                    files_written.append(str(doc_path))

            # 3. Write QA report
            qa_path = output_dir / "qa_report.md"
            qa_lines = ["# QA Report\n"]
            qa_lines.append(f"**Overall Status:** {qa.overall_status.upper()}\n")
            qa_lines.append(f"**Target:** {qa.target_id}\n")
            for check in qa.checks:
                emoji = "✅" if check.status == "pass" else "❌"
                qa_lines.append(f"- {emoji} **{check.check}** [{check.severity}]: {check.notes}")
                if check.remediation:
                    qa_lines.append(f"  - Remediation: {check.remediation}")
            qa_path.write_text("\n".join(qa_lines), encoding="utf-8")
            files_written.append(str(qa_path))

            # 4. Write planning summary
            plan_path = output_dir / "planning.md"
            plan_lines = ["# Planning Summary\n"]
            plan_lines.append(f"**Spec:** {planning.spec_id}\n")
            plan_lines.append(f"**Arc Summary:** {planning.arc_summary}\n")
            plan_lines.append(f"**Total Planned Words:** {planning.total_planned_words:,}\n")
            plan_lines.append("## Chapter Outlines\n")
            for outline in planning.chapter_outlines:
                plan_lines.append(
                    f"### {outline.title}\n"
                    f"- POV: {outline.pov_character}\n"
                    f"- Target words: {outline.word_count_target:,}\n"
                    f"- Emotional arc: {outline.emotional_arc}\n"
                    f"- Key events: {', '.join(outline.key_events)}\n"
                )
            plan_path.write_text("\n".join(plan_lines), encoding="utf-8")
            files_written.append(str(plan_path))

            # 5. Write continuity ledger
            ledger_path = output_dir / "continuity.json"
            ledger_path.write_text(
                json.dumps(ledger.model_dump(mode="json"), indent=2, default=str),
                encoding="utf-8",
            )
            files_written.append(str(ledger_path))

            # 6. Write revision log (if revision was applied)
            if revision_log is not None:
                revision_path = output_dir / "revision_log.json"
                revision_path.write_text(
                    json.dumps(revision_log.model_dump(mode="json"), indent=2, default=str),
                    encoding="utf-8",
                )
                files_written.append(str(revision_path))

            # 7. Write run manifest
            manifest_path = output_dir / "manifest.json"
            manifest = {
                "export_id": export_id,
                "project_title": user_input.title,
                "exported_at": now,
                "spec_id": spec.metadata.id,
                "chapter_count": len(draft.chapters),
                "total_word_count": draft.total_word_count,
                "qa_passed": qa.overall_status == "pass",
                "revision_applied": revision_log is not None,
                "child_documents_included": list(child_docs.keys()) if child_docs else [],
                "files": [str(p) for p in files_written],
            }
            manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            files_written.append(str(manifest_path))

        # Build QA summary
        passed_checks = sum(1 for c in qa.checks if c.status == "pass")
        total_checks = len(qa.checks)
        qa_summary = f"{passed_checks}/{total_checks} checks passed."

        return ExportBundle(
            export_id=export_id,
            project_title=user_input.title,
            exported_at=now,
            spec_summary=spec.metadata.summary,
            chapter_count=len(draft.chapters),
            total_word_count=draft.total_word_count,
            qa_passed=qa.overall_status == "pass",
            qa_summary=qa_summary,
            files_written=files_written,
        )


def _enforce_mode_policy_readiness(spec: NovelSpec, child_docs: dict[str, Any]) -> None:
    """Enforce drafting readiness consistently for governed runtime."""
    from novelwriter.mode_policy import check_drafting_readiness, get_mode_policy

    effective_mode = (
        spec.mode_metadata.workflow_mode
        if spec.mode_metadata is not None
        else "hybrid"
    )
    policy = get_mode_policy(effective_mode)
    existing_documents: list[str] = ["premise"]
    if "market_positioning" in child_docs:
        existing_documents.append("market_positioning")
    if "story_structure" in child_docs:
        existing_documents.append("beat_sheet")
    if "character_document" in child_docs:
        existing_documents.append("character_documents")

    drafting_ready, drafting_blockers = check_drafting_readiness(
        effective_mode,
        existing_documents=existing_documents,
        blueprint_locked=spec.lock_status == "locked",
        blueprint_approved=spec.lock_status == "locked",
    )
    if policy.lock_before_draft_required and spec.lock_status != "locked":
        drafting_blockers.append(
            f"{policy.label} mode requires lock-before-draft. Blueprint is not locked."
        )
    if not drafting_ready or drafting_blockers:
        raise RuntimeError("Mode policy blocks drafting: " + "; ".join(drafting_blockers))


def _enforce_export_governance(project_id: str | None) -> None:
    """Check governance readiness before any export files are written."""
    if not project_id:
        raise RuntimeError(
            "Export blocked: project_id is required for governance-checked file export."
        )
    from novelwriter.governance.api import _get_or_create_engine as _gov_engine

    gov_engine = _gov_engine(project_id)
    gov_ready, gov_reasons = gov_engine.check_export_readiness(project_id)
    if not gov_ready:
        raise RuntimeError("Export blocked by governance: " + "; ".join(gov_reasons))


# ---------------------------------------------------------------------------
# Golden Path Runner — the single orchestrator
# ---------------------------------------------------------------------------


class GoldenPathRunner:
    """Orchestrates the complete MVP Golden Path from input to export.

    Usage::

        result = GoldenPathRunner().run(
            GoldenPathInput(seed_idea="A cartographer who draws maps of the future...")
        )

    Each stage is executed sequentially.  On failure, the run halts and
    returns a partial ``GoldenPathResult`` with the error recorded.
    """

    def __init__(self, output_dir: Path | None = None) -> None:
        self.output_dir = output_dir

    def prepare_concepts(
        self,
        user_input: GoldenPathInput,
        *,
        run_id: str | None = None,
    ) -> PreparedConceptRun:
        """Run the pipeline through concept evaluation and pause for human choice."""
        run_id = run_id or _make_id("RUN")
        stages: list[StageResult] = []

        normalizer = InputNormalizer()
        seed, research = normalizer.normalize(user_input)
        stages.append(
            StageResult(
                stage="input_normalization",
                status=StageStatus.success,
                artifact_ids=[seed.metadata.id, research.metadata.id],
                summary=(
                    f"Created SeedPacket ({seed.metadata.id}) "
                    f"and ResearchPacket ({research.metadata.id})."
                ),
            )
        )

        generator = ConceptGenerator()
        concepts = generator.generate(seed, research, user_input.genre, count=3)

        # Build seed fidelity trace so downstream stages can verify that
        # seed signals (themes, constraints, differentiators) were carried
        # forward into the generated concept packets.
        seed_fidelity_trace: dict[str, Any] = {
            "seed_id": seed.metadata.id,
            "seed_themes": list(seed.themes),
            "seed_setting": seed.setting,
            "seed_characters": list(seed.characters),
            "seed_premise": seed.premise,
            "concepts_generated": len(concepts),
            "concept_ids": [c.metadata.id for c in concepts],
        }

        stages.append(
            StageResult(
                stage="concept_generation",
                status=StageStatus.success,
                artifact_ids=[c.metadata.id for c in concepts],
                summary=f"Generated {len(concepts)} concept candidates.",
            )
        )

        evaluator = ConceptEvaluator()
        ranked = evaluator.evaluate(concepts)
        selected = evaluator.select(ranked)
        stages.append(
            StageResult(
                stage="concept_evaluation",
                status=StageStatus.success,
                artifact_ids=[c.concept.metadata.id for c in ranked],
                summary=(
                    f"Evaluated {len(ranked)} concepts. "
                    f"Auto-pick would be '{selected.concept.metadata.summary}' "
                    f"(score={selected.total_score:.3f}), awaiting human greenlight."
                ),
            )
        )
        return PreparedConceptRun(
            run_id=run_id,
            input=user_input,
            stages=stages,
            seed=seed,
            research=research,
            concept_candidates=ranked,
            auto_selected_concept_id=selected.concept.metadata.id,
            seed_fidelity_trace=seed_fidelity_trace,
        )

    # ------------------------------------------------------------------
    # Phase 2 (new): Build spec from greenlit concept — pauses for
    # user review before locking.
    # ------------------------------------------------------------------

    def build_spec(
        self,
        prepared: PreparedConceptRun,
        selected_concept_id: str,
    ) -> PreparedSpecRun:
        """Build + validate a spec from the greenlit concept, then pause.

        Returns a ``PreparedSpecRun`` that the caller can present to the
        user for review.  Call ``complete_from_locked_spec`` to lock the
        spec and continue the pipeline.
        """
        run_id = prepared.run_id
        user_input = prepared.input
        stages = list(prepared.stages)

        # Resolve selected concept
        try:
            selected = next(
                c
                for c in prepared.concept_candidates
                if c.concept.metadata.id == selected_concept_id
            )
        except StopIteration as exc:
            raise ValueError(
                f"Unknown concept id '{selected_concept_id}' " f"for prepared run {prepared.run_id}"
            ) from exc

        # ---- Concept greenlight stage ----
        stages.append(
            StageResult(
                stage="concept_greenlight",
                status=StageStatus.success,
                artifact_ids=[selected.concept.metadata.id],
                summary=(
                    f"Human greenlight selected "
                    f"'{selected.concept.metadata.summary}' "
                    f"(score={selected.total_score:.3f})."
                ),
            )
        )

        # ---- Spec generation ----
        ai_spec_used = False
        if user_input.use_ai_spec_builder:
            from novelwriter.spec_builder import SpecBuilder

            builder = SpecBuilder()
            build_result = builder.build(
                selected.concept,
                prepared.seed,
                genre=user_input.genre,
                chapter_count=user_input.chapter_count,
                target_word_count=user_input.target_word_count,
                run_id=run_id,
            )
            spec = build_result.spec
            ai_spec_used = build_result.ai_used
        else:
            spec_gen = SpecGenerator()
            spec = spec_gen.generate(selected.concept, prepared.seed, user_input)

        spec_method = "AI spec builder" if ai_spec_used else "procedural"
        stages.append(
            StageResult(
                stage="spec_generation",
                status=StageStatus.success,
                artifact_ids=[spec.metadata.id],
                summary=(
                    f"Generated NovelSpec ({spec.metadata.id}) "
                    f"with {spec.chapter_plan.chapter_count} chapters "
                    f"via {spec_method} generation."
                ),
            )
        )

        # ---- Spec validation ----
        validator = SpecValidator()
        is_valid, issues = validator.validate(spec)
        stages.append(
            StageResult(
                stage="spec_validation",
                status=StageStatus.success if is_valid else StageStatus.failed,
                artifact_ids=[spec.metadata.id],
                summary=(
                    "Spec passed all validation checks."
                    if is_valid
                    else f"Validation failed: {'; '.join(issues)}"
                ),
                error=None if is_valid else "; ".join(issues),
            )
        )

        return PreparedSpecRun(
            run_id=run_id,
            input=user_input,
            stages=stages,
            seed=prepared.seed,
            research=prepared.research,
            concept_candidates=prepared.concept_candidates,
            selected_concept_id=selected.concept.metadata.id,
            spec=spec,
            spec_valid=is_valid,
            spec_issues=issues,
        )

    # ------------------------------------------------------------------
    # Phase 3 (new): Lock spec and complete remaining pipeline stages.
    # ------------------------------------------------------------------

    def complete_from_locked_spec(
        self,
        prepared_spec: PreparedSpecRun,
        progress_callback: Callable[[GoldenPathResult], None] | None = None,
    ) -> GoldenPathResult:
        """Lock the spec and run planning → drafting → continuity → QA → revision → export."""
        run_id = prepared_spec.run_id
        user_input = prepared_spec.input
        stages = list(prepared_spec.stages)
        spec = prepared_spec.spec

        result = GoldenPathResult(
            run_id=run_id,
            input=user_input,
            stages=stages,
            seed_packet_id=prepared_spec.seed.metadata.id,
            research_packet_id=prepared_spec.research.metadata.id,
            concept_candidates=prepared_spec.concept_candidates,
            selected_concept_id=prepared_spec.selected_concept_id,
            spec_id=spec.metadata.id,
        )

        def publish_progress() -> None:
            if progress_callback is not None:
                progress_callback(result)

        try:
            # ---- Spec lock ----
            locker = SpecLocker()
            spec = locker.lock(spec)
            stages.append(
                StageResult(
                    stage="spec_lock",
                    status=StageStatus.success,
                    artifact_ids=[spec.metadata.id],
                    summary=f"Spec {spec.metadata.id} LOCKED. This is the control point.",
                )
            )
            result = result.model_copy(update={"spec_locked": True, "stages": stages})
            publish_progress()

            # ---- Phase 5: Extract child documents immediately after lock ----
            # Child docs become the authoritative runtime source for all downstream stages.
            # Inline spec fields are retained for backward compat but not used as authority.
            from novelwriter.child_documents import extract_child_documents

            child_docs = _ensure_governed_runtime_docs(extract_child_documents(spec))
            _enforce_mode_policy_readiness(spec, child_docs)

            # ---- Planning ----
            planner = PlanningEngine()
            planning = planner.plan(spec, child_docs=child_docs)
            stages.append(
                StageResult(
                    stage="planning",
                    status=StageStatus.success,
                    artifact_ids=[planning.spec_id],
                    summary=(
                        f"Planned {len(planning.chapter_outlines)} chapters, "
                        f"{planning.total_planned_words:,} words."
                    ),
                )
            )
            result = result.model_copy(update={"planning": planning, "stages": stages})
            publish_progress()

            # ---- Drafting ----
            drafter = DraftingEngine()
            draft = drafter.draft(
                spec,
                planning,
                use_ai_drafting=user_input.use_ai_drafting,
                run_id=result.run_id,
                child_docs=child_docs,
            )
            _mode = (
                "AI drafting"
                if drafter.last_generation_mode == "ai"
                else (
                    "AI drafting with template fallback"
                    if drafter.last_generation_mode == "ai_with_template_fallback"
                    else (
                        "template fallback (AI requested but unavailable)"
                        if drafter.last_generation_mode == "template_fallback_only"
                        else "template drafting"
                    )
                )
            )
            stages.append(
                StageResult(
                    stage="drafting",
                    status=StageStatus.success,
                    artifact_ids=[draft.spec_id],
                    summary=(
                        f"Drafted {len(draft.chapters)} chapters, "
                        f"{draft.total_word_count:,} words"
                        f" total via {_mode}. "
                        "Requested="
                        f"{drafter.last_requested_mode}, "
                        f"provider={drafter.last_provider_mode}, "
                        f"template_fallback_chapters={drafter.last_template_fallback_chapters}."
                    ),
                )
            )
            result = result.model_copy(update={"draft": draft, "stages": stages})
            publish_progress()

            # ---- Continuity update ----
            continuity_updater = ContinuityUpdater()
            ledger = continuity_updater.update(spec, draft, child_docs=child_docs)
            stages.append(
                StageResult(
                    stage="continuity_update",
                    status=StageStatus.success,
                    artifact_ids=[ledger.metadata.id],
                    summary=(
                        f"Continuity ledger updated: {len(ledger.entities)} entities, "
                        f"{len(ledger.timeline)} timeline events, "
                        f"{len(ledger.unresolved_threads)} unresolved threads."
                    ),
                )
            )
            result = result.model_copy(
                update={"continuity_ledger_id": ledger.metadata.id, "stages": stages}
            )
            publish_progress()

            # ---- QA evaluation ----
            if user_input.enable_enhanced_qa:
                qa_gate = EnhancedQAGate(
                    narrative_pass_threshold=user_input.narrative_pass_threshold,
                )
                qa = qa_gate.evaluate(spec, draft, ledger)
            else:
                qa_evaluator = QAEvaluator()
                qa = qa_evaluator.evaluate(spec, draft, ledger, child_docs=child_docs)
            stages.append(
                StageResult(
                    stage="qa_evaluation",
                    status=StageStatus.success,
                    artifact_ids=[qa.metadata.id],
                    summary=(
                        f"QA {qa.overall_status.upper()}: "
                        f"{sum(1 for c in qa.checks if c.status == 'pass')}"
                        f"/{len(qa.checks)} checks passed."
                    ),
                )
            )
            result = result.model_copy(
                update={
                    "qa_results_id": qa.metadata.id,
                    "qa_passed": qa.overall_status == "pass",
                    "stages": stages,
                }
            )
            publish_progress()

            # ---- Revision (runs when enabled and QA reports issues) ----
            if user_input.enable_revision and qa.overall_status != "pass":
                from novelwriter.revision_engine import RevisionPipeline

                revision_pipeline = RevisionPipeline(
                    max_cycles=user_input.max_revision_cycles,
                )
                draft, ledger, qa, revision_log = revision_pipeline.run(
                    spec,
                    draft,
                    planning,
                    ledger,
                    qa,
                )
                stages.append(
                    StageResult(
                        stage="revision",
                        status=(
                            StageStatus.success
                            if revision_log.revision_complete
                            else StageStatus.failed
                        ),
                        artifact_ids=[revision_log.metadata.id],
                        summary=revision_log.summary,
                    )
                )
                result = result.model_copy(
                    update={
                        "revision_log": revision_log,
                        "revision_applied": True,
                        "qa_results_id": qa.metadata.id,
                        "qa_passed": qa.overall_status == "pass",
                        "draft": draft,
                        "continuity_ledger_id": ledger.metadata.id,
                        "stages": stages,
                    }
                )
                publish_progress()

            # ---- Export readiness gate (F2) ----
            # Before writing any files, check governance/readiness blockers.
            # project_id comes from PreparedSpecRun.project_id (the authoritative
            # project identity set at session creation time). It is never derived
            # from run_id. File-writing export requires this governance identity.
            project_id = prepared_spec.project_id
            if self.output_dir is not None:
                _enforce_export_governance(project_id)

            # ---- Export ----
            bundler = ExportBundler()
            export = bundler.export(
                user_input,
                spec,
                draft,
                qa,
                planning,
                ledger,
                self.output_dir,
                revision_log=result.revision_log,
                child_docs=child_docs,
            )
            stages.append(
                StageResult(
                    stage="export",
                    status=StageStatus.success,
                    artifact_ids=[export.export_id],
                    summary=(
                        f"Export bundle '{export.export_id}' created. "
                        f"{export.chapter_count} chapters, "
                        f"{export.total_word_count:,} words. "
                        f"QA: {'PASSED' if export.qa_passed else 'FAILED'}."
                    ),
                )
            )
            result = result.model_copy(
                update={
                    "export": export,
                    "success": True,
                    "stages": stages,
                }
            )
            publish_progress()

        except Exception as exc:
            stages.append(
                StageResult(
                    stage="error",
                    status=StageStatus.failed,
                    summary=str(exc),
                    error=str(exc),
                )
            )
            result = result.model_copy(
                update={
                    "error": str(exc),
                    "stages": stages,
                }
            )
            publish_progress()

        # Record pipeline analytics (best-effort)
        try:
            analytics_dir = self.output_dir or Path.cwd()
            analytics = PipelineAnalytics(data_dir=analytics_dir)
            analytics.record_run(result)
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Analytics recording failed for run %s: %s",
                result.run_id,
                exc,
            )
            result = result.model_copy(
                update={
                    "analytics_degraded": True,
                    "analytics_error": str(exc),
                }
            )

        return result

    def complete_from_greenlight(
        self,
        prepared: PreparedConceptRun,
        selected_concept_id: str,
    ) -> GoldenPathResult:
        """Continue a prepared run after the user greenlights a concept."""
        run_id = prepared.run_id
        user_input = prepared.input
        stages = list(prepared.stages)
        result = GoldenPathResult(
            run_id=run_id,
            input=user_input,
            stages=stages,
            seed_packet_id=prepared.seed.metadata.id,
            research_packet_id=prepared.research.metadata.id,
            concept_candidates=prepared.concept_candidates,
        )

        try:
            selected = next(
                candidate
                for candidate in prepared.concept_candidates
                if candidate.concept.metadata.id == selected_concept_id
            )
        except StopIteration as exc:
            raise ValueError(
                f"Unknown concept id '{selected_concept_id}' for prepared run {prepared.run_id}"
            ) from exc

        greenlight_summary = (
            f"Human greenlight selected '{selected.concept.metadata.summary}' "
            f"(score={selected.total_score:.3f})."
        )
        stages.append(
            StageResult(
                stage="concept_greenlight",
                status=StageStatus.success,
                artifact_ids=[selected.concept.metadata.id],
                summary=greenlight_summary,
            )
        )
        result = result.model_copy(update={"selected_concept_id": selected.concept.metadata.id})

        try:
            # ---- Stage 5-6: Spec generation ----
            ai_spec_used = False
            if user_input.use_ai_spec_builder:
                from novelwriter.spec_builder import SpecBuilder

                builder = SpecBuilder()
                build_result = builder.build(
                    selected.concept,
                    prepared.seed,
                    genre=user_input.genre,
                    chapter_count=user_input.chapter_count,
                    target_word_count=user_input.target_word_count,
                    run_id=run_id,
                )
                spec = build_result.spec
                ai_spec_used = build_result.ai_used
            else:
                spec_gen = SpecGenerator()
                spec = spec_gen.generate(selected.concept, prepared.seed, user_input)

            spec_method = "AI spec builder" if ai_spec_used else "procedural"
            stages.append(
                StageResult(
                    stage="spec_generation",
                    status=StageStatus.success,
                    artifact_ids=[spec.metadata.id],
                    summary=(
                        f"Generated NovelSpec ({spec.metadata.id}) "
                        f"with {spec.chapter_plan.chapter_count} chapters "
                        f"via {spec_method} generation."
                    ),
                )
            )

            # ---- Stage 7: Spec validation ----
            validator = SpecValidator()
            is_valid, issues = validator.validate(spec)
            if not is_valid:
                stages.append(
                    StageResult(
                        stage="spec_validation",
                        status=StageStatus.failed,
                        artifact_ids=[spec.metadata.id],
                        summary=f"Validation failed: {'; '.join(issues)}",
                        error="; ".join(issues),
                    )
                )
                result = result.model_copy(
                    update={
                        "spec_id": spec.metadata.id,
                        "error": f"Spec validation failed: {'; '.join(issues)}",
                        "stages": stages,
                    }
                )
                return result

            stages.append(
                StageResult(
                    stage="spec_validation",
                    status=StageStatus.success,
                    artifact_ids=[spec.metadata.id],
                    summary="Spec passed all validation checks.",
                )
            )

            # ---- Stage 8: Spec lock ----
            locker = SpecLocker()
            spec = locker.lock(spec)
            stages.append(
                StageResult(
                    stage="spec_lock",
                    status=StageStatus.success,
                    artifact_ids=[spec.metadata.id],
                    summary=f"Spec {spec.metadata.id} LOCKED. This is the control point.",
                )
            )
            result = result.model_copy(
                update={
                    "spec_id": spec.metadata.id,
                    "spec_locked": True,
                }
            )

            # ---- Phase 5: Extract child documents immediately after lock ----
            from novelwriter.child_documents import extract_child_documents

            child_docs = _ensure_governed_runtime_docs(extract_child_documents(spec))
            _enforce_mode_policy_readiness(spec, child_docs)

            # ---- Stage 9: Planning ----
            planner = PlanningEngine()
            planning = planner.plan(spec, child_docs=child_docs)
            stages.append(
                StageResult(
                    stage="planning",
                    status=StageStatus.success,
                    artifact_ids=[planning.spec_id],
                    summary=(
                        f"Planned {len(planning.chapter_outlines)} chapters, "
                        f"{planning.total_planned_words:,} words."
                    ),
                )
            )
            result = result.model_copy(update={"planning": planning})

            # ---- Stage 10: Drafting ----
            drafter = DraftingEngine()
            draft = drafter.draft(
                spec,
                planning,
                use_ai_drafting=user_input.use_ai_drafting,
                run_id=result.run_id,
                child_docs=child_docs,
            )
            _mode = (
                "AI drafting"
                if drafter.last_generation_mode == "ai"
                else (
                    "AI drafting with template fallback"
                    if drafter.last_generation_mode == "ai_with_template_fallback"
                    else (
                        "template fallback (AI requested but unavailable)"
                        if drafter.last_generation_mode == "template_fallback_only"
                        else "template drafting"
                    )
                )
            )
            stages.append(
                StageResult(
                    stage="drafting",
                    status=StageStatus.success,
                    artifact_ids=[draft.spec_id],
                    summary=(
                        f"Drafted {len(draft.chapters)} chapters, "
                        f"{draft.total_word_count:,} words"
                        f" total via {_mode}. "
                        "Requested="
                        f"{drafter.last_requested_mode}, "
                        f"provider={drafter.last_provider_mode}, "
                        f"template_fallback_chapters={drafter.last_template_fallback_chapters}."
                    ),
                )
            )
            result = result.model_copy(update={"draft": draft})

            # ---- Stage 11: Continuity update ----
            continuity_updater = ContinuityUpdater()
            ledger = continuity_updater.update(spec, draft, child_docs=child_docs)
            stages.append(
                StageResult(
                    stage="continuity_update",
                    status=StageStatus.success,
                    artifact_ids=[ledger.metadata.id],
                    summary=(
                        f"Continuity ledger updated: {len(ledger.entities)} entities, "
                        f"{len(ledger.timeline)} timeline events, "
                        f"{len(ledger.unresolved_threads)} unresolved threads."
                    ),
                )
            )
            result = result.model_copy(update={"continuity_ledger_id": ledger.metadata.id})

            # ---- Stage 12: QA evaluation ----
            if user_input.enable_enhanced_qa:
                qa_gate = EnhancedQAGate(
                    narrative_pass_threshold=user_input.narrative_pass_threshold,
                )
                qa = qa_gate.evaluate(spec, draft, ledger)
            else:
                qa_evaluator = QAEvaluator()
                qa = qa_evaluator.evaluate(spec, draft, ledger, child_docs=child_docs)
            stages.append(
                StageResult(
                    stage="qa_evaluation",
                    status=StageStatus.success,
                    artifact_ids=[qa.metadata.id],
                    summary=(
                        f"QA {qa.overall_status.upper()}: "
                        f"{sum(1 for c in qa.checks if c.status == 'pass')}"
                        f"/{len(qa.checks)} checks passed."
                    ),
                )
            )
            result = result.model_copy(
                update={
                    "qa_results_id": qa.metadata.id,
                    "qa_passed": qa.overall_status == "pass",
                }
            )

            # ---- Stage 12b: Revision (if enabled and QA failed) ----
            if user_input.enable_revision and qa.overall_status != "pass":
                from novelwriter.revision_engine import RevisionPipeline

                revision_pipeline = RevisionPipeline(
                    max_cycles=user_input.max_revision_cycles,
                )
                draft, ledger, qa, revision_log = revision_pipeline.run(
                    spec,
                    draft,
                    planning,
                    ledger,
                    qa,
                )
                stages.append(
                    StageResult(
                        stage="revision",
                        status=(
                            StageStatus.success
                            if revision_log.revision_complete
                            else StageStatus.failed
                        ),
                        artifact_ids=[revision_log.metadata.id],
                        summary=revision_log.summary,
                    )
                )
                result = result.model_copy(
                    update={
                        "revision_log": revision_log,
                        "revision_applied": True,
                        "qa_results_id": qa.metadata.id,
                        "qa_passed": qa.overall_status == "pass",
                        "draft": draft,
                        "continuity_ledger_id": ledger.metadata.id,
                    }
                )

            # ---- Stage 13: Export ----
            if self.output_dir is not None:
                _enforce_export_governance(None)
            bundler = ExportBundler()
            export = bundler.export(
                user_input,
                spec,
                draft,
                qa,
                planning,
                ledger,
                self.output_dir,
                revision_log=result.revision_log,
                child_docs=child_docs,
            )
            stages.append(
                StageResult(
                    stage="export",
                    status=StageStatus.success,
                    artifact_ids=[export.export_id],
                    summary=(
                        f"Export bundle '{export.export_id}' created. "
                        f"{export.chapter_count} chapters, {export.total_word_count:,} words. "
                        f"QA: {'PASSED' if export.qa_passed else 'FAILED'}."
                    ),
                )
            )
            result = result.model_copy(
                update={
                    "export": export,
                    "success": True,
                    "stages": stages,
                }
            )

        except Exception as exc:
            stages.append(
                StageResult(
                    stage="error",
                    status=StageStatus.failed,
                    summary=str(exc),
                    error=str(exc),
                )
            )
            result = result.model_copy(
                update={
                    "error": str(exc),
                    "stages": stages,
                }
            )

        # Record pipeline analytics (best-effort, never blocks the pipeline)
        try:
            analytics_dir = self.output_dir or Path.cwd()
            analytics = PipelineAnalytics(data_dir=analytics_dir)
            analytics.record_run(result)
        except Exception as exc:  # noqa: BLE001 — analytics must not break the pipeline
            logger.warning(
                "Analytics recording failed for run %s: %s",
                result.run_id,
                exc,
            )
            result = result.model_copy(
                update={
                    "analytics_degraded": True,
                    "analytics_error": str(exc),
                }
            )

        return result

    def run(self, user_input: GoldenPathInput) -> GoldenPathResult:
        """Execute the complete Golden Path pipeline."""
        prepared = self.prepare_concepts(user_input)
        selected_id = prepared.auto_selected_concept_id
        if selected_id is None:
            raise ValueError("Concept evaluation produced no selectable concept.")
        return self.complete_from_greenlight(prepared, selected_id)
