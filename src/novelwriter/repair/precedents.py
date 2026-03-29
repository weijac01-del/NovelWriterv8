"""Explicit repair precedents for bounded revision planning."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from novelwriter.evaluation.models import EvaluationFinding


@dataclass(frozen=True)
class RepairPrecedent:
    """Structured precedent describing how a failure class should be repaired."""

    precedent_key: str
    issue_family: str
    strategy: str
    scope: str
    match_patterns: tuple[str, ...]
    boundedness_notes: tuple[str, ...]
    regression_checks: tuple[str, ...]
    editorial_brief: tuple[str, ...]


_CATEGORY_DEFAULTS: dict[str, str] = {
    "continuity": "continuity_contradiction",
    "contradiction": "continuity_contradiction",
    "pacing": "reveal_timing_failure",
    "revision_delta": "weak_plan_following",
    "completeness": "weak_plan_following",
}

_REPO_ROOT = Path(__file__).resolve().parents[3]
_LIBRARY_PATH = (
    _REPO_ROOT
    / "libraries"
    / "repair_precedents"
    / "revision_precedents.json"
)


def _coerce_tuple(values: list[str] | tuple[str, ...] | None) -> tuple[str, ...]:
    if not values:
        return ()
    return tuple(v for v in values if v)


def _default_precedent_payload() -> dict[str, object]:
    return {
        "schema_version": "v1",
        "precedents": [
            {
                "precedent_key": "placeholder_collapse",
                "issue_family": "placeholder_collapse",
                "strategy": "rewrite_chapter_packet",
                "scope": "chapter",
                "match_patterns": [
                    "placeholder protagonist",
                    "placeholder location",
                    "setting appropriate to",
                    "generic promise",
                    "human condition",
                    "theme of change",
                    "placeholder promise",
                    "man",
                    "woman",
                ],
                "boundedness_notes": [
                    "Replace placeholder labels with spec-grounded names, settings, and promises only where the finding points.",
                    "Do not broaden the repair into a full redraft of unaffected chapters.",
                ],
                "regression_checks": [
                    "Spec-specific character and location names replace generic placeholders.",
                    "Seed-specific dramatic promise survives into the repaired text.",
                ],
                "editorial_brief": [
                    "Restore concrete narrative commitments that were flattened into placeholders.",
                    "Favor seed and locked-spec specifics over abstract stand-ins.",
                ],
            },
            {
                "precedent_key": "semantic_abstraction_collapse",
                "issue_family": "semantic_abstraction_collapse",
                "strategy": "rewrite_chapter_packet",
                "scope": "chapter",
                "match_patterns": [
                    "semantic collapse",
                    "abstract filler",
                    "generic abstraction",
                    "over-abstract",
                    "too abstract",
                    "abstraction collapse",
                ],
                "boundedness_notes": [
                    "Repair only the collapsed semantic zones rather than rewriting stable passages.",
                    "Pull concrete actions, stakes, and setting details from the governing plan before adding new prose.",
                ],
                "regression_checks": [
                    "Concrete actions and stakes are visible after repair.",
                    "Abstract thematic language no longer substitutes for scene-level events.",
                ],
                "editorial_brief": [
                    "Translate abstract summary language into concrete on-page action.",
                    "Re-anchor the prose in specific people, places, and causal beats.",
                ],
            },
            {
                "precedent_key": "repetition_filler_overuse",
                "issue_family": "repetition_filler_overuse",
                "strategy": "patch_text",
                "scope": "local",
                "match_patterns": [
                    "repetition",
                    "repetitive filler",
                    "repeated filler",
                    "duplicated paragraph",
                    "duplicate",
                    "filler overuse",
                    "same phrase",
                    "cliche",
                    "cliched",
                ],
                "boundedness_notes": [
                    "Tighten or replace repeated sentences locally before escalating to regeneration.",
                    "Preserve causal beats and factual continuity while de-duplicating lines.",
                ],
                "regression_checks": [
                    "Repeated sentence stems and duplicate paragraphs are removed.",
                    "Line-level tightening does not erase required plot beats.",
                ],
                "editorial_brief": [
                    "Cut duplicated language and replace filler with information-bearing prose.",
                    "Prefer local line repair over chapter-wide regeneration unless repetition is structural.",
                ],
            },
            {
                "precedent_key": "weak_plan_following",
                "issue_family": "weak_plan_following",
                "strategy": "regenerate_scene",
                "scope": "chapter",
                "match_patterns": [
                    "plan following",
                    "plan-following",
                    "off-outline",
                    "planning mismatch",
                    "missed beat",
                    "not in the plan",
                    "scene plan",
                    "chapter plan",
                    "structure role",
                ],
                "boundedness_notes": [
                    "Regenerate only the scene or chapter span needed to restore the planned beat.",
                    "Preserve locked-spec commitments and already-cleared continuity facts.",
                ],
                "regression_checks": [
                    "Required planning beats and scene obligations reappear in the repaired text.",
                    "Repair restores alignment without changing unrelated downstream chapters.",
                ],
                "editorial_brief": [
                    "Reattach the draft to the visible chapter plan and structure role.",
                    "Use the plan as the governing source of scene obligations during repair.",
                ],
            },
            {
                "precedent_key": "dropped_setup_payoff",
                "issue_family": "dropped_setup_payoff",
                "strategy": "regenerate_scene",
                "scope": "chapter",
                "match_patterns": [
                    "setup/payoff",
                    "setup payoff",
                    "unfulfilled setup",
                    "dropped setup",
                    "payoff missing",
                    "setup thread",
                ],
                "boundedness_notes": [
                    "Repair the affected setup/payoff span without disturbing already-valid threads.",
                    "Use continuity obligations to decide whether the fix belongs in setup, payoff, or both.",
                ],
                "regression_checks": [
                    "Named setup is either paid off or intentionally preserved as unresolved with support.",
                    "Repair does not create a new contradiction in continuity state.",
                ],
                "editorial_brief": [
                    "Close or deliberately carry forward setup/payoff obligations.",
                    "Use continuity and chapter obligations to place the payoff at the correct moment.",
                ],
            },
            {
                "precedent_key": "weak_chapter_ending_hook",
                "issue_family": "weak_chapter_ending_hook",
                "strategy": "rewrite_ending",
                "scope": "local",
                "match_patterns": [
                    "weak ending",
                    "hook failure",
                    "chapter ending",
                    "ending lacks hook",
                    "flat ending",
                    "no hook",
                ],
                "boundedness_notes": [
                    "Restrict the repair to the chapter ending or final beat unless the finding proves upstream support is missing.",
                    "Do not introduce a hook that breaks the chapter's established logic.",
                ],
                "regression_checks": [
                    "Ending now carries forward pressure, question, or consequence.",
                    "The revised hook remains consistent with the chapter's actual events.",
                ],
                "editorial_brief": [
                    "Sharpen the final beat into a credible hook or consequence.",
                    "Use existing chapter stakes rather than bolting on a disconnected cliffhanger.",
                ],
            },
            {
                "precedent_key": "reveal_timing_failure",
                "issue_family": "reveal_timing_failure",
                "strategy": "regenerate_scene",
                "scope": "chapter",
                "match_patterns": [
                    "reveal timing",
                    "reveal too early",
                    "reveal too late",
                    "premature reveal",
                    "delayed reveal",
                ],
                "boundedness_notes": [
                    "Adjust only the reveal window and its immediate setup/payoff scaffolding.",
                    "Keep already-valid continuity and plan beats intact where possible.",
                ],
                "regression_checks": [
                    "Reveal lands at a more defensible point in scene order.",
                    "Setup signals still support the revised reveal timing.",
                ],
                "editorial_brief": [
                    "Move the reveal to the beat where it creates pressure instead of diffusion.",
                    "Retain enough setup so the reveal feels earned after repair.",
                ],
            },
            {
                "precedent_key": "continuity_contradiction",
                "issue_family": "continuity_contradiction",
                "strategy": "adjust_continuity",
                "scope": "chapter",
                "match_patterns": [
                    "continuity",
                    "contradiction",
                    "ledger mismatch",
                    "state conflict",
                    "conflict with ledger",
                    "fact conflict",
                ],
                "boundedness_notes": [
                    "Patch only the contradictory continuity span and any directly impacted ledger references.",
                    "Prefer fact-preserving correction over broader prose regeneration.",
                ],
                "regression_checks": [
                    "Contradicted fact now matches the active ledger or established fact set.",
                    "Repair introduces no new contradiction in adjacent continuity references.",
                ],
                "editorial_brief": [
                    "Resolve the contradiction against the active continuity source of truth.",
                    "Keep the correction narrowly bounded to the conflicting fact pattern.",
                ],
            },
        ],
    }


@lru_cache(maxsize=1)
def load_precedents() -> tuple[RepairPrecedent, ...]:
    """Load explicit repair precedents from the repo library layer."""
    if _LIBRARY_PATH.exists():
        payload = json.loads(_LIBRARY_PATH.read_text(encoding="utf-8"))
    else:
        payload = _default_precedent_payload()

    precedents = []
    for raw in payload.get("precedents", []):
        precedents.append(
            RepairPrecedent(
                precedent_key=raw["precedent_key"],
                issue_family=raw["issue_family"],
                strategy=raw["strategy"],
                scope=raw.get("scope", "local"),
                match_patterns=_coerce_tuple(raw.get("match_patterns")),
                boundedness_notes=_coerce_tuple(raw.get("boundedness_notes")),
                regression_checks=_coerce_tuple(raw.get("regression_checks")),
                editorial_brief=_coerce_tuple(raw.get("editorial_brief")),
            )
        )
    return tuple(precedents)


def match_precedent(finding: EvaluationFinding) -> RepairPrecedent | None:
    """Return the best explicit precedent for an evaluation finding."""
    searchable_parts = [
        finding.category,
        finding.title,
        finding.description,
        finding.location or "",
        finding.recommendation or "",
        *finding.evidence,
    ]
    searchable = " ".join(part.lower() for part in searchable_parts if part)

    best: RepairPrecedent | None = None
    best_score = 0
    for precedent in load_precedents():
        score = sum(
            1 for pattern in precedent.match_patterns
            if pattern and pattern.lower() in searchable
        )
        if finding.category in {"continuity", "contradiction"} and precedent.issue_family == "continuity_contradiction":
            score += 1
        if finding.category in {"revision_delta", "completeness"} and precedent.issue_family == "weak_plan_following":
            score += 1
        if finding.category == "pacing" and precedent.issue_family == "reveal_timing_failure":
            score += 1

        if score > best_score:
            best = precedent
            best_score = score

    if best is not None and best_score > 0:
        return best

    default_family = _CATEGORY_DEFAULTS.get(finding.category)
    if not default_family:
        return None

    for precedent in load_precedents():
        if precedent.issue_family == default_family:
            return precedent
    return None
