"""Scene-level and arc-level generation architecture.

Provides decomposition of a NovelSpec into arc and scene packets,
scene draft generation via a provider, chapter assembly, and
tracking of revelations and beat coverage.
"""

from __future__ import annotations

import math
import secrets
from datetime import date, datetime, timezone
from typing import Optional

from novelwriter.models import (
    BaseMetadata,
    NovelSpec,
    ArtifactStatus,
    Provenance,
    ProvenanceSource,
    ProvenanceRights,
)
from novelwriter.artifacts import (
    ScenePacket,
    SceneObjective,
    SceneDraft,
    ArcPacket,
    AssemblyReport,
    RevelationLedger,
    BeatCoverageReport,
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
    depends_on: Optional[list[str]] = None,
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
# ArcDecomposer
# ---------------------------------------------------------------------------


class ArcDecomposer:
    """Decomposes a :class:`NovelSpec` into a list of :class:`ArcPacket` instances."""

    def decompose(self, spec: NovelSpec) -> list[ArcPacket]:
        act_summaries = spec.story_architecture.act_summaries
        num_arcs = len(act_summaries)
        if num_arcs == 0:
            return []

        distribution = _distribute_chapters(spec.chapter_plan.chapter_count, num_arcs)
        setup_pairs = spec.continuity_plan.setup_payoff_pairs

        arcs: list[ArcPacket] = []
        for arc_idx, (summary, chap_count) in enumerate(
            zip(act_summaries, distribution)
        ):
            arc_id = _make_id("ARC")
            chapter_ids = [_make_id("CH") for _ in range(chap_count)]

            goals = self._build_goals(spec, arc_idx, num_arcs, summary)
            tensions = self._build_tensions(spec, arc_idx, num_arcs)
            resolution = self._build_resolution(spec, arc_idx, num_arcs, summary)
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
        spec: NovelSpec, idx: int, total: int, summary: str
    ) -> list[str]:
        goals = [summary]
        chars = spec.characters
        theme = spec.story_architecture.theme_statement

        if idx == 0:
            if chars:
                names = ", ".join(c.name for c in chars[:3])
                goals.append(f"Introduce {names}")
            goals.append(f"Establish theme: {theme}")
        elif idx == total - 1:
            goals.append(f"Deliver climax: {spec.story_architecture.climax_design}")
            goals.append(f"Resolve theme: {theme}")
        else:
            goals.append(
                f"Develop midpoint: {spec.story_architecture.midpoint_turn}"
            )
            if chars:
                goals.append(f"Deepen conflict for {chars[0].name}")
        return goals

    @staticmethod
    def _build_tensions(spec: NovelSpec, idx: int, total: int) -> list[str]:
        tensions: list[str] = []
        for char in spec.characters:
            tensions.append(f"{char.name}: wants {char.wants} vs needs {char.needs}")
        threads = spec.continuity_plan.unresolved_threads
        if threads:
            start = idx * len(threads) // total
            end = (idx + 1) * len(threads) // total
            tensions.extend(threads[start:end])
        return tensions if tensions else ["Narrative tension from premise"]

    @staticmethod
    def _build_resolution(
        spec: NovelSpec, idx: int, total: int, summary: str
    ) -> str:
        if idx == total - 1:
            return spec.story_architecture.climax_design
        return f"Partial resolution of {summary[:80]}"

    @staticmethod
    def _distribute_payoffs(
        pairs: list[str], idx: int, total: int
    ) -> list[str]:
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
    ) -> list[ScenePacket]:
        chapter_word_target = spec.chapter_plan.target_word_count // max(
            spec.chapter_plan.chapter_count, 1
        )
        scene_count = self._scene_count_for(chapter_word_target)
        words_per_scene = chapter_word_target // scene_count

        local_idx = self._local_chapter_index(chapter_index, arc, spec)
        chapter_id = arc.chapter_ids[local_idx]

        pov = self._assign_pov(spec, chapter_index)
        setting = self._pick_setting(spec, chapter_index)
        emotional_pairs = _EMOTIONAL_ARCS[scene_count]
        pacing = _PACING_LABELS[scene_count]

        scenes: list[ScenePacket] = []
        for s_idx in range(scene_count):
            scene_id = _make_id("SCN")
            objectives = self._build_objectives(arc, spec, s_idx, scene_count)
            conflict = _CONFLICT_CYCLE[
                (chapter_index + s_idx) % len(_CONFLICT_CYCLE)
            ]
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
        chapter_index: int, arc: ArcPacket, spec: NovelSpec
    ) -> int:
        """Map a global *chapter_index* to the local position inside *arc*."""
        total = spec.chapter_plan.chapter_count
        num_arcs = len(spec.story_architecture.act_summaries)
        distribution = _distribute_chapters(total, num_arcs)
        arc_start = sum(distribution[: arc.arc_number - 1])
        return chapter_index - arc_start

    @staticmethod
    def _assign_pov(spec: NovelSpec, chapter_index: int) -> str:
        if not spec.characters:
            return "Narrator"
        pov_plan = spec.chapter_plan.pov_plan.lower()
        if "single" in pov_plan:
            protagonists = [
                c for c in spec.characters if c.role.lower() == "protagonist"
            ]
            return protagonists[0].name if protagonists else spec.characters[0].name
        return spec.characters[chapter_index % len(spec.characters)].name

    @staticmethod
    def _pick_setting(spec: NovelSpec, chapter_index: int) -> str:
        locations = spec.setting_plan.locations
        if locations:
            return locations[chapter_index % len(locations)]
        return spec.setting_plan.setting_overview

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
                SceneObjective(
                    type="development", description="Advance the narrative"
                )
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
            revelations.append(
                arc.setup_payoffs[scene_idx % len(arc.setup_payoffs)]
            )
        threads = spec.continuity_plan.unresolved_threads
        if threads and scene_idx == scene_count // 2:
            revelations.append(
                f"Hint: {threads[scene_idx % len(threads)]}"
            )
        return revelations


# ---------------------------------------------------------------------------
# SceneDrafter
# ---------------------------------------------------------------------------


class SceneDrafter:
    """Generates a :class:`SceneDraft` from a :class:`ScenePacket` using an AI provider."""

    def __init__(self, provider_registry: ProviderRegistry) -> None:
        self._registry = provider_registry

    def draft(self, scene: ScenePacket, context: dict) -> SceneDraft:
        prompt = self._build_prompt(scene, context)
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
            generation_timestamp=datetime.now(tz=timezone.utc).isoformat(),
            quality_flags=quality_flags,
        )

    @staticmethod
    def _build_prompt(scene: ScenePacket, context: dict) -> str:
        objectives_text = "; ".join(
            f"{o.type}: {o.description}" for o in scene.scene_objectives
        )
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
            lines.append(
                f"Information to reveal: {', '.join(scene.information_revealed)}."
            )
        for key, value in context.items():
            lines.append(f"{key}: {value}")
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

            tail_words = {
                w.lower().strip(".,!?;:'\"") for w in tail.split()[-6:]
            }
            head_words = {
                w.lower().strip(".,!?;:'\"") for w in head.split()[:6]
            }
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
    ) -> BeatCoverageReport:
        beats_planned = self._extract_planned_beats(spec)
        beats_covered = self._find_covered_beats(beats_planned, arcs, scenes)
        beats_missing = [b for b in beats_planned if b not in beats_covered]
        coverage_rate = (
            len(beats_covered) / len(beats_planned) if beats_planned else 1.0
        )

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
    def _extract_planned_beats(spec: NovelSpec) -> list[str]:
        arch = spec.story_architecture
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
    ) -> tuple[list[ArcPacket], list[list[ScenePacket]]]:
        arc_decomposer = ArcDecomposer()
        scene_decomposer = SceneDecomposer()

        arcs = arc_decomposer.decompose(spec)

        all_scenes: list[list[ScenePacket]] = []
        global_chapter_idx = 0
        for arc in arcs:
            for _ in arc.chapter_ids:
                chapter_scenes = scene_decomposer.decompose_chapter(
                    global_chapter_idx, arc, spec
                )
                all_scenes.append(chapter_scenes)
                global_chapter_idx += 1

        return arcs, all_scenes
