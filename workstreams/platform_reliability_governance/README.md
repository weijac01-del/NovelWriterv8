# Platform Reliability and Governance Tooling

> Production-ready tooling layer for NovelWriter's runtime, setup, validation, diagnostics, manifests, and governance support.

---

## Overview

This workstream provides the platform reliability and governance tooling that makes NovelWriter easier to run, validate, diagnose, govern, and trust in production. It supports the MVP path and its acceptance criteria by strengthening traceability, auditability, and operational trustworthiness.

### What This Provides

| Module | Purpose |
|--------|---------|
| **Setup Validator** | Pre-flight environment checks (Python, packages, directories, config) |
| **Runtime Diagnostics** | Deep health checks for all system components |
| **Manifest Validator** | Artifact manifest validation, export integrity, dependency graph checks |
| **Governance Enforcer** | Automated policy enforcement (7 governance rules) |
| **Artifact Integrity** | SHA-256 checksums, corruption detection, integrity manifests |
| **Audit Logger** | Structured, append-only audit trail for all governance events |
| **CLI** | Command-line interface for all tooling operations |

### Architecture Alignment

This tooling layer supports the canonical governed lifecycle:

**research → concept → greenlight → Blueprint → readiness check → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

It does not modify the workflow itself. It provides operational infrastructure that makes the governed lifecycle more reliable, auditable, and production-trustworthy.

---

## Quick Start

### Run from command line

```bash
# Pre-flight environment validation
python -m workstreams.platform_reliability_governance.cli setup-validate

# Runtime diagnostics
python -m workstreams.platform_reliability_governance.cli diagnose

# Manifest validation
python -m workstreams.platform_reliability_governance.cli validate-manifest

# Governance compliance check
python -m workstreams.platform_reliability_governance.cli check-governance

# Artifact integrity scan
python -m workstreams.platform_reliability_governance.cli check-integrity --dir <directory>

# Audit trail query
python -m workstreams.platform_reliability_governance.cli audit-log

# Generate integrity manifest
python -m workstreams.platform_reliability_governance.cli gen-integrity --dir <directory> --output manifest.json
```

All commands support `--json` for machine-parseable output.

### Use from Python

```python
# Setup validation
from workstreams.platform_reliability_governance.setup_validator import run_setup_validation
report = run_setup_validation()
print(report.summary())

# Runtime diagnostics
from workstreams.platform_reliability_governance.runtime_diagnostics import run_diagnostics
report = run_diagnostics()
print(report.summary())

# Governance enforcement
from workstreams.platform_reliability_governance.governance_enforcer import run_governance_check
report = run_governance_check(
    spec_status="locked",
    drafting_requested=True,
    artifacts=[artifact_metadata],
)
print(report.summary())

# Artifact integrity
from workstreams.platform_reliability_governance.artifact_integrity import (
    generate_integrity_manifest,
    verify_integrity_manifest,
)
manifest = generate_integrity_manifest(directory)
report = verify_integrity_manifest(directory, manifest)

# Audit logging
from workstreams.platform_reliability_governance.audit_logger import AuditLogger
logger = AuditLogger()
logger.log_artifact_locked("SPEC-001", run_id="RUN-001")
logger.log_governance_check(compliant=True)
```

---

## Modules

### Setup Validator (`setup_validator.py`)

Pre-flight checks before running the system:
- **Python version** — verifies 3.11+
- **Required packages** — pydantic, typer, fastapi
- **Optional packages** — uvicorn, httpx, pytest
- **NovelWriter import** — verifies package is installed
- **Environment config** — checks for configuration variables
- **Writable directories** — verifies artifact output directories
- **Canonical files** — verifies key repo files exist
- **Governance files** — verifies policy files are present

### Runtime Diagnostics (`runtime_diagnostics.py`)

Deep health checks for all system components:
- **Backend modules** — verifies all 6 core modules importable
- **Web app** — verifies FastAPI app module available
- **Artifact store** — verifies storage directories exist and are writable
- **Golden Path pipeline** — verifies all pipeline components available
- **Governance policies** — verifies policy files present
- **Schema definitions** — verifies schema documentation present
- **Master manifest** — validates MASTER_MANIFEST.json
- **Resource usage** — measures disk usage and artifact counts

### Manifest Validator (`manifest_validator.py`)

Artifact manifest validation:
- **Stable ID format** — validates against `^[A-Z0-9]+(?:-[A-Z0-9]+)*$`
- **Version strings** — validates against `^v\d+\.\d+$`
- **Metadata completeness** — checks all 10 required fields
- **Status validity** — validates against canonical lifecycle states
- **Provenance validation** — checks source and rights fields
- **Export manifest** — validates completeness and file presence
- **Dependency graph** — detects dangling references and circular dependencies

### Governance Enforcer (`governance_enforcer.py`)

Automated policy enforcement with 7 governance rules:

| ID | Rule | Severity |
|----|------|----------|
| GOV-001 | Lock discipline — no drafting without locked spec | Blocking |
| GOV-002 | Rights enforcement — block do_not_use_for_generation from generation input | Blocking |
| GOV-003 | Provenance completeness — all artifacts must have source + rights | Blocking |
| GOV-004 | Status transitions — must follow valid lifecycle paths | Blocking |
| GOV-005 | Spec lock prerequisites — characters, chapters ≥3, word count ≥10K | Blocking |
| GOV-006 | Tag vocabulary — tags should use controlled prefixes | Advisory |
| GOV-007 | Export traceability — export must contain audit artifacts | Warning |

### Artifact Integrity (`artifact_integrity.py`)

Checksums, corruption detection, and verification:
- **SHA-256 checksums** — for content and files
- **JSON integrity** — validates JSON files are parseable and non-corrupt
- **Checksum verification** — verifies files against expected checksums
- **Integrity manifests** — generate and verify checksum manifests
- **Directory scanning** — scan and verify all artifacts in a directory

### Audit Logger (`audit_logger.py`)

Structured, append-only audit trail:
- **22 event types** — covering full artifact and pipeline lifecycle
- **JSONL format** — one JSON object per line, append-only
- **Filtering** — by event type, artifact ID, run ID
- **Convenience methods** — for common events (lock, unlock, greenlight, export)
- **Query support** — artifact history, run timeline

---

## Runbooks

- **[Recovery Procedures](runbooks/recovery.md)** — how to recover from common failures
- **[Troubleshooting Guide](runbooks/troubleshooting.md)** — structured diagnosis and resolution
- **[Governance Audit](runbooks/governance_audit.md)** — procedures for auditing governance compliance

---

## Tests

200 tests covering all modules:

```bash
python -m pytest workstreams/platform_reliability_governance/tests/ -v
```

Test coverage by module:
- `test_setup_validator.py` — 21 tests
- `test_runtime_diagnostics.py` — 19 tests
- `test_manifest_validator.py` — 23 tests
- `test_governance_enforcer.py` — 31 tests
- `test_artifact_integrity.py` — 22 tests
- `test_audit_logger.py` — 30 tests
- `test_cli.py` — 11 tests
- `test_api_router.py` — 19 tests
- `test_pipeline_hooks.py` — 24 tests

---

## Relationship to Canonical Materials

This tooling implements operational checks aligned to the current repo authorities:
- `docs/architecture/01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md` — governed lifecycle ordering and surface law
- `docs/architecture/02_GOVERNANCE_STATE_MODEL.md` — governance/readiness/review posture and traceability expectations
- `docs/architecture/03_CANONICAL_DOCUMENT_TAXONOMY.md` — document classes and ownership boundaries
- `docs/architecture/04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md` — dependency and export/reconcile semantics
- `docs/architecture/07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md` — schema authority and boundary rules
- `docs/CURRENT_STATE.md` — live implementation posture
- `pipeline/03_PIPELINE/SCHEMA_REGISTRY.json` — active machine-readable schema inventory

This tooling does **not** define canonical policy. It reads and enforces the current repo truth.
