"""Phrase-pattern-pack specific validation.

Enforces thickness, uniqueness, and operational richness for phrase_pattern_pack records
beyond what Pydantic schema validation alone can enforce.

These checks reject boilerplate template-stamp records and ensure the pack functions
as a real pattern library rather than a metadata catalogue.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .models import PhrasePatternRecord


# ---------------------------------------------------------------------------
# Boilerplate detection helpers
# ---------------------------------------------------------------------------

_KNOWN_BOILERPLATE_PHRASES = frozenset(
    {
        "swap who controls the opening turn without changing the underlying pressure logic",
        "shift the scene from spoken line to interrupted action at the pressure peak",
        "use silence or gesture as one response beat while preserving the abstract move-shape",
        "the pattern collapses into generic argument filler with no pressure delta",
        "all turns say the same thing at the same intensity",
        "store only abstract move-shapes and scene logic, never memorable wording.",
        "use for structure and pressure sequencing, not quote imitation.",
        "the responding speaker either narrows, stalls, or reframes under pressure.",
        "the exchange leaves a usable shift in trust, leverage, or obligation.",
        "useful for prompt shaping, dialogue planning, and scene-pressure repair.",
        "if ignored, dialogue defaults to generic back-and-forth with no structural escalation.",
        "rebuild the exchange around setup, pressure, response, and follow-through rather than rewriting lines in isolation.",
    }
)


def _boilerplate_score(text: str) -> bool:
    """Return True if text matches a known boilerplate phrase."""
    return text.strip().lower().rstrip(".") in {
        p.rstrip(".") for p in _KNOWN_BOILERPLATE_PHRASES
    }


def _field_fingerprint(items: list[str]) -> str:
    """Canonical fingerprint for a list of strings (order-insensitive)."""
    return hashlib.sha1(
        json.dumps(sorted(s.strip().lower() for s in items), ensure_ascii=False).encode()
    ).hexdigest()


def _turn_structure_fingerprint(ts: dict[str, str]) -> str:
    return hashlib.sha1(
        json.dumps(
            {k: v.strip().lower() for k, v in ts.items()}, sort_keys=True, ensure_ascii=False
        ).encode()
    ).hexdigest()


def _record_near_duplicate_hash(record: PhrasePatternRecord) -> str:
    """Hash of the key content fields used for near-duplicate detection."""
    ts = record.turn_structure
    payload = {
        "abstract_shape": record.abstract_shape.strip().lower(),
        "pressure_vector": record.pressure_vector.strip().lower(),
        "resolution": record.resolution_or_nonresolution_shape.strip().lower(),
        "setup_move": ts.setup_move.strip().lower(),
        "pressure_move": ts.pressure_move.strip().lower(),
    }
    return hashlib.sha1(
        json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


# ---------------------------------------------------------------------------
# Per-record thickness checks
# ---------------------------------------------------------------------------

def _check_single_record_thickness(record: PhrasePatternRecord) -> list[str]:
    """Return failure messages for a single record that fails thickness requirements."""
    failures: list[str] = []
    rid = record.record_id

    # abstract_shape must be a genuine arc, not a short label
    if len(record.abstract_shape.split("->")) < 3:
        failures.append(
            f"{rid}: abstract_shape must describe an arc with at least 3 named stages "
            f"(got: {record.abstract_shape!r})."
        )

    # pressure_vector must be a non-trivial phrase (> 6 words)
    if len(record.pressure_vector.split()) < 6:
        failures.append(
            f"{rid}: pressure_vector is too brief to be operationally useful "
            f"(got: {record.pressure_vector!r})."
        )

    # turn_structure: all 4 moves must be non-boilerplate and sufficiently specific
    ts = record.turn_structure
    for field_name, value in [
        ("setup_move", ts.setup_move),
        ("pressure_move", ts.pressure_move),
        ("response_move", ts.response_move),
        ("follow_through_move", ts.follow_through_move),
    ]:
        if _boilerplate_score(value):
            failures.append(
                f"{rid}: turn_structure.{field_name} is a known boilerplate phrase; "
                f"it must be specific to this pattern×variant cell."
            )
        if len(value.split()) < 8:
            failures.append(
                f"{rid}: turn_structure.{field_name} is too short to be operationally useful "
                f"(got: {value!r})."
            )

    # allowed_variations: no item may be a known boilerplate phrase
    for i, variation in enumerate(record.allowed_variations):
        if _boilerplate_score(variation):
            failures.append(
                f"{rid}: allowed_variations[{i}] is a known boilerplate phrase: {variation!r}."
            )

    # negative_indicators: no item may be a known boilerplate phrase
    for i, indicator in enumerate(record.negative_indicators):
        if _boilerplate_score(indicator):
            failures.append(
                f"{rid}: negative_indicators[{i}] is a known boilerplate phrase: {indicator!r}."
            )

    # originality_rules: no item may be a known boilerplate phrase
    for i, rule in enumerate(record.originality_rules):
        if _boilerplate_score(rule):
            failures.append(
                f"{rid}: originality_rules[{i}] is a known boilerplate phrase: {rule!r}."
            )

    # repair_implication fields must be specific
    ri = record.repair_implication
    for field_name, value in [
        ("failure_if_ignored", ri.failure_if_ignored),
        ("repair_guidance", ri.repair_guidance),
    ]:
        if _boilerplate_score(value):
            failures.append(
                f"{rid}: repair_implication.{field_name} is a known boilerplate phrase; "
                f"must be specific to this record."
            )

    return failures


# ---------------------------------------------------------------------------
# Cross-record checks
# ---------------------------------------------------------------------------

def _check_allowed_variations_uniqueness(
    records: list[PhrasePatternRecord],
) -> list[str]:
    """Within each pattern_family, allowed_variations must not be identical."""
    failures: list[str] = []
    by_family: dict[str, list[PhrasePatternRecord]] = defaultdict(list)
    for r in records:
        by_family[r.pattern_family].append(r)

    for family, family_records in by_family.items():
        fingerprints: dict[str, list[str]] = defaultdict(list)
        for r in family_records:
            fp = _field_fingerprint(r.allowed_variations)
            fingerprints[fp].append(r.record_id)
        for fp, record_ids in fingerprints.items():
            if len(record_ids) > 1:
                failures.append(
                    f"pattern_family={family}: records {record_ids} share identical "
                    f"allowed_variations content. Each record must have distinct variations."
                )
    return failures


def _check_negative_indicators_uniqueness(
    records: list[PhrasePatternRecord],
) -> list[str]:
    """Within each pattern_family, negative_indicators must not be identical."""
    failures: list[str] = []
    by_family: dict[str, list[PhrasePatternRecord]] = defaultdict(list)
    for r in records:
        by_family[r.pattern_family].append(r)

    for family, family_records in by_family.items():
        fingerprints: dict[str, list[str]] = defaultdict(list)
        for r in family_records:
            fp = _field_fingerprint(r.negative_indicators)
            fingerprints[fp].append(r.record_id)
        for fp, record_ids in fingerprints.items():
            if len(record_ids) > 1:
                failures.append(
                    f"pattern_family={family}: records {record_ids} share identical "
                    f"negative_indicators. Each record must have variant-specific failure signals."
                )
    return failures


def _check_turn_structure_uniqueness(
    records: list[PhrasePatternRecord],
) -> list[str]:
    """Within each pattern_family, turn_structure content must vary across records."""
    failures: list[str] = []
    by_family: dict[str, list[PhrasePatternRecord]] = defaultdict(list)
    for r in records:
        by_family[r.pattern_family].append(r)

    for family, family_records in by_family.items():
        ts_field_values: dict[str, dict[str, int]] = {
            "setup_move": Counter(),
            "pressure_move": Counter(),
            "follow_through_move": Counter(),
        }
        for r in family_records:
            ts = r.turn_structure
            ts_field_values["setup_move"][ts.setup_move.strip().lower()] += 1
            ts_field_values["pressure_move"][ts.pressure_move.strip().lower()] += 1
            ts_field_values["follow_through_move"][ts.follow_through_move.strip().lower()] += 1

        for field_name, counts in ts_field_values.items():
            for value, count in counts.items():
                if count > 2:
                    failures.append(
                        f"pattern_family={family}: turn_structure.{field_name} value appears "
                        f"{count} times (max 2 allowed). Records must have variant-specific "
                        f"turn structure."
                    )
    return failures


def _check_linked_constructs_diversity(
    records: list[PhrasePatternRecord],
) -> list[str]:
    """Within each pattern_family, linked_constructs must not all point to the same targets."""
    failures: list[str] = []
    by_family: dict[str, list[PhrasePatternRecord]] = defaultdict(list)
    for r in records:
        by_family[r.pattern_family].append(r)

    for family, family_records in by_family.items():
        if not family_records:
            continue
        all_link_sets: list[frozenset[str]] = [
            frozenset(lc.record_id for lc in r.linked_constructs)
            for r in family_records
        ]
        unique_link_sets = set(all_link_sets)
        # If more than half the records in a family share the exact same link pair, fail
        if len(unique_link_sets) < max(2, len(family_records) // 2):
            failures.append(
                f"pattern_family={family}: linked_constructs lack diversity; "
                f"only {len(unique_link_sets)} distinct link combinations across "
                f"{len(family_records)} records. Records must link to contextually "
                f"appropriate targets, not a single shared pair."
            )
    return failures


def _check_pressure_vector_uniqueness(
    records: list[PhrasePatternRecord],
) -> list[str]:
    """Every record must have a unique pressure_vector."""
    failures: list[str] = []
    seen: dict[str, str] = {}
    for r in records:
        key = r.pressure_vector.strip().lower()
        if key in seen:
            failures.append(
                f"{r.record_id} has the same pressure_vector as {seen[key]}: {r.pressure_vector!r}."
            )
        else:
            seen[key] = r.record_id
    return failures


def _check_near_duplicates(
    records: list[PhrasePatternRecord],
) -> list[str]:
    """Detect near-duplicate records based on key content fingerprint."""
    failures: list[str] = []
    seen: dict[str, str] = {}
    for r in records:
        fp = _record_near_duplicate_hash(r)
        if fp in seen:
            failures.append(
                f"{r.record_id} is a near-duplicate of {seen[fp]} "
                f"(identical abstract_shape, pressure_vector, resolution, and turn setup/pressure)."
            )
        else:
            seen[fp] = r.record_id
    return failures


def _check_coverage_breadth(
    records: list[PhrasePatternRecord],
    required_families: int = 10,
    max_dominance_fraction: float = 0.20,
) -> list[str]:
    """Verify coverage across pattern families with no excessive concentration."""
    failures: list[str] = []
    counts = Counter(r.pattern_family for r in records)
    if len(counts) < required_families:
        failures.append(
            f"phrase_pattern_pack covers only {len(counts)} pattern families; "
            f"requires at least {required_families}."
        )
    total = len(records) or 1
    limit = int(total * max_dominance_fraction)
    for family, count in counts.items():
        if count > limit:
            failures.append(
                f"pattern_family={family} has {count} records, exceeding the "
                f"{max_dominance_fraction:.0%} dominance ceiling ({limit} records)."
            )
    return failures


def _check_abstraction_safety(
    records: list[PhrasePatternRecord],
) -> list[str]:
    """Check that records do not contain verbatim quote-like content."""
    failures: list[str] = []
    forbidden_signals = (
        '"',   # direct quote marks in content fields suggest verbatim material
    )
    content_fields = [
        "abstract_shape",
        "pressure_vector",
        "resolution_or_nonresolution_shape",
    ]
    for r in records:
        for field_name in content_fields:
            value: str = getattr(r, field_name, "")
            for signal in forbidden_signals:
                if signal in value:
                    failures.append(
                        f"{r.record_id}: {field_name} contains quote character suggesting "
                        f"verbatim material. This pack must remain abstraction-only."
                    )
                    break
        # Check forbidden_forms entries don't contain verbatim attribution language
        for ff in r.forbidden_forms:
            if '"' in ff and any(
                word in ff.lower() for word in ["says", "replied", "asked", "wrote"]
            ):
                failures.append(
                    f"{r.record_id}: forbidden_forms entry appears to contain verbatim "
                    f"dialogue: {ff!r}."
                )
    return failures


# ---------------------------------------------------------------------------
# Pack-level validation entry point
# ---------------------------------------------------------------------------

def validate_phrase_pattern_pack(
    records: list[Any],
    *,
    required_minimum: int = 80,
    strict: bool = True,
) -> dict[str, Any]:
    """Run all phrase-pattern-pack specific validation checks.

    Args:
        records: List of PhrasePatternRecord instances.
        required_minimum: Minimum number of records required.
        strict: If True, all failures are treated as fatal. If False, returns
                a report even when failures are present.

    Returns:
        dict with keys:
          - passed: bool
          - record_count: int
          - failure_count: int
          - failures: list[str]
          - coverage: dict[str, int]
    """
    typed_records: list[PhrasePatternRecord] = []
    per_record_failures: list[str] = []

    for item in records:
        if isinstance(item, PhrasePatternRecord):
            typed_records.append(item)
        else:
            per_record_failures.append(
                f"Record {getattr(item, 'record_id', '?')} is not a PhrasePatternRecord."
            )

    failures: list[str] = [*per_record_failures]

    # Record count
    if len(typed_records) < required_minimum:
        failures.append(
            f"Record count {len(typed_records)} is below required minimum {required_minimum}."
        )

    # Per-record thickness
    for record in typed_records:
        failures.extend(_check_single_record_thickness(record))

    # Cross-record checks
    failures.extend(_check_allowed_variations_uniqueness(typed_records))
    failures.extend(_check_negative_indicators_uniqueness(typed_records))
    failures.extend(_check_turn_structure_uniqueness(typed_records))
    failures.extend(_check_linked_constructs_diversity(typed_records))
    failures.extend(_check_pressure_vector_uniqueness(typed_records))
    failures.extend(_check_near_duplicates(typed_records))
    failures.extend(_check_coverage_breadth(typed_records))
    failures.extend(_check_abstraction_safety(typed_records))

    coverage = dict(Counter(r.pattern_family for r in typed_records))
    passed = not failures

    return {
        "passed": passed,
        "record_count": len(typed_records),
        "failure_count": len(failures),
        "failures": failures,
        "coverage": coverage,
    }


def load_and_validate_phrase_pattern_pack(
    repo_root: Path,
    *,
    strict: bool = True,
) -> dict[str, Any]:
    """Load all phrase_pattern_pack source records from disk and validate them.

    Args:
        repo_root: Repository root path.
        strict: Passed through to validate_phrase_pattern_pack.

    Returns:
        Validation report dict.
    """
    from pydantic import ValidationError

    pack_root = repo_root / "libraries" / "editorial_packs" / "phrase_pattern_pack"
    records: list[Any] = []
    load_failures: list[str] = []

    for path in sorted(
        p
        for p in pack_root.glob("**/*.json")
        if "promoted_runtime" not in p.parts
    ):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            record = PhrasePatternRecord.model_validate(payload)
            records.append(record)
        except (json.JSONDecodeError, ValidationError, OSError) as exc:
            load_failures.append(f"{path.name}: {exc}")

    report = validate_phrase_pattern_pack(records, strict=strict)
    if load_failures:
        report["failures"] = [*load_failures, *report["failures"]]
        report["failure_count"] = len(report["failures"])
        report["passed"] = False

    return report
