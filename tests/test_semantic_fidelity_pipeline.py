from novelwriter.golden_path import (
    ConceptGenerator,
    GoldenPathInput,
    InputNormalizer,
    SpecGenerator,
)

BANNED_TOKENS = {
    "human condition",
    "setting appropriate to",
    "protagonist",
}


def test_seed_normalization_defaults_stay_seed_specific() -> None:
    seed, _ = InputNormalizer().normalize(
        GoldenPathInput(
            title="Ledger Storm",
            seed_idea="An archivist smuggles censored weather ledgers across a flooded city.",
            genre="Thriller",
            chapter_count=6,
            target_word_count=20000,
        )
    )
    assert seed.themes
    assert seed.characters
    assert "human condition" not in {theme.lower() for theme in seed.themes}
    assert "protagonist" not in {char.lower() for char in seed.characters}
    assert "setting appropriate to" not in seed.setting.lower()


def test_concept_and_spec_fallback_texts_avoid_generic_placeholders() -> None:
    input_payload = GoldenPathInput(
        title="Ledger Storm",
        seed_idea=(
            "A memory broker hunts erased civic records"
            " while black-market tides erase districts."
        ),
        genre="Thriller",
        chapter_count=9,
        target_word_count=36000,
    )
    seed, research = InputNormalizer().normalize(input_payload)
    concept = ConceptGenerator().generate(seed, research, genre=input_payload.genre, count=1)[0]
    spec = SpecGenerator().generate(concept, seed, input_payload)

    corpus = "\n".join(
        [
            concept.logline,
            concept.pitch,
            concept.reader_promise,
            spec.story_architecture.theme_statement,
            spec.continuity_plan.canonical_facts[0],
            spec.characters[0].name,
        ]
    ).lower()
    for token in BANNED_TOKENS:
        assert token not in corpus
