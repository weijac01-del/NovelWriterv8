"""Semantic-fidelity overrides for the procedural Golden Path fallback path.

These overrides intentionally leave the broader NovelWriter architecture alone.
They harden the non-provider procedural pipeline so that seed-specific material
survives normalization, concepting, spec generation, planning, drafting, QA,
and revision instead of collapsing into generic placeholders.
"""

from __future__ import annotations

import re
from typing import Any

_APPLIED = False

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "because", "been", "before",
    "being", "but", "by", "for", "from", "had", "has", "have", "he", "her",
    "his", "i", "if", "in", "into", "is", "it", "its", "of", "on", "or",
    "she", "that", "the", "their", "them", "then", "there", "they", "this",
    "to", "was", "were", "when", "while", "who", "with", "would", "after",
    "over", "under", "through", "about", "against", "up", "out", "off",
    "barely", "gets", "get", "trying", "tries", "must", "can", "could",
}

NAME_BLOCKLIST = {
    "The", "A", "An", "When", "After", "Before", "Later", "Someone",
    "Something", "Nothing", "Chapter", "Act", "In", "On", "At",
}

GENERIC_CHARACTER_NAMES = {
    "protagonist", "narrator", "man", "woman", "boy", "girl",
}

THEME_KEYWORDS = {
    "motorcycle accident": "survival after catastrophe",
    "accident": "survival after catastrophe",
    "crash": "survival after catastrophe",
    "survive": "survival after catastrophe",
    "survives": "survival after catastrophe",
    "reconcile": "reconciliation",
    "reconciliation": "reconciliation",
    "ex-wife": "fractured love",
    "ex husband": "fractured love",
    "ex-husband": "fractured love",
    "divorce": "fractured love",
    "redemption": "redemption",
    "second chance": "second chances",
    "forgive": "forgiveness",
    "forgiveness": "forgiveness",
    "memory": "memory",
    "archive": "historical erasure",
    "record": "historical erasure",
    "truth": "contested truth",
    "justice": "justice",
    "power": "power",
    "loss": "loss",
    "grief": "grief",
    "fear": "fear",
    "family": "family",
    "betrayal": "betrayal",
    "war": "conflict",
    "revenge": "revenge",
    "love": "love",
    "hope": "hope",
}

ROLE_PATTERNS = [
    "detective", "scientist", "artist", "teacher", "doctor", "soldier",
    "captain", "queen", "king", "prince", "princess", "wizard", "thief",
    "merchant", "farmer", "writer", "cartographer", "explorer", "pilot",
    "engineer", "professor", "archivist", "journalist", "lawyer",
    "mother", "father", "daughter", "son", "brother", "sister",
    "husband", "wife", "partner", "widow", "widower", "orphan",
    "stranger",
]

SETTING_KEYWORDS = {
    "city": "an urban city under pressure",
    "forest": "a dense forest landscape",
    "ocean": "a maritime setting",
    "space": "deep space",
    "island": "a remote island locale",
    "mountain": "mountainous terrain",
    "desert": "a desert landscape",
    "village": "a small village",
    "castle": "a castle and the lands around it",
    "school": "an academic institution",
    "hospital": "a medical setting",
    "lighthouse": "a coastal lighthouse",
    "archive": "a records archive and the city it governs",
    "court": "a courthouse and its surrounding civic machinery",
    "road": "roads and roadside spaces",
}

PLACEHOLDER_PATTERNS = (
    "setting appropriate to",
    "human condition",
    "secondary location",
    "central conflict",
    "event 1.",
    "event 2.",
    "event 3.",
)


def _dedupe_keep_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        clean = re.sub(r"\s+", " ", item).strip(" .,-")
        if not clean:
            continue
        key = clean.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(clean)
    return result


def _meaningful_tokens(text: str) -> list[str]:
    tokens = re.findall(r"[A-Za-z][A-Za-z'-]+", text.lower())
    return [
        token for token in tokens
        if token not in STOPWORDS and len(token) >= 4
    ]


def _sentence_fragments(seed_idea: str) -> list[str]:
    parts = re.split(
        r"[.;]|(?:\band then\b)|(?:\bbut\b)|(?:\bwhile\b)|(?:\bbefore\b)|(?:\bafter\b)",
        seed_idea,
        flags=re.IGNORECASE,
    )
    cleaned = []
    for part in parts:
        phrase = re.sub(r"\s+", " ", part).strip(" ,.-")
        if len(phrase.split()) >= 3:
            cleaned.append(phrase)
    return _dedupe_keep_order(cleaned)


def _clip_words(text: str, limit: int = 12) -> str:
    words = re.sub(r"\s+", " ", text).strip().split()
    if len(words) <= limit:
        return " ".join(words)
    return " ".join(words[:limit]).rstrip(",.;:") + "…"


def _seed_beats(seed_idea: str) -> list[str]:
    fragments = _sentence_fragments(seed_idea)
    beats = _dedupe_keep_order(fragments[:6])
    if len(beats) >= 3:
        return beats

    lower = seed_idea.lower()
    extras: list[str] = []
    if "accident" in lower or "crash" in lower:
        extras.append("the aftermath of the accident forces a new way of living")
    if "ex-wife" in lower or "ex wife" in lower or "reconcile" in lower:
        extras.append("an attempt to repair a broken former marriage")
    if "redemption" in lower or "second chance" in lower:
        extras.append("the search for a second chance and some form of redemption")
    if "truth" in lower or "secret" in lower:
        extras.append("the truth refuses to stay buried")
    beats.extend(extras)
    if not beats:
        beats = [_clip_words(seed_idea, 14)]
    return _dedupe_keep_order(beats[:6])


def _seed_themes(seed_idea: str) -> list[str]:
    lower = seed_idea.lower()
    themes = [theme for key, theme in THEME_KEYWORDS.items() if key in lower]
    if not themes:
        fragments = _sentence_fragments(seed_idea)
        for fragment in fragments[:2]:
            if len(fragment.split()) >= 3:
                themes.append(_clip_words(fragment, 6))
    if not themes:
        tokens = _meaningful_tokens(seed_idea)
        if tokens:
            themes.append(tokens[0])
        if len(tokens) > 1:
            themes.append(tokens[1])
    if len(themes) == 1:
        tokens = _meaningful_tokens(seed_idea)
        themes.append(f"the cost of {tokens[0]}" if tokens else "private consequences")
    return _dedupe_keep_order(themes[:4])


def _extract_named_people(seed_idea: str) -> list[str]:
    matches = re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b", seed_idea)
    people = []
    for match in matches:
        if match in NAME_BLOCKLIST:
            continue
        people.append(match)
    return _dedupe_keep_order(people)


def _extract_role_phrases(seed_idea: str) -> list[str]:
    lower = seed_idea.lower()
    found: list[str] = []
    for role in ROLE_PATTERNS:
        pattern = rf"(?:a|an|the|his|her|their)\s+((?:[a-z-]+\s+){{0,2}}{re.escape(role)})\b"
        match = re.search(pattern, lower)
        if match:
            found.append(match.group(1))
        elif role in lower:
            found.append(role)
    if "ex-wife" in lower:
        found.append("ex-wife")
    if "ex-husband" in lower:
        found.append("ex-husband")
    return _dedupe_keep_order(found)


def _extract_primary_character(seed_idea: str) -> str:
    lower = seed_idea.lower()
    named_people = _extract_named_people(seed_idea)
    if named_people:
        return named_people[0]
    roles = _extract_role_phrases(seed_idea)
    if roles:
        return roles[0]
    if "motorcycle accident" in lower or "motorcycle crash" in lower:
        return "motorcycle crash survivor"
    if "accident" in lower or "crash" in lower:
        return "accident survivor"
    if "ex-wife" in lower:
        return "estranged former husband"
    tokens = _meaningful_tokens(seed_idea)
    if tokens:
        return f"lead figure shaped by {tokens[0]}"
    return "lead figure"


def _extract_secondary_characters(seed_idea: str, primary: str) -> list[str]:
    candidates = _extract_named_people(seed_idea) + _extract_role_phrases(seed_idea)
    filtered = []
    for candidate in _dedupe_keep_order(candidates):
        if candidate.lower() == primary.lower():
            continue
        filtered.append(candidate)
    return filtered[:4]


def _derive_setting(seed_idea: str, genre: str) -> str:
    lower = seed_idea.lower()
    for key, value in SETTING_KEYWORDS.items():
        if key in lower:
            return value

    parts: list[str] = []
    if "motorcycle" in lower or "crash" in lower or "accident" in lower:
        parts.append("roads, hospitals, and recovery rooms")
    if "ex-wife" in lower or "divorce" in lower or "family" in lower:
        parts.append("the domestic afterlife of a broken relationship")
    if "archive" in lower or "record" in lower:
        parts.append("records rooms and contested civic spaces")
    if parts:
        return "a setting shaped by " + " and ".join(parts)
    return f"a {genre.lower()} world grounded in {_clip_words(seed_idea, 12)}"


def _character_role(index: int, name: str) -> str:
    lower = name.lower()
    if index == 0:
        return "protagonist"
    if "wife" in lower or "husband" in lower or "partner" in lower:
        return "relationship anchor"
    if "journalist" in lower or "detective" in lower:
        return "counterpart"
    return "supporting"


def _character_want(name: str, beats: list[str]) -> str:
    beat = beats[0] if beats else "the pressure created by the premise"
    return f"Navigate {beat} without losing the rest of their life."


def _character_need(themes: list[str]) -> str:
    theme = themes[1] if len(themes) > 1 else themes[0]
    return f"Face {theme} honestly instead of retreating into old habits."


def _character_wound(themes: list[str], beats: list[str]) -> str:
    beat = beats[0] if beats else "what has already been lost"
    theme = themes[0]
    return f"Carries the unresolved cost of {theme} and {beat}."


def _character_arc(themes: list[str], beats: list[str]) -> str:
    beat = beats[-1] if beats else "a hard-earned turning point"
    theme = themes[-1] if themes else "change"
    return f"Moves from avoidance toward {theme}, especially when forced to confront {beat}."


def _chapter_titles(beats: list[str], chapter_count: int) -> list[str]:
    titles = []
    labels = [
        "Fracture", "Complication", "Reversal", "Aftershock", "Choice",
        "Exposure", "Pressure", "Crossing", "Break", "Reckoning",
        "Climax", "Landing",
    ]
    for idx in range(chapter_count):
        beat = beats[min(idx, len(beats) - 1)]
        key_words = [word.capitalize() for word in re.findall(r"[A-Za-z]+", beat)[:3]]
        if key_words:
            title = " ".join(key_words)
        else:
            title = labels[min(idx, len(labels) - 1)]
        titles.append(title[:60])
    return titles


def _chapter_targets_from_seed(seed_idea: str, chapter_count: int) -> list[str]:
    beats = _seed_beats(seed_idea)
    labels = [
        "Opening fracture", "Escalation", "Pressure", "Complication",
        "Midpoint turn", "Countermove", "Aftermath", "Reversal",
        "Collapse", "Reckoning", "Climax", "Landing",
    ]
    targets = []
    for idx in range(chapter_count):
        beat = beats[min(idx, len(beats) - 1)]
        label = labels[min(idx, len(labels) - 1)]
        targets.append(f"Ch{idx + 1}: {label} — {beat}")
    return targets


def _act_summaries(protagonist: str, setting: str, beats: list[str], chapter_count: int) -> list[str]:
    first = beats[0] if beats else "the seed premise begins to move"
    mid = beats[min(len(beats) - 1, max(1, len(beats) // 2))] if beats else "the story complicates"
    last = beats[-1] if beats else "the consequences arrive"
    one_third = max(1, chapter_count // 3)
    two_third = max(one_third + 1, 2 * chapter_count // 3)
    return [
        f"Act 1 (Chapters 1-{one_third}): introduce {protagonist} in {setting} and bring the pressure of {first} to the surface.",
        f"Act 2 (Chapters {one_third + 1}-{two_third}): force {protagonist} deeper into {mid} until retreat stops being possible.",
        f"Act 3 (Chapters {two_third + 1}-{chapter_count}): drive toward {last} and the emotional cost of the final choice.",
    ]


def _planning_key_events(target_text: str, protagonist: str, unresolved: str | None) -> list[str]:
    core = target_text.split("—", 1)[-1].strip()
    events = [
        core,
        f"{protagonist} must react before the pressure hardens into a worse cost.",
    ]
    if unresolved:
        events.append(unresolved)
    else:
        events.append(f"The consequences of {core.lower()} refuse to stay contained.")
    return events


def _looks_generic(text: str) -> bool:
    lowered = text.lower()
    if lowered in GENERIC_CHARACTER_NAMES:
        return True
    return any(pattern in lowered for pattern in PLACEHOLDER_PATTERNS)


def _semantic_collapse_notes(spec, draft, ledger) -> list[str]:
    notes: list[str] = []
    for char in spec.characters:
        if char.name.lower() in GENERIC_CHARACTER_NAMES:
            notes.append(f"generic character label '{char.name}'")
    if _looks_generic(spec.setting_plan.setting_overview):
        notes.append("generic setting label")
    if any(loc.lower() == "secondary location" for loc in spec.setting_plan.locations):
        notes.append("placeholder location 'Secondary location'")
    theme_statement = spec.story_architecture.theme_statement.lower()
    if "human condition" in theme_statement or theme_statement.strip() in {"a story about change.", "change"}:
        notes.append("generic theme statement")
    if any(_looks_generic(fact) for fact in spec.continuity_plan.canonical_facts):
        notes.append("generic continuity fact")
    draft_text = " ".join(ch.draft_text for ch in draft.chapters).lower()
    for pattern in PLACEHOLDER_PATTERNS:
        if pattern in draft_text:
            notes.append(f"draft repeats placeholder pattern '{pattern}'")
    for entity in ledger.entities:
        if entity.entity_type == "character" and entity.name.lower() in GENERIC_CHARACTER_NAMES:
            notes.append(f"continuity ledger uses generic character '{entity.name}'")
    return _dedupe_keep_order(notes)


def _generate_scene_paragraphs(outline, spec, protagonist_profile) -> list[str]:
    protagonist = protagonist_profile.name
    setting = spec.setting_plan.setting_overview
    target = outline.summary
    events = outline.key_events
    theme_statement = spec.story_architecture.theme_statement
    unresolved = spec.continuity_plan.unresolved_threads[0] if spec.continuity_plan.unresolved_threads else "the unresolved pressure at the heart of the novel"
    paragraphs = [
        (
            f"{protagonist} cannot treat {setting} as background anymore. {target} "
            f"The chapter opens with the practical world already tilted by what has happened."
        ),
        (
            f"The first pressure point is simple to name and hard to survive: {events[0]}. "
            f"That beat forces {protagonist} to move instead of waiting for clarity to arrive on its own."
        ),
        (
            f"A second turn follows quickly. {events[1]} "
            f"The emotional cost is not abstract; it brushes against {protagonist_profile.wound.lower()}"
        ),
        (
            f'There is room for speech now, but not for easy comfort. "{protagonist}," someone says, '
            f'"you do not get to walk past this and call it caution." The line lands because it names '
            f"what the chapter has been circling all along."
        ),
        (
            f"The scene keeps pulling on {unresolved}. {events[2]} "
            f"By the end of the chapter, {protagonist} is closer to {protagonist_profile.arc.lower()}."
        ),
        (
            f"{theme_statement} The chapter closes by leaving a concrete next move on the table, "
            f"rather than retreating into vague atmosphere or summary."
        ),
    ]
    return paragraphs


def _build_specific_rewrite(spec, planning, chapter_number: int) -> str:
    outline = next(
        (candidate for candidate in planning.chapter_outlines if candidate.chapter_number == chapter_number),
        None,
    )
    protagonist = spec.characters[0]
    if outline is None:
        return (
            f"{protagonist.name} is forced to act inside {spec.setting_plan.setting_overview}. "
            f"The chapter now centers concrete pressure instead of a placeholder summary."
        )
    return "\n\n".join(_generate_scene_paragraphs(outline, spec, protagonist))


def _apply_input_overrides(gp) -> None:
    def extract_themes(seed_idea: str) -> list[str]:
        return _seed_themes(seed_idea)

    def extract_characters(seed_idea: str) -> list[str]:
        primary = _extract_primary_character(seed_idea)
        secondary = _extract_secondary_characters(seed_idea, primary)
        return _dedupe_keep_order([primary, *secondary])

    def extract_setting(seed_idea: str, genre: str) -> str:
        return _derive_setting(seed_idea, genre)

    gp.InputNormalizer._extract_themes = staticmethod(extract_themes)
    gp.InputNormalizer._extract_characters = staticmethod(extract_characters)
    gp.InputNormalizer._extract_setting = staticmethod(extract_setting)


def _apply_concept_overrides(gp) -> None:
    def make_variations(seed, research, genre: str, count: int) -> list[dict[str, Any]]:
        premise = seed.premise
        themes = seed.themes or _seed_themes(premise)
        beats = _seed_beats(premise)
        protagonist = seed.characters[0] if seed.characters else _extract_primary_character(premise)
        counterpart = seed.characters[1] if len(seed.characters) > 1 else None
        setting = seed.setting
        audience = f"Adult {genre.lower()} readers"
        core_hook = beats[0]
        relationship_hook = counterpart or "the people still bound to the central wound"
        research_hint = research.key_findings[0] if research.key_findings else premise

        variations = [
            {
                "angle": "Character-driven",
                "logline": (
                    f"After {core_hook.lower()}, {protagonist} has to live through "
                    f"{themes[0]} while dealing with {relationship_hook} in {setting}."
                ),
                "pitch": (
                    f"A {genre.lower()} built around {protagonist}'s interior damage and the concrete fallout of "
                    f"{_clip_words(premise, 18)}"
                ),
                "audience": audience,
                "promise": (
                    f"An emotionally specific novel about {themes[0]} and {themes[1]} that stays close to the lived cost of the premise."
                ),
                "tropes_must": ["earned emotional consequences", "specific relational stakes"],
                "tropes_prefer": ["quiet reversals", "compressed pressure"],
                "tropes_avoid": ["deus ex machina", "generic moralizing"],
                "differentiation": (
                    f"The hook never leaves the seed premise behind: {protagonist}, {relationship_hook}, and {setting} remain central."
                ),
                "risk_flags": [],
            },
            {
                "angle": "Plot-driven",
                "logline": (
                    f"When {core_hook.lower()} exposes a larger chain of consequences, {protagonist} is forced to keep choosing inside {setting}."
                ),
                "pitch": (
                    f"A tightly escalating {genre.lower()} where every turn grows out of {research_hint[:120]}"
                ),
                "audience": f"Mainstream {genre.lower()} readers",
                "promise": (
                    f"A tense, consequence-driven read about {themes[0]} that keeps the seed's concrete incident in view."
                ),
                "tropes_must": ["escalating consequences"],
                "tropes_prefer": ["earned reveals", "clock pressure"],
                "tropes_avoid": ["info dump", "placeholder mystery"],
                "differentiation": (
                    f"The plot grows from the actual seed beat '{_clip_words(core_hook, 10)}' instead of a generic problem statement."
                ),
                "risk_flags": ["complexity management"] if len(beats) > 4 else [],
            },
            {
                "angle": "Theme-driven",
                "logline": (
                    f"In {setting}, {protagonist}'s struggle with {themes[0]} and {themes[1]} becomes inseparable from {core_hook.lower()}."
                ),
                "pitch": (
                    f"A resonant {genre.lower()} that treats {_clip_words(core_hook, 12)} as the engine for questions about {themes[0]}."
                ),
                "audience": f"Literary-minded {genre.lower()} readers",
                "promise": (
                    f"A thematically rich story about {themes[0]}, {themes[1]}, and what the premise costs the people inside it."
                ),
                "tropes_must": ["thematic resonance"],
                "tropes_prefer": ["motif echo", "compressed aftermath"],
                "tropes_avoid": ["generic uplift", "theme-statement sludge"],
                "differentiation": (
                    f"The themes are anchored to the seed's actual incident rather than floating abstractions."
                ),
                "risk_flags": ["pacing risk for commercial audiences"],
            },
        ]
        return variations[:count]

    gp.ConceptGenerator._make_variations = staticmethod(make_variations)


def _apply_spec_override(gp) -> None:
    def generate(self, concept, seed, user_input):
        chapter_count = user_input.chapter_count
        target_words = user_input.target_word_count
        genre = user_input.genre
        style_params = gp._STYLE_PARAMS.get(user_input.style_preset.value, gp._STYLE_PARAMS["default"])
        beats = _seed_beats(seed.premise)
        themes = seed.themes or _seed_themes(seed.premise)
        protagonist_name = seed.characters[0] if seed.characters else _extract_primary_character(seed.premise)
        chapter_targets = _chapter_targets_from_seed(seed.premise, chapter_count)
        chapter_titles = _chapter_titles(beats, chapter_count)

        characters = []
        for idx, name in enumerate(seed.characters[:5] or [protagonist_name]):
            characters.append(
                gp.CharacterProfile(
                    character_id=gp._make_id("CHAR"),
                    name=name,
                    role=_character_role(idx, name),
                    wants=_character_want(name, beats),
                    needs=_character_need(themes),
                    wound=_character_wound(themes, beats),
                    arc=_character_arc(themes, beats),
                )
            )

        setting_overview = seed.setting or _derive_setting(seed.premise, genre)
        unresolved_threads = []
        if len(seed.characters) > 1:
            unresolved_threads.append(f"What future is still possible between {seed.characters[0]} and {seed.characters[1]}?")
        unresolved_threads.append(f"What will {protagonist_name} do about {beats[-1]}?")
        unresolved_threads = _dedupe_keep_order(unresolved_threads)

        canonical_facts = [
            f"The novel is anchored in {setting_overview}.",
            f"The lead figure is {protagonist_name}.",
            f"The inciting pressure is {beats[0]}.",
            f"Later pressure grows through {beats[min(len(beats) - 1, 1)]}.",
        ]

        spec = gp.NovelSpec(
            metadata=gp._metadata(
                "SPEC",
                "novel_spec",
                f"Novel Spec for '{user_input.title}'",
                depends_on=[concept.metadata.id],
                status=gp.ArtifactStatus.draft,
            ),
            lock_status="unlocked",
            commercial_positioning=gp.CommercialPositioning(
                genre=genre,
                subgenre=concept.trope_bundle.must[0] if concept.trope_bundle.must else genre,
                audience_segment=concept.target_audience,
                promise_statement=concept.reader_promise,
                trope_bundle=concept.trope_bundle,
                comps_shape=[f"Comp shaped by {_clip_words(beats[0], 8)}"],
                series_strategy="Standalone",
            ),
            story_architecture=gp.StoryArchitecture(
                beat_model="3-act",
                act_summaries=_act_summaries(protagonist_name, setting_overview, beats, chapter_count),
                midpoint_turn=f"The midpoint lands when {beats[min(len(beats) - 1, max(1, len(beats) // 2))]}.",
                climax_design=f"The climax forces {protagonist_name} to decide what {themes[0]} will cost.",
                theme_statement=f"A story about {', '.join(themes[:2])}.",
                twist_budget=2,
            ),
            characters=characters,
            setting_plan=gp.SettingPlan(
                setting_overview=setting_overview,
                rules=[
                    "The setting must retain the seed premise's concrete pressures.",
                    f"The consequences of {themes[0]} should stay visible on the page.",
                ],
                locations=[
                    setting_overview,
                    f"A secondary pressure point tied to {beats[min(len(beats) - 1, 1)]}.",
                ],
            ),
            chapter_plan=gp.ChapterPlan(
                chapter_count=chapter_count,
                target_word_count=target_words,
                chapter_targets=[
                    f"{target} | Title cue: {chapter_titles[idx]}"
                    for idx, target in enumerate(chapter_targets)
                ],
                pov_plan="Single POV" if len(characters) <= 2 else "Multiple POV",
                cliffhanger_cadence="Every 2-3 chapters",
            ),
            style_controls=gp.StyleControls(
                palette_id=concept.recommended_style_palette_id,
                tone=style_params["tone"],
                diction=style_params["diction"],
                rhythm=style_params["rhythm"],
                narration_distance=style_params["narration_distance"],
                content_intensity=style_params["content_intensity"],
                banned_moves=["purple prose", "author mimicry", "generic placeholders"],
            ),
            continuity_plan=gp.ContinuityPlan(
                canonical_facts=canonical_facts,
                setup_payoff_pairs=[f"{beats[0]}/{beats[-1]}"],
                unresolved_threads=unresolved_threads,
            ),
            qa_expectations=[
                "No placeholder labels in character, setting, or theme fields.",
                "Key seed beats must remain visible through planning and draft generation.",
                "Continuity must hold across all chapters.",
                "Style controls must respect the chosen preset without generic filler.",
            ],
        )
        return spec

    gp.SpecGenerator.generate = generate


def _apply_planning_override(gp) -> None:
    def plan(self, spec):
        if spec.lock_status != "locked":
            raise ValueError("Cannot plan from an unlocked spec.")

        chapter_count = spec.chapter_plan.chapter_count
        target_words = spec.chapter_plan.target_word_count
        words_per_chapter = target_words // chapter_count
        protagonist = spec.characters[0]
        unresolved = spec.continuity_plan.unresolved_threads[0] if spec.continuity_plan.unresolved_threads else None
        chapter_targets = spec.chapter_plan.chapter_targets
        outlines = []
        narrative_beats = []

        for idx in range(chapter_count):
            number = idx + 1
            target_text = chapter_targets[idx]
            clean_target = target_text.split("|", 1)[0].strip()
            cue = target_text.split("Title cue:", 1)[-1].strip() if "Title cue:" in target_text else clean_target
            if number <= chapter_count // 3:
                emotional_arc = "disorientation turning into intent"
            elif number <= (2 * chapter_count) // 3:
                emotional_arc = "pressure hardening into decision"
            else:
                emotional_arc = "reckoning and emotional consequence"
            title = cue if cue else f"Chapter {number}"
            key_events = _planning_key_events(clean_target, protagonist.name, unresolved)
            summary = (
                f"{clean_target}. Keep the focus on {protagonist.name} inside "
                f"{spec.setting_plan.setting_overview} while preserving concrete cause and effect."
            )
            outline = gp.ChapterOutline(
                chapter_id=gp._make_id("CH"),
                chapter_number=number,
                title=title,
                summary=summary,
                pov_character=protagonist.name,
                word_count_target=words_per_chapter,
                key_events=key_events,
                emotional_arc=emotional_arc,
            )
            outlines.append(outline)
            narrative_beats.append(f"Beat {number}: {clean_target}")

        arc_summary = " ".join(spec.story_architecture.act_summaries)
        return gp.PlanningArtifact(
            spec_id=spec.metadata.id,
            chapter_outlines=outlines,
            total_planned_words=target_words,
            arc_summary=arc_summary,
            narrative_beats=narrative_beats,
        )

    gp.PlanningEngine.plan = plan


def _apply_drafting_override(gp) -> None:
    def generate_chapter_text(self, outline, spec, pov_name: str, setting: str) -> str:
        protagonist_profile = spec.characters[0]
        return "\n\n".join(_generate_scene_paragraphs(outline, spec, protagonist_profile))

    gp.DraftingEngine._generate_chapter_text = generate_chapter_text


def _apply_qa_override(gp) -> None:
    original_evaluate = gp.QAEvaluator.evaluate

    def evaluate(self, spec, draft, ledger):
        qa = original_evaluate(self, spec, draft, ledger)
        notes = _semantic_collapse_notes(spec, draft, ledger)
        if notes:
            qa.checks.append(
                gp.QaCheckResult(
                    check="Semantic fidelity / placeholder collapse",
                    status="fail",
                    severity="high",
                    notes="Detected generic placeholders or abstraction collapse: " + "; ".join(notes),
                    remediation="Regenerate or revise from the locked spec and planning artifacts using seed-specific beats, names, settings, and stakes.",
                )
            )
            qa.overall_status = "fail"
        else:
            qa.checks.append(
                gp.QaCheckResult(
                    check="Semantic fidelity / placeholder collapse",
                    status="pass",
                    severity="low",
                    notes="No generic placeholder collapse detected in spec, continuity, or draft artifacts.",
                    remediation="",
                )
            )
        return qa

    gp.QAEvaluator.evaluate = evaluate


def _apply_revision_override(rev) -> None:
    rev._CHECK_TO_PASS["Semantic fidelity / placeholder collapse"] = "developmental"

    def revise(self, spec, draft, planning, issues):
        from novelwriter.golden_path import DraftBundle as DB

        changes = []
        chapters = list(draft.chapters)

        for issue in issues:
            if issue.check == "Draft content quality":
                chapters, new_changes = self._fix_thin_chapters(chapters, spec, planning, issue)
                changes.extend(new_changes)
            elif issue.check == "Word count target":
                chapters, new_changes = self._fix_word_count(chapters, spec, planning, issue)
                changes.extend(new_changes)
            elif issue.check == "Chapter count":
                chapters, new_changes = self._fix_chapter_count(chapters, spec, planning, issue)
                changes.extend(new_changes)
            elif issue.check == "Semantic fidelity / placeholder collapse":
                chapters, new_changes = self._fix_semantic_fidelity(chapters, spec, planning, issue)
                changes.extend(new_changes)

        total_words = sum(ch.word_count for ch in chapters)
        return DB(spec_id=draft.spec_id, chapters=chapters, total_word_count=total_words), changes

    def fix_thin_chapters(self, chapters, spec, planning, issue):
        from novelwriter.golden_path import ChapterDraft
        changes = []
        new_chapters = []
        for ch in chapters:
            if len(ch.draft_text.strip()) >= rev.MIN_CHAPTER_LENGTH:
                new_chapters.append(ch)
                continue
            rewritten = _build_specific_rewrite(spec, planning, ch.chapter_number)
            new_chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text=rewritten,
                    word_count=len(rewritten.split()),
                )
            )
            changes.append(
                rev.RevisionChange(
                    change_id=rev._make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch.chapter_number,
                    change_type="rewrite",
                    description=f"Rebuilt thin chapter {ch.chapter_number} from planning and locked-spec beats.",
                    original_snippet=ch.draft_text[:100],
                    revised_snippet=rewritten[:100],
                )
            )
        return new_chapters, changes

    def fix_word_count(self, chapters, spec, planning, issue):
        from novelwriter.golden_path import ChapterDraft
        changes = []
        new_chapters = []
        for ch in chapters:
            outline = next((candidate for candidate in planning.chapter_outlines if candidate.chapter_number == ch.chapter_number), None)
            extension_target = outline.key_events[-1] if outline else spec.continuity_plan.unresolved_threads[0]
            extension = (
                f"\n\nThe chapter refuses to let {extension_target.lower()} stay offstage. "
                f"{spec.characters[0].name} has to treat that pressure as real, immediate, and expensive."
                f"\n\nBy the end of the beat, the emotional arc is still moving toward {spec.characters[0].arc.lower()}."
            )
            new_text = ch.draft_text + extension
            new_chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text=new_text,
                    word_count=len(new_text.split()),
                )
            )
            changes.append(
                rev.RevisionChange(
                    change_id=rev._make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch.chapter_number,
                    change_type="insert",
                    description=f"Extended chapter {ch.chapter_number} with seed-specific material instead of generic filler.",
                    original_snippet="",
                    revised_snippet=extension.strip()[:100],
                )
            )
        return new_chapters, changes

    def fix_chapter_count(self, chapters, spec, planning, issue):
        from novelwriter.golden_path import ChapterDraft
        expected = spec.chapter_plan.chapter_count
        current = len(chapters)
        changes = []
        new_chapters = list(chapters)
        for number in range(current + 1, expected + 1):
            outline = next((candidate for candidate in planning.chapter_outlines if candidate.chapter_number == number), None)
            text = _build_specific_rewrite(spec, planning, number)
            title = outline.title if outline else f"Chapter {number}"
            chapter_id = outline.chapter_id if outline else rev._make_id("CH")
            new_chapters.append(
                ChapterDraft(
                    chapter_id=chapter_id,
                    chapter_number=number,
                    title=title,
                    draft_text=text,
                    word_count=len(text.split()),
                )
            )
            changes.append(
                rev.RevisionChange(
                    change_id=rev._make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=number,
                    change_type="insert",
                    description=f"Added missing chapter {number} using locked-spec planning beats.",
                    original_snippet="",
                    revised_snippet=text[:100],
                )
            )
        return new_chapters, changes

    def fix_semantic_fidelity(self, chapters, spec, planning, issue):
        from novelwriter.golden_path import ChapterDraft
        changes = []
        new_chapters = []
        for ch in chapters:
            if not _looks_generic(ch.draft_text):
                new_chapters.append(ch)
                continue
            rewritten = _build_specific_rewrite(spec, planning, ch.chapter_number)
            new_chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text=rewritten,
                    word_count=len(rewritten.split()),
                )
            )
            changes.append(
                rev.RevisionChange(
                    change_id=rev._make_id("CHG"),
                    issue_id=issue.issue_id,
                    chapter_number=ch.chapter_number,
                    change_type="rewrite",
                    description=f"Rewrote chapter {ch.chapter_number} to remove placeholder collapse and restore seed-specific detail.",
                    original_snippet=ch.draft_text[:100],
                    revised_snippet=rewritten[:100],
                )
            )
        return new_chapters, changes

    rev.DevelopmentalReviser.revise = revise
    rev.DevelopmentalReviser._fix_thin_chapters = fix_thin_chapters
    rev.DevelopmentalReviser._fix_word_count = fix_word_count
    rev.DevelopmentalReviser._fix_chapter_count = fix_chapter_count
    rev.DevelopmentalReviser._fix_semantic_fidelity = fix_semantic_fidelity


def apply() -> None:
    global _APPLIED
    if _APPLIED:
        return

    from novelwriter import golden_path as gp
    from novelwriter import revision_engine as rev

    _apply_input_overrides(gp)
    _apply_concept_overrides(gp)
    _apply_spec_override(gp)
    _apply_planning_override(gp)
    _apply_drafting_override(gp)
    _apply_qa_override(gp)
    _apply_revision_override(rev)

    _APPLIED = True
