"""Pack-local regression tests for voice_pack validator.

Covers the rules in validator_design.md without touching the blocked
shared test surface (tests/test_library_content.py).

Central wiring note: once the central integration pass wires
validate_voice_pack into pipeline._score_thickness(), these tests
should be imported/referenced from the shared suite. Until then they
run standalone via pytest discovery.
"""
from __future__ import annotations

import copy

import pytest

from novelwriter.library_content.models import (
    CadenceProfile,
    IdiolectProfile,
    LinkedConstruct,
    LexicalPreferenceProfile,
    ProvenanceRecord,
    RepairImplication,
    RuntimeOptionRecord,
    RuntimeUse,
    SupportStrength,
    VoiceArchetypeRecord,
)
from novelwriter.library_content.voice_pack_validator import (
    VoiceValidationReport,
    validate_voice_pack,
)

# ---------------------------------------------------------------------------
# Minimal fixture helpers
# ---------------------------------------------------------------------------

_BASE_PROVENANCE = ProvenanceRecord(
    source="repo_authored",
    rights="owned",
    method="test_authored",
    source_refs=[
        "workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md",
        "workstreams/content_system_expansion/02_RICHNESS_BENCHMARK.md",
    ],
    notes="Fixture note specific to this test record.",
)

_BASE_CADENCE = CadenceProfile(
    sentence_shape="short declarative sentences",
    pause_style="pauses before tactical decisions",
    interruption_style="cuts in with priority redirects",
    turn_length_bias="brief unless clarifying risk",
)

_BASE_IDIOLECT = IdiolectProfile(
    formality="mid",
    verbosity="low",
    directness="high",
    metaphor_tendency="low",
    hedging_rate="low",
)

_BASE_LEXICAL = LexicalPreferenceProfile(
    preferred_terms=["confirm", "window", "fallback", "mark"],
    avoided_terms=["always", "never"],
    taboo_phrases=["generic monologue", "stock phrase"],
)

_BASE_REPAIR = RepairImplication(
    downstream_use=(
        "Use this record when scene repair needs the speaker's interaction logic "
        "restored to mobile command under pressure; it matters once clock-check "
        "language has eroded."
    ),
    failure_if_ignored=(
        "Without this voice record, mobile command scenes lose their governing "
        "pressure logic and flatten into generic directive prose."
    ),
    repair_guidance=(
        "Restore clock checks and route-fragment commands first, then check that "
        "the status move still shapes authority before editing plot exposition."
    ),
)

_BASE_DOWNSTREAM: list[RuntimeUse] = [
    RuntimeUse(
        use_case="controlled_generation",
        guidance=(
            "Anchor generation in clock checks and route-fragment commands; "
            "keep two-step confirmation loops as the pressure escalation so "
            "the output stays specific to mobile unit command."
        ),
    ),
    RuntimeUse(
        use_case="diagnostics",
        guidance=(
            "Flag lines that drop clock checks, ignore the status move "
            "'Uses rank to set task cadence', or borrow sibling supply-led "
            "directives vocabulary."
        ),
    ),
    RuntimeUse(
        use_case="repair",
        guidance=(
            "Replant clock checks and route-fragment commands, reintroduce "
            "'Uses rank to set task cadence', then verify intimacy still "
            "reads as delegation trust before polishing syntax."
        ),
    ),
]

_BASE_LINKED: list[LinkedConstruct] = [
    LinkedConstruct(
        family="diction_pack",
        record_id="DP-MILITARY-COMMAND-BRIEF-V1",
        relation="supports_register",
        rationale=(
            "DP-MILITARY-COMMAND-BRIEF-V1 is the right anchor because mobile "
            "unit command scenes require terms like window and fallback without "
            "importing civilian or administrative register."
        ),
    ),
    LinkedConstruct(
        family="repair_precedents",
        record_id="PREC-VOICE-HIGH-PUBLIC-V1",
        relation="repair_route",
        rationale=(
            "PREC-VOICE-HIGH-PUBLIC-V1 fits because when this voice breaks it "
            "shows up as pressure-response flattening under mobile command, "
            "which is the diagnostic signature that precedent models."
        ),
    ),
]


def _make_record(
    record_id: str,
    archetype_label: str,
    role_context: str,
    stress_shift: str,
    dialogue_markers: list[str],
    interiority_markers: list[str],
    status_behavior: str = "Uses rank to set task cadence.",
    intimacy_behavior: str = "Shows trust by delegating risk-critical choices.",
    cadence: CadenceProfile | None = None,
    lexical: LexicalPreferenceProfile | None = None,
    downstream: list[RuntimeUse] | None = None,
    repair: RepairImplication | None = None,
    linked: list[LinkedConstruct] | None = None,
    humor_profile: str | None = None,
    silence_behavior: str | None = None,
) -> VoiceArchetypeRecord:
    return VoiceArchetypeRecord(
        schema_version="library.voice-archetype-record.v1",
        family="voice_pack",
        record_id=record_id,
        archetype_label=archetype_label,
        role_context=role_context,
        definition=(
            f"{archetype_label} is a reusable voice-control record for "
            f"{role_context} with distinct cadence and failure modes."
        ),
        idiolect=_BASE_IDIOLECT,
        cadence_profile=cadence or _BASE_CADENCE,
        lexical_preferences=lexical or _BASE_LEXICAL,
        directness_profile=f"{archetype_label.split(' — ')[0]} directness profile.",
        status_behavior=status_behavior,
        intimacy_behavior=intimacy_behavior,
        stress_shift=stress_shift,
        dialogue_markers=dialogue_markers,
        interiority_markers=interiority_markers,
        false_note_signals=["generic monologues", "stock scene cues"],
        downstream_uses=downstream or copy.deepcopy(_BASE_DOWNSTREAM),
        repair_implication=repair or copy.deepcopy(_BASE_REPAIR),
        linked_constructs=linked or copy.deepcopy(_BASE_LINKED),
        support_strength="high",
        provenance=copy.deepcopy(_BASE_PROVENANCE),
        humor_profile=humor_profile,
        silence_behavior=silence_behavior,
    )


# ---------------------------------------------------------------------------
# Good (passing) record pairs — distinct on every checked field
# ---------------------------------------------------------------------------

GOOD_A = _make_record(
    record_id="VP-CMD-FIELD-LEADER-V1",
    archetype_label="Commanding — field leader",
    role_context="mobile unit command during uncertain terrain contact",
    stress_shift="Under pressure, compresses to time stamps and fallback branches.",
    dialogue_markers=["clock checks", "route-fragment commands", "two-step confirmation loops"],
    interiority_markers=["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
    status_behavior="Uses rank to set task cadence, then reopens floor for tactical exceptions.",
    intimacy_behavior="Shows trust by delegating risk-critical choices to proven operators.",
)
# Give GOOD_A a record-specific provenance note so it does not share the base fixture note with GOOD_B.
GOOD_A = GOOD_A.model_copy(
    update={
        "provenance": GOOD_A.provenance.model_copy(
            update={"notes": "Field-leader fixture: mobile unit command under terrain pressure."}
        )
    }
)

GOOD_B = _make_record(
    record_id="VP-CMD-SIEGE-CAPTAIN-V1",
    archetype_label="Commanding — siege captain",
    role_context="static perimeter command where attrition and morale management run in parallel",
    stress_shift="Stress pushes toward ledger language, ration math, and explicit sacrifice ordering.",
    dialogue_markers=["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
    interiority_markers=["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
    status_behavior="Frames authority as stewardship of endurance resources and breach thresholds.",
    intimacy_behavior="Signals care through ration transparency and guarded admissions of cost.",
    downstream=[
        RuntimeUse(
            use_case="controlled_generation",
            guidance=(
                "Ground generation in supply-led directives and watch-rotation decrees; "
                "track attrition math explicitly so output stays specific to static "
                "perimeter command rather than drifting into mobile-unit register."
            ),
        ),
        RuntimeUse(
            use_case="diagnostics",
            guidance=(
                "Flag lines that abandon supply-led directives, ignore breach-threshold "
                "warnings, or import clock-check vocabulary from sibling field records."
            ),
        ),
        RuntimeUse(
            use_case="repair",
            guidance=(
                "Restore supply-led directives and watch-rotation decrees first, then "
                "verify attrition framing still governs scene logic before polishing prose."
            ),
        ),
    ],
    repair=RepairImplication(
        downstream_use=(
            "Use this record in revisions where static perimeter command has been "
            "flattened; it restores supply-led directives and breach-threshold warnings."
        ),
        failure_if_ignored=(
            "Without correction, siege scenes lose VP-CMD-SIEGE-CAPTAIN-V1's governing "
            "logic and sibling clock-check vocabulary infiltrates the cadence."
        ),
        repair_guidance=(
            "Re-establish supply-led directives, confirm watch-rotation decrees, and "
            "let ledger language reshape cadence before trimming any sibling residue."
        ),
    ),
    linked=[
        LinkedConstruct(
            family="diction_pack",
            record_id="DP-MILITARY-COMMAND-BRIEF-V1",
            relation="supports_register",
            rationale=(
                "The diction link to DP-MILITARY-COMMAND-BRIEF-V1 allows ration and "
                "bastion vocabulary to flow naturally in static perimeter command scenes "
                "without importing mobile-unit field language."
            ),
        ),
        LinkedConstruct(
            family="repair_precedents",
            record_id="PREC-PACE-HIGH2-CASCADE-V1",
            relation="repair_route",
            rationale=(
                "PREC-PACE-HIGH2-CASCADE-V1 fits because VP-CMD-SIEGE-CAPTAIN-V1 "
                "typically fails by losing supply-led directives, which maps to the "
                "pacing cascade defect signature rather than a generic voice fix."
            ),
        ),
    ],
)
# Give GOOD_B a record-specific provenance note distinct from GOOD_A.
GOOD_B = GOOD_B.model_copy(
    update={
        "provenance": GOOD_B.provenance.model_copy(
            update={"notes": "Siege-captain fixture: static perimeter command under attrition pressure."}
        )
    }
)


# ---------------------------------------------------------------------------
# Bad record factories (each triggers a specific failure rule)
# ---------------------------------------------------------------------------

def _bad_stress_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Sibling pair with identical stress_shift and dialogue_markers."""
    shared_stress = "Under stress, sentences get even shorter and checks replace explanation."
    shared_markers = ["goal-first wording", "checkback questions", "compressed corrective phrases"]
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "high-stakes command rooms and field leadership",
        shared_stress,
        shared_markers,
        ["risk triage", "resource counting", "casualty avoidance"],
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "high-stakes command rooms and field leadership",
        shared_stress,
        shared_markers,
        ["risk triage", "resource counting", "casualty avoidance"],
    )
    return a, b


def _bad_generic_downstream_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Pair where every downstream guidance field uses the known-bad shell text."""
    bad_downstream = [
        RuntimeUse(
            use_case="controlled_generation",
            guidance="Constrain dialogue and interiority generation to the archetype markers.",
        ),
        RuntimeUse(
            use_case="diagnostics",
            guidance="Check for false-note signals when characters lose archetype integrity.",
        ),
        RuntimeUse(
            use_case="repair",
            guidance="Use the stress-shift and status behavior fields to repair flattened voice.",
        ),
    ]
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "mobile unit command during uncertain terrain contact",
        "Under pressure, compresses to time stamps.",
        ["clock checks", "route-fragment commands", "two-step confirmation loops"],
        ["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
        downstream=bad_downstream,
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "static perimeter command where attrition runs in parallel",
        "Stress pushes toward ledger language and explicit sacrifice ordering.",
        ["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
        ["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
        downstream=copy.deepcopy(bad_downstream),
    )
    return a, b


def _bad_repair_shell_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Pair sharing identical repair_implication shells (live-record pattern)."""
    bad_repair = RepairImplication(
        downstream_use="Used for pack selection, prompt shaping, dialogue diagnostics, and revision repair.",
        failure_if_ignored="If ignored, distinct speakers blur into the same line-level cadence and social behavior.",
        repair_guidance="Rebuild cadence, markers, and stress shift before revising content-level beats.",
    )
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "mobile unit command during uncertain terrain contact",
        "Under pressure, compresses to time stamps.",
        ["clock checks", "route-fragment commands", "two-step confirmation loops"],
        ["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
        repair=copy.deepcopy(bad_repair),
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "static perimeter command where attrition runs in parallel",
        "Stress pushes toward ledger language and explicit sacrifice ordering.",
        ["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
        ["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
        repair=copy.deepcopy(bad_repair),
    )
    return a, b


def _bad_optional_field_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Pair with shared humor_profile and silence_behavior shells."""
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "mobile unit command during uncertain terrain contact",
        "Under pressure, compresses to time stamps.",
        ["clock checks", "route-fragment commands", "two-step confirmation loops"],
        ["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
        humor_profile="Varies by context but never overrides the core status behavior.",
        silence_behavior="Silence is used strategically and should reflect the archetype's control pattern.",
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "static perimeter command where attrition runs in parallel",
        "Stress pushes toward ledger language and explicit sacrifice ordering.",
        ["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
        ["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
        humor_profile="Varies by context but never overrides the core status behavior.",
        silence_behavior="Silence is used strategically and should reflect the archetype's control pattern.",
    )
    return a, b


def _bad_provenance_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Pair with templated provenance notes (live-record pattern)."""
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "mobile unit command during uncertain terrain contact",
        "Under pressure, compresses to time stamps.",
        ["clock checks", "route-fragment commands", "two-step confirmation loops"],
        ["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "static perimeter command where attrition runs in parallel",
        "Stress pushes toward ledger language and explicit sacrifice ordering.",
        ["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
        ["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
    )
    # Inject templated provenance notes (live-record pattern)
    bad_note_a = "Authored for voice archetype Commanding — field leader."
    bad_note_b = "Authored for voice archetype Commanding — siege captain."
    a = a.model_copy(
        update={"provenance": a.provenance.model_copy(update={"notes": bad_note_a})}
    )
    b = b.model_copy(
        update={"provenance": b.provenance.model_copy(update={"notes": bad_note_b})}
    )
    return a, b


def _bad_linked_rationale_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Pair sharing generic linked-construct rationale shells."""
    bad_linked = [
        LinkedConstruct(
            family="diction_pack",
            record_id="DP-MILITARY-COMMAND-BRIEF-V1",
            relation="supports_register",
            rationale="The diction record keeps the voice grounded in a matching register.",
        ),
        LinkedConstruct(
            family="repair_precedents",
            record_id="PREC-VOICE-HIGH-PUBLIC-V1",
            relation="repair_route",
            rationale="Use the voice precedent when this archetype collapses into generic dialogue.",
        ),
    ]
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "mobile unit command during uncertain terrain contact",
        "Under pressure, compresses to time stamps.",
        ["clock checks", "route-fragment commands", "two-step confirmation loops"],
        ["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
        linked=copy.deepcopy(bad_linked),
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "static perimeter command where attrition runs in parallel",
        "Stress pushes toward ledger language and explicit sacrifice ordering.",
        ["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
        ["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
        linked=copy.deepcopy(bad_linked),
    )
    return a, b


# ---------------------------------------------------------------------------
# Tests — passing cases
# ---------------------------------------------------------------------------


def test_good_pair_passes() -> None:
    report = validate_voice_pack([GOOD_A, GOOD_B])
    assert report.passed, f"Expected pass but got failures:\n" + "\n".join(report.failure_reasons)


def test_empty_pack_fails() -> None:
    report = validate_voice_pack([])
    assert not report.passed
    assert any("empty" in r for r in report.failure_reasons)


# ---------------------------------------------------------------------------
# Tests — pairwise duplicate detection
# ---------------------------------------------------------------------------


def test_pairwise_stress_shift_duplication_detected() -> None:
    a, b = _bad_stress_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any("pairwise_stress_shift_duplication" in r for r in report.failure_reasons)


def test_pairwise_dialogue_marker_duplication_detected() -> None:
    a, b = _bad_stress_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any("pairwise_dialogue_marker_duplication" in r for r in report.failure_reasons)


def test_pairwise_interiority_marker_duplication_detected() -> None:
    a, b = _bad_stress_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any("pairwise_interiority_marker_duplication" in r for r in report.failure_reasons)


def test_archetype_same_skeleton_fingerprint_detected() -> None:
    a, b = _bad_stress_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any("archetype_same_skeleton_fingerprint" in r for r in report.failure_reasons)


def test_generic_role_context_pairwise_detected() -> None:
    a, b = _bad_stress_pair()
    # Both share role_context "high-stakes command rooms and field leadership"
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any("generic_role_context_and_behavior_text_check" in r for r in report.failure_reasons)


def test_pairwise_repair_implication_duplication_detected() -> None:
    a, b = _bad_repair_shell_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any("pairwise_repair_implication_duplication" in r for r in report.failure_reasons)


def test_pairwise_linked_construct_rationale_duplication_detected() -> None:
    a, b = _bad_linked_rationale_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any("pairwise_linked_construct_rationale_duplication" in r for r in report.failure_reasons)


# ---------------------------------------------------------------------------
# Tests — denylist / pack-wide shell detection
# ---------------------------------------------------------------------------


def test_generic_downstream_generation_shell_detected() -> None:
    a, b = _bad_generic_downstream_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any(
        "pack_wide_downstream_generation_shell_reuse" in r
        or "denylist" in r
        for r in report.failure_reasons
    )


def test_generic_downstream_diagnostics_shell_detected() -> None:
    a, b = _bad_generic_downstream_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any(
        "pack_wide_downstream_diagnostics_shell_reuse" in r
        or "denylist" in r
        for r in report.failure_reasons
    )


def test_generic_repair_shell_detected() -> None:
    a, b = _bad_repair_shell_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any(
        "pack_wide_repair" in r or "denylist" in r
        for r in report.failure_reasons
    )


def test_generic_provenance_notes_detected() -> None:
    a, b = _bad_provenance_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any(
        "pack_wide_provenance_note_template_reuse" in r or "denylist" in r
        for r in report.failure_reasons
    )


def test_generic_linked_rationale_shell_detected() -> None:
    a, b = _bad_linked_rationale_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any(
        "pack_wide_linked_construct_rationale_shell_reuse" in r or "denylist" in r
        for r in report.failure_reasons
    )


def test_optional_field_humor_shell_detected() -> None:
    a, b = _bad_optional_field_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any(
        "optional_field_humor_profile_shell_reuse" in r or "denylist" in r
        for r in report.failure_reasons
    )


def test_optional_field_silence_shell_detected() -> None:
    a, b = _bad_optional_field_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert any(
        "optional_field_silence_behavior_shell_reuse" in r or "denylist" in r
        for r in report.failure_reasons
    )


# ---------------------------------------------------------------------------
# Tests — failure_reasons is non-empty when not passed
# ---------------------------------------------------------------------------


def test_failure_reasons_non_empty_on_failure() -> None:
    a, b = _bad_stress_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed
    assert len(report.failure_reasons) > 0


def test_report_is_frozen_dataclass() -> None:
    report = validate_voice_pack([GOOD_A, GOOD_B])
    with pytest.raises((AttributeError, TypeError)):
        report.passed = False  # type: ignore[misc]


# ---------------------------------------------------------------------------
# Factories for exact pack-wide duplicate (non-denylist text)
# ---------------------------------------------------------------------------


def _bad_exact_packwide_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Pair with exactly identical controlled_generation guidance — not a denylist pattern.

    This specifically tests the exact-match path in _check_packwide_shell.
    On the old code (_PACKWIDE_EXACT_MAX=2) a 2-record exact match silently
    passes.  On the fixed code (_PACKWIDE_EXACT_MAX=1) it must be caught.
    """
    exact_guidance = [
        RuntimeUse(
            use_case="controlled_generation",
            guidance=(
                "Keep orbital station dialog grounded in resource-management frames; "
                "enforce oxygen-allocation and docking-window constraints before any "
                "social resolution so generation stays operationally specific."
            ),
        ),
        RuntimeUse(
            use_case="diagnostics",
            guidance=(
                "Flag lines that drop the oxygen-allocation frame and let social "
                "maneuvering override operational specificity in station scenes."
            ),
        ),
        RuntimeUse(
            use_case="repair",
            guidance=(
                "Re-establish oxygen-allocation and docking-window constraints, then "
                "confirm resource-management framing still governs before polishing."
            ),
        ),
    ]
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "mobile unit command during uncertain terrain contact",
        "Under pressure, compresses to time stamps and fallback branches.",
        ["clock checks", "route-fragment commands", "two-step confirmation loops"],
        ["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
        downstream=copy.deepcopy(exact_guidance),
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "static perimeter command where attrition and morale management run in parallel",
        "Stress pushes toward ledger language, ration math, and explicit sacrifice ordering.",
        ["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
        ["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
        downstream=copy.deepcopy(exact_guidance),
    )
    return a, b


# ---------------------------------------------------------------------------
# Factories for optional-field invariance (metaphor_tendency, hedging_profile)
# ---------------------------------------------------------------------------


def _bad_metaphor_tendency_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Pair with identical metaphor_tendency free-text shell."""
    shared_metaphor = (
        "Metaphor is deployed sparingly and only when it clarifies tactical stakes; "
        "ornamental figurative language is avoided in favour of operational precision."
    )
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "mobile unit command during uncertain terrain contact",
        "Under pressure, compresses to time stamps and fallback branches.",
        ["clock checks", "route-fragment commands", "two-step confirmation loops"],
        ["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "static perimeter command where attrition and morale management run in parallel",
        "Stress pushes toward ledger language, ration math, and explicit sacrifice ordering.",
        ["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
        ["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
    )
    a = a.model_copy(update={"metaphor_tendency": shared_metaphor})
    b = b.model_copy(update={"metaphor_tendency": shared_metaphor})
    return a, b


def _bad_hedging_profile_pair() -> tuple[VoiceArchetypeRecord, VoiceArchetypeRecord]:
    """Pair with identical hedging_profile free-text shell."""
    shared_hedging = (
        "Hedging is absent from directive speech; uncertainty is expressed through "
        "explicit contingency framing rather than softened claims or modal hedges."
    )
    a = _make_record(
        "VP-CMD-FIELD-LEADER-V1",
        "Commanding — field leader",
        "mobile unit command during uncertain terrain contact",
        "Under pressure, compresses to time stamps and fallback branches.",
        ["clock checks", "route-fragment commands", "two-step confirmation loops"],
        ["map-risk recalculation", "casualty-odds triage", "contingency slotting"],
    )
    b = _make_record(
        "VP-CMD-SIEGE-CAPTAIN-V1",
        "Commanding — siege captain",
        "static perimeter command where attrition and morale management run in parallel",
        "Stress pushes toward ledger language, ration math, and explicit sacrifice ordering.",
        ["supply-led directives", "watch-rotation decrees", "breach-threshold warnings"],
        ["attrition accounting", "morale-fracture monitoring", "defense-depth sequencing"],
    )
    a = a.model_copy(update={"hedging_profile": shared_hedging})
    b = b.model_copy(update={"hedging_profile": shared_hedging})
    return a, b


# ---------------------------------------------------------------------------
# RuntimeOptionRecord fixture helpers (for runtime-summary tests)
# ---------------------------------------------------------------------------


def _make_runtime_record(
    record_id: str,
    summary: str,
    selection_cues: list[str],
) -> RuntimeOptionRecord:
    return RuntimeOptionRecord(
        schema_version="library.runtime-option-record.v1",
        family="voice_pack",
        record_id=record_id,
        label=f"Voice — {record_id}",
        summary=summary,
        selection_cues=selection_cues,
        coverage_bucket="voice",
        support_strength=SupportStrength.high,
        provenance=ProvenanceRecord(
            source="repo_authored",
            rights="owned",
            method="test_authored",
            source_refs=[
                "workstreams/content_system_expansion/01_TARGET_RECORD_CONTRACTS.md",
                "workstreams/content_system_expansion/02_RICHNESS_BENCHMARK.md",
            ],
            notes="Fixture runtime record for test coverage.",
        ),
        downstream_uses=[
            "Use as the primary voice selector in generation prompts.",
            "Use in diagnostics to detect cadence collapse.",
        ],
        source_record_path="libraries/editorial_packs/voice_pack/test_record.json",
    )


_RUNTIME_GOOD_A = _make_runtime_record(
    record_id="VP-CMD-FIELD-LEADER-V1",
    summary=(
        "Mobile command archetype: clock checks, route-fragment commands, "
        "two-step confirmation loops under uncertain terrain pressure."
    ),
    selection_cues=[
        "speaker issues time-bound directives",
        "scenes involve route or resource allocation",
        "authority is established through operational specificity",
    ],
)

_RUNTIME_GOOD_B = _make_runtime_record(
    record_id="VP-CMD-SIEGE-CAPTAIN-V1",
    summary=(
        "Static perimeter command archetype: supply-led directives, watch-rotation "
        "decrees, attrition accounting under sustained siege conditions."
    ),
    selection_cues=[
        "speaker governs through resource rationing",
        "scenes involve endurance or breach threshold management",
        "authority is expressed through stewardship framing",
    ],
)


def _bad_runtime_pair() -> tuple[RuntimeOptionRecord, RuntimeOptionRecord]:
    """Two runtime records with near-identical summaries and shared selection cues."""
    shared_cues = [
        "speaker issues directives under pressure",
        "scenes involve resource or route management",
        "authority established through operational detail",
    ]
    a = _make_runtime_record(
        record_id="VP-CMD-FIELD-LEADER-V1",
        summary=(
            "Command archetype: uses operational detail and resource framing "
            "to establish authority under pressure when scenes demand directive precision."
        ),
        selection_cues=shared_cues,
    )
    b = _make_runtime_record(
        record_id="VP-CMD-SIEGE-CAPTAIN-V1",
        summary=(
            "Command archetype: uses operational detail and resource framing "
            "to establish authority under stress when scenes require directive precision."
        ),
        selection_cues=shared_cues,
    )
    return a, b


# ---------------------------------------------------------------------------
# Tests — exact pack-wide two-record duplicate detection (PART 1 fix)
# ---------------------------------------------------------------------------


def test_packwide_exact_two_record_duplicate_detected() -> None:
    """Two records sharing an exact pack-wide shell must be caught.

    On the old code (_PACKWIDE_EXACT_MAX=2, count>2 required) this silently
    passes.  On the fixed code (_PACKWIDE_EXACT_MAX=1, count>1) it must fail.
    """
    a, b = _bad_exact_packwide_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed, (
        "Expected failure for two-record exact pack-wide shell duplicate, "
        f"but validator passed.\nFailure reasons: {report.failure_reasons}"
    )
    assert any(
        "pack_wide_downstream_generation_shell_reuse" in r
        for r in report.failure_reasons
    ), f"Expected pack_wide_downstream_generation_shell_reuse failure. Got:\n{report.failure_reasons}"


# ---------------------------------------------------------------------------
# Tests — optional-field invariance on real free-text fields (PART 2 fix)
# ---------------------------------------------------------------------------


def test_optional_field_metaphor_tendency_invariance_detected() -> None:
    """Identical metaphor_tendency free-text across two records must be caught."""
    a, b = _bad_metaphor_tendency_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed, (
        "Expected failure for identical metaphor_tendency shells, "
        f"but validator passed.\nFailure reasons: {report.failure_reasons}"
    )
    assert any(
        "optional_field_invariance_scaffold_check" in r and "metaphor_tendency" in r
        for r in report.failure_reasons
    ), f"Expected metaphor_tendency invariance failure. Got:\n{report.failure_reasons}"


def test_optional_field_hedging_profile_invariance_detected() -> None:
    """Identical hedging_profile free-text across two records must be caught."""
    a, b = _bad_hedging_profile_pair()
    report = validate_voice_pack([a, b])
    assert not report.passed, (
        "Expected failure for identical hedging_profile shells, "
        f"but validator passed.\nFailure reasons: {report.failure_reasons}"
    )
    assert any(
        "optional_field_invariance_scaffold_check" in r and "hedging_profile" in r
        for r in report.failure_reasons
    ), f"Expected hedging_profile invariance failure. Got:\n{report.failure_reasons}"


# ---------------------------------------------------------------------------
# Tests — runtime-summary duplication (PART 3: Option A — real fixtures)
# ---------------------------------------------------------------------------


def test_runtime_summary_good_pair_passes() -> None:
    """Distinct runtime summaries and non-overlapping cues must pass."""
    report = validate_voice_pack(
        [GOOD_A, GOOD_B],
        runtime_records=[_RUNTIME_GOOD_A, _RUNTIME_GOOD_B],
    )
    assert report.passed, (
        "Expected pass for good runtime record pair but got failures:\n"
        + "\n".join(report.failure_reasons)
    )


def test_runtime_summary_duplication_detected() -> None:
    """Near-identical runtime summaries with shared cues must be caught."""
    bad_a, bad_b = _bad_runtime_pair()
    report = validate_voice_pack(
        [GOOD_A, GOOD_B],
        runtime_records=[bad_a, bad_b],
    )
    assert not report.passed, (
        "Expected failure for near-duplicate runtime summaries, "
        f"but validator passed.\nFailure reasons: {report.failure_reasons}"
    )
    assert any(
        "pairwise_runtime_summary_duplication" in r
        for r in report.failure_reasons
    ), f"Expected pairwise_runtime_summary_duplication failure. Got:\n{report.failure_reasons}"
