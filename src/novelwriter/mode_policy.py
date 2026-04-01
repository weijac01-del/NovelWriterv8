"""Centralized mode policy layer.

This module is the **single source of truth** for workflow-mode semantics
across the entire product.  Every mode-sensitive decision in the backend,
API, and frontend must derive from the definitions here — never from
scattered per-file conditionals.

Canonical modes (rollout order):
  1. **Hybrid** — default; balanced governance
  2. **Quick Draft** — constrained auxiliary; strongest lock posture

Deferred modes (exist conceptually, not yet fully operational):
  3. Heavy Outliner
  4. Discovery
  5. Series
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Literal

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Canonical types
# ---------------------------------------------------------------------------

WorkflowMode = Literal["hybrid", "quick_draft", "heavy_outliner", "discovery", "series"]
SupportedMode = Literal["hybrid", "quick_draft"]

SUPPORTED_MODES: tuple[SupportedMode, ...] = ("hybrid", "quick_draft")
ALL_MODES: tuple[WorkflowMode, ...] = (
    "hybrid",
    "quick_draft",
    "heavy_outliner",
    "discovery",
    "series",
)
DEFERRED_MODES: tuple[WorkflowMode, ...] = ("heavy_outliner", "discovery", "series")
DEFAULT_MODE: SupportedMode = "hybrid"

# ---------------------------------------------------------------------------
# Per-mode document stacks
# ---------------------------------------------------------------------------

_HYBRID_REQUIRED_BEFORE_DRAFTING = [
    "premise",
    "market_positioning",
    "beat_sheet",
    "character_documents",
]

_HYBRID_ACTIVE_DOCUMENT_STACK = [
    "premise",
    "market_positioning",
    "beat_sheet",
    "character_documents",
    "continuity_ledger",
    "chapter_drafts",
    "editorial_assessment",
    "revision_plan",
]

_HYBRID_OPTIONAL_DOCUMENTS = [
    "chapter_outline",
    "scene_cards",
    "world_notes",
    "theme_statement",
]

_QUICK_DRAFT_REQUIRED_BEFORE_DRAFTING = [
    "premise",
    "market_positioning",
]

_QUICK_DRAFT_ACTIVE_DOCUMENT_STACK = [
    "premise",
    "market_positioning",
    "continuity_ledger",
    "chapter_drafts",
    "editorial_assessment",
    "revision_plan",
]

_QUICK_DRAFT_OPTIONAL_DOCUMENTS: list[str] = []


# ---------------------------------------------------------------------------
# Mode policy dataclass
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ModePolicy:
    """Immutable policy record for a single workflow mode."""

    mode: WorkflowMode
    label: str
    description: str
    is_default: bool = False
    supported: bool = True

    # Document expectations
    active_document_stack: list[str] = field(default_factory=list)
    hidden_document_types: list[str] = field(default_factory=list)
    required_before_drafting: list[str] = field(default_factory=list)
    optional_documents: list[str] = field(default_factory=list)

    # Governance posture
    stronger_lock_posture: bool = False
    lock_before_draft_required: bool = False
    hard_lock_default: bool = False
    review_tolerance: Literal["relaxed", "standard", "strict"] = "standard"

    # Gating
    planning_rigor: Literal["minimal", "moderate", "thorough"] = "moderate"
    blueprint_approval_required: bool = True
    readiness_threshold: Literal["relaxed", "standard", "strict"] = "standard"

    # Warnings
    unlock_warning_severity: Literal["info", "warning", "critical"] = "warning"
    stale_handling: Literal["advisory", "warning", "blocking"] = "warning"
    missing_doc_severity: Literal["info", "warning", "blocking"] = "warning"

    # Progression
    guided_progression: bool = True
    reentry_surface_preference: Literal["workflow", "writing_studio", "planning_board"] = "workflow"


# ---------------------------------------------------------------------------
# Canonical policy registry
# ---------------------------------------------------------------------------

HYBRID_POLICY = ModePolicy(
    mode="hybrid",
    label="Hybrid",
    description=(
        "Balanced governance with flexible upstream documents, "
        "impact-aware changes, and explicit governing baseline approval."
    ),
    is_default=True,
    supported=True,
    active_document_stack=list(_HYBRID_ACTIVE_DOCUMENT_STACK),
    optional_documents=list(_HYBRID_OPTIONAL_DOCUMENTS),
    hidden_document_types=[],
    required_before_drafting=list(_HYBRID_REQUIRED_BEFORE_DRAFTING),
    stronger_lock_posture=False,
    lock_before_draft_required=False,
    hard_lock_default=False,
    review_tolerance="standard",
    planning_rigor="moderate",
    blueprint_approval_required=True,
    readiness_threshold="standard",
    unlock_warning_severity="warning",
    stale_handling="warning",
    missing_doc_severity="warning",
    guided_progression=True,
    reentry_surface_preference="workflow",
)

QUICK_DRAFT_POLICY = ModePolicy(
    mode="quick_draft",
    label="Quick Draft",
    description=(
        "Fast, constrained path with the strongest lock posture, "
        "fewer choices, and aggressive stale/blocking enforcement."
    ),
    is_default=False,
    supported=True,
    active_document_stack=list(_QUICK_DRAFT_ACTIVE_DOCUMENT_STACK),
    optional_documents=list(_QUICK_DRAFT_OPTIONAL_DOCUMENTS),
    hidden_document_types=["chapter_outline", "scene_cards", "world_notes", "theme_statement"],
    required_before_drafting=list(_QUICK_DRAFT_REQUIRED_BEFORE_DRAFTING),
    stronger_lock_posture=True,
    lock_before_draft_required=True,
    hard_lock_default=True,
    review_tolerance="strict",
    planning_rigor="minimal",
    blueprint_approval_required=True,
    readiness_threshold="strict",
    unlock_warning_severity="critical",
    stale_handling="blocking",
    missing_doc_severity="blocking",
    guided_progression=True,
    reentry_surface_preference="workflow",
)

# Deferred mode placeholders — not user-selectable but structurally present
_HEAVY_OUTLINER_POLICY = ModePolicy(
    mode="heavy_outliner",
    label="Heavy Outliner",
    description="Extensive outline-first approach with denser planning before drafting.",
    supported=False,
    planning_rigor="thorough",
)

_DISCOVERY_POLICY = ModePolicy(
    mode="discovery",
    label="Discovery",
    description="Exploratory writing with post-draft reverse outline.",
    supported=False,
    planning_rigor="minimal",
)

_SERIES_POLICY = ModePolicy(
    mode="series",
    label="Series",
    description="Multi-book continuity management with cross-book governance.",
    supported=False,
)

MODE_POLICY_REGISTRY: dict[WorkflowMode, ModePolicy] = {
    "hybrid": HYBRID_POLICY,
    "quick_draft": QUICK_DRAFT_POLICY,
    "heavy_outliner": _HEAVY_OUTLINER_POLICY,
    "discovery": _DISCOVERY_POLICY,
    "series": _SERIES_POLICY,
}


def get_mode_policy(mode: WorkflowMode | str | None) -> ModePolicy:
    """Return the policy for *mode*, falling back to the default mode.

    If *mode* is ``None``, empty, or unrecognised, returns the default
    (Hybrid) policy.
    """
    if not mode or mode not in MODE_POLICY_REGISTRY:
        return MODE_POLICY_REGISTRY[DEFAULT_MODE]
    return MODE_POLICY_REGISTRY[mode]


def resolve_effective_mode(mode: WorkflowMode | str | None) -> SupportedMode:
    """Resolve a raw mode value to a supported mode.

    Unsupported/deferred modes and ``None`` resolve to the default mode.

    .. important::
        This function is intended for **new or runtime-constructed** mode values
        (e.g. constructing a default mode on project creation, or resolving a
        user-supplied mode string from an API request).  Do **NOT** use it when
        reading a previously persisted project mode — use
        :func:`validate_persisted_mode` instead, which raises rather than
        silently normalizing invalid persisted state.
    """
    if mode in SUPPORTED_MODES:
        return mode  # type: ignore[return-value]
    if mode:
        _log.warning("Unsupported mode '%s' resolved to default '%s'", mode, DEFAULT_MODE)
    return DEFAULT_MODE


def validate_persisted_mode(mode: WorkflowMode | str | None) -> SupportedMode:
    """Validate a persisted project mode and raise if it is not a supported mode.

    Use this function when reading back a mode that was previously persisted to
    a project record.  Unlike :func:`resolve_effective_mode`, this function does
    NOT silently fall back to the default mode — it raises :exc:`ValueError` so
    that callers discover corrupt or unsupported persisted state rather than
    quietly continuing under a mismatched mode.

    Use :func:`repair_persisted_mode` for data-migration paths where a one-time
    fallback is acceptable and should be explicitly logged.
    """
    if mode is None:
        return DEFAULT_MODE
    if mode in SUPPORTED_MODES:
        return mode  # type: ignore[return-value]
    if mode in DEFERRED_MODES:
        _log.error(
            "Persisted mode '%s' is a deferred (not yet operational) mode. "
            "This project was saved with a mode that is not fully supported. "
            "Use repair_persisted_mode() to migrate to a supported mode.",
            mode,
        )
        raise ValueError(
            f"Persisted mode '{mode}' is a deferred mode and is not operational. "
            f"Supported: {', '.join(SUPPORTED_MODES)}. "
            f"Use repair_persisted_mode() for data-migration contexts."
        )
    _log.error(
        "Persisted mode '%s' is unrecognised and cannot be resolved. "
        "Project data may be corrupt or from an incompatible version. "
        "Supported modes: %s. Use repair_persisted_mode() to recover.",
        mode,
        ", ".join(SUPPORTED_MODES),
    )
    raise ValueError(
        f"Persisted mode '{mode}' is not a supported project mode. "
        f"Supported: {', '.join(SUPPORTED_MODES)}. "
        f"Use repair_persisted_mode() for data-migration contexts."
    )


def repair_persisted_mode(mode: WorkflowMode | str | None) -> SupportedMode:
    """Repair an invalid persisted mode by falling back to DEFAULT_MODE.

    FOR DATA MIGRATION ONLY — never call this in normal runtime flows.
    Emits a ``WARNING`` level log before applying the fallback so that
    migrations are traceable.
    """
    if mode is None or mode in SUPPORTED_MODES:
        return mode or DEFAULT_MODE  # type: ignore[return-value]
    _log.warning(
        "MIGRATION: Repairing invalid persisted mode '%s' → '%s'. "
        "This should only occur in data-migration paths, never in normal runtime.",
        mode,
        DEFAULT_MODE,
    )
    return DEFAULT_MODE


def is_mode_supported(mode: str | None) -> bool:
    """Return True if *mode* is fully supported (not deferred)."""
    return mode in SUPPORTED_MODES


def is_mode_deferred(mode: str | None) -> bool:
    """Return True if *mode* is a known deferred (not yet operational) mode."""
    return mode in DEFERRED_MODES


# ---------------------------------------------------------------------------
# Transition rules
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ModeTransitionResult:
    """Outcome of a mode transition evaluation."""

    allowed: bool
    warnings: list[str] = field(default_factory=list)
    reconcile_required: bool = False
    governance_impact: str = ""
    source_mode: str = ""
    target_mode: str = ""


def evaluate_mode_transition(
    source: WorkflowMode | str | None,
    target: WorkflowMode | str,
    *,
    has_planning_work: bool = False,
    has_draft_work: bool = False,
    has_locked_documents: bool = False,
    has_unresolved_governance: bool = False,
) -> ModeTransitionResult:
    """Evaluate whether a mode transition is allowed and what consequences apply.

    Returns a :class:`ModeTransitionResult` describing warnings, reconcile
    needs, and whether the transition is permitted.
    """
    source_resolved = resolve_effective_mode(source)
    target_str = str(target)

    # Block transitions to deferred modes
    if target_str in DEFERRED_MODES:
        return ModeTransitionResult(
            allowed=False,
            warnings=[
                f"{MODE_POLICY_REGISTRY[target_str].label} is not yet available. "
                "Supported modes: "
                f"{', '.join(p.label for p in MODE_POLICY_REGISTRY.values() if p.supported)}."
            ],
            source_mode=source_resolved,
            target_mode=target_str,
        )

    if target_str not in SUPPORTED_MODES:
        return ModeTransitionResult(
            allowed=False,
            warnings=[f"Unknown mode: {target_str}"],
            source_mode=source_resolved,
            target_mode=target_str,
        )

    # No-op transition
    if source_resolved == target_str:
        return ModeTransitionResult(
            allowed=True,
            source_mode=source_resolved,
            target_mode=target_str,
        )

    warnings: list[str] = []
    reconcile_required = False
    governance_impact = ""

    # Hybrid → Quick Draft: tightening governance
    if source_resolved == "hybrid" and target_str == "quick_draft":
        warnings.append(
            "Switching to Quick Draft enables the strongest lock posture. "
            "Existing documents will be subject to stricter governance."
        )
        if has_planning_work:
            warnings.append(
                "Existing planning work will be retained but evaluated under "
                "Quick Draft's stricter readiness requirements."
            )
        if has_draft_work:
            warnings.append(
                "Existing draft work will be retained. Quick Draft enforces "
                "lock-before-draft — a locked Blueprint will be required."
            )
            reconcile_required = True
        if has_locked_documents:
            warnings.append(
                "Locked documents will remain locked. Quick Draft's stronger "
                "lock posture means unlocking will produce critical warnings."
            )
        governance_impact = (
            "Governance tightens: lock posture becomes strongest, "
            "stale handling becomes blocking, review tolerance becomes strict."
        )

    # Quick Draft → Hybrid: relaxing governance
    elif source_resolved == "quick_draft" and target_str == "hybrid":
        warnings.append(
            "Switching to Hybrid relaxes lock posture and governance strictness. "
            "Previously constrained documents gain more flexible change paths."
        )
        if has_unresolved_governance:
            warnings.append(
                "Unresolved governance issues exist. Switching to Hybrid will "
                "soften enforcement but these issues should still be addressed."
            )
            reconcile_required = True
        governance_impact = (
            "Governance relaxes: lock posture becomes standard, "
            "stale handling becomes warning, review tolerance becomes standard."
        )

    return ModeTransitionResult(
        allowed=True,
        warnings=warnings,
        reconcile_required=reconcile_required,
        governance_impact=governance_impact,
        source_mode=source_resolved,
        target_mode=target_str,
    )


# ---------------------------------------------------------------------------
# Mode-aware enforcement helpers
# ---------------------------------------------------------------------------


def check_drafting_readiness(
    mode: WorkflowMode | str | None,
    *,
    existing_documents: list[str] | None = None,
    blueprint_locked: bool = False,
    blueprint_approved: bool = False,
) -> tuple[bool, list[str]]:
    """Check whether drafting is permitted under the given mode.

    Returns ``(ready, blockers)`` where *blockers* is a list of human-readable
    strings describing what is missing.
    """
    policy = get_mode_policy(mode)
    existing = set(existing_documents or [])
    blockers: list[str] = []

    # Check required documents
    for doc in policy.required_before_drafting:
        if doc not in existing:
            severity = "Required" if policy.missing_doc_severity == "blocking" else "Recommended"
            blockers.append(
                f"{severity}: '{doc}' is expected before drafting in {policy.label} mode."
            )

    # Lock-before-draft check
    if policy.lock_before_draft_required and not blueprint_locked:
        blockers.append(
            f"{policy.label} mode requires a locked Blueprint before drafting can begin."
        )

    # Blueprint approval check
    if policy.blueprint_approval_required and not blueprint_approved:
        severity = "Required" if policy.readiness_threshold == "strict" else "Recommended"
        blockers.append(
            f"{severity}: Blueprint approval is expected before drafting in {policy.label} mode."
        )

    is_ready = len(blockers) == 0 if policy.readiness_threshold == "strict" else True
    if policy.readiness_threshold == "standard" and blockers:
        # In standard mode, missing recommended items don't block but warn
        is_ready = all("Recommended" in b for b in blockers)

    return is_ready, blockers


def get_lock_posture(mode: WorkflowMode | str | None) -> dict[str, object]:
    """Return the lock posture description for a mode."""
    policy = get_mode_policy(mode)
    return {
        "mode": policy.mode,
        "stronger_lock_posture": policy.stronger_lock_posture,
        "lock_before_draft_required": policy.lock_before_draft_required,
        "hard_lock_default": policy.hard_lock_default,
        "unlock_warning_severity": policy.unlock_warning_severity,
        "description": (
            "Strongest lock posture — hard lock is the default and "
            "unlocking produces critical warnings."
            if policy.stronger_lock_posture
            else "Standard lock posture — lock is available but not "
            "universally required before drafting."
        ),
    }


def get_review_posture(mode: WorkflowMode | str | None) -> dict[str, object]:
    """Return the review posture description for a mode."""
    policy = get_mode_policy(mode)
    return {
        "mode": policy.mode,
        "review_tolerance": policy.review_tolerance,
        "stale_handling": policy.stale_handling,
        "readiness_threshold": policy.readiness_threshold,
        "description": (
            "Strict review — stale documents are blocking, " "readiness must be fully satisfied."
            if policy.review_tolerance == "strict"
            else "Standard review — stale documents produce warnings, "
            "readiness is recommended but not blocking."
        ),
    }


def get_mode_warnings(
    mode: WorkflowMode | str | None,
    *,
    has_stale_documents: bool = False,
    has_missing_required: bool = False,
    has_unlocked_blueprint: bool = False,
    has_unresolved_governance: bool = False,
) -> list[dict[str, str]]:
    """Return mode-specific warnings based on project state.

    Each warning is a dict with ``severity`` and ``message`` keys.
    """
    policy = get_mode_policy(mode)
    warnings: list[dict[str, str]] = []

    if has_stale_documents:
        sev = policy.stale_handling
        msg = (
            "Some documents are stale and must be updated before proceeding."
            if sev == "blocking"
            else "Some documents may need updating."
        )
        warnings.append({"severity": sev, "message": msg})

    if has_missing_required:
        sev = policy.missing_doc_severity
        msg = (
            f"Required documents are missing for {policy.label} mode."
            if sev == "blocking"
            else f"Some recommended documents for {policy.label} mode are not yet created."
        )
        warnings.append({"severity": sev, "message": msg})

    if has_unlocked_blueprint and policy.lock_before_draft_required:
        warnings.append(
            {
                "severity": "blocking",
                "message": f"{policy.label} mode requires a locked Blueprint before drafting.",
            }
        )
    elif has_unlocked_blueprint:
        warnings.append(
            {
                "severity": "info",
                "message": (
                    "Blueprint is not yet locked." " Consider approving the governing baseline."
                ),
            }
        )

    if has_unresolved_governance:
        sev = "blocking" if policy.review_tolerance == "strict" else "warning"
        warnings.append(
            {
                "severity": sev,
                "message": "Unresolved governance issues exist and should be addressed.",
            }
        )

    return warnings


# ---------------------------------------------------------------------------
# Serialisation helpers for API / frontend consumption
# ---------------------------------------------------------------------------


def mode_policy_to_dict(policy: ModePolicy) -> dict[str, object]:
    """Serialise a :class:`ModePolicy` to a JSON-friendly dict."""
    return {
        "mode": policy.mode,
        "label": policy.label,
        "description": policy.description,
        "is_default": policy.is_default,
        "supported": policy.supported,
        "active_document_stack": policy.active_document_stack,
        "hidden_document_types": policy.hidden_document_types,
        "required_before_drafting": policy.required_before_drafting,
        "optional_documents": policy.optional_documents,
        "stronger_lock_posture": policy.stronger_lock_posture,
        "lock_before_draft_required": policy.lock_before_draft_required,
        "hard_lock_default": policy.hard_lock_default,
        "review_tolerance": policy.review_tolerance,
        "planning_rigor": policy.planning_rigor,
        "blueprint_approval_required": policy.blueprint_approval_required,
        "readiness_threshold": policy.readiness_threshold,
        "unlock_warning_severity": policy.unlock_warning_severity,
        "stale_handling": policy.stale_handling,
        "missing_doc_severity": policy.missing_doc_severity,
        "guided_progression": policy.guided_progression,
        "reentry_surface_preference": policy.reentry_surface_preference,
    }


def all_supported_policies() -> list[dict[str, object]]:
    """Return serialised policy dicts for all supported (non-deferred) modes."""
    return [mode_policy_to_dict(p) for p in MODE_POLICY_REGISTRY.values() if p.supported]


def all_policies_with_availability() -> list[dict[str, object]]:
    """Return serialised policy dicts for all modes with availability status."""
    result = []
    for p in MODE_POLICY_REGISTRY.values():
        d = mode_policy_to_dict(p)
        d["available"] = p.supported
        d["deferred_reason"] = (
            None if p.supported else f"{p.label} is planned but not yet fully operational."
        )
        result.append(d)
    return result
