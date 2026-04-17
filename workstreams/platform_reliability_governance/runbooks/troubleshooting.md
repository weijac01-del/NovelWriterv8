# Troubleshooting Guide — NovelWriter Platform

> Structured guide for diagnosing and resolving common issues.

---

## Quick Diagnostic Commands

```bash
# Full environment health check
python -m workstreams.platform_reliability_governance.cli setup-validate

# Runtime component diagnostics
python -m workstreams.platform_reliability_governance.cli diagnose

# Manifest validation
python -m workstreams.platform_reliability_governance.cli validate-manifest

# Governance compliance check
python -m workstreams.platform_reliability_governance.cli check-governance

# Artifact integrity scan
python -m workstreams.platform_reliability_governance.cli check-integrity --dir <directory>

# Audit trail query
python -m workstreams.platform_reliability_governance.cli audit-log --type <event_type>
```

All commands support `--json` for machine-parseable output.

---

## Issue: "Cannot import novelwriter"

**Cause:** Package not installed in editable mode.

**Fix:**
```bash
pip install -e ".[dev,web]"
```

**Verify:**
```bash
python -c "import novelwriter; print('OK')"
```

---

## Issue: "Drafting blocked — governing baseline not established"

**Cause:** The pipeline correctly enforces GOV-001 (no drafting until Blueprint/governing-baseline prerequisites are satisfied). Internal compatibility helpers may still expose technical `spec` field names.

**Fix:**
1. Review Blueprint/spec data for completeness:
   ```python
   from novelwriter.golden_path import SpecValidator
   valid, issues = SpecValidator().validate(spec)
   print(issues)
   ```
2. Fix any validation issues.
3. Establish the governing baseline / lock the internal spec record:
   ```python
   from novelwriter.golden_path import SpecLocker
   locked_spec = SpecLocker().lock(spec)
   ```

**Check:** the internal `spec.lock_status` field should be `"locked"` before drafting.

---

## Issue: Pipeline stage returns empty artifacts

**Cause:** Usually insufficient input data or template-backed generation with missing context.

**Diagnosis:**
1. Check the stage's input artifacts exist and have content.
2. Check the GoldenPathResult.stages list for the specific stage error.
3. Run diagnostics to verify all pipeline components are available:
   ```bash
   python -m workstreams.platform_reliability_governance.cli diagnose --json
   ```

**Fix:** Ensure seed idea is descriptive (≥10 characters), genre is set, and input normalization completed.

---

## Issue: QA score is very low

**Cause:** Draft quality issues detected by the evaluator harness.

**Diagnosis:**
1. Check the QA report artifact for severity breakdown.
2. Look at individual evaluator results (17 evaluators in EvalHarness).
3. Check continuity ledger for unresolved conflicts.

**Fix:**
1. Run a revision pass:
   ```python
   from novelwriter.revision_engine import RevisionPipeline
   pipeline = RevisionPipeline()
   result = pipeline.run(draft, spec, qa_results)
   ```
2. If issues persist, check spec quality (vague specs produce vague drafts).

---

## Issue: Integrity check shows mismatched checksums

**Cause:** Artifact files were modified after the integrity manifest was generated.

**Diagnosis:**
```bash
python -m workstreams.platform_reliability_governance.cli check-integrity --manifest integrity.json --dir <directory>
```

**Fix:**
1. Determine if the modification was intentional (revision, editorial update).
2. If intentional, regenerate the integrity manifest:
   ```bash
   python -m workstreams.platform_reliability_governance.cli gen-integrity --dir <directory> --output integrity.json
   ```
3. If unintentional, restore from the previous version (check artifact version history).
4. Log the integrity event in the audit trail.

---

## Issue: Governance check reports policy violations

**Cause:** Artifacts or pipeline state violates one or more governance policies.

**Diagnosis:**
```bash
python -m workstreams.platform_reliability_governance.cli check-governance --json
```

**Common violations and fixes:**

| Policy | Violation | Fix |
|--------|-----------|-----|
| GOV-001 | Drafting with unlocked spec | Lock the spec first |
| GOV-002 | Using restricted-rights artifact | Remove from generation input |
| GOV-003 | Missing provenance metadata | Add source + rights to artifact |
| GOV-004 | Invalid status transition | Follow valid lifecycle path |
| GOV-005 | Spec doesn't meet lock prereqs | Add characters, chapters, word count |
| GOV-006 | Unrecognized tag prefix | Use controlled vocabulary prefixes |
| GOV-007 | Export lacks traceability | Include spec + QA + revision in export |

---

## Issue: Audit log is empty or missing events

**Cause:** Audit logging not integrated into the pipeline run, or log file path mismatch.

**Diagnosis:**
```bash
python -m workstreams.platform_reliability_governance.cli audit-log
```

**Fix:**
1. Verify the log file location:
   ```python
   from workstreams.platform_reliability_governance.audit_logger import AuditLogger
   logger = AuditLogger()
   print(logger.log_path)
   ```
2. Ensure the directory is writable.
3. For pipeline integration, wrap key operations with audit logging calls.

---

## Issue: Setup validation fails on "missing governance files"

**Cause:** Running from the wrong directory or the current architecture/status authority docs are missing.

**Fix:**
1. Ensure you're running from the repository root.
2. Verify the authority files exist:
   ```bash
   ls docs/architecture/README.md docs/CURRENT_STATE.md docs/ACTIVE_ISSUES.md
   ```
3. If missing, restore them from the default branch.

---

## Issue: JSON export/manifest contains unexpected structure

**Diagnosis:**
```bash
python -m workstreams.platform_reliability_governance.cli validate-manifest --path <file>
```

**Common causes:**
1. Schema version mismatch
2. Missing required fields in artifact metadata
3. Circular dependencies in artifact graph

**Fix:** Review validation report findings and correct the identified issues.

---

## Escalation Path

If standard troubleshooting doesn't resolve the issue:

1. Run full diagnostics with JSON output: `python -m workstreams.platform_reliability_governance.cli diagnose --json`
2. Export audit trail: `python -m workstreams.platform_reliability_governance.cli audit-log --json`
3. Generate integrity manifest: `python -m workstreams.platform_reliability_governance.cli gen-integrity`
4. Save all outputs and include with the escalation report.
