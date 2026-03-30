"""Production retrieval engine for the Source Intelligence and Retrieval layer.

Provides real, queryable retrieval over the source/evidence layer — JSONL record
stores produced by the batch normalizers.  Supports filtering by record type,
pack family, confidence threshold, downstream-use class, and free-text search
across payloads.

Integrates with :class:`~novelwriter.source_registry.SourceRegistry` for
provenance-governed access and with the context engine's ``retrieved`` source
type for downstream pipeline consumption.
"""

from __future__ import annotations

import gzip
import json
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from novelwriter.source_registry import (
    SourceRegistry,
)

# ---------------------------------------------------------------------------
# Record types organised by output layer
# ---------------------------------------------------------------------------

RAW_LAYER_TYPES = frozenset(
    {
        "raw_book_record",
        "raw_book_chunk",
        "raw_scene_record",
        "raw_relation_record",
        "raw_summary_record",
        "raw_metadata_record",
        "raw_dialogue_turn",
        "raw_persona_record",
        "raw_voice_example_record",
        "raw_pattern_example_record",
        "raw_graph_node",
        "raw_graph_edge",
    }
)

EVIDENCE_LAYER_TYPES = frozenset(
    {
        "scene_function_candidate",
        "scene_diction_signal",
        "scene_syntax_signal",
        "scene_sensory_signal",
        "scene_move_pattern_candidate",
        "semantic_relation_candidate",
        "character_voice_candidate",
        "voice_pack_candidate",
        "phrase_pattern_candidate",
        "persona_archetype_candidate",
        "graph_node_candidate",
        "graph_edge_candidate",
    }
)

EVALUATION_LAYER_TYPES = frozenset(
    {
        "continuity_eval_case",
        "dialogue_summary_benchmark",
        "story_comprehension_benchmark",
    }
)

ALL_KNOWN_TYPES = RAW_LAYER_TYPES | EVIDENCE_LAYER_TYPES | EVALUATION_LAYER_TYPES

# ---------------------------------------------------------------------------
# Record store — loads JSONL / JSONL.gz files into an in-memory index
# ---------------------------------------------------------------------------


class EvidenceRecord:
    """Wrapper around a single evidence/source record from JSONL output."""

    __slots__ = ("_data",)

    def __init__(self, data: dict[str, Any]) -> None:
        self._data = data

    @property
    def record_type(self) -> str:
        return self._data.get("record_type", "")

    @property
    def record_id(self) -> str:
        return self._data.get("record_id", "")

    @property
    def source_id(self) -> str:
        return self._data.get("source_id", "")

    @property
    def allowed_downstream_use(self) -> str:
        return self._data.get("allowed_downstream_use", "")

    @property
    def target_pack_family(self) -> str:
        return self._data.get("target_pack_family", "")

    @property
    def extraction_confidence(self) -> float:
        return float(self._data.get("extraction_confidence", 0.0))

    @property
    def requires_human_review(self) -> bool:
        return bool(self._data.get("requires_human_review", False))

    @property
    def evidence_role(self) -> str:
        return self._data.get("evidence_role", "")

    @property
    def raw_payload(self) -> dict[str, Any]:
        return self._data.get("raw_payload", {})

    def to_dict(self) -> dict[str, Any]:
        return dict(self._data)

    def __repr__(self) -> str:
        return f"EvidenceRecord(type={self.record_type!r}, " f"id={self.record_id!r})"


# ---------------------------------------------------------------------------
# JSONL file reader (plain + gzip)
# ---------------------------------------------------------------------------


def _iter_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    """Yield parsed JSON objects from a JSONL or JSONL.gz file."""
    if path.suffixes[-2:] == [".jsonl", ".gz"] or path.name.endswith(".jsonl.gz"):
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    yield json.loads(line)
    elif path.suffix == ".jsonl":
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    yield json.loads(line)


def _load_json(path: Path) -> Any:
    """Load a JSON file (plain or gzip)."""
    if path.name.endswith(".json.gz"):
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Record Store
# ---------------------------------------------------------------------------


class RecordStore:
    """In-memory store for evidence/source records loaded from JSONL files."""

    def __init__(self) -> None:
        self._records: list[EvidenceRecord] = []
        self._index_by_type: dict[str, list[int]] = {}
        self._index_by_source: dict[str, list[int]] = {}
        self._index_by_family: dict[str, list[int]] = {}
        self._loaded_files: list[str] = []

    @property
    def record_count(self) -> int:
        return len(self._records)

    @property
    def loaded_files(self) -> list[str]:
        return list(self._loaded_files)

    def load_jsonl(self, path: Path) -> int:
        """Load records from a JSONL (or .jsonl.gz) file. Returns count loaded."""
        count = 0
        for raw in _iter_jsonl(path):
            idx = len(self._records)
            rec = EvidenceRecord(raw)
            self._records.append(rec)
            self._index_by_type.setdefault(rec.record_type, []).append(idx)
            if rec.source_id:
                self._index_by_source.setdefault(rec.source_id, []).append(idx)
            if rec.target_pack_family:
                self._index_by_family.setdefault(rec.target_pack_family, []).append(idx)
            count += 1
        self._loaded_files.append(str(path))
        return count

    def load_directory(self, directory: Path, *, recursive: bool = True) -> int:
        """Load all JSONL files from a directory. Returns total count loaded."""
        total = 0
        pattern = "**/*.jsonl*" if recursive else "*.jsonl*"
        for fp in sorted(directory.glob(pattern)):
            if fp.is_file():
                total += self.load_jsonl(fp)
        return total

    def load_synthesis_bundle(self, path: Path) -> list[dict[str, Any]]:
        """Load a synthesis bundle JSON file and return its entries."""
        data = _load_json(path)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return [data]
        return []

    # --- retrieval ---

    def all_records(self) -> list[EvidenceRecord]:
        return list(self._records)

    def by_type(self, record_type: str) -> list[EvidenceRecord]:
        """Retrieve all records of a given type."""
        indices = self._index_by_type.get(record_type, [])
        return [self._records[i] for i in indices]

    def by_source(self, source_id: str) -> list[EvidenceRecord]:
        """Retrieve all records from a given source."""
        indices = self._index_by_source.get(source_id, [])
        return [self._records[i] for i in indices]

    def by_pack_family(self, family: str) -> list[EvidenceRecord]:
        """Retrieve all records targeting a given pack family."""
        indices = self._index_by_family.get(family, [])
        return [self._records[i] for i in indices]

    @property
    def record_types(self) -> list[str]:
        return sorted(self._index_by_type.keys())

    @property
    def source_ids(self) -> list[str]:
        return sorted(self._index_by_source.keys())

    @property
    def pack_families(self) -> list[str]:
        return sorted(self._index_by_family.keys())

    def query(
        self,
        *,
        record_type: str | None = None,
        source_id: str | None = None,
        pack_family: str | None = None,
        min_confidence: float | None = None,
        max_confidence: float | None = None,
        allowed_downstream_use: str | None = None,
        requires_human_review: bool | None = None,
        evidence_role: str | None = None,
        payload_contains: str | None = None,
        limit: int | None = None,
    ) -> list[EvidenceRecord]:
        """Query records with composable filters (all AND-ed).

        Parameters
        ----------
        record_type : str, optional
            Filter by record type.
        source_id : str, optional
            Filter by source ID.
        pack_family : str, optional
            Filter by target pack family.
        min_confidence : float, optional
            Minimum extraction confidence (inclusive).
        max_confidence : float, optional
            Maximum extraction confidence (inclusive).
        allowed_downstream_use : str, optional
            Filter by downstream-use class.
        requires_human_review : bool, optional
            Filter by human-review requirement.
        evidence_role : str, optional
            Filter by evidence role.
        payload_contains : str, optional
            Free-text search within serialised raw_payload.
        limit : int, optional
            Maximum number of results to return.
        """
        # Start with narrowest indexed set
        if record_type is not None:
            candidates = self.by_type(record_type)
        elif source_id is not None:
            candidates = self.by_source(source_id)
        elif pack_family is not None:
            candidates = self.by_pack_family(pack_family)
        else:
            candidates = self._records

        results: list[EvidenceRecord] = []
        payload_needle = payload_contains.lower() if payload_contains else None

        for rec in candidates:
            if record_type is not None and rec.record_type != record_type:
                continue
            if source_id is not None and rec.source_id != source_id:
                continue
            if pack_family is not None and rec.target_pack_family != pack_family:
                continue
            if min_confidence is not None and rec.extraction_confidence < min_confidence:
                continue
            if max_confidence is not None and rec.extraction_confidence > max_confidence:
                continue
            if (
                allowed_downstream_use is not None
                and rec.allowed_downstream_use != allowed_downstream_use
            ):
                continue
            if (
                requires_human_review is not None
                and rec.requires_human_review != requires_human_review
            ):
                continue
            if evidence_role is not None and rec.evidence_role != evidence_role:
                continue
            if payload_needle is not None:
                serialised = json.dumps(rec.raw_payload).lower()
                if payload_needle not in serialised:
                    continue
            results.append(rec)
            if limit is not None and len(results) >= limit:
                break

        return results

    def stats(self) -> dict[str, Any]:
        """Return summary statistics for the loaded record store."""
        type_counts = {k: len(v) for k, v in self._index_by_type.items()}
        family_counts = {k: len(v) for k, v in self._index_by_family.items()}
        return {
            "total_records": len(self._records),
            "loaded_files": len(self._loaded_files),
            "record_type_counts": type_counts,
            "pack_family_counts": family_counts,
            "source_count": len(self._index_by_source),
        }


# ---------------------------------------------------------------------------
# SourceRetriever — governed retrieval with registry integration
# ---------------------------------------------------------------------------


class RetrievalResult:
    """A retrieval result that bundles records with provenance metadata."""

    __slots__ = ("records", "query_params", "source_governance", "retrieved_at")

    def __init__(
        self,
        records: list[EvidenceRecord],
        query_params: dict[str, Any],
        source_governance: dict[str, Any],
    ) -> None:
        self.records = records
        self.query_params = query_params
        self.source_governance = source_governance
        self.retrieved_at = datetime.now(tz=UTC).isoformat()

    @property
    def count(self) -> int:
        return len(self.records)

    def to_dict(self) -> dict[str, Any]:
        return {
            "retrieved_at": self.retrieved_at,
            "query_params": self.query_params,
            "result_count": self.count,
            "source_governance": self.source_governance,
            "records": [r.to_dict() for r in self.records],
        }


class SourceRetriever:
    """Governed source retrieval engine.

    Combines :class:`RecordStore` (evidence records) with
    :class:`~novelwriter.source_registry.SourceRegistry` (governance) to
    provide retrieval that respects provenance, rights, and downstream-use
    gating rules.

    Typical usage::

        retriever = SourceRetriever(registry, store)
        result = retriever.retrieve(
            record_type="scene_function_candidate",
            min_confidence=0.7,
        )
        for rec in result.records:
            print(rec.record_id, rec.extraction_confidence)
    """

    def __init__(
        self,
        registry: SourceRegistry,
        store: RecordStore,
    ) -> None:
        self.registry = registry
        self.store = store

    def retrieve(
        self,
        *,
        record_type: str | None = None,
        source_id: str | None = None,
        pack_family: str | None = None,
        min_confidence: float | None = None,
        max_confidence: float | None = None,
        allowed_downstream_use: str | None = None,
        requires_human_review: bool | None = None,
        evidence_role: str | None = None,
        payload_contains: str | None = None,
        limit: int | None = None,
        exclude_quarantined: bool = True,
    ) -> RetrievalResult:
        """Retrieve records with governance-aware filtering.

        By default, quarantined and do_not_use_for_generation sources are
        excluded.  This can be overridden for audit/inspection purposes.
        """
        raw_results = self.store.query(
            record_type=record_type,
            source_id=source_id,
            pack_family=pack_family,
            min_confidence=min_confidence,
            max_confidence=max_confidence,
            allowed_downstream_use=allowed_downstream_use,
            requires_human_review=requires_human_review,
            evidence_role=evidence_role,
            payload_contains=payload_contains,
            limit=None,  # apply limit after governance filter
        )

        # Apply governance filter
        governed: list[EvidenceRecord] = []
        blocked_count = 0
        for rec in raw_results:
            if exclude_quarantined and rec.allowed_downstream_use in (
                "quarantined",
                "do_not_use_for_generation",
            ):
                blocked_count += 1
                continue
            # Check registry-level gating if source is registered
            reg_entry = self.registry.get(rec.source_id)
            if reg_entry and exclude_quarantined:
                if reg_entry.allowed_downstream_use in (
                    "quarantined",
                    "do_not_use_for_generation",
                ):
                    blocked_count += 1
                    continue
            governed.append(rec)
            if limit is not None and len(governed) >= limit:
                break

        governance_info = {
            "total_candidates": len(raw_results),
            "blocked_by_governance": blocked_count,
            "returned": len(governed),
            "exclude_quarantined": exclude_quarantined,
        }

        query_params = {
            k: v
            for k, v in {
                "record_type": record_type,
                "source_id": source_id,
                "pack_family": pack_family,
                "min_confidence": min_confidence,
                "max_confidence": max_confidence,
                "allowed_downstream_use": allowed_downstream_use,
                "requires_human_review": requires_human_review,
                "evidence_role": evidence_role,
                "payload_contains": payload_contains,
                "limit": limit,
            }.items()
            if v is not None
        }

        return RetrievalResult(governed, query_params, governance_info)

    def retrieve_for_pack(
        self,
        pack_family: str,
        *,
        min_confidence: float = 0.5,
        exclude_review_pending: bool = False,
    ) -> RetrievalResult:
        """Retrieve evidence records targeting a specific pack family.

        Convenience method for pack-authoring workflows.
        """
        return self.retrieve(
            pack_family=pack_family,
            min_confidence=min_confidence,
            requires_human_review=False if exclude_review_pending else None,
        )

    def retrieve_for_context(
        self,
        *,
        record_type: str | None = None,
        pack_family: str | None = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Retrieve records formatted for the context engine's ``retrieved`` source.

        Returns dicts ready to be wrapped as ``ContextEntry`` objects.
        """
        result = self.retrieve(
            record_type=record_type,
            pack_family=pack_family,
            limit=limit,
        )
        context_entries: list[dict[str, Any]] = []
        for rec in result.records:
            context_entries.append(
                {
                    "artifact_id": rec.record_id,
                    "content_key": f"{rec.record_type}:{rec.record_id}",
                    "priority": min(10, max(1, int(rec.extraction_confidence * 10))),
                    "token_estimate": _estimate_tokens(rec),
                    "rationale": (
                        f"Retrieved {rec.record_type} from source {rec.source_id} "
                        f"(confidence={rec.extraction_confidence:.2f})"
                    ),
                    "source": "retrieved",
                }
            )
        return context_entries


def _estimate_tokens(rec: EvidenceRecord) -> int:
    """Rough token estimate for a record payload."""
    payload_str = json.dumps(rec.raw_payload)
    return max(50, len(payload_str) // 4)


# ---------------------------------------------------------------------------
# Convenience: load an entire batch output tree
# ---------------------------------------------------------------------------


def load_batch_outputs(
    batch_dir: Path,
    registry: SourceRegistry | None = None,
) -> tuple[SourceRegistry, RecordStore]:
    """Load all outputs from a batch directory into a registry + record store.

    Expects the batch directory to contain:
    - ``batch_manifest.json`` (or ``production_manifest.json``)
    - ``outputs/`` with ``raw_normalized/``, ``evidence/``, ``evaluation/``,
      ``synthesis/`` subdirectories containing JSONL files.

    Returns ``(registry, store)`` tuple.
    """
    if registry is None:
        registry = SourceRegistry()

    # Ingest manifest
    for manifest_name in ("batch_manifest.json", "production_manifest.json"):
        manifest_path = batch_dir / manifest_name
        if manifest_path.exists():
            registry.ingest_batch_manifest(manifest_path)

    # Load records from output layers
    store = RecordStore()
    outputs_dir = batch_dir / "outputs"
    if outputs_dir.is_dir():
        store.load_directory(outputs_dir)

    # Also check for normalized/ evidence/ bundles/ at top level (character dialogue pattern)
    for subdir_name in ("normalized", "evidence", "bundles"):
        subdir = batch_dir / subdir_name
        if subdir.is_dir():
            store.load_directory(subdir)

    return registry, store
