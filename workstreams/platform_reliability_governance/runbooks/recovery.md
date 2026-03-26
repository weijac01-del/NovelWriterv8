# Recovery Procedures — NovelWriter Platform

> Runbook for recovering from common failures in the NovelWriter pipeline.

---

## 1. Failed Golden Path Execution

### Symptoms
- Pipeline halts mid-run with error in console/logs
- Run artifacts are incomplete (missing QA, export, or revision output)
- `StageResult.status == "failed"` in run output

### Investigation
```bash
# Check which stage failed
python -m workstreams.platform_reliability_governance.cli diagnose

# Check audit trail for the run
python -m workstreams.platform_reliability_governance.cli audit-log --run <RUN-ID>

# Verify artifact integrity for partial output
python -m workstreams.platform_reliability_governance.cli check-integrity --dir 02_CORPUS_RUNS/
```

### Recovery Steps
1. **Identify the failed stage** from the GoldenPathResult output or audit log.
2. **Check if the spec is locked** — if spec_locked=False and the failure is post-spec, the pipeline correctly blocked.
3. **Review checkpoint state** — the orchestrator saves checkpoints:
   ```python
   from novelwriter.orchestrator import ExecutionEngine
   # Load checkpoint from checkpoint directory
   ```
4. **Re-run from checkpoint** — if the issue was transient (AI provider timeout):
   ```python
   runner = GoldenPathRunner(output_dir)
   # Provide the same input to restart
   result = runner.run(original_input)
   ```
5. **If spec validation failed**, review and fix the spec before re-locking:
   ```python
   from novelwriter.golden_path import SpecValidator
   validator = SpecValidator()
   valid, issues = validator.validate(spec)
   # Fix reported issues, then re-validate
   ```

### Prevention
- Run setup validation before starting a pipeline run
- Verify spec completeness before attempting lock
- Check governance compliance before drafting

---

## 2. Corrupted Artifacts

### Symptoms
- JSON parse errors when loading artifacts
- Checksum mismatches in integrity checks
- Unexpected empty or truncated files

### Investigation
```bash
# Scan for corruption in artifact directories
python -m workstreams.platform_reliability_governance.cli check-integrity --dir 04_SPECS/
python -m workstreams.platform_reliability_governance.cli check-integrity --dir 05_DRAFTS/

# Generate fresh integrity manifest
python -m workstreams.platform_reliability_governance.cli gen-integrity --dir 04_SPECS/ --output /tmp/integrity.json
```

### Recovery Steps
1. **Identify corrupted files** from the integrity report.
2. **Check if previous versions exist** — artifacts have version history:
   - Look for `v1.0`, `v2.0` versions of the same artifact
   - Check the artifact's `supersedes` field for earlier versions
3. **Regenerate from upstream** — if the corrupted artifact has `depends_on` set:
   - Re-run the pipeline stage that produced the artifact
   - The upstream artifacts (seeds, concepts, specs) are the source of truth
4. **Verify the repair** — re-run integrity check after restoration.

### Prevention
- Generate integrity manifests after each successful run
- Enable audit logging to track all artifact mutations
- Use atomic file operations (write-to-temp, rename)

---

## 3. Locked Spec Needs Revision

### Symptoms
- QA reports critical issues in a draft produced from a locked spec
- Editorial review requires spec changes before continuing

### Investigation
```bash
# Check governance status of the spec
python -m workstreams.platform_reliability_governance.cli check-governance
```

### Recovery Steps
1. **Document the reason** — any spec unlock must have a recorded rationale.
2. **Unlock the spec** via API or code:
   ```python
   # Via web API
   # POST /api/artifacts/{spec_id}/unlock
   
   # Via governance logger
   from workstreams.platform_reliability_governance.audit_logger import AuditLogger
   logger = AuditLogger()
   logger.log_artifact_unlocked(spec_id, reason="QA found critical character inconsistency")
   ```
3. **Make edits** — update the spec as needed.
4. **Re-validate and re-lock** — the spec must pass validation before locking again.
5. **Re-run affected downstream stages** — planning, drafting, continuity, QA all depend on the spec.

### Prevention
- Invest time in thorough spec review before lock
- Run governance checks (`check_spec_lock_prerequisites`) before locking
- Use the concept evaluation stage to surface issues early

---

## 4. Environment Setup Failures

### Symptoms
- Import errors when running the pipeline
- Missing dependencies
- Wrong Python version

### Investigation
```bash
# Run full setup validation
python -m workstreams.platform_reliability_governance.cli setup-validate

# Check with JSON output for scripting
python -m workstreams.platform_reliability_governance.cli setup-validate --json
```

### Recovery Steps
1. **Install missing packages:**
   ```bash
   pip install -e ".[dev,web]"
   ```
2. **Verify Python version** — requires 3.11+:
   ```bash
   python --version
   ```
3. **Create missing directories:**
   ```bash
   mkdir -p 02_CORPUS_RUNS 04_SPECS 05_DRAFTS 06_EXPORTS
   ```
4. **Copy `.env.example` to `.env`** and configure as needed.

---

## 5. Export Package Incomplete

### Symptoms
- Export manifest references files that don't exist
- Export validation reports missing artifacts
- Missing audit trail in export

### Investigation
```bash
# Validate the export manifest
python -m workstreams.platform_reliability_governance.cli validate-manifest --path 06_EXPORTS/latest/manifest.json

# Check integrity of export files
python -m workstreams.platform_reliability_governance.cli check-integrity --dir 06_EXPORTS/latest/
```

### Recovery Steps
1. **Identify missing components** from the validation report.
2. **Re-run the export stage** with the existing draft + spec + QA artifacts.
3. **Verify traceability** — export must include spec snapshot, QA report, and revision log.
4. **Validate the repaired export:**
   ```python
   from workstreams.platform_reliability_governance.manifest_validator import validate_export_manifest
   report = validate_export_manifest(manifest_dict, output_dir=export_path)
   assert report.valid
   ```

---

## General Recovery Principles

1. **Never bypass governance gates to "fix" a problem** — if the spec needs changes, unlock it properly.
2. **Always audit recovery actions** — use the audit logger to record what was done and why.
3. **Verify integrity after recovery** — run integrity checks to confirm the fix worked.
4. **Re-run validation** — after any recovery, run the full governance check to ensure compliance.
