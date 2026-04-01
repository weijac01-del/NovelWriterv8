"""Deterministic mock provider for testing and offline development.

Returns stage-aware responses that are structurally representative
of real model output, enabling full pipeline testing without network
access or API credentials.
"""

from __future__ import annotations

import json
import time
from typing import Any

from novelwriter.ai.providers.base import AIProvider

# ---------------------------------------------------------------------------
# Stage-specific mock responses
# ---------------------------------------------------------------------------

_MOCK_RESPONSES: dict[str, str] = {
    "concept_generation": json.dumps(
        {
            "concepts": [
                {
                    "title": "The Last Cartographer",
                    "logline": (
                        "A cartographer discovers that the maps"
                        " they draw reshape reality itself."
                    ),
                    "genre": "Literary Fiction",
                    "themes": ["identity", "perception", "power of creation"],
                    "target_audience": "Adult literary fiction readers who enjoy magical realism",
                    "reader_promise": (
                        "A mind-bending journey where the line"
                        " between map and territory dissolves"
                    ),
                    "differentiation": (
                        "Unique premise combining cartography" " with reality manipulation"
                    ),
                    "risk_flags": ["complex metaphysics may alienate casual readers"],
                },
                {
                    "title": "Meridian Lines",
                    "logline": (
                        "Two rival mapmakers race to chart an"
                        " unmappable territory that exists"
                        " between dimensions."
                    ),
                    "genre": "Literary Fiction",
                    "themes": ["rivalry", "discovery", "the unknown"],
                    "target_audience": "Readers of literary speculative fiction",
                    "reader_promise": (
                        "An intellectual adventure that questions" " what we can truly know"
                    ),
                    "differentiation": "Dual protagonist structure with competing worldviews",
                    "risk_flags": ["pacing may be slow for thriller fans"],
                },
                {
                    "title": "Paper Territories",
                    "logline": (
                        "A grieving cartographer finds solace"
                        " mapping imaginary lands, until the"
                        " lands start mapping back."
                    ),
                    "genre": "Literary Fiction",
                    "themes": ["grief", "healing", "imagination"],
                    "target_audience": "Literary fiction readers who enjoy emotional depth",
                    "reader_promise": (
                        "A poignant exploration of how we" " navigate loss through creation"
                    ),
                    "differentiation": "Emotional core wrapped in a fantastical premise",
                    "risk_flags": [],
                },
            ]
        }
    ),
    "concept_evaluation": json.dumps(
        {
            "evaluations": [
                {
                    "concept_index": 0,
                    "scores": {
                        "premise_clarity": 0.85,
                        "audience_fit": 0.80,
                        "differentiation": 0.90,
                        "execution_feasibility": 0.75,
                        "risk_profile": 0.70,
                    },
                    "total_score": 0.81,
                    "explanation": (
                        "Strong premise with clear hook." " Metaphysics need careful handling."
                    ),
                },
                {
                    "concept_index": 1,
                    "scores": {
                        "premise_clarity": 0.75,
                        "audience_fit": 0.70,
                        "differentiation": 0.80,
                        "execution_feasibility": 0.70,
                        "risk_profile": 0.65,
                    },
                    "total_score": 0.73,
                    "explanation": "Interesting dual structure but may be complex to execute well.",
                },
                {
                    "concept_index": 2,
                    "scores": {
                        "premise_clarity": 0.90,
                        "audience_fit": 0.85,
                        "differentiation": 0.75,
                        "execution_feasibility": 0.85,
                        "risk_profile": 0.90,
                    },
                    "total_score": 0.85,
                    "explanation": (
                        "Emotionally grounded with broad appeal." " Most feasible to execute."
                    ),
                },
            ],
            "recommendation": "Concept 3 (Paper Territories) scores highest overall.",
        }
    ),
    "spec_generation": json.dumps(
        {
            "title": "Paper Territories",
            "genre": "Literary Fiction",
            "subgenre": "Magical Realism",
            "beat_model": "3-act",
            "act_summaries": [
                "Act 1: Introduction of the grieving cartographer and their coping mechanism.",
                "Act 2: The imaginary lands begin manifesting, escalating stakes.",
                "Act 3: Confrontation with the nature of creation and acceptance of loss.",
            ],
            "theme_statement": (
                "Grief can be transformed through creative" " acts into new understanding."
            ),
            "characters": [
                {
                    "name": "Elena Marsh",
                    "role": "protagonist",
                    "arc": "From avoidance to acceptance",
                },
                {"name": "David Chen", "role": "mentor", "arc": "From skepticism to wonder"},
                {
                    "name": "The Cartographer's Ghost",
                    "role": "antagonist",
                    "arc": "From haunting to release",
                },
            ],
            "chapter_count": 12,
            "target_word_count": 60000,
        }
    ),
    "planning": json.dumps(
        {
            "chapters": [
                {
                    "number": 1,
                    "title": "The Empty Studio",
                    "summary": "Elena returns to her late partner's cartography studio.",
                    "pov": "Elena",
                    "target_words": 5000,
                },
                {
                    "number": 2,
                    "title": "First Lines",
                    "summary": "Elena begins drawing a map of a place that doesn't exist.",
                    "pov": "Elena",
                    "target_words": 5000,
                },
                {
                    "number": 3,
                    "title": "The Mentor's Visit",
                    "summary": "David Chen arrives with a commission that changes everything.",
                    "pov": "Elena",
                    "target_words": 5000,
                },
            ],
            "arc_summary": "A three-act journey from grief through creation to acceptance.",
            "narrative_beats": [
                "Hook",
                "Inciting incident",
                "Rising action",
                "Midpoint",
                "Climax",
                "Resolution",
            ],
        }
    ),
    "scene_generation": json.dumps(
        {
            "scenes": [
                {
                    "scene_id": "SC-001",
                    "chapter_number": 1,
                    "scene_number": 1,
                    "title": "Threshold",
                    "summary": (
                        "Elena stands at the studio door,"
                        " unable to enter for three months"
                        " since Marcus died."
                    ),
                    "pov": "Elena",
                    "location": "Studio doorway",
                    "characters": ["Elena"],
                    "emotional_arc": "Hesitation → resolve",
                    "target_words": 1500,
                },
                {
                    "scene_id": "SC-002",
                    "chapter_number": 1,
                    "scene_number": 2,
                    "title": "The Half-Finished Map",
                    "summary": (
                        "Elena enters the studio and discovers"
                        " Marcus's unfinished map on the"
                        " drafting table."
                    ),
                    "pov": "Elena",
                    "location": "Inside the studio",
                    "characters": ["Elena"],
                    "emotional_arc": "Grief → curiosity",
                    "target_words": 2000,
                },
                {
                    "scene_id": "SC-003",
                    "chapter_number": 1,
                    "scene_number": 3,
                    "title": "First Strokes",
                    "summary": (
                        "Elena picks up a pen and begins"
                        " extending the map into imaginary"
                        " territory."
                    ),
                    "pov": "Elena",
                    "location": "Studio, drafting table",
                    "characters": ["Elena"],
                    "emotional_arc": "Curiosity → tentative hope",
                    "target_words": 1500,
                },
            ],
        }
    ),
    "bounded_drafting": (
        "The studio still smelled of ink and old paper. Elena stood in the doorway, "
        "one hand on the frame, as if the threshold itself might give way beneath her. "
        "Three months since Marcus had died, and she hadn't been able to bring herself "
        "to cross this particular border.\n\n"
        "The morning light fell through the skylight in pale, geometric shapes — "
        "parallelograms of gold that shifted across the drafting table like the "
        "slow sweep of a sundial. Marcus would have mapped them. He mapped everything: "
        "the way shadows moved through rooms, the patterns of rain on windows, "
        "the invisible boundaries between one neighborhood and the next.\n\n"
        "Elena took a breath and stepped inside. The floorboards creaked — a sound "
        "so familiar it felt like a voice. She crossed to the drafting table and ran "
        "her fingers along its edge. A half-finished map was still pinned there, "
        "its contour lines trailing off into blankness at the eastern edge, "
        "like a sentence left forever unfinished."
    ),
    "revision": json.dumps(
        {
            "issues_addressed": 2,
            "changes": [
                {
                    "chapter_number": 1,
                    "change_type": "rewrite",
                    "description": "Strengthened opening paragraph for immediate emotional impact.",
                    "original_text": "Elena stood at the door. She had not entered for some time.",
                    "revised_text": (
                        "Elena stood in the doorway, one hand on the frame, as if "
                        "the threshold itself might give way beneath her."
                    ),
                },
                {
                    "chapter_number": 1,
                    "change_type": "patch",
                    "description": "Removed redundant grief reference that echoed paragraph two.",
                    "original_text": (
                        "She thought of Marcus again, the grief" " washing over her like a wave."
                    ),
                    "revised_text": (
                        "The floorboards creaked — a sound so familiar it felt like a voice."
                    ),
                },
            ],
            "text": (
                "The studio still smelled of ink and old paper. Elena stood in the doorway, "
                "one hand on the frame, as if the threshold itself might give way beneath her. "
                "Three months since Marcus had died, and she hadn't been able to bring herself "
                "to cross this particular border.\n\n"
                "The morning light fell through the skylight in pale, geometric shapes. "
                "Marcus would have mapped them — the way shadows moved through rooms, "
                "the patterns of rain on windows.\n\n"
                "Elena took a breath and stepped inside. The floorboards creaked — a sound "
                "so familiar it felt like a voice."
            ),
            "word_count": 97,
            "summary": "Revised 2 issues: tightened opening, removed redundant grief echo.",
        }
    ),
    "revision_regeneration": json.dumps(
        {
            "issues_addressed": 2,
            "changes": [
                {
                    "chapter_number": 1,
                    "change_type": "rewrite",
                    "description": "Strengthened opening paragraph for immediate emotional impact.",
                    "original_text": "Elena stood at the door. She had not entered for some time.",
                    "revised_text": (
                        "Elena stood in the doorway, one hand on the frame, as if "
                        "the threshold itself might give way beneath her."
                    ),
                },
                {
                    "chapter_number": 1,
                    "change_type": "patch",
                    "description": "Removed redundant grief reference that echoed paragraph two.",
                    "original_text": (
                        "She thought of Marcus again, the grief" " washing over her like a wave."
                    ),
                    "revised_text": (
                        "The floorboards creaked — a sound so familiar it felt like a voice."
                    ),
                },
            ],
            "text": (
                "The studio still smelled of ink and old paper. Elena stood in the doorway, "
                "one hand on the frame, as if the threshold itself might give way beneath her. "
                "Three months since Marcus had died, and she hadn't been able to bring herself "
                "to cross this particular border.\n\n"
                "The morning light fell through the skylight in pale, geometric shapes. "
                "Marcus would have mapped them — the way shadows moved through rooms, "
                "the patterns of rain on windows.\n\n"
                "Elena took a breath and stepped inside. The floorboards creaked — a sound "
                "so familiar it felt like a voice."
            ),
            "word_count": 97,
            "summary": "Revised 2 issues: tightened opening, removed redundant grief echo.",
        }
    ),
    "drafting": (
        "The studio still smelled of ink and old paper. Elena stood in the doorway, "
        "one hand on the frame, as if the threshold itself might give way beneath her. "
        "Three months since Marcus had died, and she hadn't been able to bring herself "
        "to cross this particular border.\n\n"
        "The morning light fell through the skylight in pale, geometric shapes — "
        "parallelograms of gold that shifted across the drafting table like the "
        "slow sweep of a sundial. Marcus would have mapped them. He mapped everything: "
        "the way shadows moved through rooms, the patterns of rain on windows, "
        "the invisible boundaries between one neighborhood and the next.\n\n"
        "Elena took a breath and stepped inside. The floorboards creaked — a sound "
        "so familiar it felt like a voice. She crossed to the drafting table and ran "
        "her fingers along its edge. A half-finished map was still pinned there, "
        "its contour lines trailing off into blankness at the eastern edge, "
        "like a sentence left forever unfinished."
    ),
    "continuity_summary": json.dumps(
        {
            "entities_tracked": 3,
            "timeline_events": 12,
            "unresolved_threads": [
                "Elena's relationship with her sister",
                "The origin of the maps' power",
            ],
            "continuity_issues": [],
            "summary": "Continuity ledger updated. No contradictions detected.",
        }
    ),
    "qa_evaluation": json.dumps(
        {
            "overall_status": "pass",
            "checks": [
                {
                    "check": "word_count",
                    "status": "pass",
                    "severity": "medium",
                    "notes": "Within target range",
                },
                {
                    "check": "chapter_count",
                    "status": "pass",
                    "severity": "high",
                    "notes": "Matches spec",
                },
                {
                    "check": "character_continuity",
                    "status": "pass",
                    "severity": "high",
                    "notes": "All characters tracked",
                },
                {
                    "check": "timeline_completeness",
                    "status": "pass",
                    "severity": "medium",
                    "notes": "All chapters covered",
                },
                {
                    "check": "pov_consistency",
                    "status": "pass",
                    "severity": "medium",
                    "notes": "Single POV maintained",
                },
            ],
            "summary": "5/5 checks passed. Draft meets quality standards.",
        }
    ),
    "repair_plan": json.dumps(
        {
            "issues_found": 1,
            "repair_actions": [
                {
                    "issue": "Minor pacing inconsistency in chapter 4",
                    "severity": "low",
                    "action": "Add transitional paragraph between scenes 2 and 3",
                    "target_chapter": 4,
                },
            ],
            "estimated_effort": "low",
            "summary": "One minor pacing issue identified. Low-effort repair recommended.",
        }
    ),
    "input_normalization": json.dumps(
        {
            "themes": ["identity", "creation", "loss"],
            "characters": ["Cartographer"],
            "setting": "A coastal studio town",
            "genre_conventions": (
                "Literary fiction emphasizing internal" " conflict and prose quality."
            ),
        }
    ),
    "editorial_style_analysis": json.dumps(
        {
            "overall_score": 0.82,
            "voice_consistency": 0.85,
            "tone_consistency": 0.80,
            "pacing_consistency": 0.78,
            "diction_consistency": 0.84,
            "findings": [
                {
                    "finding_id": "style-001",
                    "severity": "medium",
                    "title": "Tone shift in middle chapters",
                    "description": (
                        "Chapters 4-6 shift to a more detached"
                        " tone compared to the intimate voice"
                        " established in chapters 1-3."
                    ),
                    "evidence": (
                        "Chapter 1 uses 'she felt' constructions;"
                        " chapters 4-6 use more distant"
                        " 'one might observe' phrasing."
                    ),
                    "location": "Chapters 4-6",
                    "recommendation": (
                        "Revise middle chapters to maintain the"
                        " intimate narrative distance"
                        " established early."
                    ),
                },
                {
                    "finding_id": "style-002",
                    "severity": "low",
                    "title": "Diction level variation",
                    "description": "Minor vocabulary sophistication fluctuation between chapters.",
                    "evidence": "Chapter 2 uses simpler vocabulary than chapters 1 and 3.",
                    "location": "Chapter 2",
                    "recommendation": (
                        "Review chapter 2 for vocabulary" " consistency with surrounding chapters."
                    ),
                },
            ],
        }
    ),
    "editorial_narrative_analysis": json.dumps(
        {
            "continuity_score": 0.88,
            "engagement_score": 0.82,
            "structure_score": 0.85,
            "character_depth_score": 0.79,
            "strengths": [
                "Strong emotional core with compelling protagonist arc",
                "Effective use of setting as metaphor for internal state",
                "Well-paced opening that hooks the reader",
            ],
            "weaknesses": [
                "Supporting characters need deeper motivation",
                "Middle section pacing could be tightened",
                "Theme of creation vs destruction underexplored in Act 2",
            ],
            "recommendations": [
                "Expand David Chen's backstory in chapters 3-4 to deepen mentor relationship",
                "Tighten pacing in chapters 5-7 by cutting repetitive introspection",
                "Add a scene in Act 2 that directly confronts the creation/destruction theme",
                "Strengthen the setup/payoff chain for the maps' power revelation",
            ],
            "tension_arc": {
                "chapter_1": 0.4,
                "chapter_2": 0.5,
                "chapter_3": 0.65,
            },
            "theme_tracking": {
                "grief": {
                    "present_in": ["chapter_1", "chapter_2", "chapter_3"],
                    "strength": "strong",
                },
                "creation": {"present_in": ["chapter_2", "chapter_3"], "strength": "moderate"},
                "healing": {"present_in": ["chapter_3"], "strength": "emerging"},
            },
            "pacing_analysis": {
                "chapter_1": "Measured, contemplative — effective for setup",
                "chapter_2": "Slightly slow — could benefit from earlier inciting tension",
                "chapter_3": "Good acceleration — mentor arrival drives momentum",
            },
            "findings": [
                {
                    "finding_id": "narr-001",
                    "category": "character_depth",
                    "severity": "medium",
                    "title": "Underdeveloped supporting character",
                    "description": (
                        "David Chen lacks clear personal" " motivation beyond mentor archetype."
                    ),
                    "evidence": "No scenes showing David's own stakes or vulnerabilities.",
                    "location": "Chapters 3-6",
                    "recommendation": (
                        "Add a scene revealing David's personal" " connection to cartography."
                    ),
                },
                {
                    "finding_id": "narr-002",
                    "category": "pacing",
                    "severity": "low",
                    "title": "Repetitive introspection in middle chapters",
                    "description": (
                        "Elena's internal monologue repeats"
                        " similar grief themes without"
                        " progression."
                    ),
                    "evidence": "Chapters 5 and 6 contain nearly identical reflections on loss.",
                    "location": "Chapters 5-6",
                    "recommendation": "Vary the emotional register of introspective passages.",
                },
            ],
        }
    ),
}


class MockAIProvider(AIProvider):
    """Deterministic mock provider for testing and offline development.

    Returns pre-defined, stage-aware responses that structurally match
    what a real model would return for each pipeline stage.

    Parameters
    ----------
    latency_ms:
        Simulated response latency in milliseconds.
    responses:
        Optional overrides mapping stage names to response text.
    """

    def __init__(
        self,
        *,
        latency_ms: int = 25,
        responses: dict[str, str] | None = None,
    ) -> None:
        self._latency_ms = latency_ms
        self._custom_responses = responses or {}
        self._call_count = 0
        self._provider_id = "mock-ai"

    @property
    def provider_id(self) -> str:
        return self._provider_id

    @property
    def model_name(self) -> str:
        return "mock-deterministic-v1"

    def is_available(self) -> bool:
        return True

    def supports_structured_output(self) -> bool:
        return True

    def complete(
        self,
        *,
        system_message: str,
        user_message: str,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        top_p: float = 1.0,
        stage_hint: str = "",
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return a deterministic response based on the stage hint.

        The ``stage_hint`` kwarg selects which mock response to return.
        If not provided, falls back to a generic response.
        """
        self._call_count += 1
        start = time.monotonic()

        # Simulate latency
        if self._latency_ms > 0:
            time.sleep(self._latency_ms / 1000.0)

        # Select response text
        text = (
            self._custom_responses.get(stage_hint)
            or _MOCK_RESPONSES.get(stage_hint)
            or f"Mock response for stage '{stage_hint}': {user_message[:100]}"
        )

        elapsed_ms = max(1, int((time.monotonic() - start) * 1000))
        input_tokens = max(1, len(system_message + user_message) // 4)
        output_tokens = max(1, len(text) // 4)

        return {
            "text": text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "latency_ms": elapsed_ms,
            "model": model or "mock-deterministic-v1",
            "raw_metadata": {
                "mock": True,
                "call_number": self._call_count,
                "stage_hint": stage_hint,
            },
        }
