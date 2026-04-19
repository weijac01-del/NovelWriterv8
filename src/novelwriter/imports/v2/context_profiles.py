"""Per-document-type Blueprint context profiles.

Each profile defines which Blueprint sections are primary vs secondary
for prompt-context assembly.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ContextProfile(BaseModel):
    """Blueprint section selection for one document family."""

    primary_sections: list[str] = Field(default_factory=list)
    secondary_sections: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Profile definitions (spec §10)
# ---------------------------------------------------------------------------

CHAPTER_PACKET_PROFILE = ContextProfile(
    primary_sections=[
        "Chapter Spine",
        "Story Structure",
        "Premise & Positioning",
    ],
    secondary_sections=[
        "Cast",
        "World & Continuity",
        "Style & Editorial Intent",
        "Revision Guardrails",
    ],
)

SCENE_CARD_PROFILE = ContextProfile(
    primary_sections=[
        "Chapter Spine",
        "Story Structure",
    ],
    secondary_sections=[
        "Cast",
        "World & Continuity",
        "Style & Editorial Intent",
    ],
)

SEQUENCE_NOTES_PROFILE = ContextProfile(
    primary_sections=[
        "Story Structure",
        "Chapter Spine",
    ],
    secondary_sections=[
        "Premise & Positioning",
        "Cast",
        "World & Continuity",
    ],
)

PLANNING_NOTES_PROFILE = ContextProfile(
    primary_sections=[],
    secondary_sections=[
        "Cast",
        "World & Continuity",
        "Story Structure",
        "Chapter Spine",
        "Style & Editorial Intent",
    ],
)


_PROFILES: dict[str, ContextProfile] = {
    "chapter_packet": CHAPTER_PACKET_PROFILE,
    "scene_card": SCENE_CARD_PROFILE,
    "sequence_notes": SEQUENCE_NOTES_PROFILE,
    "planning_notes": PLANNING_NOTES_PROFILE,
}


def get_context_profile(kind: str) -> ContextProfile:
    """Return the context profile for a planning-document kind.

    Raises ``KeyError`` if the kind is not recognized.
    """
    try:
        return _PROFILES[kind]
    except KeyError:
        raise KeyError(
            f"No context profile defined for kind {kind!r}. "
            f"Known kinds: {', '.join(sorted(_PROFILES))}"
        ) from None
