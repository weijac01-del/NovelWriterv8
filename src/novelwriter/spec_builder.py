"""AI-driven Spec Builder — automated concept-to-spec generation.

This module replaces the hardcoded procedural spec generation with an
AI-powered builder that follows the mapping rules defined in
``workflows/spec_builder_rules.md``.  It uses the :class:`AIExecutor`
with the ``spec_generation`` prompt to produce a complete
:class:`NovelSpec` from a concept, seed, and style parameters.

When AI inference is unavailable or returns unparseable output, the
builder falls back to deterministic procedural generation so the
pipeline never stalls.

Usage::

    from novelwriter.spec_builder import SpecBuilder

    builder = SpecBuilder()                    # default (mock) AI mode
    spec = builder.build(concept, seed, genre="Thriller", chapter_count=24)
"""

from __future__ import annotations

import json
import logging
import secrets
from datetime import date
from typing import Any

from novelwriter.ai import (
    AIExecutor,
    AILayerConfig,
    AIMode,
    InferenceRecord,
    InferenceStatus,
    StageConfig,
)
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    ChapterPlan,
    CharacterProfile,
    CommercialPositioning,
    ConceptPacket,
    ContinuityPlan,
    NovelSpec,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
    SeedPacket,
    SettingPlan,
    StoryArchitecture,
    StyleControls,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Seed-to-spec fidelity validation
# ---------------------------------------------------------------------------


def _child_summary_types(spec: NovelSpec) -> set[str]:
    return {summary.document_type for summary in spec.child_document_summaries}


def _resolve_authoritative_value(
    spec: NovelSpec,
    child_docs: dict[str, Any] | None,
    *,
    doc_type: str,
    inline_value: Any,
    field_name: str,
) -> Any:
    child_types = _child_summary_types(spec)
    child_doc = (child_docs or {}).get(doc_type)
    if doc_type in child_types:
        if child_doc is None:
            raise ValueError(
                f"Missing authoritative child document '{doc_type}' for field '{field_name}'."
            )
        return child_doc
    return inline_value


def validate_concept_fidelity_in_spec(
    spec: NovelSpec,
    concept: ConceptPacket,
    seed: SeedPacket,
    child_docs: dict[str, Any] | None = None,
) -> list[str]:
    """Check that greenlit concept signals appear in the generated spec.

    This is a non-blocking validation that logs warnings for any concept
    or seed signals that were dropped during spec generation.  It returns
    a list of human-readable warning strings (empty when everything
    carries through).
    """
    warnings: list[str] = []

    story_structure = _resolve_authoritative_value(
        spec,
        child_docs,
        doc_type="story_structure",
        inline_value=spec.story_architecture,
        field_name="story_architecture",
    )
    market_positioning = _resolve_authoritative_value(
        spec,
        child_docs,
        doc_type="market_positioning",
        inline_value=spec.commercial_positioning,
        field_name="commercial_positioning",
    )
    world_setting = _resolve_authoritative_value(
        spec,
        child_docs,
        doc_type="world_setting",
        inline_value=spec.setting_plan,
        field_name="setting_plan",
    )

    # 1. Theme carry-through: seed themes should appear somewhere in spec
    spec_text = " ".join(
        [
            story_structure.theme_statement,
            " ".join(story_structure.act_summaries),
            " ".join(spec.qa_expectations),
            market_positioning.promise_statement,
        ]
    ).lower()

    for theme in seed.themes:
        if theme.lower() not in spec_text:
            msg = (
                f"Seed theme '{theme}' not found in spec "
                f"(theme_statement, act_summaries, qa_expectations, "
                f"promise_statement)."
            )
            warnings.append(msg)
            logger.warning("Seed fidelity: %s", msg)

    # 2. Setting carry-through
    setting_text = " ".join(
        [
            world_setting.setting_overview,
            " ".join(world_setting.locations),
        ]
    ).lower()
    if seed.setting and seed.setting.lower() not in setting_text:
        msg = f"Seed setting '{seed.setting}' not reflected in spec " f"setting_plan."
        warnings.append(msg)
        logger.warning("Seed fidelity: %s", msg)

    # 3. Concept differentiation signal
    diff_lower = concept.differentiation.lower()
    if diff_lower and diff_lower not in spec_text:
        msg = f"Concept differentiation '{concept.differentiation}' " f"not found in spec text."
        warnings.append(msg)
        logger.warning("Seed fidelity: %s", msg)

    # 4. Concept logline → promise alignment (keyword overlap)
    logline_words = {w.lower() for w in concept.logline.split() if len(w) > 3}
    promise_words = {
        w.lower() for w in market_positioning.promise_statement.split() if len(w) > 3
    }
    if logline_words and not logline_words & promise_words:
        msg = (
            "No keyword overlap between concept logline and spec "
            "promise_statement — concept signal may have been lost."
        )
        warnings.append(msg)
        logger.warning("Seed fidelity: %s", msg)

    if not warnings:
        logger.info("Seed fidelity check passed — all signals carried through.")

    return warnings


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _today() -> date:
    return date.today()


def _genre_from_trope_bundle(trope_bundle: Any) -> str:
    """Derive a genre label from a trope bundle's ``must`` list.

    When the caller does not provide an explicit genre, the first
    required trope is used as a proxy.  This is an approximation —
    trope labels (e.g. "isolated setting") are not always genre names —
    but it keeps the pipeline moving when no genre is supplied.
    """
    must = getattr(trope_bundle, "must", None) or []
    return must[0] if must else "Fiction"


def _metadata(
    prefix: str,
    artifact_type: str,
    summary: str,
    *,
    status: ArtifactStatus = ArtifactStatus.draft,
    depends_on: list[str] | None = None,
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
        tags=[artifact_type],
        provenance=Provenance(
            source=ProvenanceSource.generated,
            rights=ProvenanceRights.owned,
        ),
        summary=summary,
    )


# Default style parameters by genre.
_DEFAULT_STYLE: dict[str, dict[str, float]] = {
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
    "literary": {
        "tone": 0.3,
        "diction": 0.7,
        "rhythm": 0.6,
        "narration_distance": 0.4,
        "content_intensity": 0.3,
    },
}
_FALLBACK_STYLE: dict[str, float] = {
    "tone": 0.5,
    "diction": 0.5,
    "rhythm": 0.5,
    "narration_distance": 0.5,
    "content_intensity": 0.5,
}


# ---------------------------------------------------------------------------
# SpecBuilder
# ---------------------------------------------------------------------------


class SpecBuildResult:
    """Outcome of a :meth:`SpecBuilder.build` call.

    Attributes
    ----------
    spec : NovelSpec
        The generated specification.
    ai_used : bool
        ``True`` when the spec was derived from AI output rather than
        the deterministic fallback.
    inference_record : InferenceRecord | None
        The raw AI record (``None`` when fallback was used without an AI
        call).
    issues : list[str]
        Any non-fatal issues encountered during construction.
    """

    def __init__(
        self,
        spec: NovelSpec,
        *,
        ai_used: bool = False,
        inference_record: InferenceRecord | None = None,
        issues: list[str] | None = None,
    ) -> None:
        self.spec = spec
        self.ai_used = ai_used
        self.inference_record = inference_record
        self.issues = issues or []


class SpecBuilder:
    """AI-driven spec builder that maps concept → NovelSpec.

    Parameters
    ----------
    ai_config:
        AI layer configuration.  Defaults to mock mode so the builder
        works without credentials.
    executor:
        Pre-built executor (testing convenience).  When provided,
        *ai_config* is ignored.
    """

    STAGE_NAME = "spec_generation"
    PROMPT_ID = "spec_generation"
    MODEL_ID = "gpt-4o-mini"

    def __init__(
        self,
        ai_config: AILayerConfig | None = None,
        *,
        executor: AIExecutor | None = None,
    ) -> None:
        if executor is not None:
            self._executor = executor
        else:
            cfg = ai_config or AILayerConfig(
                mode=AIMode.mock,
                persist_records=False,
            )
            self._executor = AIExecutor(cfg)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
        *,
        genre: str = "",
        chapter_count: int = 24,
        target_word_count: int = 80000,
        style_palette_id: str = "",
        run_id: str = "",
    ) -> SpecBuildResult:
        """Build a NovelSpec from *concept* and *seed* using AI inference.

        Falls back to deterministic generation when AI output cannot be
        parsed into a valid spec.

        Parameters
        ----------
        concept:
            Selected concept packet.
        seed:
            Normalised seed packet.
        genre:
            Explicit genre override; defaults to concept's trope bundle.
        chapter_count:
            Number of chapters (minimum 3).
        target_word_count:
            Target total word count (minimum 10 000).
        style_palette_id:
            Style palette ID; defaults to concept recommendation.
        run_id:
            Optional pipeline run ID for traceability.
        """
        genre = genre or _genre_from_trope_bundle(concept.trope_bundle)
        palette_id = style_palette_id or concept.recommended_style_palette_id

        # Attempt AI inference
        record = self._call_ai(concept, seed, genre, chapter_count, target_word_count, run_id)

        issues: list[str] = []

        if record.status in (InferenceStatus.success, InferenceStatus.fallback_used):
            parsed = record.parsed_result
            if parsed is not None:
                try:
                    spec = self._spec_from_ai(
                        parsed,
                        concept,
                        seed,
                        genre=genre,
                        chapter_count=chapter_count,
                        target_word_count=target_word_count,
                        palette_id=palette_id,
                    )
                    return SpecBuildResult(
                        spec=spec,
                        ai_used=True,
                        inference_record=record,
                    )
                except Exception as exc:
                    issues.append(f"AI output parse failed: {exc}")
                    logger.warning(
                        "AI spec parse failed; falling back to procedural: %s",
                        exc,
                    )
            else:
                issues.append("AI returned unparsed output; using fallback.")
        else:
            issues.append(f"AI call status: {record.status.value}")

        # Deterministic fallback
        spec = self._procedural_fallback(
            concept,
            seed,
            genre=genre,
            chapter_count=chapter_count,
            target_word_count=target_word_count,
            palette_id=palette_id,
        )
        return SpecBuildResult(
            spec=spec,
            ai_used=False,
            inference_record=record,
            issues=issues,
        )

    # ------------------------------------------------------------------
    # AI call
    # ------------------------------------------------------------------

    def _call_ai(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
        genre: str,
        chapter_count: int,
        target_word_count: int,
        run_id: str,
    ) -> InferenceRecord:
        """Execute the spec_generation prompt via AIExecutor."""
        concept_summary = {
            "logline": concept.logline,
            "pitch": concept.pitch,
            "genre": genre,
            "target_audience": concept.target_audience,
            "reader_promise": concept.reader_promise,
            "trope_bundle": concept.trope_bundle.model_dump(),
            "differentiation": concept.differentiation,
            "risk_flags": concept.risk_flags,
            "themes": seed.themes,
            "characters": seed.characters,
            "setting": seed.setting,
            "premise": seed.premise,
            "chapter_count": chapter_count,
        }
        variables = {
            "concept_json": json.dumps(concept_summary, indent=2),
            "target_word_count": str(target_word_count),
        }
        stage_config = StageConfig(
            stage_name=self.STAGE_NAME,
            model_id=self.MODEL_ID,
            prompt_id=self.PROMPT_ID,
            temperature=0.7,
            max_tokens=4096,
            output_parser="json",
            fallback_to_mock=True,
        )
        return self._executor.run_stage(
            stage_config=stage_config,
            variables=variables,
            run_id=run_id,
        )

    # ------------------------------------------------------------------
    # AI output → NovelSpec mapping
    # ------------------------------------------------------------------

    def _spec_from_ai(
        self,
        data: dict[str, Any],
        concept: ConceptPacket,
        seed: SeedPacket,
        *,
        genre: str,
        chapter_count: int,
        target_word_count: int,
        palette_id: str,
    ) -> NovelSpec:
        """Map parsed AI output to a validated NovelSpec.

        The AI output may not match the exact Pydantic schema, so this
        method bridges the gap — extracting what it can from the AI
        response and filling missing fields from the concept/seed.
        """
        # Characters — AI may return list of dicts or a simplified form
        characters = self._extract_characters(data, seed)

        # Story architecture
        act_summaries = data.get("act_summaries") or self._default_act_summaries(
            chapter_count,
            characters,
            seed,
        )
        theme_stmt = data.get("theme_statement") or (
            f"A story about {' and '.join(seed.themes[:2])}"
            if seed.themes
            else "A story about the human condition."
        )
        beat_model = data.get("beat_model", "3-act")

        # Chapter targets
        chapter_targets = data.get("chapter_targets") or self._default_chapter_targets(
            chapter_count,
        )
        # Ensure exact count match
        if len(chapter_targets) != chapter_count:
            chapter_targets = self._default_chapter_targets(chapter_count)

        # Style controls
        style_params = self._resolve_style(data, genre)

        spec = NovelSpec(
            metadata=_metadata(
                "SPEC",
                "novel_spec",
                f"AI-generated Novel Spec — {data.get('title', concept.logline[:60])}",
                depends_on=[concept.metadata.id],
            ),
            lock_status="unlocked",
            commercial_positioning=CommercialPositioning(
                genre=genre,
                subgenre=data.get(
                    "subgenre",
                    concept.trope_bundle.must[0] if concept.trope_bundle.must else genre,
                ),
                audience_segment=data.get(
                    "target_audience",
                    concept.target_audience,
                ),
                promise_statement=data.get(
                    "reader_promise",
                    concept.reader_promise,
                ),
                trope_bundle=concept.trope_bundle,
                comps_shape=data.get(
                    "comps_shape",
                    [f"Comp in {genre} space"],
                ),
                series_strategy=data.get("series_strategy", "Standalone"),
            ),
            story_architecture=StoryArchitecture(
                beat_model=beat_model,
                act_summaries=act_summaries,
                midpoint_turn=data.get(
                    "midpoint_turn",
                    "A revelation changes everything.",
                ),
                climax_design=data.get(
                    "climax_design",
                    f"{characters[0].name} faces the ultimate test.",
                ),
                theme_statement=theme_stmt,
                twist_budget=int(data.get("twist_budget", 2)),
            ),
            characters=characters,
            setting_plan=SettingPlan(
                setting_overview=data.get(
                    "setting_overview",
                    seed.setting,
                ),
                rules=data.get(
                    "setting_rules",
                    [
                        f"Consistent with {genre} conventions",
                        "Internal logic must hold",
                    ],
                ),
                locations=data.get(
                    "locations",
                    [seed.setting, "Secondary location"],
                ),
            ),
            chapter_plan=ChapterPlan(
                chapter_count=chapter_count,
                target_word_count=target_word_count,
                chapter_targets=chapter_targets,
                pov_plan=data.get(
                    "pov_plan",
                    "Single POV" if len(characters) <= 2 else "Multiple POV",
                ),
                cliffhanger_cadence=data.get(
                    "cliffhanger_cadence",
                    "Every 3 chapters",
                ),
            ),
            style_controls=StyleControls(
                palette_id=palette_id,
                tone=style_params["tone"],
                diction=style_params["diction"],
                rhythm=style_params["rhythm"],
                narration_distance=style_params["narration_distance"],
                content_intensity=style_params["content_intensity"],
                banned_moves=data.get("banned_moves", ["purple prose", "author mimicry"]),
            ),
            continuity_plan=ContinuityPlan(
                canonical_facts=data.get(
                    "canonical_facts",
                    [
                        f"Story set in {seed.setting}",
                        f"Protagonist is {characters[0].name}" if characters else "Protagonist TBD",
                    ],
                ),
                setup_payoff_pairs=data.get(
                    "setup_payoff_pairs",
                    [
                        f"{seed.themes[0] if seed.themes else 'mystery'} setup/payoff",
                    ],
                ),
                unresolved_threads=data.get(
                    "unresolved_threads",
                    [
                        f"What drives {characters[0].name}?" if characters else "Central question",
                    ],
                ),
            ),
            qa_expectations=data.get(
                "qa_expectations",
                [
                    "No POV inconsistencies",
                    "Continuity must hold across all chapters",
                    f"Style controls respected (tone={style_params['tone']})",
                    "No unresolved setups without payoffs",
                ],
            ),
        )
        return spec

    # ------------------------------------------------------------------
    # Extraction helpers
    # ------------------------------------------------------------------

    def _extract_characters(
        self,
        data: dict[str, Any],
        seed: SeedPacket,
    ) -> list[CharacterProfile]:
        """Extract character profiles from AI output, falling back to seed."""
        raw = data.get("characters", [])
        profiles: list[CharacterProfile] = []

        if isinstance(raw, list):
            for item in raw:
                if isinstance(item, dict) and item.get("name"):
                    profiles.append(
                        CharacterProfile(
                            character_id=_make_id("CHAR"),
                            name=item["name"],
                            role=item.get("role", "supporting"),
                            wants=item.get("wants", "Central desire"),
                            needs=item.get("needs", "Deep need"),
                            wound=item.get("wound", "Past trauma"),
                            arc=item.get("arc", "Transformation"),
                        )
                    )

        # Fallback to seed characters
        if not profiles:
            roles = ["protagonist", "antagonist", "ally", "mentor", "catalyst"]
            theme_0 = seed.themes[0] if seed.themes else "the story"
            theme_last = seed.themes[-1] if seed.themes else "change"
            for i, name in enumerate(seed.characters[:5]):
                profiles.append(
                    CharacterProfile(
                        character_id=_make_id("CHAR"),
                        name=name,
                        role=roles[i] if i < len(roles) else "supporting",
                        wants=f"Central desire tied to {theme_0}",
                        needs=f"What they truly need: acceptance of {theme_last}",
                        wound=f"Past trauma related to {theme_0}",
                        arc=f"Transformation from resistance to embracing {theme_0}",
                    )
                )

        # Ensure at least one character
        if not profiles:
            profiles.append(
                CharacterProfile(
                    character_id=_make_id("CHAR"),
                    name="Protagonist",
                    role="protagonist",
                    wants="To resolve the central conflict",
                    needs="To understand themselves",
                    wound="A past they cannot escape",
                    arc="From denial to acceptance",
                )
            )

        return profiles

    @staticmethod
    def _resolve_style(data: dict[str, Any], genre: str) -> dict[str, float]:
        """Resolve style parameters from AI output, genre defaults, or fallback."""
        ai_style = data.get("style_parameters") or data.get("style_controls") or {}
        keys = ("tone", "diction", "rhythm", "narration_distance", "content_intensity")
        genre_defaults = _DEFAULT_STYLE.get(genre.lower(), _FALLBACK_STYLE)

        result: dict[str, float] = {}
        for k in keys:
            val = ai_style.get(k)
            if isinstance(val, (int, float)) and 0 <= val <= 1:
                result[k] = float(val)
            else:
                result[k] = genre_defaults.get(k, _FALLBACK_STYLE[k])
        return result

    # ------------------------------------------------------------------
    # Deterministic fallback (mirrors golden_path SpecGenerator)
    # ------------------------------------------------------------------

    def _procedural_fallback(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
        *,
        genre: str,
        chapter_count: int,
        target_word_count: int,
        palette_id: str,
    ) -> NovelSpec:
        """Build a spec purely from structured inputs — no AI required."""
        characters = self._extract_characters({}, seed)
        prot_name = characters[0].name
        theme0 = seed.themes[0] if seed.themes else "the central conflict"
        style_params = _DEFAULT_STYLE.get(genre.lower(), _FALLBACK_STYLE)

        act_summaries = self._default_act_summaries(chapter_count, characters, seed)
        chapter_targets = self._default_chapter_targets(chapter_count)

        return NovelSpec(
            metadata=_metadata(
                "SPEC",
                "novel_spec",
                f"Novel Spec for concept '{concept.logline[:60]}'",
                depends_on=[concept.metadata.id],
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
                midpoint_turn=f"A revelation about {theme0} changes everything.",
                climax_design=f"{prot_name} faces the ultimate test of {theme0}.",
                theme_statement=(
                    f"A story about "
                    f"{' and '.join(seed.themes[:2]) if seed.themes else 'the human condition'}."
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
                target_word_count=target_word_count,
                chapter_targets=chapter_targets,
                pov_plan="Single POV" if len(characters) <= 2 else "Multiple POV",
                cliffhanger_cadence="Every 3 chapters",
            ),
            style_controls=StyleControls(
                palette_id=palette_id,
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
                    f"Protagonist is {characters[0].name}" if characters else "Protagonist TBD",
                ],
                setup_payoff_pairs=[f"{seed.themes[0] if seed.themes else 'mystery'} setup/payoff"],
                unresolved_threads=[
                    f"What drives {characters[0].name}?" if characters else "Central question",
                ],
            ),
            qa_expectations=[
                "No POV inconsistencies",
                "Continuity must hold across all chapters",
                f"Style controls respected (tone={style_params['tone']})",
                "No unresolved setups without payoffs",
            ],
        )

    # ------------------------------------------------------------------
    # Default generators
    # ------------------------------------------------------------------

    @staticmethod
    def _default_act_summaries(
        chapter_count: int,
        characters: list[CharacterProfile],
        seed: SeedPacket,
    ) -> list[str]:
        prot = characters[0].name if characters else "Protagonist"
        return [
            f"Act 1 (Chapters 1-{chapter_count // 3}): Setup — introduce {prot} in {seed.setting}.",
            (
                f"Act 2 (Chapters {chapter_count // 3 + 1}-{2 * chapter_count // 3}): "
                "Confrontation — escalating stakes. Midpoint reversal changes everything."
            ),
            (
                f"Act 3 (Chapters {2 * chapter_count // 3 + 1}-{chapter_count}): "
                f"Resolution — climax and denouement. {prot}'s arc completes."
            ),
        ]

    @staticmethod
    def _default_chapter_targets(chapter_count: int) -> list[str]:
        targets: list[str] = []
        for i in range(1, chapter_count + 1):
            if i == 1:
                targets.append(f"Ch{i}: Hook — open with tension, introduce world and protagonist")
            elif i <= chapter_count // 3:
                targets.append(f"Ch{i}: Setup — deepen character and stakes")
            elif i == chapter_count // 2:
                targets.append(f"Ch{i}: Midpoint — major reversal or revelation")
            elif i <= 2 * chapter_count // 3:
                targets.append(f"Ch{i}: Escalation — rising stakes, complications")
            elif i == chapter_count - 1:
                targets.append(f"Ch{i}: Climax — maximum tension and resolution")
            elif i == chapter_count:
                targets.append(f"Ch{i}: Denouement — emotional landing, loose ends")
            else:
                targets.append(f"Ch{i}: Deepening — advance subplots and tension")
        return targets
