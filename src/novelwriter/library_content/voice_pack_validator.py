from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations

from .models import RuntimeOptionRecord, VoiceArchetypeRecord

# ---------------------------------------------------------------------------
# Regex helpers
# ---------------------------------------------------------------------------

_WORD_RE = re.compile(r"[a-z0-9]+")
# Matches voice-pack record IDs (VP-CMD-FIELD-LEADER-V1, etc.)
_RECORD_ID_RE = re.compile(r"\bVP-[A-Z]{3}-[A-Z0-9-]+-V\d+\b", re.IGNORECASE)
# Matches linked-construct IDs from diction/repair/scene/phrase families
_LINKED_ID_RE = re.compile(r"\b(?:DP|PREC|PPP|SLX)-[A-Z0-9-]+-V\d+\b", re.IGNORECASE)

# ---------------------------------------------------------------------------
# Tunable threshold constants — all magic numbers live here
# ---------------------------------------------------------------------------

# Pack-wide shell reuse
_PACKWIDE_EXACT_MAX = 1        # exact-match count above which a scaffold is flagged (>1 means any 2+ records sharing it)
_PACKWIDE_MIN_WORDS = 6        # minimum normalized word count to apply pack-wide checks
_PACKWIDE_TRIG_SIM = 0.72      # trigram Jaccard threshold for high-similarity shell detection

# Pairwise duplicate thresholds (within archetype family)
_PAIRWISE_REPAIR_SIM = 0.82    # Jaccard: repair_implication near-match
_PAIRWISE_RUNTIME_SIM = 0.80   # Jaccard: stress_shift / runtime summary near-match
_PAIRWISE_RATIONALE_SIM = 0.68 # Jaccard: linked-construct rationale near-match (same target)

# Optional field invariance
_OPTIONAL_TRIG_SIM = 0.72      # trigram Jaccard threshold for optional field shell pairs

# Generic text check
_GENERIC_CONTENT_MIN = 5       # min unique content tokens required in role_context

# ---------------------------------------------------------------------------
# Known-bad shell patterns — denylist (regex, case-insensitive)
# These match exact template language found in pre-rewrite live voice records
# and in the bad-pattern examples from test_regression_cases.json.
# Matching any of these is an immediate failure for the affected field.
# ---------------------------------------------------------------------------

_DENYLIST: list[str] = [
    # Live-record generic downstream guidance shells
    r"constrain dialogue and interiority generation to the archetype markers",
    r"check for false.note signals when characters lose archetype integrity",
    r"use the stress.shift and status behavior fields to repair flattened voice",
    # Live-record generic repair_implication shells
    r"used for pack selection.*prompt shaping.*dialogue diagnostics.*revision repair",
    r"if ignored.*distinct speakers blur into the same line.level cadence",
    r"rebuild cadence.*markers.*and stress shift before revising content.level beats",
    # Live-record generic provenance and optional-field shells
    r"authored for voice archetype",
    r"varies by context but never overrides the core status behavior",
    r"silence is used strategically and should reflect the archetype",
    # Live-record generic linked-construct rationale shells
    r"the diction record keeps the voice grounded in a matching register",
    r"use the voice precedent when this archetype collapses into generic dialogue",
    # Earlier staging-pass shell patterns (from test_regression_cases.json bad examples)
    r"when generating new lines.*enforce the.*turn.shape and lexical boundaries.*stay operationally plausible",
    r"during review.*flag passages where.*stops signaling.*substitutes sibling.family reflexes",
    r"for revision passes.*restore stress.shift progression.*re.check false.note signals",
    r"used to recover voice fidelity in.*scenes where dialogue drift flattens role.specific control patterns",
    r"if ignored in.*beats.*speaker collapses into generic archetype voice.*scene.level power logic",
    r"repair by reestablishing this record.*cadence markers.*status.*intimacy stance.*stress adaptation before touching plot",
    r"second.pass staging rewrite emphasizing pack.wide scaffold diversity",
    r"needs this diction lane to keep lexical choices consistent with.*preventing cross.family register bleed",
    r"routes to prec.*because failures in.*scenes present as this precedent.*diagnostic signature",
    r"humor cadence must remain compatible with",
    r"silence should track.*stress.shift",
]

_COMPILED_DENYLIST = [re.compile(p, re.IGNORECASE | re.DOTALL) for p in _DENYLIST]


# ---------------------------------------------------------------------------
# Data class for results
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class VoiceValidationReport:
    passed: bool
    failure_reasons: list[str]


# ---------------------------------------------------------------------------
# Normalization helpers
# ---------------------------------------------------------------------------


def _tokens(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())


def _norm(text: str, record: VoiceArchetypeRecord | None = None) -> str:
    """
    Normalize text for comparison.

    Steps:
      1. Lowercase
      2. Replace voice-pack record IDs with __VPID__
      3. Replace linked-construct IDs with __LINKEDID__
      4. If record provided, replace that record's role_context with __ROLECONTEXT__
      5. Strip non-word characters (keep word chars and spaces)
      6. Fold whitespace
    """
    t = text.lower()
    t = _RECORD_ID_RE.sub("__VPID__", t)
    t = _LINKED_ID_RE.sub("__LINKEDID__", t)
    if record is not None and record.role_context:
        escaped = re.escape(record.role_context.lower())
        t = re.sub(escaped, "__ROLECONTEXT__", t, flags=re.IGNORECASE)
    t = re.sub(r"[^\w\s]", " ", t)
    return " ".join(t.split())


def _jaccard(a: str, b: str) -> float:
    sa = set(_tokens(a))
    sb = set(_tokens(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _trigram_jaccard(a: str, b: str) -> float:
    """Token-trigram Jaccard similarity. Falls back to plain Jaccard for short texts."""
    words_a = _tokens(a)
    words_b = _tokens(b)
    if len(words_a) < 3 or len(words_b) < 3:
        return _jaccard(a, b)
    grams_a = {tuple(words_a[i: i + 3]) for i in range(len(words_a) - 2)}
    grams_b = {tuple(words_b[i: i + 3]) for i in range(len(words_b) - 2)}
    if not grams_a or not grams_b:
        return 0.0
    return len(grams_a & grams_b) / len(grams_a | grams_b)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _archetype_family(record: VoiceArchetypeRecord) -> str:
    """Derive archetype family name from archetype_label (text before ' — ')."""
    return record.archetype_label.split(" — ", 1)[0].lower()


def _skeleton_fingerprint(record: VoiceArchetypeRecord) -> str:
    """
    Build a behavioral skeleton fingerprint for archetype-same-template detection.

    Covers: role_context, status_behavior, intimacy_behavior, stress_shift,
    all four cadence_profile subfields, and preferred_terms list.
    If siblings share this fingerprint they are behaviorally identical templates
    regardless of label differences.
    """
    parts = [
        _norm(record.role_context),
        _norm(record.status_behavior),
        _norm(record.intimacy_behavior),
        _norm(record.stress_shift),
        _norm(record.cadence_profile.sentence_shape),
        _norm(record.cadence_profile.pause_style),
        _norm(record.cadence_profile.interruption_style),
        _norm(record.cadence_profile.turn_length_bias),
        _norm(" ".join(sorted(record.lexical_preferences.preferred_terms))),
    ]
    return " | ".join(parts)


def _get_use_guidance(record: VoiceArchetypeRecord, use_case: str) -> str:
    for use in record.downstream_uses:
        if use.use_case == use_case:
            return use.guidance
    return ""


# ---------------------------------------------------------------------------
# Pack-wide shell detection (exact + trigram similarity)
# ---------------------------------------------------------------------------


def _check_packwide_shell(
    field_path: str,
    check_rule: str,
    texts: list[tuple[str, str]],  # (record_id, per-record-normalized text)
    failures: list[str],
) -> None:
    """
    Flag pack-wide shell reuse in a field across records.

    Failure modes reported:
    - Exact-normalized collision: 2+ records share identical text after normalization.
    - High-similarity pair: two records whose trigram Jaccard >= _PACKWIDE_TRIG_SIM.
    """
    # Exact collision
    exact_counter: Counter[str] = Counter()
    for _, norm_text in texts:
        if norm_text and len(norm_text.split()) >= _PACKWIDE_MIN_WORDS:
            exact_counter[norm_text] += 1
    for norm_text, count in exact_counter.items():
        if count > _PACKWIDE_EXACT_MAX:
            offenders = [rid for rid, nt in texts if nt == norm_text]
            failures.append(
                f"[{check_rule}] Exact shell reuse in {field_path!r} "
                f"({count} records share identical normalized text): {offenders!r}. "
                f"Signature excerpt: {norm_text[:80]!r}."
            )

    # High-similarity pairs (skip exact duplicates — already reported above)
    substantial = [
        (rid, nt)
        for rid, nt in texts
        if nt and len(nt.split()) >= _PACKWIDE_MIN_WORDS
    ]
    for (id1, nt1), (id2, nt2) in combinations(substantial, 2):
        if nt1 == nt2:
            continue  # already captured by exact check above
        sim = _trigram_jaccard(nt1, nt2)
        if sim >= _PACKWIDE_TRIG_SIM:
            failures.append(
                f"[{check_rule}] High-similarity shell reuse in {field_path!r}: "
                f"{id1!r} vs {id2!r} (trigram_jaccard={sim:.2f}). "
                f"Signatures: {nt1[:60]!r} | {nt2[:60]!r}."
            )


# ---------------------------------------------------------------------------
# Main validator
# ---------------------------------------------------------------------------


def validate_voice_pack(
    records: list[VoiceArchetypeRecord],
    runtime_records: list[RuntimeOptionRecord] | None = None,
    *,
    include_static_quality_checks: bool = True,
) -> VoiceValidationReport:
    """
    Validate a loaded voice_pack record set against all rules from validator_design.md.

    Checks run in order:
      1. Denylist pattern scan (known-bad shell language)
      2. Pairwise duplicate checks within each archetype family
      3. Pack-wide shell reuse checks
      4. Optional-field invariance checks
      5. Generic role/status/intimacy text checks
      6. Runtime summary coherence (if runtime_records provided)

    All checks fail open: no silent demotion to warnings.
    """
    failures: list[str] = []

    if not records:
        return VoiceValidationReport(False, ["voice_pack is empty"])

    if not include_static_quality_checks:
        if runtime_records:
            source_ids = {record.record_id for record in records}
            runtime_ids = [item.record_id for item in runtime_records]
            if len(runtime_ids) != len(set(runtime_ids)):
                failures.append("Runtime voice record set contains duplicate record_ids.")
            for runtime_record in runtime_records:
                if runtime_record.record_id not in source_ids:
                    failures.append(
                        f"Runtime voice record {runtime_record.record_id!r} has no source match."
                    )
                if not runtime_record.summary.strip():
                    failures.append(
                        f"Runtime voice record {runtime_record.record_id!r} has an empty summary."
                    )
                if not runtime_record.selection_cues:
                    failures.append(
                        f"Runtime voice record {runtime_record.record_id!r} has no selection cues."
                    )
        return VoiceValidationReport(passed=not failures, failure_reasons=sorted(set(failures)))

    # -----------------------------------------------------------------------
    # 1. Denylist pattern scan
    # -----------------------------------------------------------------------
    for record in records:
        fields_to_scan: list[tuple[str, str]] = [
            (
                "downstream_uses[controlled_generation].guidance",
                _get_use_guidance(record, "controlled_generation"),
            ),
            (
                "downstream_uses[diagnostics].guidance",
                _get_use_guidance(record, "diagnostics"),
            ),
            (
                "downstream_uses[repair].guidance",
                _get_use_guidance(record, "repair"),
            ),
            ("repair_implication.downstream_use", record.repair_implication.downstream_use),
            ("repair_implication.failure_if_ignored", record.repair_implication.failure_if_ignored),
            ("repair_implication.repair_guidance", record.repair_implication.repair_guidance),
            ("provenance.notes", record.provenance.notes),
        ]
        if record.humor_profile:
            fields_to_scan.append(("humor_profile", record.humor_profile))
        if record.silence_behavior:
            fields_to_scan.append(("silence_behavior", record.silence_behavior))
        for lc in record.linked_constructs:
            fields_to_scan.append(
                (f"linked_constructs[{lc.record_id}].rationale", lc.rationale)
            )

        for field_path, text in fields_to_scan:
            if not text:
                continue
            for pattern in _COMPILED_DENYLIST:
                if pattern.search(text):
                    failures.append(
                        f"[generic_role_context_and_behavior_text_check|denylist] "
                        f"{record.record_id}.{field_path}: matches known-bad shell pattern "
                        f"({pattern.pattern[:70]!r})."
                    )
                    break  # one failure per field per record

    # -----------------------------------------------------------------------
    # 2. Pairwise duplicate checks (within archetype families)
    # -----------------------------------------------------------------------
    by_family: dict[str, list[VoiceArchetypeRecord]] = defaultdict(list)
    for record in records:
        by_family[_archetype_family(record)].append(record)

    for family, fam_records in by_family.items():
        for left, right in combinations(fam_records, 2):
            pair_id = f"{left.record_id} vs {right.record_id}"

            # pairwise_stress_shift_duplication + pairwise_runtime_summary_duplication
            nl_stress = _norm(left.stress_shift)
            nr_stress = _norm(right.stress_shift)
            if nl_stress == nr_stress:
                failures.append(
                    f"[pairwise_stress_shift_duplication|pairwise_runtime_summary_duplication] "
                    f"Family {family!r}: {pair_id} — identical normalized stress_shift."
                )
            elif _jaccard(nl_stress, nr_stress) >= _PAIRWISE_RUNTIME_SIM:
                failures.append(
                    f"[pairwise_runtime_summary_duplication] "
                    f"Family {family!r}: {pair_id} — near-identical stress_shift "
                    f"(jaccard={_jaccard(nl_stress, nr_stress):.2f})."
                )

            # pairwise_dialogue_marker_duplication
            ldm = frozenset(m.lower().strip() for m in left.dialogue_markers)
            rdm = frozenset(m.lower().strip() for m in right.dialogue_markers)
            if ldm == rdm:
                failures.append(
                    f"[pairwise_dialogue_marker_duplication] "
                    f"Family {family!r}: {pair_id} — identical dialogue_markers set."
                )

            # pairwise_interiority_marker_duplication
            lim = frozenset(m.lower().strip() for m in left.interiority_markers)
            rim = frozenset(m.lower().strip() for m in right.interiority_markers)
            if lim == rim:
                failures.append(
                    f"[pairwise_interiority_marker_duplication] "
                    f"Family {family!r}: {pair_id} — identical interiority_markers set."
                )

            # pairwise_repair_implication_duplication
            # Normalize each field against its own record, then compare
            left_repair = " ".join([
                _norm(left.repair_implication.downstream_use, left),
                _norm(left.repair_implication.failure_if_ignored, left),
                _norm(left.repair_implication.repair_guidance, left),
            ])
            right_repair = " ".join([
                _norm(right.repair_implication.downstream_use, right),
                _norm(right.repair_implication.failure_if_ignored, right),
                _norm(right.repair_implication.repair_guidance, right),
            ])
            repair_sim = _jaccard(left_repair, right_repair)
            if left_repair == right_repair or repair_sim >= _PAIRWISE_REPAIR_SIM:
                failures.append(
                    f"[pairwise_repair_implication_duplication] "
                    f"Family {family!r}: {pair_id} — materially identical repair_implication "
                    f"after normalization (jaccard={repair_sim:.2f})."
                )

            # pairwise_linked_construct_rationale_duplication
            left_links = {lc.record_id: lc.rationale for lc in left.linked_constructs}
            right_links = {lc.record_id: lc.rationale for lc in right.linked_constructs}
            for target_id in set(left_links) & set(right_links):
                lr_norm = _norm(left_links[target_id], left)
                rr_norm = _norm(right_links[target_id], right)
                rat_sim = _jaccard(lr_norm, rr_norm)
                if lr_norm == rr_norm or rat_sim >= _PAIRWISE_RATIONALE_SIM:
                    failures.append(
                        f"[pairwise_linked_construct_rationale_duplication] "
                        f"Family {family!r}: {pair_id} — near-identical linked_constructs "
                        f"rationale for target {target_id!r} (jaccard={rat_sim:.2f})."
                    )

            # archetype_same_skeleton_fingerprint
            lfp = _skeleton_fingerprint(left)
            rfp = _skeleton_fingerprint(right)
            if lfp == rfp:
                failures.append(
                    f"[archetype_same_skeleton_fingerprint] "
                    f"Family {family!r}: {pair_id} — identical behavioral skeleton fingerprint "
                    f"(role_context + status + intimacy + stress_shift + cadence + preferred_terms)."
                )

    # -----------------------------------------------------------------------
    # 3. Pack-wide shell reuse checks
    # -----------------------------------------------------------------------

    def _field_texts(
        extractor: object,
    ) -> list[tuple[str, str]]:
        """Build (record_id, per-record-normalized text) list for a field accessor."""
        result: list[tuple[str, str]] = []
        for r in records:
            raw: str = extractor(r)  # type: ignore[operator]
            result.append((r.record_id, _norm(raw, r)))
        return result

    _check_packwide_shell(
        "downstream_uses[controlled_generation].guidance",
        "pack_wide_downstream_generation_shell_reuse",
        _field_texts(lambda r: _get_use_guidance(r, "controlled_generation")),
        failures,
    )
    _check_packwide_shell(
        "downstream_uses[diagnostics].guidance",
        "pack_wide_downstream_diagnostics_shell_reuse",
        _field_texts(lambda r: _get_use_guidance(r, "diagnostics")),
        failures,
    )
    _check_packwide_shell(
        "downstream_uses[repair].guidance",
        "pack_wide_downstream_repair_shell_reuse",
        _field_texts(lambda r: _get_use_guidance(r, "repair")),
        failures,
    )
    _check_packwide_shell(
        "repair_implication.downstream_use",
        "pack_wide_repair_downstream_use_shell_reuse",
        _field_texts(lambda r: r.repair_implication.downstream_use),
        failures,
    )
    _check_packwide_shell(
        "repair_implication.failure_if_ignored",
        "pack_wide_repair_failure_shell_reuse",
        _field_texts(lambda r: r.repair_implication.failure_if_ignored),
        failures,
    )
    _check_packwide_shell(
        "repair_implication.repair_guidance",
        "pack_wide_repair_guidance_shell_reuse",
        _field_texts(lambda r: r.repair_implication.repair_guidance),
        failures,
    )
    _check_packwide_shell(
        "provenance.notes",
        "pack_wide_provenance_note_template_reuse",
        _field_texts(lambda r: r.provenance.notes),
        failures,
    )

    # linked_constructs rationale — each link is a separate entry
    rationale_texts: list[tuple[str, str]] = []
    for r in records:
        for lc in r.linked_constructs:
            rationale_texts.append(
                (f"{r.record_id}[{lc.record_id}]", _norm(lc.rationale, r))
            )
    _check_packwide_shell(
        "linked_constructs[].rationale",
        "pack_wide_linked_construct_rationale_shell_reuse",
        rationale_texts,
        failures,
    )

    # -----------------------------------------------------------------------
    # 4. Optional-field invariance checks
    # -----------------------------------------------------------------------
    # All five optional free-text string fields on VoiceArchetypeRecord are
    # checked for pack-wide shell reuse.  hedging_profile, metaphor_tendency,
    # and interruption_behavior are str | None (free text), not enums —
    # they are subject to the same scaffold-reuse rules as humor_profile and
    # silence_behavior.

    humor_texts = [
        (r.record_id, _norm(r.humor_profile, r))
        for r in records
        if r.humor_profile
    ]
    if len(humor_texts) > 1:
        _check_packwide_shell(
            "humor_profile",
            "optional_field_humor_profile_shell_reuse",
            humor_texts,
            failures,
        )

    silence_texts = [
        (r.record_id, _norm(r.silence_behavior, r))
        for r in records
        if r.silence_behavior
    ]
    if len(silence_texts) > 1:
        _check_packwide_shell(
            "silence_behavior",
            "optional_field_silence_behavior_shell_reuse",
            silence_texts,
            failures,
        )

    interruption_texts = [
        (r.record_id, _norm(r.interruption_behavior, r))
        for r in records
        if r.interruption_behavior
    ]
    if len(interruption_texts) > 1:
        _check_packwide_shell(
            "interruption_behavior",
            "optional_field_invariance_scaffold_check",
            interruption_texts,
            failures,
        )

    metaphor_texts = [
        (r.record_id, _norm(r.metaphor_tendency, r))
        for r in records
        if r.metaphor_tendency
    ]
    if len(metaphor_texts) > 1:
        _check_packwide_shell(
            "metaphor_tendency",
            "optional_field_invariance_scaffold_check",
            metaphor_texts,
            failures,
        )

    hedging_texts = [
        (r.record_id, _norm(r.hedging_profile, r))
        for r in records
        if r.hedging_profile
    ]
    if len(hedging_texts) > 1:
        _check_packwide_shell(
            "hedging_profile",
            "optional_field_invariance_scaffold_check",
            hedging_texts,
            failures,
        )

    # -----------------------------------------------------------------------
    # 5. Generic role_context and behavior text checks
    # -----------------------------------------------------------------------

    # Check for pairwise-identical role_context within the same archetype family
    for family, fam_records in by_family.items():
        for left, right in combinations(fam_records, 2):
            if _norm(left.role_context) == _norm(right.role_context):
                failures.append(
                    f"[generic_role_context_and_behavior_text_check] "
                    f"Family {family!r}: {left.record_id} vs {right.record_id} — "
                    f"identical role_context text (role-skin duplicate)."
                )

    # Check pack-wide role_context uniqueness (different families must also be distinct)
    role_ctx_counter: Counter[str] = Counter()
    for r in records:
        role_ctx_counter[_norm(r.role_context)] += 1
    for norm_role, count in role_ctx_counter.items():
        if count > 1:
            offenders = [r.record_id for r in records if _norm(r.role_context) == norm_role]
            failures.append(
                f"[generic_role_context_and_behavior_text_check] "
                f"role_context text shared by {count} records pack-wide: {offenders!r}."
            )

    # Check for sparse/generic role_context (too few unique content tokens)
    _STOP = {
        "a", "an", "the", "and", "or", "for", "of", "with", "in", "on", "at",
        "to", "as", "is", "are", "was", "be", "by", "where", "that", "which",
        "during", "under", "over", "into", "from",
    }
    for r in records:
        content_tokens = {t for t in _tokens(r.role_context) if t not in _STOP}
        if len(content_tokens) < _GENERIC_CONTENT_MIN:
            failures.append(
                f"[generic_role_context_and_behavior_text_check] "
                f"{r.record_id}: role_context has too few unique content tokens "
                f"({len(content_tokens)} < {_GENERIC_CONTENT_MIN}): "
                f"{r.role_context!r}."
            )

    # -----------------------------------------------------------------------
    # 6. Runtime summary coherence (optional, only when runtime_records supplied)
    # -----------------------------------------------------------------------
    if runtime_records:
        for left, right in combinations(runtime_records, 2):
            if left.record_id == right.record_id:
                continue
            sim = _jaccard(left.summary, right.summary)
            shared_cues = len(set(left.selection_cues) & set(right.selection_cues))
            if sim >= 0.80 and shared_cues >= 2:
                failures.append(
                    f"[pairwise_runtime_summary_duplication] "
                    f"Runtime summaries too similar: {left.record_id!r} vs {right.record_id!r} "
                    f"(jaccard={sim:.2f}, shared_cues={shared_cues})."
                )

    return VoiceValidationReport(passed=not failures, failure_reasons=sorted(set(failures)))
