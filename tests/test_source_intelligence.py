"""Tests for the Source Intelligence and Retrieval layer.

Covers:
- SourceRegistry: registration, governance validation, query, persistence
- SourceRetrieval: record loading, querying, governed retrieval
- PromotionPipeline: intake, review, promotion, canonicalization
- Integration: end-to-end batch loading → retrieval → promotion
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

from novelwriter.source_promotion import (
    PromotionPipeline,
    PromotionRecord,
)
from novelwriter.source_registry import (
    SourceEntry,
    SourceRegistry,
    check_transition,
    validate_downstream_use,
)
from novelwriter.source_retrieval import (
    EvidenceRecord,
    RecordStore,
    SourceRetriever,
    load_batch_outputs,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_source(
    source_id: str = "test-source-001",
    source_name: str = "Test Source",
    allowed_downstream_use: str = "abstraction_only",
    license_status: str = "unknown",
    **kwargs: object,
) -> dict:
    base = {
        "source_id": source_id,
        "source_name": source_name,
        "allowed_downstream_use": allowed_downstream_use,
        "license_status": license_status,
    }
    base.update(kwargs)
    return base


def _make_record(
    record_type: str = "scene_function_candidate",
    record_id: str = "rec-001",
    source_id: str = "test-source-001",
    allowed_downstream_use: str = "abstraction_only",
    extraction_confidence: float = 0.75,
    target_pack_family: str = "scene_lexicon_pack",
    evidence_role: str = "function_signal",
    requires_human_review: bool = False,
    raw_payload: dict | None = None,
) -> dict:
    return {
        "record_type": record_type,
        "record_id": record_id,
        "source_id": source_id,
        "allowed_downstream_use": allowed_downstream_use,
        "extraction_confidence": extraction_confidence,
        "target_pack_family": target_pack_family,
        "evidence_role": evidence_role,
        "requires_human_review": requires_human_review,
        "raw_payload": raw_payload or {"function": "investigation", "conf": 0.8},
    }


def _write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")


def _write_jsonl_gz(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")


# ===========================================================================
# SourceRegistry Tests
# ===========================================================================


class TestSourceEntry:
    def test_create_valid_entry(self) -> None:
        data = _make_source()
        entry = SourceEntry(data)
        assert entry.source_id == "test-source-001"
        assert entry.source_name == "Test Source"
        assert entry.allowed_downstream_use == "abstraction_only"
        assert entry.license_status == "unknown"

    def test_missing_required_field_raises(self) -> None:
        with pytest.raises(ValueError, match="missing required fields"):
            SourceEntry({"source_id": "x"})

    def test_invalid_downstream_use_raises(self) -> None:
        with pytest.raises(ValueError, match="Invalid allowed_downstream_use"):
            SourceEntry(_make_source(allowed_downstream_use="invalid_class"))

    def test_to_dict_roundtrip(self) -> None:
        data = _make_source(supplement_class="omnibus_scene_database")
        entry = SourceEntry(data)
        d = entry.to_dict()
        assert d["source_id"] == "test-source-001"
        assert d["supplement_class"] == "omnibus_scene_database"


class TestGatingValidation:
    def test_unknown_license_blocks_direct_ingestion(self) -> None:
        entry = SourceEntry(
            _make_source(
                allowed_downstream_use="direct_structured_ingestion",
                license_status="unknown",
            )
        )
        violations = validate_downstream_use(entry)
        assert len(violations) == 1
        assert violations[0].rule == "unknown_license_direct_use"

    def test_restricted_license_must_be_quarantined(self) -> None:
        entry = SourceEntry(
            _make_source(
                allowed_downstream_use="abstraction_only",
                license_status="restricted",
            )
        )
        violations = validate_downstream_use(entry)
        assert len(violations) == 1
        assert violations[0].rule == "restricted_not_quarantined"

    def test_evaluation_class_must_be_qa_only(self) -> None:
        entry = SourceEntry(
            _make_source(
                allowed_downstream_use="abstraction_only",
                supplement_class="evaluation_fixture",
            )
        )
        violations = validate_downstream_use(entry)
        assert len(violations) == 1
        assert violations[0].rule == "evaluation_class_not_qa_only"

    def test_valid_entry_has_no_violations(self) -> None:
        entry = SourceEntry(_make_source())
        violations = validate_downstream_use(entry)
        assert violations == []

    def test_quarantined_restricted_is_valid(self) -> None:
        entry = SourceEntry(
            _make_source(
                allowed_downstream_use="quarantined",
                license_status="restricted",
            )
        )
        violations = validate_downstream_use(entry)
        assert violations == []


class TestTransitionChecks:
    def test_forbidden_transition_detected(self) -> None:
        v = check_transition("quarantined", "direct_structured_ingestion")
        assert v is not None
        assert v.rule == "forbidden_transition"

    def test_allowed_transition_passes(self) -> None:
        v = check_transition("abstraction_only", "direct_structured_ingestion")
        assert v is None

    def test_qa_to_direct_forbidden(self) -> None:
        v = check_transition("qa_only", "direct_structured_ingestion")
        assert v is not None


class TestSourceRegistry:
    def test_register_and_query(self) -> None:
        reg = SourceRegistry()
        entry = reg.register(_make_source())
        assert "test-source-001" in reg
        assert len(reg) == 1
        assert reg.get("test-source-001") is entry

    def test_register_invalid_source_raises(self) -> None:
        reg = SourceRegistry()
        with pytest.raises(ValueError, match="Cannot register"):
            reg.register(
                _make_source(
                    allowed_downstream_use="direct_structured_ingestion",
                    license_status="unknown",
                )
            )
        assert len(reg) == 0
        assert len(reg.violations) == 1

    def test_query_by_downstream_use(self) -> None:
        reg = SourceRegistry()
        reg.register(_make_source("s1", "Source 1", "abstraction_only"))
        reg.register(
            _make_source("s2", "Source 2", "qa_only", supplement_class="evaluation_fixture")
        )
        results = reg.query(allowed_downstream_use="abstraction_only")
        assert len(results) == 1
        assert results[0].source_id == "s1"

    def test_query_by_name_contains(self) -> None:
        reg = SourceRegistry()
        reg.register(_make_source("s1", "Alpha Book"))
        reg.register(_make_source("s2", "Beta Novel"))
        results = reg.query(source_name_contains="alpha")
        assert len(results) == 1
        assert results[0].source_id == "s1"

    def test_ingest_batch_manifest(self, tmp_path: Path) -> None:
        manifest = {
            "batch_id": "test_batch",
            "sources_handled": [
                _make_source("b1", "Book One"),
                _make_source("b2", "Book Two"),
            ],
        }
        manifest_path = tmp_path / "batch_manifest.json"
        manifest_path.write_text(json.dumps(manifest))
        reg = SourceRegistry()
        entries = reg.ingest_batch_manifest(manifest_path)
        assert len(entries) == 2
        assert len(reg) == 2

    def test_ingest_manifest_skips_invalid(self, tmp_path: Path) -> None:
        manifest = {
            "sources_handled": [
                _make_source("ok1", "OK Source"),
                _make_source(
                    "bad1",
                    "Bad Source",
                    allowed_downstream_use="direct_structured_ingestion",
                    license_status="unknown",
                ),
            ],
        }
        manifest_path = tmp_path / "batch_manifest.json"
        manifest_path.write_text(json.dumps(manifest))
        reg = SourceRegistry()
        entries = reg.ingest_batch_manifest(manifest_path)
        assert len(entries) == 1
        assert entries[0].source_id == "ok1"
        assert len(reg.violations) == 1

    def test_save_and_load(self, tmp_path: Path) -> None:
        reg = SourceRegistry()
        reg.register(_make_source("s1", "Source One"))
        reg.register(_make_source("s2", "Source Two"))
        path = tmp_path / "registry.json"
        reg.save(path)
        assert path.exists()

        loaded = SourceRegistry.load(path)
        assert len(loaded) == 2
        assert "s1" in loaded
        assert "s2" in loaded

    def test_export_registry(self) -> None:
        reg = SourceRegistry()
        reg.register(_make_source())
        export = reg.export_registry()
        assert export["entry_count"] == 1
        assert len(export["entries"]) == 1
        assert export["violation_count"] == 0

    def test_validate_all(self) -> None:
        reg = SourceRegistry()
        reg.register(_make_source("s1", "S1"))
        violations = reg.validate_all()
        assert violations == []

    def test_history_tracking(self) -> None:
        reg = SourceRegistry()
        reg.register(_make_source("s1", "S1"))
        assert len(reg.history) == 1
        assert reg.history[0]["action"] == "register"
        assert reg.history[0]["source_id"] == "s1"


# ===========================================================================
# RecordStore and SourceRetrieval Tests
# ===========================================================================


class TestEvidenceRecord:
    def test_basic_properties(self) -> None:
        data = _make_record()
        rec = EvidenceRecord(data)
        assert rec.record_type == "scene_function_candidate"
        assert rec.record_id == "rec-001"
        assert rec.source_id == "test-source-001"
        assert rec.extraction_confidence == 0.75
        assert rec.target_pack_family == "scene_lexicon_pack"
        assert rec.requires_human_review is False

    def test_to_dict_roundtrip(self) -> None:
        data = _make_record()
        rec = EvidenceRecord(data)
        d = rec.to_dict()
        assert d == data


class TestRecordStore:
    def test_load_jsonl(self, tmp_path: Path) -> None:
        records = [_make_record(record_id=f"rec-{i}") for i in range(5)]
        path = tmp_path / "test.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        count = store.load_jsonl(path)
        assert count == 5
        assert store.record_count == 5

    def test_load_jsonl_gz(self, tmp_path: Path) -> None:
        records = [_make_record(record_id=f"rec-{i}") for i in range(3)]
        path = tmp_path / "test.jsonl.gz"
        _write_jsonl_gz(path, records)
        store = RecordStore()
        count = store.load_jsonl(path)
        assert count == 3

    def test_load_directory(self, tmp_path: Path) -> None:
        subdir = tmp_path / "evidence"
        subdir.mkdir()
        _write_jsonl(
            subdir / "candidates.jsonl",
            [_make_record(record_id=f"a-{i}") for i in range(3)],
        )
        _write_jsonl(
            subdir / "signals.jsonl",
            [
                _make_record(record_id=f"b-{i}", record_type="scene_diction_signal")
                for i in range(2)
            ],
        )
        store = RecordStore()
        count = store.load_directory(tmp_path)
        assert count == 5

    def test_by_type(self, tmp_path: Path) -> None:
        records = [
            _make_record(record_id="r1", record_type="scene_function_candidate"),
            _make_record(record_id="r2", record_type="scene_diction_signal"),
            _make_record(record_id="r3", record_type="scene_function_candidate"),
        ]
        path = tmp_path / "mixed.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)
        candidates = store.by_type("scene_function_candidate")
        assert len(candidates) == 2
        signals = store.by_type("scene_diction_signal")
        assert len(signals) == 1

    def test_by_source(self, tmp_path: Path) -> None:
        records = [
            _make_record(record_id="r1", source_id="src-a"),
            _make_record(record_id="r2", source_id="src-b"),
            _make_record(record_id="r3", source_id="src-a"),
        ]
        path = tmp_path / "sources.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)
        results = store.by_source("src-a")
        assert len(results) == 2

    def test_by_pack_family(self, tmp_path: Path) -> None:
        records = [
            _make_record(record_id="r1", target_pack_family="scene_lexicon_pack"),
            _make_record(record_id="r2", target_pack_family="diction_pack"),
            _make_record(record_id="r3", target_pack_family="scene_lexicon_pack"),
        ]
        path = tmp_path / "families.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)
        results = store.by_pack_family("scene_lexicon_pack")
        assert len(results) == 2

    def test_query_composite(self, tmp_path: Path) -> None:
        records = [
            _make_record(record_id="r1", extraction_confidence=0.9),
            _make_record(record_id="r2", extraction_confidence=0.3),
            _make_record(record_id="r3", extraction_confidence=0.7, requires_human_review=True),
        ]
        path = tmp_path / "query.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)

        # High confidence only
        results = store.query(min_confidence=0.6)
        assert len(results) == 2

        # High confidence without review
        results = store.query(min_confidence=0.6, requires_human_review=False)
        assert len(results) == 1
        assert results[0].record_id == "r1"

    def test_query_payload_contains(self, tmp_path: Path) -> None:
        records = [
            _make_record(record_id="r1", raw_payload={"function": "investigation"}),
            _make_record(record_id="r2", raw_payload={"function": "revelation"}),
        ]
        path = tmp_path / "payload.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)

        results = store.query(payload_contains="investigation")
        assert len(results) == 1
        assert results[0].record_id == "r1"

    def test_query_with_limit(self, tmp_path: Path) -> None:
        records = [_make_record(record_id=f"r-{i}") for i in range(10)]
        path = tmp_path / "limit.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)
        results = store.query(limit=3)
        assert len(results) == 3

    def test_stats(self, tmp_path: Path) -> None:
        records = [
            _make_record(record_id="r1", record_type="scene_function_candidate"),
            _make_record(record_id="r2", record_type="scene_diction_signal"),
        ]
        path = tmp_path / "stats.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)
        s = store.stats()
        assert s["total_records"] == 2
        assert s["loaded_files"] == 1
        assert "scene_function_candidate" in s["record_type_counts"]

    def test_record_types_and_families(self, tmp_path: Path) -> None:
        records = [
            _make_record(record_id="r1", record_type="a", target_pack_family="fam_x"),
            _make_record(record_id="r2", record_type="b", target_pack_family="fam_y"),
        ]
        path = tmp_path / "types.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)
        assert store.record_types == ["a", "b"]
        assert store.pack_families == ["fam_x", "fam_y"]


class TestSourceRetriever:
    def _setup(self, tmp_path: Path) -> tuple[SourceRetriever, RecordStore]:
        reg = SourceRegistry()
        reg.register(_make_source("src-ok", "OK Source"))
        reg.register(
            _make_source("src-qa", "QA Source", "qa_only", supplement_class="evaluation_fixture")
        )

        records = [
            _make_record(record_id="r1", source_id="src-ok", extraction_confidence=0.8),
            _make_record(record_id="r2", source_id="src-ok", extraction_confidence=0.4),
            _make_record(
                record_id="r3",
                source_id="src-qa",
                allowed_downstream_use="qa_only",
                extraction_confidence=0.9,
            ),
        ]
        path = tmp_path / "evidence.jsonl"
        _write_jsonl(path, records)

        store = RecordStore()
        store.load_jsonl(path)
        retriever = SourceRetriever(reg, store)
        return retriever, store

    def test_basic_retrieval(self, tmp_path: Path) -> None:
        retriever, _ = self._setup(tmp_path)
        result = retriever.retrieve()
        assert result.count == 3

    def test_retrieval_excludes_quarantined(self, tmp_path: Path) -> None:
        reg = SourceRegistry()
        reg.register(_make_source("src-ok", "OK"))
        records = [
            _make_record(record_id="r1", source_id="src-ok"),
            _make_record(record_id="r2", source_id="src-ok", allowed_downstream_use="quarantined"),
        ]
        path = tmp_path / "q.jsonl"
        _write_jsonl(path, records)
        store = RecordStore()
        store.load_jsonl(path)
        retriever = SourceRetriever(reg, store)
        result = retriever.retrieve()
        assert result.count == 1
        assert result.source_governance["blocked_by_governance"] == 1

    def test_retrieval_with_confidence_filter(self, tmp_path: Path) -> None:
        retriever, _ = self._setup(tmp_path)
        result = retriever.retrieve(min_confidence=0.7)
        assert result.count == 2  # r1 (0.8) + r3 (0.9)

    def test_retrieve_for_pack(self, tmp_path: Path) -> None:
        retriever, _ = self._setup(tmp_path)
        result = retriever.retrieve_for_pack("scene_lexicon_pack")
        assert all(r.target_pack_family == "scene_lexicon_pack" for r in result.records)

    def test_retrieve_for_context(self, tmp_path: Path) -> None:
        retriever, _ = self._setup(tmp_path)
        entries = retriever.retrieve_for_context(limit=2)
        assert len(entries) == 2
        assert all("artifact_id" in e for e in entries)
        assert all("token_estimate" in e for e in entries)
        assert all(e["source"] == "retrieved" for e in entries)

    def test_retrieval_result_to_dict(self, tmp_path: Path) -> None:
        retriever, _ = self._setup(tmp_path)
        result = retriever.retrieve(limit=1)
        d = result.to_dict()
        assert "retrieved_at" in d
        assert d["result_count"] == 1
        assert "source_governance" in d


class TestLoadBatchOutputs:
    def test_load_batch_with_manifest(self, tmp_path: Path) -> None:
        batch_dir = tmp_path / "batch"
        outputs = batch_dir / "outputs" / "evidence"
        outputs.mkdir(parents=True)
        _write_jsonl(
            outputs / "candidates.jsonl",
            [
                _make_record(record_id="r1", source_id="src-1"),
                _make_record(record_id="r2", source_id="src-1"),
            ],
        )
        manifest = {
            "batch_id": "test",
            "sources_handled": [
                _make_source("src-1", "Source One"),
            ],
        }
        (batch_dir / "batch_manifest.json").write_text(json.dumps(manifest))
        registry, store = load_batch_outputs(batch_dir)
        assert len(registry) == 1
        assert store.record_count == 2

    def test_load_batch_no_manifest(self, tmp_path: Path) -> None:
        batch_dir = tmp_path / "batch"
        outputs = batch_dir / "outputs" / "raw_normalized"
        outputs.mkdir(parents=True)
        _write_jsonl(outputs / "records.jsonl", [_make_record()])
        registry, store = load_batch_outputs(batch_dir)
        assert len(registry) == 0
        assert store.record_count == 1


# ===========================================================================
# PromotionPipeline Tests
# ===========================================================================


class TestPromotionRecord:
    def test_create_from_evidence(self) -> None:
        rec = EvidenceRecord(_make_record())
        promo = PromotionRecord(rec)
        assert promo.tier == "candidate"
        assert promo.review_status == "pending"
        assert len(promo.history) == 1

    def test_to_dict(self) -> None:
        rec = EvidenceRecord(_make_record())
        promo = PromotionRecord(rec)
        d = promo.to_dict()
        assert d["record_id"] == "rec-001"
        assert d["tier"] == "candidate"


class TestPromotionPipeline:
    def _make_pipeline_with_records(self) -> tuple[PromotionPipeline, list[EvidenceRecord]]:
        reg = SourceRegistry()
        reg.register(_make_source("src-1", "Source 1"))
        pipeline = PromotionPipeline(reg)

        records = [
            EvidenceRecord(_make_record(record_id="r1", extraction_confidence=0.8)),
            EvidenceRecord(_make_record(record_id="r2", extraction_confidence=0.3)),
            EvidenceRecord(
                _make_record(
                    record_id="r3",
                    extraction_confidence=0.9,
                    requires_human_review=True,
                )
            ),
        ]
        pipeline.intake(records)
        return pipeline, records

    def test_intake(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        assert pipeline.record_count == 3

    def test_intake_blocks_quarantined(self) -> None:
        reg = SourceRegistry()
        pipeline = PromotionPipeline(reg)
        rec = EvidenceRecord(
            _make_record(
                record_id="q1",
                allowed_downstream_use="quarantined",
            )
        )
        pipeline.intake([rec])
        promo = pipeline.get("q1")
        assert promo is not None
        assert promo.review_status == "blocked"

    def test_intake_flags_review_required(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        promo = pipeline.get("r3")
        assert promo is not None
        assert promo.review_status == "review_required"

    def test_pending_review(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pending = pipeline.pending_review()
        assert len(pending) == 3  # r1=pending, r2=pending, r3=review_required

    def test_approve_and_promote(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.approve("r1", reviewer="editor", notes="Good quality")
        promo = pipeline.get("r1")
        assert promo is not None
        assert promo.tier == "reviewed"
        assert promo.review_status == "approved"
        assert promo.reviewer == "editor"

        # Promote
        pipeline.promote("r1")
        promo = pipeline.get("r1")
        assert promo is not None
        assert promo.tier == "promoted"

    def test_reject(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.reject("r2", reviewer="editor", reason="Low confidence")
        promo = pipeline.get("r2")
        assert promo is not None
        assert promo.review_status == "rejected"
        assert promo.tier == "candidate"

    def test_promote_low_confidence_fails(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.approve("r2", reviewer="editor")
        with pytest.raises(ValueError, match="Cannot promote"):
            pipeline.promote("r2")

    def test_promote_unapproved_fails(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        with pytest.raises(ValueError, match="Cannot promote"):
            pipeline.promote("r1")

    def test_promote_eligible_batch(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.approve("r1", reviewer="editor")
        pipeline.approve("r3", reviewer="editor")
        promoted = pipeline.promote_eligible()
        assert len(promoted) == 2

    def test_canonicalize(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.approve("r1", reviewer="editor")
        pipeline.promote("r1")
        pipeline.canonicalize("r1")
        promo = pipeline.get("r1")
        assert promo is not None
        assert promo.tier == "canonical"

    def test_canonicalize_non_promoted_fails(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.approve("r1", reviewer="editor")
        with pytest.raises(ValueError, match="must be at 'promoted' tier"):
            pipeline.canonicalize("r1")

    def test_forbidden_transformation_raises(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        with pytest.raises(ValueError, match="forbidden by gating rules"):
            pipeline.approve(
                "r1",
                reviewer="editor",
                transformation="quote_bank_generation",
            )

    def test_safe_transformation_accepted(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.approve(
            "r1",
            reviewer="editor",
            transformation="clustering",
        )
        promo = pipeline.get("r1")
        assert promo is not None
        assert promo.transformation_applied == "clustering"

    def test_by_tier(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.approve("r1", reviewer="editor")
        candidates = pipeline.by_tier("candidate")
        reviewed = pipeline.by_tier("reviewed")
        assert len(candidates) == 2  # r2 + r3 still candidate
        assert len(reviewed) == 1

    def test_summary(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        s = pipeline.summary()
        assert s["total_records"] == 3
        assert "candidate" in s["tier_counts"]

    def test_audit_log(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        pipeline.approve("r1", reviewer="editor")
        log = pipeline.audit_log
        assert any(e["action"] == "intake" for e in log)
        assert any(e["action"] == "approve" for e in log)

    def test_export_state(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        state = pipeline.export_state()
        assert state["pipeline_id"] == "source-promotion-pipeline"
        assert state["version"] == "v1.0"
        assert len(state["records"]) == 3

    def test_save(self, tmp_path: Path) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        path = tmp_path / "pipeline_state.json"
        pipeline.save(path)
        assert path.exists()
        data = json.loads(path.read_text())
        assert data["summary"]["total_records"] == 3

    def test_check_eligibility_not_found(self) -> None:
        reg = SourceRegistry()
        pipeline = PromotionPipeline(reg)
        decision = pipeline.check_promotion_eligibility("nonexistent")
        assert not decision.eligible

    def test_check_eligibility_wrong_tier(self) -> None:
        pipeline, _ = self._make_pipeline_with_records()
        decision = pipeline.check_promotion_eligibility("r1")
        assert not decision.eligible
        assert "reviewed" in decision.reason

    def test_duplicate_intake_ignored(self) -> None:
        pipeline, records = self._make_pipeline_with_records()
        count = pipeline.intake(records)
        assert count == 0  # all duplicates


# ===========================================================================
# Integration Tests
# ===========================================================================


class TestEndToEndIntegration:
    """End-to-end: batch dir → registry → retrieval → promotion."""

    def test_full_pipeline(self, tmp_path: Path) -> None:
        # 1. Create batch directory structure
        batch_dir = tmp_path / "batch"
        evidence_dir = batch_dir / "outputs" / "evidence"
        raw_dir = batch_dir / "outputs" / "raw_normalized"
        evidence_dir.mkdir(parents=True)
        raw_dir.mkdir(parents=True)

        # Write manifest
        manifest = {
            "batch_id": "integration_test",
            "production_status": "canonical_production_ready",
            "sources_handled": [
                _make_source(
                    "src-alpha", "Alpha Corpus", supplement_class="omnibus_scene_database"
                ),
                _make_source("src-beta", "Beta Corpus"),
            ],
        }
        (batch_dir / "batch_manifest.json").write_text(json.dumps(manifest))

        # Write evidence records
        evidence_records = [
            _make_record(
                record_id=f"alpha-ev-{i}",
                source_id="src-alpha",
                extraction_confidence=0.6 + i * 0.1,
                target_pack_family="scene_lexicon_pack",
            )
            for i in range(5)
        ]
        _write_jsonl(evidence_dir / "scene_function_candidate.jsonl", evidence_records)

        # Write raw records
        raw_records = [
            _make_record(
                record_id=f"alpha-raw-{i}",
                record_type="raw_book_record",
                source_id="src-alpha",
                target_pack_family="",
            )
            for i in range(3)
        ]
        _write_jsonl(raw_dir / "raw_book_record.jsonl", raw_records)

        # 2. Load batch
        registry, store = load_batch_outputs(batch_dir)
        assert len(registry) == 2
        assert store.record_count == 8

        # 3. Retrieve evidence
        retriever = SourceRetriever(registry, store)
        result = retriever.retrieve(
            record_type="scene_function_candidate",
            min_confidence=0.7,
        )
        assert result.count >= 3

        # 4. Promotion pipeline
        pipeline = PromotionPipeline(registry)
        pipeline.intake(result.records)
        assert pipeline.record_count >= 3

        # Approve all
        for rec in pipeline.pending_review():
            pipeline.approve(rec.record_id, reviewer="test-editor")

        # Promote eligible
        promoted = pipeline.promote_eligible()
        assert len(promoted) >= 3

        # Canonicalize first one
        first_promoted = promoted[0]
        pipeline.canonicalize(first_promoted.record_id)
        assert pipeline.get(first_promoted.record_id).tier == "canonical"

        # 5. Verify summary
        summary = pipeline.summary()
        assert summary["total_records"] >= 3
        assert "canonical" in summary["tier_counts"]

    def test_governance_blocks_restricted_sources(self, tmp_path: Path) -> None:
        """Ensure restricted sources cannot be promoted through the pipeline."""
        batch_dir = tmp_path / "restricted_batch"
        evidence_dir = batch_dir / "outputs" / "evidence"
        evidence_dir.mkdir(parents=True)

        # Manifest with restricted-like source using quarantined downstream use
        manifest = {
            "sources_handled": [
                _make_source(
                    "restricted-src",
                    "Restricted Source",
                    allowed_downstream_use="quarantined",
                    license_status="unknown",
                ),
            ],
        }
        (batch_dir / "batch_manifest.json").write_text(json.dumps(manifest))

        evidence_records = [
            _make_record(
                record_id="restricted-ev-1",
                source_id="restricted-src",
                allowed_downstream_use="quarantined",
                extraction_confidence=0.95,
            ),
        ]
        _write_jsonl(evidence_dir / "candidates.jsonl", evidence_records)

        registry, store = load_batch_outputs(batch_dir)

        # Retrieval should exclude quarantined by default
        retriever = SourceRetriever(registry, store)
        result = retriever.retrieve()
        assert result.count == 0
        assert result.source_governance["blocked_by_governance"] == 1

        # Promotion pipeline should block
        pipeline = PromotionPipeline(registry)
        pipeline.intake(store.all_records())
        promo = pipeline.get("restricted-ev-1")
        assert promo is not None
        assert promo.review_status == "blocked"
