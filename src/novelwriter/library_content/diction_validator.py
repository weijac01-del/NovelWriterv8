from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from .models import DictionDomainRecord, RuntimeOptionRecord

_WORD_RE = re.compile(r"[a-z0-9']+")

# ---------------------------------------------------------------------------
# Named threshold constants — tuning these here keeps all magic numbers in one
# place and makes the intent of each check immediately clear.
# ---------------------------------------------------------------------------

# Rule 1 – boilerplate downstream guidance
_DOWNSTREAM_GUIDANCE_MIN_WORDS = 6       # minimum word count for a guidance fragment to be counted
_DOWNSTREAM_GUIDANCE_MAX_REUSE = 2       # repetition count at which a guidance template is flagged

# Rule 2 – repair scaffold reuse
_REPAIR_SCAFFOLD_MAX_REUSE = 2

# Rule 3 – linked-construct overuse
_LINKED_RATIONALE_MAX_REUSE = 3
_LINKED_TARGET_SUSPICIOUS_MAX = 5        # per-target appearance count that flags suspicious overuse

# Rule 5 – usage-pattern quality
_USAGE_PATTERN_MIN_CHARS = 24            # minimum character length of any usage-pattern item
_USAGE_PATTERN_INTERCHANGE_SIM = 0.74   # Jaccard threshold above which patterns are interchangeable

# Rule 6 – confusable/translate/avoid control depth
_CONTROL_DEPTH_MIN_TOKENS = 8           # distinct content tokens expected across the three lists

# Rule 7 – domain-swapped template / pack-level similarity
_DOMAIN_SWAPPED_SIM_THRESHOLD = 0.56    # per-pair Jaccard above which domain-swap risk is flagged
_PACK_AVG_SIM_THRESHOLD = 0.38          # pack-level mean Jaccard cap before blob-risk failure

# Rule 8 – overlap boundary
_OVERLAP_BOUNDARY_SIM_THRESHOLD = 0.40  # per-pair Jaccard cap for semantically adjacent groups

# Rule 11 – collocation shallow reuse
_COLLOCATION_MIN_WORDS = 2              # minimum word count for a valid collocation entry
_COLLOCATION_MAX_REUSE = 3              # pack-wide repetition count that flags generic collocations

# Rule 12 – runtime summary / selection-cue coherence
_RUNTIME_SUMMARY_SIM_THRESHOLD = 0.62  # Jaccard threshold for runtime summary similarity
_RUNTIME_SHARED_CUES_MAX = 2           # shared selection-cue count above which records are flagged

# Rule 13 – scaffold-stem repetition
_SCAFFOLD_STEM_REPEAT_MAX = 5          # max times a 4-token stem may appear pack-wide

_GENERIC_STOPS = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "into",
    "from",
    "under",
    "over",
    "while",
    "without",
    "about",
    "across",
    "through",
    "around",
    "during",
    "scene",
    "reader",
    "domain",
    "diction",
    "language",
    "terms",
    "term",
}
_GENERIC_AUTHENTICITY = (
    "be accurate",
    "sound authentic",
    "be authentic",
    "feel real",
    "be realistic",
)
_ACTION_VERBS = {
    "anchor",
    "translate",
    "name",
    "show",
    "tie",
    "limit",
    "reserve",
    "avoid",
    "escalate",
    "defer",
    "quantify",
    "sequence",
    "confirm",
    "state",
    "mark",
    "route",
    "include",
    "keep",
    "ensure",
    "use",
}


@dataclass(frozen=True)
class DictionValidationReport:
    passed: bool
    failure_reasons: list[str]


# ---------------------------------------------------------------------------
# Staging-package validation constants
# ---------------------------------------------------------------------------

# The governed diction ID set and its exact live-path mirror.
# Each entry is (record_id, subdirectory) matching libraries/editorial_packs/diction_pack/<subdir>/<id>.json
_GOVERNED_DICTION_IDS: list[tuple[str, str]] = [
    ("DP-ACADEMIC-THEORETICAL-V1", "academic"),
    ("DP-ARISTOCRATIC-COURTLY-V1", "aristocratic"),
    ("DP-BUREAUCRATIC-CASEWORK-V1", "bureaucratic"),
    ("DP-CRIMINAL-STREET-DEAL-V1", "criminal"),
    ("DP-LEGAL-TRIAL-PREP-V1", "legal"),
    ("DP-MEDICAL-TRIAGE-V1", "medical"),
    ("DP-MILITARY-COMMAND-BRIEF-V1", "military"),
    ("DP-OCCULT-RITUAL-INSTRUCTION-V1", "occult"),
    ("DP-RELIGIOUS-DEVOTIONAL-V1", "religious"),
    ("DP-RURAL-MANUAL-LABOR-V1", "rural"),
    ("DP-SPECULATIVE-TECHNICAL-V1", "speculative"),
    ("DP-STREET-INFORMAL-POWER-V1", "street"),
]

_REQUIRED_STAGING_ARTIFACTS: list[str] = [
    "README.md",
    "implementation_manifest.json",
    "live_pack_audit.json",
    "collision_map.md",
    "validator_design.md",
    "integration_notes.md",
    "test_regression_cases.json",
]

# Path under the staging root where the prepared source tree lives, mirroring the live pack layout.
_PREPARED_SOURCE_SUBPATH = Path("prepared_source_tree/libraries/editorial_packs/diction_pack")


@dataclass(frozen=True)
class DictionStagingPackageReport:
    passed: bool
    failure_reasons: list[str]


def validate_diction_staging_package(staging_root: Path) -> DictionStagingPackageReport:
    """Validate the diction staging package for artifact presence, governed-ID coverage,
    and live-path-structure mirroring.

    Implements validator_design.md checks:
    - required_staging_artifact_presence (check #2)
    - governed_id_and_path_coverage (check #3)

    Fails open: every detected problem is recorded; the report passes only when no
    failures are found.

    Args:
        staging_root: Absolute or repo-relative path to the diction_pack staging folder
            (e.g. ``workstreams/.../diction_pack``).

    Returns:
        DictionStagingPackageReport with ``passed=True`` only when all artifact-level
        checks succeed.
    """
    failures: list[str] = []

    # --- Check 2: required staging artifact presence ---
    for artifact in _REQUIRED_STAGING_ARTIFACTS:
        artifact_path = staging_root / artifact
        if not artifact_path.exists():
            failures.append(
                f"[missing-artifact] Required staging artifact not found: {artifact!r} "
                f"(expected at {artifact_path})."
            )

    # --- Check 2b: prepared_source_tree must exist as a directory ---
    prepared_root = staging_root / _PREPARED_SOURCE_SUBPATH
    if not prepared_root.is_dir():
        failures.append(
            f"[missing-artifact] Prepared source tree directory not found: {prepared_root}."
        )
        return DictionStagingPackageReport(passed=False, failure_reasons=failures)

    # --- Check 3: governed ID/path coverage ---
    # Build a map from record_id -> list of paths where that id was found.
    found_id_paths: dict[str, list[Path]] = {}
    for json_path in sorted(prepared_root.rglob("*.json")):
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
            record_id = data.get("record_id")
        except Exception as exc:
            failures.append(
                f"[schema/model failure] Could not parse staged file {json_path}: {exc}."
            )
            continue

        if not record_id:
            failures.append(
                f"[schema/model failure] Staged file {json_path} has no 'record_id' field."
            )
            continue

        found_id_paths.setdefault(record_id, []).append(json_path)

    governed_ids = {record_id for record_id, _ in _GOVERNED_DICTION_IDS}

    # Fail on any governed ID that is absent from the prepared source tree.
    for record_id, subdir in _GOVERNED_DICTION_IDS:
        if record_id not in found_id_paths:
            failures.append(
                f"[missing-artifact] Governed ID {record_id!r} not found in prepared source tree."
            )

    # Fail on any governed ID that appears more than once.
    for record_id, paths in found_id_paths.items():
        if record_id in governed_ids and len(paths) > 1:
            path_list = ", ".join(str(p) for p in paths)
            failures.append(
                f"[duplicate-id] Governed ID {record_id!r} appears {len(paths)} times "
                f"(must appear exactly once): {path_list}."
            )

    # Fail on any JSON file whose record_id is not in the governed set.
    for record_id, paths in found_id_paths.items():
        if record_id not in governed_ids:
            path_list = ", ".join(str(p) for p in paths)
            failures.append(
                f"[ungoverned-id] Staged file(s) contain ungoverned record_id {record_id!r}: "
                f"{path_list}."
            )

    # Check 3b: path structure must mirror the live pack exactly.
    # Expected: prepared_root/<subdir>/<record_id>.json
    for record_id, expected_subdir in _GOVERNED_DICTION_IDS:
        expected_path = prepared_root / expected_subdir / f"{record_id}.json"
        if not expected_path.exists():
            failures.append(
                f"[path-mirror-violation] Governed ID {record_id!r} is missing its expected "
                f"live-mirror path {expected_path.relative_to(staging_root)}."
            )

    return DictionStagingPackageReport(passed=not failures, failure_reasons=failures)


def _tokens(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())


def _norm_text(text: str, record: DictionDomainRecord | None = None) -> str:
    tokens = _tokens(text)
    if record is not None:
        banned = {*_tokens(record.domain), *_tokens(record.subdomain.replace("_", " "))}
        tokens = [t for t in tokens if t not in banned]
    tokens = [t for t in tokens if t not in _GENERIC_STOPS]
    return " ".join(tokens)


def _jaccard(left: str, right: str) -> float:
    lset = set(_tokens(left))
    rset = set(_tokens(right))
    if not lset or not rset:
        return 0.0
    return len(lset & rset) / len(lset | rset)


def _mean_best_similarity(left: list[str], right: list[str]) -> float:
    if not left or not right:
        return 0.0
    scores: list[float] = []
    for item in left:
        scores.append(max(_jaccard(item, candidate) for candidate in right))
    for item in right:
        scores.append(max(_jaccard(item, candidate) for candidate in left))
    return sum(scores) / len(scores)


def _record_semantic_signature(record: DictionDomainRecord) -> set[str]:
    text = " ".join(
        [
            *record.core_terms,
            *record.support_terms,
            *record.confusable_terms,
            *record.terms_to_translate_for_reader,
            *record.terms_to_avoid_or_limit,
            *record.insider_usage_pattern,
            *record.narrator_usage_pattern,
            *record.dialogue_usage_pattern,
        ]
    )
    return {t for t in _tokens(_norm_text(text, record)) if len(t) > 3}


def validate_diction_pack(
    records: list[DictionDomainRecord],
    runtime_records: list[RuntimeOptionRecord] | None = None,
) -> DictionValidationReport:
    failures: list[str] = []
    if not records:
        return DictionValidationReport(False, ["diction_pack is empty"])

    # Rule 1: boilerplate downstream guidance
    guidance_counter: Counter[str] = Counter()
    for record in records:
        for use in record.downstream_uses:
            guidance_counter[_norm_text(use.guidance, record)] += 1
    for guidance, count in guidance_counter.items():
        if len(guidance.split()) >= _DOWNSTREAM_GUIDANCE_MIN_WORDS and count >= _DOWNSTREAM_GUIDANCE_MAX_REUSE:
            failures.append(f"Downstream-use guidance scaffold repeated {count} times: {guidance!r}.")

    # Rule 2: boilerplate repair scaffold
    repair_signatures = [
        (
            record.record_id,
            _norm_text(record.repair_implication.downstream_use, record),
            _norm_text(record.repair_implication.failure_if_ignored, record),
            _norm_text(record.repair_implication.repair_guidance, record),
        )
        for record in records
    ]
    sig_counter = Counter(sig[1:] for sig in repair_signatures)
    for sig, count in sig_counter.items():
        if count >= _REPAIR_SCAFFOLD_MAX_REUSE:
            failures.append(f"Repair scaffold reused across records ({count}): {sig!r}.")

    # Rule 3: linked construct overuse
    link_counter: Counter[tuple[str, str]] = Counter()
    target_counter: Counter[str] = Counter()
    for record in records:
        for link in record.linked_constructs:
            target_counter[link.record_id] += 1
            link_counter[(link.record_id, _norm_text(link.rationale, record))] += 1
    for (target, rationale), count in link_counter.items():
        if count >= _LINKED_RATIONALE_MAX_REUSE:
            failures.append(
                f"Linked-construct rationale scaffold reused for {target} across {count} records."
            )
    for suspicious in ("VP-CMD-FIELD-LEADER-V1", "PREC-DICT-HIGH-PUBLIC-V1"):
        if target_counter[suspicious] >= _LINKED_TARGET_SUSPICIOUS_MAX:
            failures.append(f"Suspicious linked-construct overuse: {suspicious} appears {target_counter[suspicious]} times.")

    # Rule 4: provenance template check
    template_re = re.compile(r"authored for diction domain\s+\w+\s*/\s*[\w_]+", re.IGNORECASE)
    for record in records:
        notes = record.provenance.notes.strip()
        if template_re.search(notes):
            failures.append(f"{record.record_id} has templated provenance notes.")
        if record.provenance.method == "matrix_driven_substantive_authoring" and len(notes.split()) < 8:
            failures.append(f"{record.record_id} over-relies on matrix_driven_substantive_authoring without substantive note.")

    # Rule 5/6/9/10/11: record-level quality checks
    collocation_counter: Counter[str] = Counter()
    for record in records:
        usage_min_chars = min(
            len(item)
            for item in [
                *record.insider_usage_pattern,
                *record.narrator_usage_pattern,
                *record.dialogue_usage_pattern,
            ]
        )
        if usage_min_chars < _USAGE_PATTERN_MIN_CHARS:
            failures.append(f"{record.record_id} has weak usage-pattern content (too short).")

        usage_gap = max(
            _mean_best_similarity(record.insider_usage_pattern, record.narrator_usage_pattern),
            _mean_best_similarity(record.insider_usage_pattern, record.dialogue_usage_pattern),
            _mean_best_similarity(record.narrator_usage_pattern, record.dialogue_usage_pattern),
        )
        if usage_gap >= _USAGE_PATTERN_INTERCHANGE_SIM:
            failures.append(f"{record.record_id} usage patterns are overly interchangeable.")

        control_terms = {
            *_tokens(" ".join(record.confusable_terms)),
            *_tokens(" ".join(record.terms_to_translate_for_reader)),
            *_tokens(" ".join(record.terms_to_avoid_or_limit)),
        }
        if len({t for t in control_terms if len(t) > 3}) < _CONTROL_DEPTH_MIN_TOKENS:
            failures.append(f"{record.record_id} lacks confusable/translate/avoid control depth.")

        for rule in record.authenticity_rules:
            rule_lower = rule.lower()
            if any(bad in rule_lower for bad in _GENERIC_AUTHENTICITY):
                failures.append(f"{record.record_id} has weak generic authenticity rule: {rule!r}.")
            if not any(v in rule_lower for v in _ACTION_VERBS):
                failures.append(f"{record.record_id} authenticity rule is non-operational: {rule!r}.")

        for collocation in record.collocations:
            collocation_counter[_norm_text(collocation, record)] += 1
            if len(collocation.split()) < _COLLOCATION_MIN_WORDS:
                failures.append(f"{record.record_id} has shallow collocation: {collocation!r}.")

    for collocation, count in collocation_counter.items():
        if len(collocation.split()) >= _COLLOCATION_MIN_WORDS and count >= _COLLOCATION_MAX_REUSE:
            failures.append(f"Generic collocation reused across pack: {collocation!r} ({count}x).")

    # Rule 7 + 14: domain-swapped template and accept-count-only similarity
    signatures = [(record.record_id, _record_semantic_signature(record)) for record in records]
    similarities: list[float] = []
    for (left_id, left_sig), (right_id, right_sig) in combinations(signatures, 2):
        if not left_sig or not right_sig:
            continue
        sim = len(left_sig & right_sig) / len(left_sig | right_sig)
        similarities.append(sim)
        if sim >= _DOMAIN_SWAPPED_SIM_THRESHOLD:
            failures.append(f"Domain-swapped template risk: {left_id} vs {right_id} similarity={sim:.2f}.")
    if similarities and (sum(similarities) / len(similarities)) >= _PACK_AVG_SIM_THRESHOLD:
        failures.append("Pack-level diction similarity remains too high (cross-domain semantic blob risk).")

    # Rule 8: overlap boundary checks
    groups = [
        ("legal/bureaucratic/academic", ["DP-LEGAL-TRIAL-PREP-V1", "DP-BUREAUCRATIC-CASEWORK-V1", "DP-ACADEMIC-THEORETICAL-V1"]),
        ("medical/military/speculative", ["DP-MEDICAL-TRIAGE-V1", "DP-MILITARY-COMMAND-BRIEF-V1", "DP-SPECULATIVE-TECHNICAL-V1"]),
        ("occult/religious", ["DP-OCCULT-RITUAL-INSTRUCTION-V1", "DP-RELIGIOUS-DEVOTIONAL-V1"]),
        ("criminal/street", ["DP-CRIMINAL-STREET-DEAL-V1", "DP-STREET-INFORMAL-POWER-V1"]),
        ("aristocratic/formality", ["DP-ARISTOCRATIC-COURTLY-V1", "DP-LEGAL-TRIAL-PREP-V1", "DP-BUREAUCRATIC-CASEWORK-V1"]),
        ("rural/plainspoken", ["DP-RURAL-MANUAL-LABOR-V1", "DP-CRIMINAL-STREET-DEAL-V1", "DP-STREET-INFORMAL-POWER-V1"]),
    ]
    sig_by_id = {record_id: sig for record_id, sig in signatures}
    for label, ids in groups:
        for id_ in ids:
            if id_ not in sig_by_id:
                # We only fail if the record was EXPECTED but is missing from the provided set.
                # If we are validating a subset, this might be okay, but for the pack it is a failure.
                if len(records) >= 12:
                    failures.append(
                        f"Overlap boundary group {label!r}: expected record {id_!r} not found in pack."
                    )
        for left_id, right_id in combinations(ids, 2):
            left_sig = sig_by_id.get(left_id, set())
            right_sig = sig_by_id.get(right_id, set())
            if not left_sig or not right_sig:
                continue
            sim = len(left_sig & right_sig) / len(left_sig | right_sig)
            if sim >= _OVERLAP_BOUNDARY_SIM_THRESHOLD:
                failures.append(f"Overlap boundary failure in {label}: {left_id} vs {right_id} ({sim:.2f}).")

    # Rule 12 runtime summary coherence
    if runtime_records:
        for left, right in combinations(runtime_records, 2):
            if left.record_id == right.record_id:
                continue
            summary_sim = _jaccard(left.summary, right.summary)
            cues_sim = len(set(left.selection_cues) & set(right.selection_cues))
            if summary_sim >= _RUNTIME_SUMMARY_SIM_THRESHOLD and cues_sim >= _RUNTIME_SHARED_CUES_MAX:
                failures.append(
                    f"Runtime summary/selection cues are too generic between {left.record_id} and {right.record_id}."
                )

    # Rule 13 scaffold stem repetition
    stems = Counter()
    for record in records:
        for text in [
            record.repair_implication.downstream_use,
            record.repair_implication.failure_if_ignored,
            record.repair_implication.repair_guidance,
            *record.authenticity_rules,
            *record.narrator_usage_pattern,
            *record.dialogue_usage_pattern,
            *(use.guidance for use in record.downstream_uses),
        ]:
            stem = " ".join(_norm_text(text, record).split()[:4])
            if stem:
                stems[stem] += 1
    for stem, count in stems.items():
        if count >= _SCAFFOLD_STEM_REPEAT_MAX:
            failures.append(f"Pack-wide scaffold stem repeated {count} times: {stem!r}.")

    # Rule 18: candidate excerpt residue
    residue_checks = [
        (None, ["bakery", "romcom", "banter", "flirt"], "bakery-romcom banter residue"),
        (["DP-CRIMINAL-STREET-DEAL-V1", "DP-STREET-INFORMAL-POWER-V1"], ["podcast", "thriller", "self-surveillance"], "podcast-thriller residue"),
        (["DP-OCCULT-RITUAL-INSTRUCTION-V1", "DP-RELIGIOUS-DEVOTIONAL-V1"], ["gothic", "obsession", "poe"], "gothic obsession residue"),
        (["DP-SPECULATIVE-TECHNICAL-V1", "DP-ACADEMIC-THEORETICAL-V1"], ["proust", "sentence worship"], "high-modernist residue"),
    ]
    for record in records:
        text_blob = " ".join([
            record.definition,
            " ".join(record.core_terms),
            " ".join(record.support_terms),
            " ".join(record.insider_usage_pattern),
            " ".join(record.narrator_usage_pattern),
            " ".join(record.dialogue_usage_pattern),
        ]).lower()
        for target_ids, forbidden_terms, label in residue_checks:
            if target_ids is None or record.record_id in target_ids:
                for term in forbidden_terms:
                    if term in text_blob:
                        failures.append(f"{record.record_id} has {label}: found {term!r}.")

    return DictionValidationReport(passed=not failures, failure_reasons=failures)
