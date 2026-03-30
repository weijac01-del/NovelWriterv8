"""Unified source registry for the Source Intelligence and Retrieval layer.

Maintains a canonical registry of all source materials with provenance metadata,
downstream-use permissions, and gating enforcement. Consolidates manifests from
all extraction batches into a single queryable registry that enforces governance
rules from ``governance/rights_provenance.md`` and the extraction-supplement
gating rules in ``docs/build-packet/extraction_supplement/06_GATING_AND_SAFE_USE_RULES.md``.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Downstream-use taxonomy (mirrors extraction supplement 06)
# ---------------------------------------------------------------------------

DOWNSTREAM_USE_CLASSES = frozenset(
    {
        "direct_structured_ingestion",
        "abstraction_only",
        "qa_only",
        "quarantined",
        "do_not_use_for_generation",
    }
)

# Default downstream-use by supplement class
_DEFAULT_DOWNSTREAM_USE: dict[str, str] = {
    "omnibus_scene_database": "abstraction_only",
    "voice_support": "abstraction_only",
    "phrase_pattern_support": "abstraction_only",
    "giant_persona_system": "abstraction_only",
    "narrative_graph_structure": "direct_structured_ingestion",
    "narrative_graph_text": "abstraction_only",
    "evaluation_fixture": "qa_only",
    "qa_benchmark": "qa_only",
}

# Forbidden downstream-use transitions (cannot weaken gating)
_FORBIDDEN_TRANSITIONS: set[tuple[str, str]] = {
    ("quarantined", "direct_structured_ingestion"),
    ("quarantined", "abstraction_only"),
    ("do_not_use_for_generation", "direct_structured_ingestion"),
    ("do_not_use_for_generation", "abstraction_only"),
    ("qa_only", "direct_structured_ingestion"),
}

# ---------------------------------------------------------------------------
# Source entry model
# ---------------------------------------------------------------------------

_REQUIRED_ENTRY_FIELDS = frozenset(
    {
        "source_id",
        "source_name",
        "allowed_downstream_use",
        "license_status",
    }
)


def _now_iso() -> str:
    return datetime.now(tz=UTC).isoformat()


def _sha1(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()


class SourceEntry:
    """A single registered source with full provenance metadata."""

    __slots__ = ("_data",)

    def __init__(self, data: dict[str, Any]) -> None:
        missing = _REQUIRED_ENTRY_FIELDS - set(data.keys())
        if missing:
            raise ValueError(f"Source entry missing required fields: {sorted(missing)}")
        use = data.get("allowed_downstream_use", "")
        if use and use not in DOWNSTREAM_USE_CLASSES:
            raise ValueError(
                f"Invalid allowed_downstream_use '{use}'; "
                f"must be one of {sorted(DOWNSTREAM_USE_CLASSES)}"
            )
        self._data = dict(data)

    # --- accessors ---

    @property
    def source_id(self) -> str:
        return self._data["source_id"]

    @property
    def source_name(self) -> str:
        return self._data["source_name"]

    @property
    def allowed_downstream_use(self) -> str:
        return self._data["allowed_downstream_use"]

    @property
    def license_status(self) -> str:
        return self._data["license_status"]

    @property
    def supplement_class(self) -> str:
        return self._data.get("supplement_class", "")

    @property
    def requires_human_review(self) -> bool:
        return bool(self._data.get("requires_human_review", False))

    @property
    def source_sha1(self) -> str:
        return self._data.get("source_sha1", "")

    def to_dict(self) -> dict[str, Any]:
        return dict(self._data)

    def __repr__(self) -> str:
        return (
            f"SourceEntry(source_id={self.source_id!r}, "
            f"downstream_use={self.allowed_downstream_use!r})"
        )


# ---------------------------------------------------------------------------
# Gating policy enforcement
# ---------------------------------------------------------------------------


class GatingViolation:
    """Represents a governance violation found during registry validation."""

    __slots__ = ("source_id", "rule", "detail")

    def __init__(self, source_id: str, rule: str, detail: str) -> None:
        self.source_id = source_id
        self.rule = rule
        self.detail = detail

    def to_dict(self) -> dict[str, str]:
        return {
            "source_id": self.source_id,
            "rule": self.rule,
            "detail": self.detail,
        }

    def __repr__(self) -> str:
        return f"GatingViolation({self.source_id!r}, {self.rule!r})"


def validate_downstream_use(entry: SourceEntry) -> list[GatingViolation]:
    """Validate that downstream-use and license status are consistent.

    Rules enforced (from governance/rights_provenance.md + extraction supplement 06):
    - ``rights:unknown`` → allowed_use must NOT be ``direct_structured_ingestion``
    - ``rights:restricted`` / ``do_not_use_for_generation`` → must be quarantined
    - evaluation/QA supplement classes → must be ``qa_only``
    """
    violations: list[GatingViolation] = []
    sid = entry.source_id
    use = entry.allowed_downstream_use
    lic = entry.license_status

    # Unknown-license sources cannot be used for direct ingestion
    if lic == "unknown" and use == "direct_structured_ingestion":
        violations.append(
            GatingViolation(
                sid,
                "unknown_license_direct_use",
                "Sources with unknown license cannot have direct_structured_ingestion use.",
            )
        )

    # Restricted / do-not-use sources must be quarantined
    if lic in ("restricted", "do_not_use_for_generation") and use not in (
        "quarantined",
        "do_not_use_for_generation",
    ):
        violations.append(
            GatingViolation(
                sid,
                "restricted_not_quarantined",
                f"Source with license_status={lic!r} must be quarantined or "
                f"do_not_use_for_generation, not {use!r}.",
            )
        )

    # Evaluation-class sources must be qa_only
    sc = entry.supplement_class
    if sc in ("evaluation_fixture", "qa_benchmark") and use != "qa_only":
        violations.append(
            GatingViolation(
                sid,
                "evaluation_class_not_qa_only",
                f"Supplement class {sc!r} requires qa_only, not {use!r}.",
            )
        )

    return violations


def check_transition(current_use: str, target_use: str) -> GatingViolation | None:
    """Check if a downstream-use transition is allowed.

    Returns a ``GatingViolation`` if the transition is forbidden, else ``None``.
    """
    if (current_use, target_use) in _FORBIDDEN_TRANSITIONS:
        return GatingViolation(
            "",
            "forbidden_transition",
            f"Cannot transition from {current_use!r} to {target_use!r}.",
        )
    return None


# ---------------------------------------------------------------------------
# Source Registry
# ---------------------------------------------------------------------------


class SourceRegistry:
    """Canonical, governed registry of all source materials.

    The registry consolidates batch manifests and individual source entries into
    a single queryable store.  Every mutation is validated against governance
    gating rules before being committed.

    Typical usage::

        registry = SourceRegistry()
        registry.ingest_batch_manifest(manifest_path)
        results = registry.query(allowed_downstream_use="abstraction_only")
    """

    def __init__(self) -> None:
        self._entries: dict[str, SourceEntry] = {}
        self._violations: list[GatingViolation] = []
        self._history: list[dict[str, Any]] = []

    # --- ingest ---

    def register(self, data: dict[str, Any]) -> SourceEntry:
        """Register a single source entry, enforcing governance rules."""
        entry = SourceEntry(data)
        violations = validate_downstream_use(entry)
        if violations:
            self._violations.extend(violations)
            raise ValueError(
                f"Cannot register source {entry.source_id!r}: "
                + "; ".join(v.detail for v in violations)
            )
        self._entries[entry.source_id] = entry
        self._history.append(
            {
                "action": "register",
                "source_id": entry.source_id,
                "timestamp": _now_iso(),
            }
        )
        return entry

    def ingest_batch_manifest(self, manifest_path: Path) -> list[SourceEntry]:
        """Ingest all sources from a batch manifest JSON file.

        Reads ``sources_handled`` from the manifest and registers each source.
        """
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        sources = manifest.get("sources_handled", [])
        entries: list[SourceEntry] = []
        for src in sources:
            # Ensure required fields have at least defaults
            src.setdefault("license_status", "unknown")
            src.setdefault("allowed_downstream_use", "abstraction_only")
            try:
                entry = self.register(src)
                entries.append(entry)
            except ValueError:
                continue  # violations already recorded
        return entries

    def ingest_manifest_dict(self, manifest: dict[str, Any]) -> list[SourceEntry]:
        """Ingest sources from a manifest dict (in-memory)."""
        sources = manifest.get("sources_handled", [])
        entries: list[SourceEntry] = []
        for src in sources:
            src.setdefault("license_status", "unknown")
            src.setdefault("allowed_downstream_use", "abstraction_only")
            try:
                entry = self.register(src)
                entries.append(entry)
            except ValueError:
                continue
        return entries

    # --- query ---

    def get(self, source_id: str) -> SourceEntry | None:
        """Retrieve a source entry by ID."""
        return self._entries.get(source_id)

    def __contains__(self, source_id: str) -> bool:
        return source_id in self._entries

    def __len__(self) -> int:
        return len(self._entries)

    def all_entries(self) -> list[SourceEntry]:
        """Return all registered source entries."""
        return list(self._entries.values())

    def query(
        self,
        *,
        allowed_downstream_use: str | None = None,
        license_status: str | None = None,
        supplement_class: str | None = None,
        requires_human_review: bool | None = None,
        source_name_contains: str | None = None,
    ) -> list[SourceEntry]:
        """Query sources with optional filters.

        All supplied filters are AND-ed together.
        """
        results: list[SourceEntry] = []
        for entry in self._entries.values():
            if (
                allowed_downstream_use is not None
                and entry.allowed_downstream_use != allowed_downstream_use
            ):
                continue
            if license_status is not None and entry.license_status != license_status:
                continue
            if supplement_class is not None and entry.supplement_class != supplement_class:
                continue
            if (
                requires_human_review is not None
                and entry.requires_human_review != requires_human_review
            ):
                continue
            if (
                source_name_contains is not None
                and source_name_contains.lower() not in entry.source_name.lower()
            ):
                continue
            results.append(entry)
        return results

    # --- governance ---

    @property
    def violations(self) -> list[GatingViolation]:
        """Return all gating violations encountered during registration."""
        return list(self._violations)

    def validate_all(self) -> list[GatingViolation]:
        """Re-validate every registered entry against governance rules."""
        all_violations: list[GatingViolation] = []
        for entry in self._entries.values():
            all_violations.extend(validate_downstream_use(entry))
        return all_violations

    @property
    def history(self) -> list[dict[str, Any]]:
        """Return the registry mutation history for audit."""
        return list(self._history)

    # --- export ---

    def export_registry(self) -> dict[str, Any]:
        """Export the full registry as a serializable dict."""
        return {
            "registry_id": "source-intelligence-registry",
            "version": "v1.0",
            "exported_at": _now_iso(),
            "entry_count": len(self._entries),
            "entries": [e.to_dict() for e in self._entries.values()],
            "violation_count": len(self._violations),
            "violations": [v.to_dict() for v in self._violations],
        }

    def save(self, path: Path) -> Path:
        """Persist the registry to a JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.export_registry(), indent=2, sort_keys=False),
            encoding="utf-8",
        )
        return path

    @classmethod
    def load(cls, path: Path) -> SourceRegistry:
        """Load a previously saved registry."""
        data = json.loads(path.read_text(encoding="utf-8"))
        registry = cls()
        for entry_data in data.get("entries", []):
            try:
                registry.register(entry_data)
            except ValueError:
                continue
        return registry
