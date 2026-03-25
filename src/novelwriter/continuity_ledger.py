"""Continuity Ledger 2.0 – validated writes, versioning, and narrative-present gating.

Provides structured tracking of character locations, knowledge, object custody,
relationships, obligations, timeline events, reveals, and conflicts across scenes.
All mutations go through a propose → validate → commit pipeline with anti-poisoning
checks that prevent future-state leakage and contradictory entries.
"""

from __future__ import annotations

import re
import secrets
from datetime import date, datetime, timezone
from typing import Optional

from novelwriter.artifacts import (
    LedgerEntry,
    LedgerUpdateCandidate,
    LedgerVersion,
)
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    ContinuityLedger,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_STABLE_ID_RE = re.compile(r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$")

VALID_ENTRY_TYPES: set[str] = {
    "location",
    "knowledge",
    "custody",
    "relationship",
    "obligation",
    "timeline",
    "reveal",
    "conflict",
    "emotional",
    "world_rule",
    "completion",
}

_MAX_VALUE_LENGTH = 4000

# ---------------------------------------------------------------------------
# Helpers (same pattern as orchestrator.py)
# ---------------------------------------------------------------------------


def _make_id(prefix: str) -> str:
    """Generate an artifact ID with the given prefix and a random hex suffix."""
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _now_iso() -> str:
    """Return the current UTC time as an ISO-8601 string."""
    return datetime.now(tz=timezone.utc).isoformat()


def _make_metadata(artifact_id: str, artifact_type: str, summary: str) -> BaseMetadata:
    """Create a standard BaseMetadata instance for ledger artifacts."""
    today = date.today()
    return BaseMetadata(
        id=artifact_id,
        type=artifact_type,
        status=ArtifactStatus.active,
        version="v1.0",
        created=today,
        updated=today,
        depends_on=[],
        tags=[artifact_type],
        provenance=Provenance(
            source=ProvenanceSource.generated,
            rights=ProvenanceRights.owned,
        ),
        summary=summary,
    )


# ---------------------------------------------------------------------------
# LedgerValidator
# ---------------------------------------------------------------------------


class LedgerValidator:
    """Validates proposed ledger entries against anti-poisoning and consistency rules."""

    def validate_entries(
        self,
        existing: list[LedgerEntry],
        proposed: list[LedgerEntry],
    ) -> tuple[bool, list[str]]:
        """Check proposed entries for:
        - ID format validity
        - No duplicate scene+entity+key combos within the proposal
        - No direct contradictions with validated entries
        - Reasonable value lengths
        Returns (all_valid, list of issues).
        """
        issues: list[str] = []

        # Build lookup of existing validated entries keyed by (entity_id, key)
        validated_map: dict[tuple[str, str], LedgerEntry] = {}
        for entry in existing:
            if entry.validated:
                validated_map[(entry.entity_id, entry.key)] = entry

        seen_combos: set[tuple[str, str, str]] = set()

        for entry in proposed:
            # ID format check
            if not _STABLE_ID_RE.match(entry.entry_id):
                issues.append(
                    f"Entry '{entry.entry_id}' has an invalid ID format "
                    f"(must match {_STABLE_ID_RE.pattern})."
                )

            # Entity ID format check
            if not _STABLE_ID_RE.match(entry.entity_id):
                issues.append(
                    f"Entity ID '{entry.entity_id}' on entry '{entry.entry_id}' "
                    f"does not follow the stable ID pattern."
                )

            # Entry type check
            if entry.entry_type not in VALID_ENTRY_TYPES:
                issues.append(
                    f"Entry '{entry.entry_id}' has unknown entry_type "
                    f"'{entry.entry_type}'."
                )

            # Value length check
            if len(entry.value) > _MAX_VALUE_LENGTH:
                issues.append(
                    f"Entry '{entry.entry_id}' value exceeds maximum length "
                    f"({len(entry.value)} > {_MAX_VALUE_LENGTH})."
                )

            # Duplicate scene+entity+key within this proposal
            combo = (entry.scene_ref, entry.entity_id, entry.key)
            if combo in seen_combos:
                issues.append(
                    f"Duplicate scene+entity+key combo in proposal: "
                    f"scene={entry.scene_ref}, entity={entry.entity_id}, "
                    f"key={entry.key}."
                )
            seen_combos.add(combo)

            # Contradiction check against existing validated entries
            existing_entry = validated_map.get((entry.entity_id, entry.key))
            if existing_entry is not None:
                if (
                    existing_entry.value != entry.value
                    and existing_entry.scene_ref == entry.scene_ref
                ):
                    issues.append(
                        f"Contradiction: entry '{entry.entry_id}' sets "
                        f"{entry.entity_id}.{entry.key}='{entry.value}' but "
                        f"validated entry '{existing_entry.entry_id}' already "
                        f"records '{existing_entry.value}' for the same scene."
                    )

        return (len(issues) == 0, issues)


# ---------------------------------------------------------------------------
# NarrativePresentGate
# ---------------------------------------------------------------------------


class NarrativePresentGate:
    """Enforces narrative-present gating so drafting nodes can't see future state."""

    def __init__(self, scene_order: list[str]) -> None:
        """scene_order is the canonical ordered list of all scene IDs."""
        self._scene_order = list(scene_order)
        self._index_map: dict[str, int] = {
            sid: idx for idx, sid in enumerate(self._scene_order)
        }

    def _cutoff_index(self, current_scene: str) -> Optional[int]:
        """Return the index of *current_scene* in the order, or None if unknown."""
        return self._index_map.get(current_scene)

    def filter_entries(
        self, entries: list[LedgerEntry], current_scene: str
    ) -> list[LedgerEntry]:
        """Return only entries from scenes at or before *current_scene* in the order."""
        cutoff = self._cutoff_index(current_scene)
        if cutoff is None:
            return []
        result: list[LedgerEntry] = []
        for entry in entries:
            entry_idx = self._index_map.get(entry.scene_ref)
            if entry_idx is not None and entry_idx <= cutoff:
                result.append(entry)
        return result

    def filter_artifacts(
        self,
        artifact_ids: list[str],
        artifact_scene_map: dict[str, str],
        current_scene: str,
    ) -> list[str]:
        """Filter artifact IDs to only those associated with scenes up to current."""
        cutoff = self._cutoff_index(current_scene)
        if cutoff is None:
            return []
        result: list[str] = []
        for aid in artifact_ids:
            scene_id = artifact_scene_map.get(aid)
            if scene_id is not None:
                scene_idx = self._index_map.get(scene_id)
                if scene_idx is not None and scene_idx <= cutoff:
                    result.append(aid)
        return result


# ---------------------------------------------------------------------------
# ContinuityLedgerV2
# ---------------------------------------------------------------------------


class ContinuityLedgerV2:
    """Upgraded continuity ledger with validated writes, versioning, and gating."""

    def __init__(self, ledger_id: str, spec_id: str) -> None:
        self._ledger_id = ledger_id
        self._spec_id = spec_id
        self._entries: list[LedgerEntry] = []
        self._version: int = 0
        self._last_scene_processed: str = ""
        self._last_chapter_processed: str = ""
        self._validator = LedgerValidator()
        self._committed_candidates: set[str] = set()

    # -- properties ----------------------------------------------------------

    @property
    def current_version(self) -> int:
        return self._version

    @property
    def entry_count(self) -> int:
        return len(self._entries)

    # -- query helpers -------------------------------------------------------

    def get_entries_by_type(self, entry_type: str) -> list[LedgerEntry]:
        return [e for e in self._entries if e.entry_type == entry_type]

    def get_entries_for_entity(self, entity_id: str) -> list[LedgerEntry]:
        return [e for e in self._entries if e.entity_id == entity_id]

    def get_entries_up_to_scene(
        self, scene_ref: str, scene_order: list[str]
    ) -> list[LedgerEntry]:
        """Narrative-present gating: only return entries from scenes up to and
        including *scene_ref*.  *scene_order* is an ordered list of scene IDs."""
        gate = NarrativePresentGate(scene_order)
        return gate.filter_entries(self._entries, scene_ref)

    # -- mutation pipeline ---------------------------------------------------

    def propose_update(
        self,
        source_scene_id: str,
        proposed_entries: list[dict],
        extraction_confidence: float = 0.8,
    ) -> LedgerUpdateCandidate:
        """Create a candidate update from a verified scene draft.  Does NOT commit."""
        candidate_id = _make_id("CAND")
        entries: list[LedgerEntry] = []
        for raw in proposed_entries:
            entry = LedgerEntry(
                entry_id=raw.get("entry_id", _make_id("LE")),
                entry_type=raw.get("entry_type", "knowledge"),
                entity_id=raw.get("entity_id", "UNKNOWN"),
                key=raw.get("key", ""),
                value=raw.get("value", ""),
                scene_ref=raw.get("scene_ref", source_scene_id),
                chapter_ref=raw.get("chapter_ref", ""),
                version=self._version + 1,
                supersedes=raw.get("supersedes"),
                validated=False,
            )
            entries.append(entry)

        return LedgerUpdateCandidate(
            candidate_id=candidate_id,
            source_scene_id=source_scene_id,
            proposed_entries=entries,
            extraction_confidence=extraction_confidence,
            validated=False,
            validation_notes="",
        )

    def validate_candidate(
        self, candidate: LedgerUpdateCandidate
    ) -> tuple[bool, list[str]]:
        """Validate a candidate update against anti-poisoning rules.

        Returns (is_valid, list of validation notes).
        """
        is_valid, issues = self._validator.validate_entries(
            self._entries, candidate.proposed_entries
        )
        notes_text = "; ".join(issues) if issues else "OK"
        # Mutate candidate in-place to record validation result
        candidate.validated = is_valid
        candidate.validation_notes = notes_text
        return is_valid, issues

    def commit_update(self, candidate: LedgerUpdateCandidate) -> LedgerVersion:
        """Commit a validated candidate update.  Increments version.

        Raises ValueError if candidate was not successfully validated.
        """
        if not candidate.validated:
            raise ValueError(
                f"Candidate '{candidate.candidate_id}' has not passed validation. "
                "Call validate_candidate() first and resolve any issues."
            )
        if candidate.candidate_id in self._committed_candidates:
            raise ValueError(
                f"Candidate '{candidate.candidate_id}' has already been committed."
            )

        self._version += 1

        # Mark each entry as validated and stamp with the new version
        committed_entries: list[LedgerEntry] = []
        for entry in candidate.proposed_entries:
            stamped = entry.model_copy(
                update={"validated": True, "version": self._version}
            )
            committed_entries.append(stamped)

        self._entries.extend(committed_entries)
        self._committed_candidates.add(candidate.candidate_id)

        if committed_entries:
            last = committed_entries[-1]
            self._last_scene_processed = last.scene_ref
            self._last_chapter_processed = last.chapter_ref

        return self.snapshot()

    # -- snapshot ------------------------------------------------------------

    def snapshot(self) -> LedgerVersion:
        """Return a LedgerVersion snapshot of current state."""
        meta = _make_metadata(
            artifact_id=self._ledger_id,
            artifact_type="continuity_ledger",
            summary=f"Ledger v{self._version} – {len(self._entries)} entries",
        )
        return LedgerVersion(
            metadata=meta,
            ledger_id=self._ledger_id,
            version=self._version,
            entries=list(self._entries),
            entry_count=len(self._entries),
            last_scene_processed=self._last_scene_processed,
            last_chapter_processed=self._last_chapter_processed,
        )

    # -- convenience state views ---------------------------------------------

    def _latest_by_entity_key(
        self, entry_type: str
    ) -> dict[tuple[str, str], LedgerEntry]:
        """Return the highest-version validated entry per (entity_id, key)."""
        best: dict[tuple[str, str], LedgerEntry] = {}
        for e in self._entries:
            if e.entry_type != entry_type or not e.validated:
                continue
            k = (e.entity_id, e.key)
            if k not in best or e.version > best[k].version:
                best[k] = e
        return best

    def get_character_locations(self) -> dict[str, str]:
        """Return latest location for each character entity."""
        latest = self._latest_by_entity_key("location")
        result: dict[str, str] = {}
        for (entity_id, _key), entry in latest.items():
            result[entity_id] = entry.value
        return result

    def get_character_knowledge(self) -> dict[str, list[str]]:
        """Return knowledge entries grouped by character."""
        result: dict[str, list[str]] = {}
        for e in self._entries:
            if e.entry_type == "knowledge" and e.validated:
                result.setdefault(e.entity_id, []).append(
                    f"{e.key}: {e.value}"
                )
        return result

    def get_object_custody(self) -> dict[str, str]:
        """Return current holder for each tracked object."""
        latest = self._latest_by_entity_key("custody")
        result: dict[str, str] = {}
        for (entity_id, _key), entry in latest.items():
            result[entity_id] = entry.value
        return result

    def get_unresolved_obligations(self) -> list[LedgerEntry]:
        """Return obligation entries not yet resolved (no completion entry)."""
        completed_keys: set[tuple[str, str]] = set()
        for e in self._entries:
            if e.entry_type == "completion" and e.validated:
                completed_keys.add((e.entity_id, e.key))

        return [
            e
            for e in self._entries
            if e.entry_type == "obligation"
            and e.validated
            and (e.entity_id, e.key) not in completed_keys
        ]

    def get_relationship_state(self) -> list[LedgerEntry]:
        """Return current relationship entries (latest version per entity+key)."""
        latest = self._latest_by_entity_key("relationship")
        return list(latest.values())

    def get_timeline(self) -> list[LedgerEntry]:
        """Return timeline entries in insertion order."""
        return [
            e for e in self._entries if e.entry_type == "timeline" and e.validated
        ]

    def get_reveal_status(self) -> list[LedgerEntry]:
        """Return reveal tracking entries."""
        return [
            e for e in self._entries if e.entry_type == "reveal" and e.validated
        ]

    def get_active_conflicts(self) -> list[LedgerEntry]:
        """Return active conflict entries (not resolved by a completion entry)."""
        resolved_keys: set[tuple[str, str]] = set()
        for e in self._entries:
            if e.entry_type == "completion" and e.validated:
                resolved_keys.add((e.entity_id, e.key))

        return [
            e
            for e in self._entries
            if e.entry_type == "conflict"
            and e.validated
            and (e.entity_id, e.key) not in resolved_keys
        ]
