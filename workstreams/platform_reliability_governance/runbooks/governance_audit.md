# Governance Audit Procedures — NovelWriter Platform

> Procedures for auditing governance compliance of NovelWriter pipeline runs.

---

## Purpose

This runbook defines how to verify that NovelWriter pipeline runs comply with the
canonical governance framework, including:

- Lock discipline enforcement
- Rights and provenance tracking
- Artifact lifecycle compliance
- Export traceability
- Tag vocabulary conformance

---

## Pre-Audit Checklist

Before starting a governance audit, verify the environment:

```bash
# 1. Verify tooling is available
python -m workstreams.platform_reliability_governance.cli setup-validate

# 2. Verify system health
python -m workstreams.platform_reliability_governance.cli diagnose
```

---

## Audit Procedure

### Step 1: Identify the Audit Scope

Determine which runs, artifacts, or exports to audit.

```bash
# List recent audit events
python -m workstreams.platform_reliability_governance.cli audit-log --limit 100

# Filter by specific run
python -m workstreams.platform_reliability_governance.cli audit-log --run <RUN-ID>

# Filter by artifact
python -m workstreams.platform_reliability_governance.cli audit-log --artifact <ARTIFACT-ID>
```

### Step 2: Verify Lock Discipline (GOV-001)

Confirm that no drafting occurred without a locked spec.

```python
from workstreams.platform_reliability_governance.governance_enforcer import check_lock_discipline

# For each run, verify the spec was locked before drafting
violations = check_lock_discipline(spec_status="locked", drafting_requested=True)
assert len(violations) == 0, "Lock discipline violated"
```

**Audit trail evidence:**
- Look for `spec_locked` events before any `drafting_started` events
- Verify no `spec_unlocked` events between lock and draft start

### Step 3: Verify Rights Enforcement (GOV-002)

Confirm no restricted artifacts were used as generation input.

```python
from workstreams.platform_reliability_governance.governance_enforcer import check_rights_enforcement

for artifact_meta in all_artifacts:
    violations = check_rights_enforcement(artifact_meta, "generation_input")
    assert len(violations) == 0, f"Rights violation: {artifact_meta['id']}"
```

### Step 4: Verify Provenance Completeness (GOV-003)

Confirm all artifacts have proper provenance metadata.

```python
from workstreams.platform_reliability_governance.governance_enforcer import check_provenance_completeness

for artifact_meta in all_artifacts:
    violations = check_provenance_completeness(artifact_meta)
    assert not any(v.severity.value == "blocking" for v in violations)
```

### Step 5: Verify Artifact Lifecycle (GOV-004)

Confirm all status transitions followed valid paths.

```python
from workstreams.platform_reliability_governance.audit_logger import AuditLogger, AuditEventType

logger = AuditLogger()
status_events = logger.read_events(event_type=AuditEventType.artifact_status_change)
# Review each transition for validity
```

### Step 6: Verify Export Traceability (GOV-007)

Confirm exports include required audit artifacts.

```python
from workstreams.platform_reliability_governance.governance_enforcer import check_export_traceability

violations = check_export_traceability(export_manifest)
assert len(violations) == 0, "Export missing traceability artifacts"
```

### Step 7: Verify Artifact Integrity

Confirm no artifacts were corrupted or tampered with.

```bash
# Verify against stored integrity manifest
python -m workstreams.platform_reliability_governance.cli check-integrity \
    --dir <artifact-directory> \
    --manifest <integrity-manifest-path>
```

### Step 8: Generate Audit Report

Compile findings into a structured report.

```python
from workstreams.platform_reliability_governance.governance_enforcer import run_governance_check

report = run_governance_check(
    artifacts=all_artifact_metadata,
    spec=spec_dict,
    spec_status=spec_lock_status,
    drafting_requested=True,
    export_manifest=export_manifest_dict,
)

# Output findings
print(report.summary())

# Machine-readable format
import json
print(json.dumps(report.to_dict(), indent=2))
```

---

## Audit Evidence Requirements

For a complete governance audit, preserve:

1. **Setup validation report** — proves the environment was correctly configured
2. **Diagnostics report** — proves system components were healthy
3. **Governance check report** — proves policy compliance
4. **Integrity manifest + verification** — proves artifact integrity
5. **Audit trail (JSONL)** — proves temporal sequence of events
6. **Export validation report** — proves export completeness

---

## Governance Policy Reference

| ID | Policy | Severity | Source |
|----|--------|----------|--------|
| GOV-001 | Spec must be locked before drafting | Blocking | MVP_GOLDEN_PATH.md Stage F |
| GOV-002 | do_not_use_for_generation blocks generation input | Blocking | governance/rights_provenance.md |
| GOV-003 | All artifacts must have provenance | Blocking | governance/rights_provenance.md |
| GOV-004 | Status transitions must follow valid paths | Blocking | artifact_and_state_contracts.md |
| GOV-005 | Spec must meet minimum requirements before lock | Blocking | golden_path.py SpecValidator |
| GOV-006 | Tags should use controlled vocabulary | Advisory | governance/tag_taxonomy.md |
| GOV-007 | Export must contain audit-trail artifacts | Warning | MVP_ACCEPTANCE_CRITERIA.md Stage 12 |

---

## Audit Frequency

- **Per-run:** Automated governance check should run after every pipeline execution
- **Weekly:** Review audit trail for anomalies
- **Per-release:** Full audit before any production export
- **On-demand:** After incident recovery, spec unlocks, or policy changes
