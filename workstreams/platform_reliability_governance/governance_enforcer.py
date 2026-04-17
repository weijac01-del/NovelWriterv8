"""Governance enforcer — automated policy enforcement for NovelWriter.

Enforces canonical governance rules:
- Lock discipline: no drafting without locked spec
- Rights enforcement: do_not_use_for_generation artifacts blocked from generation input
- Provenance completeness: all artifacts must have provenance metadata
- Tag vocabulary: tags must conform to controlled taxonomy
- Spec completeness: spec must meet minimum requirements before lock
- Artifact lifecycle: status transitions must follow valid paths
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class PolicySeverity(str, Enum):
    """Severity of a governance policy violation."""

    blocking = "blocking"
    warning = "warning"
    advisory = "advisory"


@dataclass
class PolicyViolation:
    """A single governance policy violation."""

    policy_id: str
    severity: PolicySeverity
    message: str
    artifact_id: str = ""
    remediation: str = ""


@dataclass
class GovernanceReport:
    """Report from governance enforcement checks."""

    violations: list[PolicyViolation] = field(default_factory=list)
    policies_checked: int = 0
    artifacts_checked: int = 0

    @property
    def compliant(self) -> bool:
        return not any(v.severity == PolicySeverity.blocking for v in self.violations)

    @property
    def blocking_count(self) -> int:
        return sum(1 for v in self.violations if v.severity == PolicySeverity.blocking)

    @property
    def warning_count(self) -> int:
        return sum(1 for v in self.violations if v.severity == PolicySeverity.warning)

    def summary(self) -> str:
        status = "COMPLIANT" if self.compliant else "NON-COMPLIANT"
        lines = [
            f"Governance Check: {status}",
            f"  Policies checked: {self.policies_checked}",
            f"  Artifacts checked: {self.artifacts_checked}",
            f"  Blocking: {self.blocking_count}, Warnings: {self.warning_count}",
        ]
        for v in self.violations:
            icon = {"blocking": "✗", "warning": "⚠", "advisory": "ℹ"}[v.severity.value]
            ctx = f" [{v.artifact_id}]" if v.artifact_id else ""
            lines.append(f"  {icon} {v.policy_id}{ctx}: {v.message}")
            if v.severity == PolicySeverity.blocking and v.remediation:
                lines.append(f"    → Fix: {v.remediation}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "compliant": self.compliant,
            "policies_checked": self.policies_checked,
            "artifacts_checked": self.artifacts_checked,
            "blocking_count": self.blocking_count,
            "warning_count": self.warning_count,
            "violations": [
                {
                    "policy_id": v.policy_id,
                    "severity": v.severity.value,
                    "message": v.message,
                    "artifact_id": v.artifact_id,
                    "remediation": v.remediation,
                }
                for v in self.violations
            ],
        }


# ---------------------------------------------------------------------------
# Valid transitions aligned to the current governance state model.
# draft → active → locked → superseded → archived
# ---------------------------------------------------------------------------
VALID_STATUS_TRANSITIONS: dict[str, set[str]] = {
    "draft": {"active", "archived"},
    "active": {"locked", "superseded", "archived"},
    "locked": {"superseded", "active"},  # unlock path: locked → active
    "superseded": {"archived"},
    "archived": set(),  # terminal
}

# Controlled tag vocabulary used by this subsystem.
# This is a representative subset; in production, load from the actual file
CONTROLLED_TAG_PREFIXES = {
    "genre:",
    "craft:",
    "compliance:",
    "market:",
    "source:",
    "stage:",
    "risk:",
    "quality:",
}


# ---------------------------------------------------------------------------
# Policy check functions
# ---------------------------------------------------------------------------


def check_lock_discipline(
    spec_status: str,
    drafting_requested: bool,
) -> list[PolicyViolation]:
    """GOV-001: Enforce that spec must be locked before drafting begins.

    This is the core lock-before-draft invariant from the product architecture.
    """
    violations: list[PolicyViolation] = []
    if drafting_requested and spec_status != "locked":
        violations.append(
            PolicyViolation(
                policy_id="GOV-001",
                severity=PolicySeverity.blocking,
                message=f"Drafting requested but spec status is '{spec_status}', not 'locked'",
                remediation="Validate and lock the Novel Spec before requesting drafting",
            )
        )
    return violations


def check_rights_enforcement(
    artifact_metadata: dict,
    operation: str = "generation_input",
) -> list[PolicyViolation]:
    """GOV-002: Block do_not_use_for_generation artifacts from generation input.

    Per rights_provenance.md, artifacts with this rights flag must not be
    used as input to AI generation.
    """
    violations: list[PolicyViolation] = []
    prov = artifact_metadata.get("provenance", {})
    rights = prov.get("rights", "") if isinstance(prov, dict) else ""
    artifact_id = artifact_metadata.get("id", "unknown")

    if rights == "do_not_use_for_generation" and operation == "generation_input":
        violations.append(
            PolicyViolation(
                policy_id="GOV-002",
                severity=PolicySeverity.blocking,
                message="Artifact has 'do_not_use_for_generation' rights "
                "and cannot be used as generation input",
                artifact_id=artifact_id,
                remediation="Remove this artifact from generation input or change rights designation",
            )
        )
    return violations


def check_provenance_completeness(artifact_metadata: dict) -> list[PolicyViolation]:
    """GOV-003: All artifacts must have provenance metadata.

    Per rights_provenance.md, every artifact requires explicit source and rights tracking.
    """
    violations: list[PolicyViolation] = []
    artifact_id = artifact_metadata.get("id", "unknown")
    prov = artifact_metadata.get("provenance")

    if prov is None:
        violations.append(
            PolicyViolation(
                policy_id="GOV-003",
                severity=PolicySeverity.blocking,
                message="Artifact missing provenance metadata",
                artifact_id=artifact_id,
                remediation="Add provenance with source and rights fields",
            )
        )
        return violations

    if not isinstance(prov, dict):
        violations.append(
            PolicyViolation(
                policy_id="GOV-003",
                severity=PolicySeverity.blocking,
                message="Provenance must be a dict with 'source' and 'rights'",
                artifact_id=artifact_id,
            )
        )
        return violations

    if "source" not in prov:
        violations.append(
            PolicyViolation(
                policy_id="GOV-003",
                severity=PolicySeverity.warning,
                message="Provenance missing 'source' field",
                artifact_id=artifact_id,
            )
        )
    if "rights" not in prov:
        violations.append(
            PolicyViolation(
                policy_id="GOV-003",
                severity=PolicySeverity.warning,
                message="Provenance missing 'rights' field",
                artifact_id=artifact_id,
            )
        )
    return violations


def check_status_transition(
    current_status: str,
    new_status: str,
    artifact_id: str = "",
) -> list[PolicyViolation]:
    """GOV-004: Artifact status transitions must follow valid paths.

    Per the current governance state model used by this subsystem, the lifecycle is:
    draft → active → locked → superseded → archived
    """
    violations: list[PolicyViolation] = []
    allowed = VALID_STATUS_TRANSITIONS.get(current_status, set())
    if new_status not in allowed:
        violations.append(
            PolicyViolation(
                policy_id="GOV-004",
                severity=PolicySeverity.blocking,
                message=f"Invalid status transition: '{current_status}' → '{new_status}'. "
                f"Allowed: {sorted(allowed) if allowed else 'none (terminal state)'}",
                artifact_id=artifact_id,
                remediation=f"Transition to one of: {sorted(allowed)}" if allowed else "Cannot transition from terminal state",
            )
        )
    return violations


def check_spec_lock_prerequisites(spec: dict) -> list[PolicyViolation]:
    """GOV-005: Spec must meet minimum requirements before lock.

    Per golden_path.py SpecValidator, lock requires:
    - Characters list non-empty
    - At least 3 chapters
    - Word count target >= 10,000
    """
    violations: list[PolicyViolation] = []

    characters = spec.get("characters", [])
    if not characters:
        violations.append(
            PolicyViolation(
                policy_id="GOV-005",
                severity=PolicySeverity.blocking,
                message="Spec has no characters defined",
                remediation="Add at least one character to the spec",
            )
        )

    story = spec.get("story_architecture", spec.get("story", {}))
    chapters = story.get("chapters", []) if isinstance(story, dict) else []
    if len(chapters) < 3:
        violations.append(
            PolicyViolation(
                policy_id="GOV-005",
                severity=PolicySeverity.blocking,
                message=f"Spec has {len(chapters)} chapters (minimum 3 required)",
                remediation="Add at least 3 chapters to the spec story architecture",
            )
        )

    word_count = spec.get("target_word_count", spec.get("word_count_target", 0))
    if word_count < 10000:
        violations.append(
            PolicyViolation(
                policy_id="GOV-005",
                severity=PolicySeverity.warning,
                message=f"Target word count {word_count} is below 10,000",
                remediation="Set target_word_count to at least 10,000",
            )
        )

    return violations


def check_tag_vocabulary(
    tags: list[str],
    artifact_id: str = "",
) -> list[PolicyViolation]:
    """GOV-006: Tags should conform to controlled vocabulary.

    Tags should use recognized prefixes from this subsystem's controlled vocabulary.
    """
    violations: list[PolicyViolation] = []
    for tag in tags:
        if ":" in tag:
            prefix = tag.split(":")[0] + ":"
            if prefix not in CONTROLLED_TAG_PREFIXES:
                violations.append(
                    PolicyViolation(
                        policy_id="GOV-006",
                        severity=PolicySeverity.advisory,
                        message=f"Tag '{tag}' uses unrecognized prefix '{prefix}'",
                        artifact_id=artifact_id,
                        remediation=f"Use one of: {sorted(CONTROLLED_TAG_PREFIXES)}",
                    )
                )
    return violations


def check_export_traceability(export_manifest: dict) -> list[PolicyViolation]:
    """GOV-007: Export must contain audit-trail artifacts.

    Per the current export-traceability posture enforced by this subsystem, the export package must include
    manuscript, locked spec snapshot, QA + revision records.
    """
    violations: list[PolicyViolation] = []
    artifacts = export_manifest.get("artifacts_exported", [])
    if not isinstance(artifacts, list):
        violations.append(
            PolicyViolation(
                policy_id="GOV-007",
                severity=PolicySeverity.blocking,
                message="Export manifest has no artifacts list",
            )
        )
        return violations

    artifact_types = set()
    for a in artifacts:
        if isinstance(a, str):
            artifact_types.add(a)
        elif isinstance(a, dict):
            artifact_types.add(a.get("type", ""))

    # Check for essential export components
    essential_indicators = ["spec", "draft", "qa", "manuscript"]
    found = [ind for ind in essential_indicators if any(ind in t.lower() for t in artifact_types)]
    if len(found) < 2:
        violations.append(
            PolicyViolation(
                policy_id="GOV-007",
                severity=PolicySeverity.warning,
                message=f"Export may lack traceability (found indicators: {found}). "
                "Expected manuscript + spec + QA evidence",
            )
        )

    return violations


# ---------------------------------------------------------------------------
# Aggregate governance check
# ---------------------------------------------------------------------------


def run_governance_check(
    artifacts: list[dict] | None = None,
    spec: dict | None = None,
    spec_status: str | None = None,
    drafting_requested: bool = False,
    export_manifest: dict | None = None,
) -> GovernanceReport:
    """Run all governance checks and produce a comprehensive report.

    Args:
        artifacts: List of artifact metadata dicts to check
        spec: Novel spec dict to check for lock prerequisites
        spec_status: Current spec lock status
        drafting_requested: Whether drafting is being requested
        export_manifest: Export manifest to check for traceability
    """
    report = GovernanceReport()

    # GOV-001: Lock discipline
    if spec_status is not None:
        report.policies_checked += 1
        report.violations.extend(
            check_lock_discipline(spec_status, drafting_requested)
        )

    # Check all artifacts
    if artifacts:
        for artifact in artifacts:
            report.artifacts_checked += 1

            # GOV-002: Rights enforcement
            report.policies_checked += 1
            report.violations.extend(check_rights_enforcement(artifact))

            # GOV-003: Provenance completeness
            report.policies_checked += 1
            report.violations.extend(check_provenance_completeness(artifact))

            # GOV-006: Tag vocabulary
            tags = artifact.get("tags", [])
            if isinstance(tags, list) and tags:
                report.policies_checked += 1
                report.violations.extend(
                    check_tag_vocabulary(tags, artifact.get("id", ""))
                )

    # GOV-005: Spec lock prerequisites
    if spec:
        report.policies_checked += 1
        report.violations.extend(check_spec_lock_prerequisites(spec))

    # GOV-007: Export traceability
    if export_manifest:
        report.policies_checked += 1
        report.violations.extend(check_export_traceability(export_manifest))

    return report
