"""Scene-level and arc-level generation architecture.

Provides decomposition of a NovelSpec into arc and scene packets,
scene draft generation via a provider, chapter assembly, and
tracking of revelations and beat coverage.
"""

from __future__ import annotations

import logging
import math
import re
import secrets
from datetime import UTC, date, datetime
from typing import Any

from novelwriter.artifacts import (
    ArcPacket,
    AssemblyReport,
    BeatCoverageReport,
    BeatPlan,
    RevealPlan,
    RevelationLedger,
    SceneDraft,
    SceneObjective,
    ScenePacket,
    SetupPayoffRegistry,
)
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    NovelSpec,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
)
from novelwriter.providers import ProviderRegistry

# ---------------------------------------------------------------------------
# Tuneable constants
# ---------------------------------------------------------------------------

_WORDS_PER_SCENE = 1500
"""Target words per scene used to decide how many scenes a chapter gets."""

_SEAM_OVERLAP_THRESHOLD = 3
"""Maximum shared words at a scene boundary before flagging a seam issue."""

_SEAM_INTENSITY_THRESHOLD = 2
"""Maximum difference in punctuation intensity across a scene boundary."""

_BEAT_MIN_WORD_LENGTH = 3
"""Minimum word length considered meaningful when matching beats to corpus."""

_BEAT_MATCH_RATIO = 0.4
"""Fraction of significant beat words that must appear in the corpus to count as covered."""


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


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_id(prefix: str) -> str:
    """Generate an artifact ID with the given *prefix* and a random hex suffix."""
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _make_metadata(
    artifact_id: str,
    artifact_type: str,
    summary: str,
    depends_on: list[str] | None = None,
) -> BaseMetadata:
    """Create a standard :class:`BaseMetadata` for generated artifacts."""
    today = date.today()
    return BaseMetadata(
        id=artifact_id,
        type=artifact_type,
        status=ArtifactStatus.active,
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


def _distribute_chapters(total: int, num_arcs: int) -> list[int]:
    """Distribute *total* chapters across *num_arcs*, favouring middle arcs."""
    base, remainder = divmod(total, num_arcs)
    counts = [base] * num_arcs
    mid = num_arcs // 2
    for i in range(remainder):
        counts[(mid + i) % num_arcs] += 1
    return counts


# ---------------------------------------------------------------------------
# Post-generation placeholder detection
# ---------------------------------------------------------------------------

_PLACEHOLDER_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("[TODO]", re.compile(r"\[TODO\]", re.IGNORECASE)),
    ("Lorem ipsum", re.compile(r"Lorem\s+ipsum", re.IGNORECASE)),
    ("[INSERT", re.compile(r"\[INSERT", re.IGNORECASE)),
    ("[TBD]", re.compile(r"\[TBD\]", re.IGNORECASE)),
    ("[PLACEHOLDER", re.compile(r"\[PLACEHOLDER", re.IGNORECASE)),
    ("[FIXME", re.compile(r"\[FIXME", re.IGNORECASE)),
    ("filler: blah blah", re.compile(r"blah\s+blah", re.IGNORECASE)),
    ("filler: etc etc", re.compile(r"etc\s+etc", re.IGNORECASE)),
    (
        "scaffolding tag",
        re.compile(
            r"<\s*(?:scene\s+description|dialogue|action\s+sequence|transition)\s*>", re.IGNORECASE
        ),
    ),
    ("TODO comment", re.compile(r"#\s*TODO\b", re.IGNORECASE)),
    ("chapter placeholder", re.compile(r"CHAPTER\s+\d+\s+GOES\s+HERE", re.IGNORECASE)),
    ("flesh out later", re.compile(r"flesh\s+this\s+out\s+later", re.IGNORECASE)),
    ("expand this section", re.compile(r"expand\s+this\s+section", re.IGNORECASE)),
    ("insert description here", re.compile(r"insert\s+description\s+here", re.IGNORECASE)),
    ("add dialogue here", re.compile(r"add\s+dialogue\s+here", re.IGNORECASE)),
]


def check_placeholder_content(text: str) -> list[str]:
    """Return a list of detected placeholder patterns found in *text*.

    Each entry is a human-readable description of the match.  An empty
    list means no placeholders were detected.
    """
    detected: list[str] = []
    for label, pattern in _PLACEHOLDER_PATTERNS:
        matches = pattern.findall(text)
        if matches:
            detected.append(f"{label} (×{len(matches)})" if len(matches) > 1 else label)

    # Repetitive filler: same sentence appearing 3+ times
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    seen: dict[str, int] = {}
    for sentence in sentences:
        key = sentence.lower().strip()
        if len(key.split()) >= 3:
            seen[key] = seen.get(key, 0) + 1
    for key, count in seen.items():
        if count >= 3:
            short = key[:60] + "…" if len(key) > 60 else key
            detected.append(f"Repetitive sentence '{short}' (×{count})")

    return detected


# ---------------------------------------------------------------------------
# ArcDecomposer
# ---------------------------------------------------------------------------


class ArcDecomposer:
    """Decomposes a :class:`NovelSpec` into a list of :class:`ArcPacket` instances."""

    def decompose(
        self,
        spec: NovelSpec,
        child_docs: dict[str, Any] | None = None,
    ) -> list[ArcPacket]:
        story_structure = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="story_structure",
            inline_value=spec.story_architecture,
            field_name="story_architecture",
        )
        chapter_outline = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="chapter_outline_document",
            inline_value=spec.chapter_plan,
            field_name="chapter_plan",
        )
        character_document = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="character_document",
            inline_value=spec.characters,
            field_name="characters",
        )
        characters = (
            character_document.characters
            if hasattr(character_document, "characters")
            else character_document
        )
        act_summaries = story_structure.act_summaries
        num_arcs = len(act_summaries)
        if num_arcs == 0:
            return []

        distribution = _distribute_chapters(chapter_outline.chapter_count, num_arcs)
        setup_pairs = spec.continuity_plan.setup_payoff_pairs

        arcs: list[ArcPacket] = []
        for arc_idx, (summary, chap_count) in enumerate(
            zip(act_summaries, distribution, strict=False)
        ):
            arc_id = _make_id("ARC")
            chapter_ids = [_make_id("CH") for _ in range(chap_count)]

            goals = self._build_goals(story_structure, characters, arc_idx, num_arcs, summary)
            tensions = self._build_tensions(characters, spec, arc_idx, num_arcs)
            resolution = self._build_resolution(story_structure, arc_idx, num_arcs, summary)
            payoffs = self._distribute_payoffs(setup_pairs, arc_idx, num_arcs)

            arc = ArcPacket(
                metadata=_make_metadata(
                    arc_id,
                    "arc_packet",
                    f"Arc {arc_idx + 1}: {summary[:60]}",
                    depends_on=[spec.metadata.id],
                ),
                arc_number=arc_idx + 1,
                arc_title=f"Act {arc_idx + 1}",
                arc_summary=summary,
                chapter_ids=chapter_ids,
                arc_goals=goals,
                arc_tensions=tensions,
                arc_resolution=resolution,
                setup_payoffs=payoffs,
            )
            arcs.append(arc)

        return arcs

    # -- private helpers ------------------------------------------------------

    @staticmethod
    def _build_goals(
        story_structure: Any,
        characters: list[Any] | None,
        idx: int,
        total: int,
        summary: str,
    ) -> list[str]:
        goals = [summary]
        chars = characters or []
        theme = story_structure.theme_statement

        if idx == 0:
            if chars:
                names = ", ".join(c.name for c in chars[:3])
                goals.append(f"Introduce {names}")
            goals.append(f"Establish theme: {theme}")
        elif idx == total - 1:
            goals.append(f"Deliver climax: {story_structure.climax_design}")
            goals.append(f"Resolve theme: {theme}")
        else:
            goals.append(f"Develop midpoint: {story_structure.midpoint_turn}")
            if chars:
                goals.append(f"Deepen conflict for {chars[0].name}")
        return goals

    @staticmethod
    def _build_tensions(
        characters: list[Any] | None,
        spec: NovelSpec,
        idx: int,
        total: int,
    ) -> list[str]:
        tensions: list[str] = []
        for char in characters or []:
            tensions.append(f"{char.name}: wants {char.wants} vs needs {char.needs}")
        threads = spec.continuity_plan.unresolved_threads
        if threads:
            start = idx * len(threads) // total
            end = (idx + 1) * len(threads) // total
            tensions.extend(threads[start:end])
        return tensions if tensions else ["Narrative tension from premise"]

    @staticmethod
    def _build_resolution(story_structure: Any, idx: int, total: int, summary: str) -> str:
        if idx == total - 1:
            return story_structure.climax_design
        return f"Partial resolution of {summary[:80]}"

    @staticmethod
    def _distribute_payoffs(pairs: list[str], idx: int, total: int) -> list[str]:
        if not pairs:
            return []
        start = idx * len(pairs) // total
        end = (idx + 1) * len(pairs) // total
        return pairs[start:end]


# ---------------------------------------------------------------------------
# SceneDecomposer
# ---------------------------------------------------------------------------

_CONFLICT_CYCLE = ["internal", "interpersonal", "external", "situational"]

_EMOTIONAL_ARCS: dict[int, list[tuple[str, str]]] = {
    2: [("neutral", "tense"), ("tense", "resolved")],
    3: [("neutral", "tense"), ("tense", "heightened"), ("heightened", "resolved")],
    4: [
        ("neutral", "curious"),
        ("curious", "tense"),
        ("tense", "heightened"),
        ("heightened", "resolved"),
    ],
}

_PACING_LABELS: dict[int, list[str]] = {
    2: ["opening", "climax"],
    3: ["opening", "building", "climax"],
    4: ["opening", "building", "climax", "resolution"],
}


class SceneDecomposer:
    """Decomposes a single chapter into :class:`ScenePacket` instances."""

    def decompose_chapter(
        self,
        chapter_index: int,
        arc: ArcPacket,
        spec: NovelSpec,
        child_docs: dict[str, Any] | None = None,
    ) -> list[ScenePacket]:
        chapter_outline = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="chapter_outline_document",
            inline_value=spec.chapter_plan,
            field_name="chapter_plan",
        )
        story_structure = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="story_structure",
            inline_value=spec.story_architecture,
            field_name="story_architecture",
        )
        character_document = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="character_document",
            inline_value=spec.characters,
            field_name="characters",
        )
        world_setting = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="world_setting",
            inline_value=spec.setting_plan,
            field_name="setting_plan",
        )
        characters = (
            character_document.characters
            if hasattr(character_document, "characters")
            else character_document
        )

        chapter_word_target = chapter_outline.target_word_count // max(
            chapter_outline.chapter_count, 1
        )
        scene_count = self._scene_count_for(chapter_word_target)
        words_per_scene = chapter_word_target // scene_count

        local_idx = self._local_chapter_index(
            chapter_index,
            arc,
            chapter_outline.chapter_count,
            len(story_structure.act_summaries),
        )
        chapter_id = arc.chapter_ids[local_idx]

        pov = self._assign_pov(chapter_outline.pov_plan, characters, chapter_index)
        setting = self._pick_setting(world_setting, chapter_index)
        emotional_pairs = _EMOTIONAL_ARCS[scene_count]
        pacing = _PACING_LABELS[scene_count]

        scenes: list[ScenePacket] = []
        for s_idx in range(scene_count):
            scene_id = _make_id("SCN")
            objectives = self._build_objectives(arc, spec, s_idx, scene_count)
            conflict = _CONFLICT_CYCLE[(chapter_index + s_idx) % len(_CONFLICT_CYCLE)]
            emo_in, emo_out = emotional_pairs[s_idx]
            info_revealed = self._pick_revelations(spec, arc, s_idx, scene_count)

            scene = ScenePacket(
                metadata=_make_metadata(
                    scene_id,
                    "scene_packet",
                    f"Ch{chapter_index + 1} Scene {s_idx + 1}",
                    depends_on=[arc.metadata.id, chapter_id],
                ),
                arc_id=arc.metadata.id,
                chapter_id=chapter_id,
                scene_number=s_idx + 1,
                scene_objectives=objectives,
                pov_character=pov,
                setting_snapshot=setting,
                emotional_state_in=emo_in,
                emotional_state_out=emo_out,
                conflict_type=conflict,
                information_revealed=info_revealed,
                pacing_notes=pacing[s_idx],
                word_count_target=words_per_scene,
            )
            scenes.append(scene)

        return scenes

    # -- private helpers ------------------------------------------------------

    @staticmethod
    def _scene_count_for(chapter_word_target: int) -> int:
        raw = math.ceil(chapter_word_target / _WORDS_PER_SCENE)
        return min(4, max(2, raw))

    @staticmethod
    def _local_chapter_index(
        chapter_index: int,
        arc: ArcPacket,
        chapter_count: int,
        num_arcs: int,
    ) -> int:
        """Map a global *chapter_index* to the local position inside *arc*."""
        distribution = _distribute_chapters(chapter_count, num_arcs)
        arc_start = sum(distribution[: arc.arc_number - 1])
        return chapter_index - arc_start

    @staticmethod
    def _assign_pov(pov_plan: str, characters: list[Any] | None, chapter_index: int) -> str:
        if not characters:
            return "Narrator"
        plan = pov_plan.lower()
        if "single" in plan:
            protagonists = [c for c in characters if c.role.lower() == "protagonist"]
            return protagonists[0].name if protagonists else characters[0].name
        return characters[chapter_index % len(characters)].name

    @staticmethod
    def _pick_setting(world_setting: Any, chapter_index: int) -> str:
        locations = world_setting.locations
        if locations:
            return locations[chapter_index % len(locations)]
        return world_setting.setting_overview

    @staticmethod
    def _build_objectives(
        arc: ArcPacket,
        spec: NovelSpec,
        scene_idx: int,
        scene_count: int,
    ) -> list[SceneObjective]:
        objectives: list[SceneObjective] = []
        if scene_idx == 0:
            objectives.append(
                SceneObjective(
                    type="setup",
                    description=f"Establish context for {arc.arc_title}",
                )
            )
        if scene_idx == scene_count - 1:
            objectives.append(
                SceneObjective(
                    type="resolution",
                    description="Drive toward chapter conclusion",
                )
            )
        if arc.arc_goals:
            goal = arc.arc_goals[scene_idx % len(arc.arc_goals)]
            objectives.append(SceneObjective(type="arc_goal", description=goal))
        if arc.arc_tensions:
            tension = arc.arc_tensions[scene_idx % len(arc.arc_tensions)]
            objectives.append(SceneObjective(type="tension", description=tension))
        if not objectives:
            objectives.append(
                SceneObjective(type="development", description="Advance the narrative")
            )
        return objectives

    @staticmethod
    def _pick_revelations(
        spec: NovelSpec,
        arc: ArcPacket,
        scene_idx: int,
        scene_count: int,
    ) -> list[str]:
        revelations: list[str] = []
        if scene_idx == scene_count - 1 and arc.setup_payoffs:
            revelations.append(arc.setup_payoffs[scene_idx % len(arc.setup_payoffs)])
        threads = spec.continuity_plan.unresolved_threads
        if threads and scene_idx == scene_count // 2:
            revelations.append(f"Hint: {threads[scene_idx % len(threads)]}")
        return revelations

    def regenerate_scene(
        self,
        scene: ScenePacket,
        feedback: list[str],
        preserve_objectives: bool = True,
    ) -> ScenePacket:
        """Regenerate a scene packet incorporating feedback while preserving
        validated neighbouring scenes.  Returns a new ScenePacket with updated
        metadata."""
        new_id = _make_id("SCN")
        feedback_note = "; ".join(feedback)

        if preserve_objectives:
            objectives = list(scene.scene_objectives)
        else:
            objectives = [
                SceneObjective(
                    type="revision",
                    description=f"Revised per feedback: {feedback_note[:120]}",
                )
            ]

        pacing = scene.pacing_notes
        if any("pacing" in f.lower() for f in feedback):
            pacing = f"revised-pacing: {pacing}"

        emotional_out = scene.emotional_state_out
        if any("emotion" in f.lower() or "tone" in f.lower() for f in feedback):
            emotional_out = f"adjusted-{emotional_out}"

        return ScenePacket(
            metadata=_make_metadata(
                new_id,
                "scene_packet",
                f"Regenerated from {scene.metadata.id}: {feedback_note[:40]}",
                depends_on=[scene.metadata.id],
            ),
            arc_id=scene.arc_id,
            chapter_id=scene.chapter_id,
            scene_number=scene.scene_number,
            scene_objectives=objectives,
            pov_character=scene.pov_character,
            setting_snapshot=scene.setting_snapshot,
            emotional_state_in=scene.emotional_state_in,
            emotional_state_out=emotional_out,
            conflict_type=scene.conflict_type,
            information_revealed=list(scene.information_revealed),
            pacing_notes=pacing,
            word_count_target=scene.word_count_target,
        )


# ---------------------------------------------------------------------------
# SceneDrafter
# ---------------------------------------------------------------------------


class SceneDrafter:
    """Generates a :class:`SceneDraft` from a :class:`ScenePacket` using an AI provider."""

    def __init__(
        self,
        provider_registry: ProviderRegistry,
        scene_lexicon_pack_id: str | None = None,
    ) -> None:
        self._registry = provider_registry
        self._scene_lexicon: dict = load_scene_lexicon(scene_lexicon_pack_id)

    def draft(self, scene: ScenePacket, context: dict) -> SceneDraft:
        prompt = self._build_prompt(scene, context, self._scene_lexicon)
        provider = self._registry.get_best_for_task("scene_drafting")
        response = provider.generate(prompt, "scene_drafting")

        word_count = len(response.text.split())
        quality_flags = self._evaluate_quality(response.text, scene)

        draft_id = _make_id("DFT")
        return SceneDraft(
            metadata=_make_metadata(
                draft_id,
                "scene_draft",
                f"Draft for {scene.metadata.id}",
                depends_on=[scene.metadata.id],
            ),
            scene_packet_id=scene.metadata.id,
            draft_text=response.text,
            word_count=word_count,
            provider_used=response.provider_id,
            generation_timestamp=datetime.now(tz=UTC).isoformat(),
            quality_flags=quality_flags,
        )

    @staticmethod
    def _build_prompt(scene: ScenePacket, context: dict, lexicon: dict | None = None) -> str:
        objectives_text = "; ".join(f"{o.type}: {o.description}" for o in scene.scene_objectives)
        lines = [
            f"Write a scene of approximately {scene.word_count_target} words.",
            f"POV character: {scene.pov_character}.",
            f"Setting: {scene.setting_snapshot}.",
            f"Emotional arc: {scene.emotional_state_in} -> {scene.emotional_state_out}.",
            f"Conflict type: {scene.conflict_type}.",
            f"Objectives: {objectives_text}.",
            f"Pacing: {scene.pacing_notes}.",
        ]
        if scene.information_revealed:
            lines.append(f"Information to reveal: {', '.join(scene.information_revealed)}.")
        for key, value in context.items():
            lines.append(f"{key}: {value}")
        if lexicon:
            record = lexicon.get("record", {}) if isinstance(lexicon.get("record"), dict) else {}
            label = lexicon.get("label")
            if isinstance(label, str) and label.strip():
                lines.append(f"Scene lexicon control: {label}.")
            summary = lexicon.get("summary")
            if isinstance(summary, str) and summary.strip():
                lines.append(f"Scene lexicon summary: {summary}")
            sensory = record.get("sensory_channels")
            if isinstance(sensory, list) and sensory:
                lines.append(
                    "Prioritize sensory channels: "
                    + ", ".join(str(item) for item in sensory[:3])
                    + "."
                )
            actions = record.get("action_affordances")
            if isinstance(actions, list) and actions:
                lines.append(
                    "Use action affordances such as: "
                    + " | ".join(str(item) for item in actions[:2])
                    + "."
                )
            interactions = record.get("interaction_affordances")
            if isinstance(interactions, list) and interactions:
                lines.append(
                    "Interaction pressure should exploit: "
                    + " | ".join(str(item) for item in interactions[:2])
                    + "."
                )
            pressure = (
                record.get("emotional_pressure_profile")
                if isinstance(record.get("emotional_pressure_profile"), dict)
                else {}
            )
            if pressure:
                baseline = pressure.get("baseline")
                triggers = pressure.get("escalation_triggers")
                if isinstance(baseline, str) and baseline.strip():
                    lines.append(f"Pressure baseline: {baseline}.")
                if isinstance(triggers, list) and triggers:
                    lines.append(
                        "Escalate when: " + ", ".join(str(item) for item in triggers[:2]) + "."
                    )
            continuity_risks = record.get("continuity_risks")
            if isinstance(continuity_risks, list) and continuity_risks:
                lines.append(
                    "Continuity risks to preserve: "
                    + " | ".join(str(item) for item in continuity_risks[:2])
                    + "."
                )
        return "\n".join(lines)

    @staticmethod
    def _evaluate_quality(text: str, scene: ScenePacket) -> list[str]:
        flags: list[str] = []
        if not text.strip():
            flags.append("empty_output")
            return flags
        word_count = len(text.split())
        target = scene.word_count_target
        if word_count < target * 0.8:
            flags.append("under_target_length")
        if word_count > target * 1.2:
            flags.append("over_target_length")
        if len(text) < 50:
            flags.append("suspiciously_short")
        return flags


# ---------------------------------------------------------------------------
# ChapterAssembler
# ---------------------------------------------------------------------------

_SCENE_BREAK = "\n\n* * *\n\n"


class ChapterAssembler:
    """Assembles :class:`SceneDraft` instances into a chapter :class:`AssemblyReport`."""

    def assemble(self, scenes: list[SceneDraft], chapter_id: str) -> AssemblyReport:
        scene_texts = [s.draft_text for s in scenes]
        total_words = sum(s.word_count for s in scenes)
        seam_quality = self._evaluate_seams(scene_texts)

        notes_map = {
            "smooth": "Transitions appear smooth.",
            "rough": "Some transitions may need manual smoothing.",
            "flagged": "Scene transitions need attention; tone or pacing shifts detected.",
        }

        report_id = _make_id("ASM")
        return AssemblyReport(
            metadata=_make_metadata(
                report_id,
                "assembly_report",
                f"Assembly for {chapter_id}",
                depends_on=[s.metadata.id for s in scenes],
            ),
            chapter_id=chapter_id,
            scene_ids=[s.metadata.id for s in scenes],
            assembly_strategy="sequential_with_breaks",
            total_word_count=total_words,
            seam_quality=seam_quality,
            notes=notes_map[seam_quality],
        )

    @staticmethod
    def _evaluate_seams(texts: list[str]) -> str:
        if len(texts) <= 1:
            return "smooth"

        issues = 0
        for i in range(len(texts) - 1):
            current_end = texts[i].strip()
            next_start = texts[i + 1].strip()

            if not current_end or not next_start:
                issues += 1
                continue

            tail = current_end[-200:]
            head = next_start[:200]

            tail_words = {w.lower().strip(".,!?;:'\"") for w in tail.split()[-6:]}
            head_words = {w.lower().strip(".,!?;:'\"") for w in head.split()[:6]}
            if len(tail_words & head_words) > _SEAM_OVERLAP_THRESHOLD:
                issues += 1

            tail_intensity = tail.count("!") + tail.count("?")
            head_intensity = head.count("!") + head.count("?")
            if abs(tail_intensity - head_intensity) > _SEAM_INTENSITY_THRESHOLD:
                issues += 1

        total_seams = len(texts) - 1
        if issues == 0:
            return "smooth"
        if issues <= total_seams:
            return "rough"
        return "flagged"


# ---------------------------------------------------------------------------
# RevelationTracker
# ---------------------------------------------------------------------------


class RevelationTracker:
    """Tracks information revelations across scenes within a chapter."""

    def track(self, chapter_id: str, scenes: list[ScenePacket]) -> RevelationLedger:
        revelations: list[dict] = []
        for scene in scenes:
            for info in scene.information_revealed:
                revelations.append(
                    {
                        "scene_id": scene.metadata.id,
                        "scene_number": scene.scene_number,
                        "revelation": info,
                    }
                )

        ledger_id = _make_id("REV")
        return RevelationLedger(
            metadata=_make_metadata(
                ledger_id,
                "revelation_ledger",
                f"Revelations for {chapter_id}",
                depends_on=[chapter_id],
            ),
            chapter_id=chapter_id,
            revelations=revelations,
        )


# ---------------------------------------------------------------------------
# BeatTracker
# ---------------------------------------------------------------------------


class BeatTracker:
    """Assesses beat coverage by mapping spec beats to arc/scene content."""

    def assess(
        self,
        spec: NovelSpec,
        arcs: list[ArcPacket],
        scenes: list[ScenePacket],
        child_docs: dict[str, Any] | None = None,
    ) -> BeatCoverageReport:
        beats_planned = self._extract_planned_beats(spec, child_docs=child_docs)
        beats_covered = self._find_covered_beats(beats_planned, arcs, scenes)
        beats_missing = [b for b in beats_planned if b not in beats_covered]
        coverage_rate = len(beats_covered) / len(beats_planned) if beats_planned else 1.0

        report_id = _make_id("BEAT")
        return BeatCoverageReport(
            metadata=_make_metadata(
                report_id,
                "beat_coverage_report",
                f"Beat coverage for {spec.metadata.id}",
                depends_on=[spec.metadata.id],
            ),
            spec_id=spec.metadata.id,
            beats_planned=beats_planned,
            beats_covered=beats_covered,
            beats_missing=beats_missing,
            coverage_rate=round(coverage_rate, 4),
        )

    @staticmethod
    def _extract_planned_beats(
        spec: NovelSpec, child_docs: dict[str, Any] | None = None
    ) -> list[str]:
        arch = _resolve_authoritative_value(
            spec,
            child_docs,
            doc_type="story_structure",
            inline_value=spec.story_architecture,
            field_name="story_architecture",
        )
        beats: list[str] = list(arch.act_summaries)
        if arch.midpoint_turn:
            beats.append(arch.midpoint_turn)
        if arch.climax_design:
            beats.append(arch.climax_design)
        if arch.theme_statement:
            beats.append(arch.theme_statement)
        return beats

    @staticmethod
    def _find_covered_beats(
        planned: list[str],
        arcs: list[ArcPacket],
        scenes: list[ScenePacket],
    ) -> list[str]:
        corpus_parts: list[str] = []
        for arc in arcs:
            corpus_parts.append(arc.arc_summary.lower())
            corpus_parts.extend(g.lower() for g in arc.arc_goals)
            corpus_parts.append(arc.arc_resolution.lower())
        for scene in scenes:
            for obj in scene.scene_objectives:
                corpus_parts.append(obj.description.lower())
        corpus = " ".join(corpus_parts)

        covered: list[str] = []
        for beat in planned:
            words = [w.lower() for w in beat.split() if len(w) > _BEAT_MIN_WORD_LENGTH]
            if not words:
                covered.append(beat)
                continue
            matches = sum(1 for w in words if w in corpus)
            if matches / len(words) >= _BEAT_MATCH_RATIO:
                covered.append(beat)
        return covered


# ---------------------------------------------------------------------------
# NovelDecomposer
# ---------------------------------------------------------------------------


class NovelDecomposer:
    """Top-level orchestrator: decomposes a NovelSpec into arcs and per-chapter scenes."""

    def decompose(
        self,
        spec: NovelSpec,
        child_docs: dict[str, Any] | None = None,
    ) -> tuple[list[ArcPacket], list[list[ScenePacket]]]:
        arc_decomposer = ArcDecomposer()
        scene_decomposer = SceneDecomposer()

        arcs = arc_decomposer.decompose(spec, child_docs=child_docs)

        all_scenes: list[list[ScenePacket]] = []
        global_chapter_idx = 0
        for arc in arcs:
            for _ in arc.chapter_ids:
                chapter_scenes = scene_decomposer.decompose_chapter(
                    global_chapter_idx,
                    arc,
                    spec,
                    child_docs=child_docs,
                )
                all_scenes.append(chapter_scenes)
                global_chapter_idx += 1

        return arcs, all_scenes

    def replan_from_scene(
        self,
        spec: NovelSpec,
        completed_scenes: list[ScenePacket],
        deviation_notes: list[str],
    ) -> tuple[list[ArcPacket], list[list[ScenePacket]]]:
        """Re-plan remaining arcs/scenes when actual generated state deviates.

        *completed_scenes* are kept as-is.  Returns ``(new_arcs,
        new_scenes_by_arc)`` where the first entries correspond to already-
        completed work and later entries are freshly planned.
        """
        arc_decomposer = ArcDecomposer()
        scene_decomposer = SceneDecomposer()

        new_arcs = arc_decomposer.decompose(spec)

        all_scenes: list[list[ScenePacket]] = []
        global_chapter_idx = 0
        for arc in new_arcs:
            for chapter_id in arc.chapter_ids:
                chapter_completed = [s for s in completed_scenes if s.chapter_id == chapter_id]
                if chapter_completed:
                    all_scenes.append(chapter_completed)
                else:
                    chapter_scenes = scene_decomposer.decompose_chapter(
                        global_chapter_idx, arc, spec
                    )
                    if deviation_notes:
                        deviation_summary = "; ".join(deviation_notes)
                        adjusted: list[ScenePacket] = []
                        for sc in chapter_scenes:
                            objectives = list(sc.scene_objectives) + [
                                SceneObjective(
                                    type="deviation_adjustment",
                                    description=f"Adjust for: {deviation_summary[:120]}",
                                )
                            ]
                            adjusted.append(
                                ScenePacket(
                                    metadata=sc.metadata,
                                    arc_id=sc.arc_id,
                                    chapter_id=sc.chapter_id,
                                    scene_number=sc.scene_number,
                                    scene_objectives=objectives,
                                    pov_character=sc.pov_character,
                                    setting_snapshot=sc.setting_snapshot,
                                    emotional_state_in=sc.emotional_state_in,
                                    emotional_state_out=sc.emotional_state_out,
                                    conflict_type=sc.conflict_type,
                                    information_revealed=sc.information_revealed,
                                    pacing_notes=sc.pacing_notes,
                                    word_count_target=sc.word_count_target,
                                )
                            )
                        all_scenes.append(adjusted)
                    else:
                        all_scenes.append(chapter_scenes)
                global_chapter_idx += 1

        return new_arcs, all_scenes


# ---------------------------------------------------------------------------
# BeatPlanner
# ---------------------------------------------------------------------------

_FINAL_BEAT_MAP: dict[str, str] = {
    "resolved": "resolution",
    "tense": "cliffhanger",
    "heightened": "turn",
    "curious": "turn",
}


class BeatPlanner:
    """Derives beat-level micro-goals from scene packets."""

    def plan_beats(self, scene: ScenePacket, target_beats: int = 4) -> BeatPlan:
        """Create a beat plan from a scene packet.

        Each beat gets a *type* (setup, escalation, turn, resolution, reveal),
        *description*, *target_emotion*, and *word_budget* proportional to the
        scene's word-count target.
        """
        target_beats = max(2, target_beats)
        total_budget = scene.word_count_target
        beats: list[dict] = []

        # --- word budget distribution ---
        # setup 20%, middle beats split 50%, final beat 30%
        setup_budget = int(total_budget * 0.20)
        final_budget = int(total_budget * 0.30)
        middle_count = target_beats - 2
        if middle_count > 0:
            middle_each = int(total_budget * 0.50) // middle_count
        else:
            middle_each = 0
            setup_budget = int(total_budget * 0.50)
            final_budget = total_budget - setup_budget

        has_reveal = bool(scene.information_revealed)
        objective_types = {o.type for o in scene.scene_objectives}

        # Beat 1: setup
        beats.append(
            {
                "beat_id": _make_id("BT"),
                "type": "setup",
                "description": f"Establish scene: {scene.setting_snapshot[:60]}",
                "target_emotion": scene.emotional_state_in,
                "word_budget": setup_budget,
            }
        )

        # Middle beats
        reveal_placed = False
        for m_idx in range(middle_count):
            if has_reveal and not reveal_placed and m_idx == middle_count - 1:
                beat_type = "reveal"
                desc = f"Reveal: {scene.information_revealed[0][:80]}"
                reveal_placed = True
            elif "tension" in objective_types or "arc_goal" in objective_types:
                beat_type = "escalation"
                desc = f"Escalate conflict ({scene.conflict_type})"
            else:
                beat_type = "development"
                desc = "Develop character/plot"

            beats.append(
                {
                    "beat_id": _make_id("BT"),
                    "type": beat_type,
                    "description": desc,
                    "target_emotion": (
                        scene.emotional_state_out
                        if m_idx == middle_count - 1
                        else scene.emotional_state_in
                    ),
                    "word_budget": middle_each,
                }
            )

        # Final beat
        final_type = _FINAL_BEAT_MAP.get(scene.emotional_state_out, "turn")
        beats.append(
            {
                "beat_id": _make_id("BT"),
                "type": final_type,
                "description": f"Scene conclusion ({final_type})",
                "target_emotion": scene.emotional_state_out,
                "word_budget": final_budget,
            }
        )

        plan_id = _make_id("BP")
        return BeatPlan(
            metadata=_make_metadata(
                plan_id,
                "beat_plan",
                f"Beat plan for {scene.metadata.id}",
                depends_on=[scene.metadata.id],
            ),
            scene_id=scene.metadata.id,
            beats=beats,
            total_word_budget=total_budget,
            pacing_strategy=scene.pacing_notes,
        )


# ---------------------------------------------------------------------------
# RevealTracker
# ---------------------------------------------------------------------------


class RevealTracker:
    """Tracks information revelation across the narrative."""

    def __init__(self, spec: NovelSpec) -> None:
        self._spec = spec
        self._planned = list(spec.continuity_plan.unresolved_threads)

    def build_reveal_plan(self, scene_packets: list[ScenePacket]) -> RevealPlan:
        """Build a reveal plan by mapping *information_revealed* in scenes to
        planned revelations from the spec."""
        reveals: list[dict] = []
        delivered = 0

        for planned_item in self._planned:
            actual_scene: str | None = None
            status = "pending"
            for scene in scene_packets:
                for info in scene.information_revealed:
                    if self._matches(planned_item, info):
                        actual_scene = scene.metadata.id
                        status = "delivered"
                        delivered += 1
                        break
                if actual_scene:
                    break
            reveals.append(
                {
                    "reveal_id": _make_id("RV"),
                    "content": planned_item,
                    "planned_scene": None,
                    "actual_scene": actual_scene,
                    "status": status,
                }
            )

        plan_id = _make_id("RP")
        return RevealPlan(
            metadata=_make_metadata(
                plan_id,
                "reveal_plan",
                f"Reveal plan for {self._spec.metadata.id}",
                depends_on=[self._spec.metadata.id],
            ),
            spec_id=self._spec.metadata.id,
            reveals=reveals,
            total_reveals=len(reveals),
            reveals_delivered=delivered,
            reveals_pending=len(reveals) - delivered,
        )

    def check_reveal_timing(self, reveal_plan: RevealPlan) -> list[dict]:
        """Check for reveal timing issues.

        Returns a list of ``{reveal_id, issue, severity}`` dicts for:
        - Reveals too early in the narrative (first 10%)
        - Reveals too close together
        - Reveals missing from any scene
        """
        issues: list[dict] = []
        total = reveal_plan.total_reveals
        if total == 0:
            return issues

        delivered_indices: list[int] = []
        for idx, reveal in enumerate(reveal_plan.reveals):
            if reveal["status"] == "pending":
                issues.append(
                    {
                        "reveal_id": reveal["reveal_id"],
                        "issue": "Reveal not assigned to any scene",
                        "severity": "warning",
                    }
                )
            else:
                delivered_indices.append(idx)

        # Check for reveals too early
        for idx in delivered_indices:
            if total > 1 and idx == 0:
                position = idx / max(total - 1, 1)
                if position < 0.1:
                    issues.append(
                        {
                            "reveal_id": reveal_plan.reveals[idx]["reveal_id"],
                            "issue": "Reveal placed very early in narrative",
                            "severity": "info",
                        }
                    )

        # Check for reveals too close together
        for i in range(len(delivered_indices) - 1):
            if delivered_indices[i + 1] - delivered_indices[i] <= 1:
                issues.append(
                    {
                        "reveal_id": reveal_plan.reveals[delivered_indices[i + 1]]["reveal_id"],
                        "issue": "Reveal too close to preceding reveal",
                        "severity": "warning",
                    }
                )

        return issues

    @staticmethod
    def _matches(planned: str, actual: str) -> bool:
        """Fuzzy match: check if significant words from the planned item
        appear in the actual revelation string."""
        planned_words = {w.lower() for w in planned.split() if len(w) > _BEAT_MIN_WORD_LENGTH}
        if not planned_words:
            return False
        actual_lower = actual.lower()
        hits = sum(1 for w in planned_words if w in actual_lower)
        return hits / len(planned_words) >= _BEAT_MATCH_RATIO


# ---------------------------------------------------------------------------
# SetupPayoffTracker
# ---------------------------------------------------------------------------


class SetupPayoffTracker:
    """Tracks setup/payoff pairs across the narrative."""

    def __init__(self, spec: NovelSpec) -> None:
        self._spec = spec
        self._pairs = list(spec.continuity_plan.setup_payoff_pairs)

    def build_registry(self, scene_packets: list[ScenePacket]) -> SetupPayoffRegistry:
        """Build a setup/payoff registry from scene packets.

        Match scene objectives and *information_revealed* against planned
        setup/payoff pairs.
        """
        entries: list[dict] = []
        resolved = 0

        for pair_text in self._pairs:
            entry_id = _make_id("SP")
            setup_scene: str | None = None
            payoff_scene: str | None = None

            parts = pair_text.split("/")
            setup_text = parts[0].strip() if parts else pair_text
            payoff_text = parts[1].strip() if len(parts) > 1 else ""

            for scene in scene_packets:
                scene_corpus = self._scene_corpus(scene)
                if not setup_scene and self._text_in_corpus(setup_text, scene_corpus):
                    setup_scene = scene.metadata.id
                if (
                    payoff_text
                    and not payoff_scene
                    and self._text_in_corpus(payoff_text, scene_corpus)
                ):
                    payoff_scene = scene.metadata.id

            status = "dangling"
            if setup_scene and payoff_scene:
                status = "resolved"
                resolved += 1
            elif setup_scene:
                status = "setup_only"

            entries.append(
                {
                    "entry_id": entry_id,
                    "setup_text": setup_text,
                    "payoff_text": payoff_text,
                    "setup_scene": setup_scene,
                    "payoff_scene": payoff_scene,
                    "status": status,
                }
            )

        dangling = len(entries) - resolved
        registry_id = _make_id("SPR")
        return SetupPayoffRegistry(
            metadata=_make_metadata(
                registry_id,
                "setup_payoff_registry",
                f"Setup/payoff registry for {self._spec.metadata.id}",
                depends_on=[self._spec.metadata.id],
            ),
            spec_id=self._spec.metadata.id,
            entries=entries,
            total_setups=len(entries),
            resolved_count=resolved,
            dangling_count=dangling,
        )

    def find_dangling_setups(self, registry: SetupPayoffRegistry) -> list[str]:
        """Return *entry_id* values of setups that haven't been paid off."""
        return [e["entry_id"] for e in registry.entries if e["status"] != "resolved"]

    @staticmethod
    def _scene_corpus(scene: ScenePacket) -> str:
        parts = [o.description.lower() for o in scene.scene_objectives]
        parts.extend(i.lower() for i in scene.information_revealed)
        return " ".join(parts)

    @staticmethod
    def _text_in_corpus(text: str, corpus: str) -> bool:
        words = {w.lower() for w in text.split() if len(w) > _BEAT_MIN_WORD_LENGTH}
        if not words:
            return False
        hits = sum(1 for w in words if w in corpus)
        return hits / len(words) >= _BEAT_MATCH_RATIO


# ---------------------------------------------------------------------------
# Scene Lexicon Loader (WS-8B)
# ---------------------------------------------------------------------------

_scene_engine_logger = logging.getLogger(__name__)


def load_scene_lexicon(record_id: str | None = None) -> dict:
    """Load one validated promoted scene lexicon record plus its source payload."""
    try:
        from novelwriter.library_content import (
            load_promoted_runtime_record,
            load_source_library_record,
        )

        promoted_record = load_promoted_runtime_record("scene_lexicon_pack", record_id)
        source_record = load_source_library_record("scene_lexicon_pack", record_id)
    except Exception as exc:  # pragma: no cover - defensive fail-open
        _scene_engine_logger.warning("Failed to load promoted scene lexicon record: %s", exc)
        return {}
    if promoted_record is None or source_record is None:
        _scene_engine_logger.warning("Promoted scene lexicon record is unavailable.")
        return {}
    return {
        "record_id": promoted_record.get("record_id"),
        "label": promoted_record.get("label"),
        "summary": promoted_record.get("summary"),
        "selection_cues": list(promoted_record.get("selection_cues", [])),
        "record": source_record,
    }
