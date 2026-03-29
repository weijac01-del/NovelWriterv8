from __future__ import annotations

from novelwriter.golden_path import (
    GoldenPathInput,
    InputNormalizer,
    PlanningEngine,
    QAEvaluator,
    SpecGenerator,
    SpecLocker,
    DraftingEngine,
    ContinuityUpdater,
)


SEED = (
    "A man suffers a motorcycle accident, barely survives, gets a second chance at life, "
    "tries to reconcile with his ex-wife, and reaches a redemption-oriented ending."
)


def test_input_normalization_avoids_generic_placeholder_defaults() -> None:
    seed, research = InputNormalizer().normalize(
        GoldenPathInput(
            seed_idea=SEED,
            title="Second Chance",
            genre="Literary Fiction",
            chapter_count=3,
            target_word_count=10000,
        )
    )

    assert "human condition" not in {theme.lower() for theme in seed.themes}
    assert "change" not in {theme.lower() for theme in seed.themes}
    assert all(name.lower() not in {"man", "protagonist"} for name in seed.characters)
    assert "setting appropriate to" not in seed.setting.lower()
    assert any("accident" in theme.lower() or "redemption" in theme.lower() or "reconciliation" in theme.lower() for theme in seed.themes)



def test_procedural_spec_planning_and_draft_preserve_seed_specific_material() -> None:
    user_input = GoldenPathInput(
        seed_idea=SEED,
        title="Second Chance",
        genre="Literary Fiction",
        chapter_count=3,
        target_word_count=10000,
    )
    seed, research = InputNormalizer().normalize(user_input)
    concepts = __import__("novelwriter.golden_path", fromlist=["ConceptGenerator"]).ConceptGenerator().generate(seed, research, user_input.genre)
    selected = __import__("novelwriter.golden_path", fromlist=["ConceptEvaluator"]).ConceptEvaluator().select(
        __import__("novelwriter.golden_path", fromlist=["ConceptEvaluator"]).ConceptEvaluator().evaluate(concepts)
    )
    spec = SpecGenerator().generate(selected.concept, seed, user_input)

    assert all(character.name.lower() not in {"man", "protagonist"} for character in spec.characters)
    assert "setting appropriate to" not in spec.setting_plan.setting_overview.lower()
    assert "human condition" not in spec.story_architecture.theme_statement.lower()
    assert any("accident" in fact.lower() or "redemption" in fact.lower() or "reconcile" in fact.lower() for fact in spec.continuity_plan.canonical_facts)

    locked = SpecLocker().lock(spec)
    planning = PlanningEngine().plan(locked)
    draft = DraftingEngine().draft(locked, planning)
    full_text = " ".join(chapter.draft_text for chapter in draft.chapters).lower()

    assert "setting appropriate to" not in full_text
    assert "human condition" not in full_text
    assert "motorcycle" in full_text or "accident" in full_text or "ex-wife" in full_text or "redemption" in full_text



def test_qa_detects_placeholder_collapse_when_generic_artifacts_are_forced() -> None:
    user_input = GoldenPathInput(
        seed_idea=SEED,
        title="Second Chance",
        genre="Literary Fiction",
        chapter_count=3,
        target_word_count=10000,
    )
    seed, research = InputNormalizer().normalize(user_input)
    concepts = __import__("novelwriter.golden_path", fromlist=["ConceptGenerator"]).ConceptGenerator().generate(seed, research, user_input.genre)
    selected = __import__("novelwriter.golden_path", fromlist=["ConceptEvaluator"]).ConceptEvaluator().select(
        __import__("novelwriter.golden_path", fromlist=["ConceptEvaluator"]).ConceptEvaluator().evaluate(concepts)
    )
    spec = SpecGenerator().generate(selected.concept, seed, user_input)
    locked = SpecLocker().lock(spec)
    planning = PlanningEngine().plan(locked)
    draft = DraftingEngine().draft(locked, planning)
    ledger = ContinuityUpdater().update(locked, draft)

    generic_spec = locked.model_copy(deep=True)
    generic_spec.characters[0].name = "Man"
    generic_spec.setting_plan.setting_overview = "Setting appropriate to Literary Fiction"
    generic_spec.story_architecture.theme_statement = "A story about human condition and change."

    generic_draft = draft.model_copy(deep=True)
    generic_draft.chapters[0].draft_text = "Man stood in Setting appropriate to Literary Fiction thinking about the human condition and change."

    generic_ledger = ledger.model_copy(deep=True)
    generic_ledger.entities[0].name = "Man"

    qa = QAEvaluator().evaluate(generic_spec, generic_draft, generic_ledger)
    semantic_checks = [check for check in qa.checks if check.check == "Semantic fidelity / placeholder collapse"]

    assert semantic_checks, "Expected semantic fidelity check to be added"
    assert semantic_checks[0].status == "fail"
    assert qa.overall_status == "fail"
