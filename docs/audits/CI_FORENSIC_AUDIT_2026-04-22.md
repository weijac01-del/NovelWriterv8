# CI Forensic Audit — 2026-04-22

## Scope and constraints

- Repository inspected locally at branch `work`.
- Attempted to inspect live `main` / PR heads directly from GitHub, but unauthenticated remote access to `demtok/NovelWriterv8` failed (`fatal: could not read Username for 'https://github.com': No such device or address`).
- Therefore, this audit is fully repo-grounded for local state and local CI-equivalent command reproduction, and fail-open about any unknown remote divergence.

## CI gate map (from `.github/workflows/ci.yml`)

1. `doc-impact`
   - Runs `python scripts/check_doc_impact.py`.
   - Purpose: enforce documentation-impact governance receipts whenever protected code/surface files change without updating `docs/CURRENT_STATE.md` or `docs/ACTIVE_ISSUES.md`.

2. `python-tests` (matrix: 3.11 and 3.12)
   - Installs backend deps via `python -m pip install -r requirements-dev.txt`.
   - Runs `scripts/test/python.sh`, which is `exec pytest "$@"`.
   - Purpose: backend correctness across both supported Python versions.

3. `frontend-tests`
   - Installs frontend deps with `npm ci --prefix frontend`.
   - Runs, in order:
     - `npm test --prefix frontend`
     - `npx tsc -b --noEmit` (in `frontend/`)
     - `npx vite build` (in `frontend/`)
   - Purpose: frontend behavior (tests), static type correctness, and production build integrity.

## Commands run and concrete outcomes

### 1) `python scripts/check_doc_impact.py`

Result:
- `PASS: no changed files detected.`

Interpretation:
- In this local checkout state, doc-impact gate is green because no pending file changes existed at run time.

### 2) `scripts/test/python.sh` (first run before ensuring CI-equivalent deps)

Result:
- Collection hard-failed with 7 errors due missing `httpx` required by `starlette.testclient`.
- Representative error:
  - `ModuleNotFoundError: No module named 'httpx'`
  - `RuntimeError: The starlette.testclient module requires the httpx package to be installed.`

Interpretation:
- This is a local environment/setup mismatch, not a repo test-logic root cause, because CI explicitly installs `requirements-dev.txt` first.

### 3) `python -m pip install -r requirements-dev.txt`

Result:
- Successful install; includes `httpx` and `fakeredis`.

Interpretation:
- Reestablishes CI-equivalent Python dependency baseline.

### 4) `scripts/test/python.sh` (second run, post dependency install)

Result:
- Test run progressed through the suite and visibly reported failures in `tests/test_truth_guardrails_backend.py` (`...F.F...`) before hanging late in output streaming.

Follow-up targeted run:

### 5) `pytest -q tests/test_truth_guardrails_backend.py`

Result:
- `2 failed, 25 passed`.
- Failing tests:
  1. `test_runs_list_excludes_classified_non_live_sessions_without_explicit_demo_opt_in`
     - Assertion failure: `GPRUN-CLASSIFIED-FIXTURE` unexpectedly present in `/api/runs` output.
  2. `test_workflow_state_endpoint_rejects_classified_non_live_state_without_opt_in`
     - Expected initial read of `/api/golden-path/runs/{run_id}/workflow-state` to return 200, but got 404.

Interpretation:
- These are backend behavioral failures, not dependency/setup issues.
- They specifically involve golden-path session/workflow-state truth guardrails and classification/availability behavior.

### 6) `npm test --prefix frontend`

Result:
- Failing with **57 failed tests** (large suite-level failure), including failures in:
  - `src/test/editor-contract-guardrails.test.tsx` (multiple)
  - `src/test/results-step.test.tsx` (multiple)
  - `src/test/editor-page.test.tsx`
  - `src/test/golden-path.test.tsx`
  - `src/test/project-routing-truth.test.tsx`
  - `src/test/phase6-handoff.test.tsx`
  - `src/test/run-detail-truth.test.tsx`
  - `src/test/planning-documents-completion.test.ts`
  - `src/test/project-setup-seed-fields.test.tsx`
  - `src/test/app-redirect.test.tsx`
- Representative failure signatures:
  - Expected toaster position `top-right`, got `bottom-right`.
  - Tests expecting guided editor/loading contract messages instead observed compatibility read-only empty state.
  - Results-step expectations for labels/links like `Revision Plan 1` / `Manuscript Draft` not met.

Interpretation:
- This is a real frontend behavior-vs-test contract divergence at scale, not a single flaky test.

### 7) `cd frontend && npx tsc -b --noEmit`

Result:
- Exit code 0.

Interpretation:
- Type-check gate currently passes locally.

### 8) `cd frontend && npx vite build`

Result:
- Exit code 0; build completes.
- Non-blocking warning about large chunks.

Interpretation:
- Build gate currently passes locally.
- Frontend red signal is concentrated in runtime tests, not TS compilation/build.

### 9) Python 3.12 local parity check attempt

Command:
- `python3.12 -m pip install -r requirements-dev.txt >/tmp/pip312.log && python3.12 -m pytest -q tests/test_truth_guardrails_backend.py`

Result:
- Failed immediately: `/usr/bin/python3.12: No module named pip`.

Interpretation:
- Local 3.12 environment cannot reproduce CI matrix leg directly due missing pip bootstrap. This is a local tooling limitation, not evidence about repo behavior on CI.

## Failure taxonomy (current local evidence)

## A) Backend branch-local failures (reproduced)

1. Golden-path run listing classification leak
- Symptom: `/api/runs` includes classified non-live session payloads without explicit opt-in.
- Evidence: failing assertion in `test_runs_list_excludes_classified_non_live_sessions_without_explicit_demo_opt_in`.
- Likely mechanism: `_list_runtime_runs()` currently appends all `golden-path-session-*.json` rows via `_session_health(run_id)` and does not explicitly suppress non-live classified payloads beyond Archive Siege-specific allowance behavior.

2. Workflow-state availability/contract mismatch
- Symptom: initial workflow-state read for newly created run returned 404 when test expected 200.
- Evidence: failing assertion in `test_workflow_state_endpoint_rejects_classified_non_live_state_without_opt_in`.
- Likely mechanism: `_workflow_state_payload()` hard-returns 404 when `_workflow_state_health()` is `missing`; this can race or contract-drift against test expectation that initial state should be available.

## B) Frontend branch-local failures (reproduced)

- 57 failing Vitest tests across multiple domains (editor contract guardrails, results routing, run detail truth, handoff/status semantics, setup labels, app redirect/toaster placement).
- The breadth indicates systemic expectation drift (UI behavior and copy/routing contracts) rather than one isolated component regression.

## C) Known baseline failures already tracked in `docs/ACTIVE_ISSUES.md`

Tracked high-severity open items include:
- Backend Golden Path run/session read CI-equivalent proof still open.
- Frontend full-suite CI-equivalent proof across tests + type-check + build still open.

Local reproduction aligns with these remaining-open baseline items:
- Backend tests: not green.
- Frontend tests: not green.
- Frontend type-check/build: green.

## D) Doc-impact receipt / verification-discipline failures

- `doc-impact` script itself passed locally when run with clean tree.
- No local evidence (in this checkout state) of a current doc-impact failure.
- However, CI can legitimately fail `doc-impact` on PRs that modify protected paths without one of:
  - `docs/CURRENT_STATE.md` update,
  - `docs/ACTIVE_ISSUES.md` update, or
  - valid `docs/status/DOC_IMPACT.yaml` no-doc-impact receipt update.

## E) Environment/setup-only failures

1. Local missing Python deps before install
- Initial backend run failed only due missing `httpx`.
- Resolved by installing `requirements-dev.txt`.
- Not a CI root cause because CI installs deps explicitly.

2. Local inability to reproduce Python 3.12 leg
- `python3.12` exists but has no `pip` module in this container image.
- Prevents local 3.12 parity run; does not prove CI state either way.

3. Inability to inspect live remote `main` / PR heads
- Remote GitHub access for this repo requires auth in this environment; no direct live-branch log comparison was possible.

## F) False-assumption corrections

- “Backend failure is just missing dependency” is false as a complete explanation:
  - Missing dependency explained only the first local run pre-install.
  - After CI-equivalent dependency install, true backend test failures remained.

- “Frontend is failing type-check/build” is false for current local state:
  - `tsc` and `vite build` pass.
  - The red surface is the frontend test suite.

## Root-cause ledger (current evidence)

1. **Golden-path classified non-live gating leak in run listing**
- Scope: Backend run-list truth guardrails.
- Severity: High.
- Files/systems: `tests/test_truth_guardrails_backend.py`, `src/novelwriter/web/app.py` (`_list_runtime_runs`, `_session_health`, classification gate path).
- Tracked in ACTIVE_ISSUES: Broadly yes (backend Golden Path CI-equivalent proof remains open), but this specific failing case should be explicitly listed if not already.
- Blocks feature work: Yes for truthful runtime claims.
- Blocks truthful docs/status claims: Yes.
- Must fix before deferred mechanics: Yes.

2. **Workflow-state initial availability/contract mismatch**
- Scope: Backend workflow-state endpoint truth contract.
- Severity: High.
- Files/systems: `tests/test_truth_guardrails_backend.py`, `src/novelwriter/web/app.py` (`_workflow_state_payload`, `_workflow_state_health`).
- Tracked in ACTIVE_ISSUES: Covered by backend Golden Path/session-load CI-equivalent open issue.
- Blocks feature work: Yes for backend trustworthiness.
- Blocks truthful docs/status claims: Yes.
- Must fix before deferred mechanics: Yes.

3. **Large-scale frontend behavior/test contract divergence**
- Scope: Frontend tests across routing, editor guardrails, handoff/results, run detail truth, setup copy.
- Severity: High.
- Files/systems: test suite under `frontend/src/test/*`; implicated runtime surfaces include `frontend/src/pages/ExportPage.tsx` and related routing/editor/results pages.
- Tracked in ACTIVE_ISSUES: Yes (frontend full-suite/type-check/build proof still open).
- Blocks feature work: Yes (cannot claim stable baseline).
- Blocks truthful docs/status claims: Yes.
- Must fix before deferred mechanics: Yes.

4. **Doc-impact discipline drift risk (process, not currently reproduced failure)**
- Scope: PR hygiene/compliance.
- Severity: Medium.
- Files/systems: `.github/workflows/ci.yml`, `scripts/check_doc_impact.py`, `docs/status/DOC_IMPACT.yaml`.
- Tracked in ACTIVE_ISSUES: Not explicitly as an open issue row.
- Blocks feature work: Indirectly.
- Blocks truthful docs/status claims: Yes when violated.
- Must fix before deferred mechanics: Should be enforced as working discipline.

## Dependency-aware minimal fix order to return to trustworthy green

1. **Stabilize backend truth-guardrail failures first (specific failing cases in `tests/test_truth_guardrails_backend.py`).**
   - Why first: backend session/workflow truth is a foundational contract; until this is green, status claims and downstream work are untrustworthy.

2. **Re-run full backend CI-equivalent suite (`scripts/test/python.sh`) on a clean CI-like environment after fixing those two cases.**
   - Why second: verify there are no additional backend regressions hidden behind current failures.

3. **Stabilize frontend test suite (`npm test --prefix frontend`) focusing on shared contract drift clusters (editor guardrails, results/handoff, run detail truth, routing/copy expectations).**
   - Why third: this is currently the largest red surface and primary blocker on frontend leg.

4. **Keep `tsc` and `vite build` in the verification loop, but treat them as already-green checks for this snapshot.**
   - Why fourth: they are currently green; they confirm no compile/build regressions while test fixes land.

5. **Enforce doc-impact receipt discipline on each PR while red-to-green work proceeds.**
   - Why fifth: avoids false “all good” merges and preserves auditability/truthfulness.

## Readiness conclusion for deferred mechanics

Current state is **not ready** to move on to:
- surgical Flow Through propagation,
- automated edit migration,
- partial-chapter composition,
- cross-chapter coherence regeneration.

Reason: CI-equivalent baseline is not trustworthy green yet (backend truth-guardrail failures and large frontend test-suite red state remain).
