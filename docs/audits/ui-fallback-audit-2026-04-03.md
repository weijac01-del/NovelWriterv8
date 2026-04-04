# UI Fallback / Stateless UX Audit — 2026-04-03

## How to use this audit
- This artifact is meant to drive a **targeted UX remediation backlog** across copy, state rendering, and test expectations.
- **Supersession note:** This document supersedes the earlier fallback-UX draft that previously lived at `docs/status/UX_FALLBACK_AUDIT_2026-04-03.md`.
- Operational intent: this queue is intended to drive **both** a focused copy-only pass **and** a broader UX/state remediation pass for high-risk primary surfaces.
- Use the `Remediation type` field to split work into:
  - `copy-only` sweeps,
  - `rendering/state issue` fixes,
  - `backend/data-contract issue` follow-ups,
  - `test debt only` updates,
  - `needs product decision` decisions.
- Execution order:
  1. Critical `rendering/state issue` and `needs product decision` items on Editor/Workstation.
  2. Shared primitive `copy-only` defaults that leak generic tone globally.
  3. `test debt only` updates so tests stop blessing weak fallback language.

## 1) Audit lens
This audit flags UI states that read as scaffold/fallback/admin-shell behavior rather than governed writing product behavior. In-scope weakness includes generic null labels, internal-only error framing, vague helper copy, and sparse surface behavior that lacks intentional next-action guidance.

## 2) Confirmed weak empty states

### E-01 Shared empty-state default
- **File:** `frontend/src/components/shared/EmptyState.tsx`
- **Exact string / behavior:** `Nothing here yet.` default empty variant message.
- **Why weak:** Generic placeholder with no workflow context or action.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Replace global default with domain-required message props, or enforce contextual defaults per surface.
- **Severity:** High.

### E-02 Shared table fallback
- **File:** `frontend/src/components/shared/DataTable.tsx`
- **Exact string / behavior:** `No data available` default table empty message.
- **Why weak:** Generic admin fallback; collapses product framing.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Require empty messages at call sites with surface-specific context.
- **Severity:** High.

### E-03 Workstation unselected primary document
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string / behavior:** `No open document selected.` returned as main content fallback.
- **Why weak:** Primary writing surface can degrade into null-selection shell.
- **Evidence classification:** Confirmed live copy + confirmed code path.
- **Remediation type:** rendering/state issue + needs product decision.
- **Recommended fix direction:** Decide default-selection policy or stage-aware required action card.
- **Severity:** Critical.

### E-04 Workstation unselected checkpoint
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string / behavior:** `No review gate selected.` with generic selection instructions.
- **Why weak:** Internal gate semantics exposed as dead-end state.
- **Evidence classification:** Confirmed live copy + confirmed code path.
- **Remediation type:** rendering/state issue.
- **Recommended fix direction:** Auto-resolve active checkpoint when possible; otherwise explain exact prerequisite.
- **Severity:** High.

### E-05 Workstation binder empty
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string / behavior:** `No documents available yet.` in binder panel.
- **Why weak:** Sparse shell state with weak cause framing.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Differentiate “no Blueprint yet” vs “no generated docs yet” vs retrieval failure.
- **Severity:** High.

### E-06 Chapter queue not initialized
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string / behavior:** `No chapter packets have been initialized for this project yet.`
- **Why weak:** Queue-implementation language over writer-facing state.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Rewrite around governed drafting readiness and next step.
- **Severity:** Medium.

### E-07 Framework unselected state
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string / behavior:** `No framework selected` and companion null-state text.
- **Why weak:** Repetitive null markers with weak consequence guidance.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only + needs product decision.
- **Recommended fix direction:** Clarify impact of no framework and define intentional default framework posture.
- **Severity:** Medium.

### E-08 Planning board empties
- **File:** `frontend/src/pages/PlanningHubPage.tsx`; `frontend/src/pages/PlanningWorkspacePage.tsx`
- **Exact string / behavior:** `No planning boards yet`; `No chapters are available yet...`; `No corkboard cards yet...`.
- **Why weak:** Classic `No X yet` placeholders; low intent density.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Use explicit preconditions and mode-aware next actions.
- **Severity:** Medium.

### E-09 Golden-path results empties
- **File:** `frontend/src/components/golden-path/ResultsStep.tsx`
- **Exact string / behavior:** `No concept documents found`; `No blueprint document found`; `No manuscript draft is available yet`; `No editorial review notes are available yet`; `No export files available yet`.
- **Why weak:** Completion surface can read as missing modules instead of staged outcomes.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only + rendering/state issue.
- **Recommended fix direction:** Per-card absence reasons + provenance + next action.
- **Severity:** High.

### E-10 Blueprint guided section empties
- **File:** `frontend/src/components/editor/BlueprintGuidedEditor.tsx`
- **Exact string / behavior:** `No cast entries yet.` / `No relationship entries yet.` / `No world rules added yet.` / `No linked blueprint documents...`.
- **Why weak:** Feels like generic schema widget empties.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Replace with section-purpose prompts tied to readiness criteria.
- **Severity:** Medium.

## 3) Confirmed weak error states

### R-01 Editor contract/internal failure language
- **File:** `frontend/src/pages/EditorPage.tsx`
- **Exact string / behavior:** `Editor contract invalid`; `Guided editing is not available...`; manuscript-field contract error text.
- **Why weak:** Internal implementation detail leaks into writer-facing UX.
- **Evidence classification:** Confirmed live copy + confirmed code path.
- **Remediation type:** copy-only + backend/data-contract issue.
- **Recommended fix direction:** Introduce user-facing error taxonomy that maps contract failures to actionable recovery language.
- **Severity:** Critical.

### R-02 Workstation editor contract failure
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string / behavior:** `Editor contract invalid: manuscript field is not specified...`.
- **Why weak:** Same internal contract framing inside primary authoring workspace.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only + backend/data-contract issue.
- **Recommended fix direction:** Rephrase around artifact-mode availability and safe next action.
- **Severity:** Critical.

### R-03 Workflow status load failure
- **File:** `frontend/src/components/golden-path/ProgressStep.tsx`
- **Exact string / behavior:** `Unable to load workflow status. The workflow may still be starting up.`
- **Why weak:** Generic and speculative; weak recovery certainty.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Add run-specific fallback path and deterministic retry guidance.
- **Severity:** High.

### R-04 Shared error default
- **File:** `frontend/src/components/shared/EmptyState.tsx`
- **Exact string / behavior:** `Something went wrong.`
- **Why weak:** Pure placeholder boilerplate.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Disallow generic error defaults for product-facing surfaces.
- **Severity:** High.

### R-05 Generic unknown-error toasts
- **File:** `frontend/src/pages/EditorPage.tsx`; `frontend/src/pages/WorkstationPage.tsx`
- **Exact string / behavior:** `Save failed: ...`; `... failed: Unknown error`.
- **Why weak:** Mechanical error wrappers with low trust value.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only + backend/data-contract issue.
- **Recommended fix direction:** Add operation-specific failure copy and normalized error mapping.
- **Severity:** High.

## 4) Confirmed weak helper/subtitle/banner copy

### H-01 Editor helper line
- **File:** `frontend/src/pages/EditorPage.tsx`
- **Exact string:** `Edit this document, check for issues, and save when ready.`
- **Why weak:** Generic CRUD helper tone.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Tie helper to artifact role, governance implications, and current mode.
- **Severity:** High.

### H-02 Save-state labels
- **File:** `frontend/src/components/shared/SaveStateIndicator.tsx`
- **Exact string:** `No changes`; `Save failed`.
- **Why weak:** Minimal state labels without product semantics.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Make labels artifact-aware and disambiguate idle vs saved vs blocked.
- **Severity:** Medium.

### H-03 Workstation canned reassurance
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string:** `No blockers — ready for your next action.`
- **Why weak:** Generic affirmation with no concrete action target.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Replace with explicit next recommended action name.
- **Severity:** Medium.

### H-04 Governance null copy
- **File:** `frontend/src/components/shared/GovernancePanel.tsx`
- **Exact string:** `No impact reports.` / `No reconcile actions required.`
- **Why weak:** Compliance-critical surface collapses into generic nulls.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Provide affirmative governance-state summary with scope/time context.
- **Severity:** Medium.

### H-05 Project context gate detail
- **File:** `frontend/src/components/shared/ProjectContextGate.tsx`
- **Exact string:** `The requested project "..." is not available. Choose a project to continue.`
- **Why weak:** Correct but non-diagnostic and shell-like.
- **Evidence classification:** Confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Distinguish stale link, deleted project, or access mismatch in message variants.
- **Severity:** Medium.

## 5) Surfaces likely to render hollow/underdesigned (explicit interpretation section)

> These items are strictly implementation inferences from code patterns. They are **not** confirmed live rendering defects and should not be triaged as production incidents without runtime verification.

### S-01 Workstation high-density null-state pattern
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Observed code pattern:** Multiple independent panels with `No ...` fallback lines.
- **Interpretation (non-defect inference):** Under sparse data, this may read as disconnected null modules rather than a guided workflow.
- **Evidence classification:** Interpretation from confirmed code path.
- **Remediation type:** rendering/state issue + needs product decision.
- **Recommended fix direction:** Define surface-level fallback hierarchy with one dominant next-action card.

### S-02 Editor fallback hierarchy inversion
- **File:** `frontend/src/pages/EditorPage.tsx`
- **Observed code pattern:** Contract failures push toward advanced/source fallback.
- **Interpretation (non-defect inference):** Secondary technical surfaces may appear more actionable than the intended primary guided surface.
- **Evidence classification:** Interpretation from confirmed code path.
- **Remediation type:** rendering/state issue + needs product decision.
- **Recommended fix direction:** Keep Advanced Source secondary even in failure states; prioritize writer-safe recovery.

### S-03 AppLayout inspector placeholder
- **File:** `frontend/src/components/layout/AppLayout.tsx`
- **Observed code pattern:** `No content to display.` inspector fallback.
- **Interpretation (non-defect inference):** The side rail may read as unimplemented shell space under low-content contexts.
- **Evidence classification:** Interpretation from confirmed live copy.
- **Remediation type:** copy-only.
- **Recommended fix direction:** Add context-sensitive inspector-empty guidance.

## 6) Tests that currently bless weak framing

### T-01 Workstation null selection text assertions
- **File:** `frontend/src/test/workstation-page.test.tsx`; `frontend/src/test/workstation-truth.test.tsx`
- **Exact stale expectation:** `No open document selected.`
- **Evidence classification:** Confirmed test expectation.
- **Remediation type:** test debt only.
- **Recommended fix direction:** Assert stage-aware fallback copy with actionable guidance.

### T-02 Chapter queue empty text assertions
- **File:** `frontend/src/test/workstation-page.test.tsx`; `frontend/src/test/workstation-truth.test.tsx`
- **Exact stale expectation:** `No chapter packets have been initialized for this project yet.`
- **Evidence classification:** Confirmed test expectation.
- **Remediation type:** test debt only.
- **Recommended fix direction:** Assert writer-facing readiness framing.

### T-03 Framework empty text assertion
- **File:** `frontend/src/test/workstation-page.test.tsx`
- **Exact stale expectation:** `No framework selected`.
- **Evidence classification:** Confirmed test expectation.
- **Remediation type:** test debt only.
- **Recommended fix direction:** Assert consequence-aware framework fallback language.

### T-04 Editor contract-invalid assertions
- **File:** `frontend/src/test/editor-contract-guardrails.test.tsx`; `frontend/src/test/editor-page.test.tsx`
- **Exact stale expectation:** `Editor contract invalid` and related not-available phrasing.
- **Evidence classification:** Confirmed test expectation.
- **Remediation type:** test debt only + backend/data-contract issue.
- **Recommended fix direction:** Update tests to assert user-facing degraded-mode messaging taxonomy.

### T-05 Results and analytics empty-copy assertions
- **File:** `frontend/src/test/results-step.test.tsx`; `frontend/src/test/analytics-truth.test.tsx`
- **Exact stale expectation:** `No export files available yet`; `No project data yet`.
- **Evidence classification:** Confirmed test expectation.
- **Remediation type:** test debt only.
- **Recommended fix direction:** Assert provenance-aware empty states.

## 7) Prioritized remediation queue
1. **Critical:** R-01 / R-02 / E-03 (Editor/Workstation contract and null-selection states).
2. **High:** E-09 / R-05 / E-01 / E-02 (results-stack empties and shared primitive fallbacks).
3. **Medium but broad:** E-08 / E-10 / H-family updates + corresponding test debt (T-series).
4. **Product decision gate:** S-01 and S-02 before broad implementation sweep to avoid copy-only churn on unresolved state hierarchy.
