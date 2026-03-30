"""Semantic fallback guards for Golden Path procedural generation.

These helpers prevent generic abstractions from swallowing seed-specific intent.
"""

from __future__ import annotations

import re

_STOPWORDS = {
    "about",
    "after",
    "against",
    "along",
    "also",
    "among",
    "around",
    "before",
    "between",
    "could",
    "every",
    "from",
    "have",
    "into",
    "over",
    "their",
    "there",
    "these",
    "those",
    "through",
    "under",
    "where",
    "while",
    "with",
    "would",
    "story",
    "novel",
    "setting",
    "appropriate",
}


def _keywords(seed_idea: str, limit: int = 3) -> list[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z'-]{2,}", seed_idea.lower())
    picked: list[str] = []
    for word in words:
        if word in _STOPWORDS:
            continue
        if word not in picked:
            picked.append(word)
        if len(picked) >= limit:
            break
    return picked


def fallback_themes(seed_idea: str) -> list[str]:
    terms = _keywords(seed_idea, limit=3)
    if len(terms) >= 2:
        return [f"{terms[0]} vs {terms[1]}", f"stakes of {terms[-1]}"]
    if len(terms) == 1:
        return [f"consequences of {terms[0]}"]
    return ["seed-linked conflict", "seed-linked consequences"]


def fallback_characters(seed_idea: str) -> list[str]:
    terms = _keywords(seed_idea, limit=2)
    anchor = terms[0].title() if terms else "Seed"
    return [f"Lead tied to {anchor}"]


def fallback_setting(seed_idea: str, genre: str) -> str:
    terms = _keywords(seed_idea, limit=1)
    anchor = terms[0] if terms else "seed premise"
    return f"{genre} setting anchored to {anchor}"
