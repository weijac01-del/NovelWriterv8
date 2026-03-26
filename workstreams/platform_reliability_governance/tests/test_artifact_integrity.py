"""Tests for artifact_integrity module."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from workstreams.platform_reliability_governance.artifact_integrity import (
    IntegrityManifest,
    IntegrityReport,
    IntegrityStatus,
    compute_checksum,
    compute_file_checksum,
    generate_integrity_manifest,
    scan_and_verify_directory,
    verify_file_against_checksum,
    verify_integrity_manifest,
    verify_json_integrity,
)


class TestComputeChecksum:
    def test_deterministic(self):
        content = b"hello world"
        c1 = compute_checksum(content)
        c2 = compute_checksum(content)
        assert c1 == c2

    def test_different_content(self):
        assert compute_checksum(b"hello") != compute_checksum(b"world")

    def test_known_hash(self):
        # SHA-256 of empty string
        assert compute_checksum(b"") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


class TestComputeFileChecksum:
    def test_file_checksum(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_bytes(b"test content")
        checksum = compute_file_checksum(f)
        assert len(checksum) == 64  # SHA-256 hex length
        # Should match content checksum
        assert checksum == compute_checksum(b"test content")


class TestVerifyJsonIntegrity:
    def test_valid_json(self, tmp_path):
        f = tmp_path / "test.json"
        f.write_text('{"id": "SPEC-001", "version": "v1.0"}')
        result = verify_json_integrity(f)
        assert result.status == IntegrityStatus.verified
        assert result.computed_checksum

    def test_invalid_json(self, tmp_path):
        f = tmp_path / "bad.json"
        f.write_text("not valid json{}")
        result = verify_json_integrity(f)
        assert result.status == IntegrityStatus.corrupted

    def test_missing_file(self, tmp_path):
        result = verify_json_integrity(tmp_path / "nonexistent.json")
        assert result.status == IntegrityStatus.missing

    def test_empty_id_warns(self, tmp_path):
        f = tmp_path / "test.json"
        f.write_text('{"id": "", "version": "v1.0"}')
        result = verify_json_integrity(f)
        assert result.status == IntegrityStatus.metadata_inconsistent


class TestVerifyFileAgainstChecksum:
    def test_matching_checksum(self, tmp_path):
        f = tmp_path / "test.txt"
        content = b"test data"
        f.write_bytes(content)
        expected = compute_checksum(content)
        result = verify_file_against_checksum(f, expected)
        assert result.status == IntegrityStatus.verified

    def test_mismatched_checksum(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_bytes(b"actual data")
        result = verify_file_against_checksum(f, "wrong_checksum")
        assert result.status == IntegrityStatus.checksum_mismatch

    def test_missing_file(self, tmp_path):
        result = verify_file_against_checksum(tmp_path / "missing.txt", "abc123")
        assert result.status == IntegrityStatus.missing


class TestIntegrityManifest:
    def test_roundtrip(self):
        manifest = IntegrityManifest(
            entries={"file1.json": "abc123", "file2.json": "def456"}
        )
        d = manifest.to_dict()
        restored = IntegrityManifest.from_dict(d)
        assert restored.entries == manifest.entries

    def test_to_dict_structure(self):
        manifest = IntegrityManifest()
        d = manifest.to_dict()
        assert d["schema"] == "integrity_manifest_v1"
        assert d["algorithm"] == "sha256"


class TestGenerateIntegrityManifest:
    def test_generates_manifest(self, tmp_path):
        (tmp_path / "a.json").write_text('{"key": "value"}')
        (tmp_path / "b.json").write_text('{"other": "data"}')
        manifest = generate_integrity_manifest(tmp_path)
        assert len(manifest.entries) == 2
        assert "a.json" in manifest.entries
        assert "b.json" in manifest.entries

    def test_custom_patterns(self, tmp_path):
        (tmp_path / "a.json").write_text("{}")
        (tmp_path / "b.md").write_text("# Title")
        manifest = generate_integrity_manifest(tmp_path, patterns=["*.md"])
        assert len(manifest.entries) == 1
        assert "b.md" in manifest.entries

    def test_empty_directory(self, tmp_path):
        manifest = generate_integrity_manifest(tmp_path)
        assert len(manifest.entries) == 0


class TestVerifyIntegrityManifest:
    def test_all_verified(self, tmp_path):
        (tmp_path / "a.json").write_text("{}")
        manifest = generate_integrity_manifest(tmp_path)
        report = verify_integrity_manifest(tmp_path, manifest)
        assert report.all_verified
        assert report.total_checked == 1

    def test_modified_file_detected(self, tmp_path):
        (tmp_path / "a.json").write_text('{"original": true}')
        manifest = generate_integrity_manifest(tmp_path)
        # Modify file
        (tmp_path / "a.json").write_text('{"modified": true}')
        report = verify_integrity_manifest(tmp_path, manifest)
        assert not report.all_verified
        assert report.corrupted_count == 1

    def test_deleted_file_detected(self, tmp_path):
        (tmp_path / "a.json").write_text("{}")
        manifest = generate_integrity_manifest(tmp_path)
        (tmp_path / "a.json").unlink()
        report = verify_integrity_manifest(tmp_path, manifest)
        assert not report.all_verified
        assert report.missing_count == 1


class TestScanAndVerifyDirectory:
    def test_valid_directory(self, tmp_path):
        (tmp_path / "a.json").write_text('{"valid": true}')
        (tmp_path / "b.json").write_text('{"also": "valid"}')
        report = scan_and_verify_directory(tmp_path)
        assert report.all_verified
        assert report.total_checked == 2

    def test_corrupted_file(self, tmp_path):
        (tmp_path / "good.json").write_text('{"valid": true}')
        (tmp_path / "bad.json").write_text("not json{")
        report = scan_and_verify_directory(tmp_path)
        assert not report.all_verified
        assert report.corrupted_count == 1


class TestIntegrityReport:
    def test_summary(self):
        report = IntegrityReport(total_checked=2)
        summary = report.summary()
        assert "ALL VERIFIED" in summary

    def test_to_dict(self):
        report = IntegrityReport(total_checked=5)
        d = report.to_dict()
        assert d["total_checked"] == 5
        assert d["all_verified"] is True
