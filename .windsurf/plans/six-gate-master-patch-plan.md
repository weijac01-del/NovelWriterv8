# Six-Gate Master Patch Plan

## Executive Summary

This plan documents the investigation and implementation strategy for the six-gate master patch on the `demtok/NovelWriterv8` main branch. Based on comprehensive investigation of all gates, **five out of six gates are already complete or verified no-ops**. Only Gate 2 requires a decision on adding the "draft" placeholder token.

---

## Gate 1: Historical Terminology Demotion Labeling

**Target File:** `docs/audits/current-state-user-workflow-walkthrough-2026-04-06.md`

**Current State:** ✅ **ALREADY COMPLETE**

The file already contains a strong historical notice banner (lines 3-14) that:

- Explicitly states the document is a historical snapshot non-authoritative for active writer-facing terminology
- Calls out `Planning Board` (superseded by Planning Studio / Planning Document)
- Calls out `Workstation` / `/workstation` route (superseded by Writing Studio)
- Directs readers to canonical documentation:
  - `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`
  - `docs/CURRENT_STATE.md`
  - `docs/ACTIVE_ISSUES.md`
- Preserves body text as historical traceability material (contains stale terms intentionally)

**Required Implementation:** None - banner already meets all requirements

**Validation:** Visual inspection confirms banner strength and references

**Deliverable:** Verified no-op - document already compliant

---

## Gate 2: Placeholder-Token Expansion for check_doc_impact.py

**Target File:** `scripts/check_doc_impact.py`

**Current State:** ✅ **MOSTLY COMPLETE - DECISION NEEDED**

The `PLACEHOLDER_TOKENS` set (lines 32-47) already includes:
- Original tokens: "", "n/a", "na", "none", "pending", "placeholder", "tbd", "todo", "update this file only for a justified no_doc_impact result."
- Additional tokens already present: "wip", "in progress", "coming soon", "not yet implemented", "under construction"

**Decision Required:** Whether to add "draft" token per prompt instructions

**Analysis:**
- The current token set covers the most common work-in-progress states
- "draft" is semantically similar to "wip" but could be useful for clarity
- Adding it would be safe and consistent with existing pattern
- The current live `docs/status/DOC_IMPACT.yaml` has a real sentence justification that will pass regardless

**Recommended Action:** Add "draft" to PLACEHOLDER_TOKENS for completeness and consistency

**Implementation:**
```python
PLACEHOLDER_TOKENS = {
    "", "n/a", "na", "none", "pending", "placeholder", "tbd", "todo",
    "wip", "in progress", "coming soon", "not yet implemented", "under construction",
    "draft",  # ADD THIS LINE
    "update this file only for a justified no_doc_impact result.",
}
```

**Validation:**
```bash
python scripts/check_doc_impact.py
```

**Deliverable:** Single-line addition to PLACEHOLDER_TOKENS set

---

## Gate 3: Fix Two Inline Runtime Skips in test_revision_engine.py

**Target File:** `tests/test_revision_engine.py`

**Current State:** ✅ **ALREADY COMPLETE**

Investigation findings:
- Searched for `pytest.skip` and `@pytest.mark.skip` patterns - **found NO results**
- `test_fix_pov_consistency` (line 488-493): Contains deterministic assertion:
  ```python
  assert spec.characters, "full_pipeline_artifacts must produce a spec with at least one character"
  ```
- `test_pipeline_skips_when_qa_passes` (line 554-580): Creates a passing QA explicitly:
  ```python
  passing_checks = [
      check.model_copy(update={"status": "pass", "remediation": ""})
      for check in qa.checks
  ]
  passing_qa = qa.model_copy(update={"overall_status": "pass", "checks": passing_checks})
  ```
  And asserts the short-circuit behavior deterministically

**Required Implementation:** None - skips already removed and replaced with deterministic assertions

**Validation:**
```bash
pytest tests/test_revision_engine.py::TestLineReviser::test_fix_pov_consistency -v
pytest tests/test_revision_engine.py::TestRevisionPipeline::test_pipeline_skips_when_qa_passes -v
pytest tests/test_revision_engine.py -v
```

**Deliverable:** Verified no-op - tests already deterministic

---

## Gate 4: Frontend Focused-Test/Skipped-Test Verification

**Target:** All frontend test files in `frontend/src/test/`

**Current State:** ✅ **VERIFIED NO-OP**

Investigation findings:
- Searched for `.only()`, `.skip()`, `describe.only`, `it.only`, `test.only` - **found NO results**
- Searched for `describe.skip`, `it.skip`, `test.skip` - **found NO results**
- All 80 frontend test files (22 .test.ts, 58 .test.tsx) are clean

**Required Implementation:** None - no misuse found

**Validation:**
```bash
npm test --prefix frontend
```

**Deliverable:** Verified no-op - no test focus/skip misuse

---

## Gate 5: Docstrings for Two Empty Custom Exception Classes

**Target Files:**
- `src/novelwriter/content_pipeline/build.py` - `ContentPipelineError` class
- `src/novelwriter/library_content/pipeline.py` - `LibraryContentError` class

**Current State:** ✅ **ALREADY COMPLETE**

Investigation findings:
- `ContentPipelineError` (lines 52-62): Already has comprehensive docstring explaining unrecoverable exception for content-tree build and validation invariant violations
- `LibraryContentError` (lines 75-86): Already has comprehensive docstring explaining unrecoverable exception for repo library validation, promotion, and runtime coherence failures

Both docstrings precisely reflect the failure semantics based on raise site analysis.

**Required Implementation:** None - docstrings already present and accurate

**Validation:**
- Re-open files and verify docstrings match semantics
- Confirm no behavior changes

**Deliverable:** Verified no-op - docstrings already present

---

## Gate 6: Exception-Handler Remediation Pass

**Target Files:**
- `src/novelwriter/composition/runs.py`
- `src/novelwriter/execution/checkpoint.py`
- `src/novelwriter/execution/engine.py`
- `src/novelwriter/child_documents_api.py`
- `src/novelwriter/ai/prompts/registry.py`
- `src/novelwriter/cli.py`
- `src/novelwriter/web/app.py` (deferred batch)

**Current State:** ✅ **ALREADY COMPLETE**

Complete inventory exists in `GATE_6_EXCEPTION_HANDLER_INVENTORY.md` with 33 handlers classified:

**Bucket A (Safe Small-File):** 5 handlers - Already narrowly scoped to concrete failure modes
**Bucket B (Boundary Handlers):** 2 handlers - Legitimate degraded-resume boundaries with proper logging
**Bucket C (Request-Surface):** 26 handlers - Properly handled with:
- HTTPException raises (fail-closed)
- Structured error responses
- Best-effort runtime discovery patterns (with noqa comments justifying)
- Retry loops with logging

**Assessment:** All handlers are legitimate and properly implemented. No changes needed.

**Required Implementation:** None - all handlers already appropriate

**Validation:**
- No exception-handler-specific tests exist
- Static analysis completed
- All handlers reviewed for proper logging, truthful degraded behavior, no silent fake-healthy-state risks

**Deliverable:** Verified no-op - all handlers appropriate

---

## Summary Table

| Gate | Status | Action Required | Deliverable |
|------|--------|-----------------|-------------|
| Gate 1 | ✅ Already Complete | None | Verified no-op |
| Gate 2 | ⚠️ Decision Needed | Add "draft" token | Single-line addition |
| Gate 3 | ✅ Already Complete | None | Verified no-op |
| Gate 4 | ✅ Verified No-Op | None | Verified no-op |
| Gate 5 | ✅ Already Complete | None | Verified no-op |
| Gate 6 | ✅ Already Complete | None | Verified no-op |

---

## Implementation Plan

### Step 1: Gate 2 - Add "draft" Token
1. Edit `scripts/check_doc_impact.py`
2. Add "draft" to PLACEHOLDER_TOKENS set
3. Run validation: `python scripts/check_doc_impact.py`
4. Confirm current DOC_IMPACT.yaml still passes

### Step 2: Final Validation
1. Run per-gate validation commands for all gates
2. Confirm no regressions
3. Update doc impact status

### Step 3: Deliverables
1. Per-gate patch summary (Gate 2 only)
2. Final consolidated summary
3. Doc impact resolution

---

## Universal Guardrails Compliance

✅ Work from live current files only
✅ No fake preprocessing or placeholder logic
✅ No silent failure or fake success
✅ No bulk rewrites or edits outside explicit scope
✅ Always fail open rather than silently faking success
✅ No touching `web/app.py` in Gate 6 batch (deferred and verified no-op needed)

---

## Risk Assessment

**Low Risk:** Only one single-line change required (Gate 2). All other gates are already complete or verified no-ops. The "draft" token addition is safe and consistent with existing pattern.

---

## Next Steps

1. User confirmation to proceed with Gate 2 "draft" token addition
2. Execute single-line edit
3. Run validation
4. Provide final consolidated summary
