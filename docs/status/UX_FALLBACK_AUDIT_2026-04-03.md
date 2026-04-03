# UI Fallback / Stateless UX Audit (2026-04-03)

## 1. Audit lens
- This audit flags **live UI strings and rendering behaviors that read like scaffolding**, not intentional product language.
- In this repo, “fallback/stateless/placeholder-like” means any surface that:
  - uses generic null-state templates (`No X`, `Nothing here yet`, `No data available`) without workflow consequence,
  - reports errors in internal/system terms (`Editor contract invalid`) instead of writer-facing recovery,
  - shows defensive helper copy that could belong to any CRUD admin tool,
  - or renders sparse/empty blocks with little framing, causing trust collapse (“is this incomplete, broken, or just waiting?”).
- This audit intentionally separates **string-level weakness** from **surface-level hollowness**.

## 2. Confirmed weak empty states

### Item 1
- **File:** `frontend/src/components/shared/EmptyState.tsx`
- **Exact string or rendered behavior:** Default message fallback is `Nothing here yet.`
- **Why it is weak:** This is textbook scaffold copy. It says nothing about writing workflow state, missing prerequisites, or next action.
- **Better product posture:** Empty states should declare governed context (“No Blueprint selected for this panel”) plus immediate next step.
- **Severity:** High

### Item 2
- **File:** `frontend/src/components/shared/DataTable.tsx`
- **Exact string or rendered behavior:** Default table fallback `No data available`.
- **Why it is weak:** Generic admin-table placeholder; no domain framing.
- **Better product posture:** Table-specific, workflow-specific empties (e.g., no workflows run yet vs filters excluded results).
- **Severity:** High

### Item 3
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string or rendered behavior:** `No open document selected.` rendered as terminal panel state.
- **Why it is weak:** The primary writing surface can degrade to “no selection” text instead of steering to a known default task.
- **Better product posture:** Contextual prompt tied to current stage/checkpoint with one-click path.
- **Severity:** Critical

### Item 4
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string or rendered behavior:** `No review gate selected.` and follow-up instructional text.
- **Why it is weak:** Internal gating construct exposed as null-state UI; feels like an unbound control panel.
- **Better product posture:** Resolve to active checkpoint automatically, or explicitly state why no gate can be active.
- **Severity:** High

### Item 5
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string or rendered behavior:** `No documents available yet.` in binder panel.
- **Why it is weak:** High-level shell empties out with minimal recovery context.
- **Better product posture:** Explain whether project has no Blueprint, no generated artifacts, or load failure.
- **Severity:** High

### Item 6
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string or rendered behavior:** `No chapter packets have been initialized for this project yet.`
- **Why it is weak:** Correct but system-facing; speaks in backend queue terms.
- **Better product posture:** Writer-facing framing around chapter workflow readiness and why packets are pending.
- **Severity:** Medium

### Item 7
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string or rendered behavior:** `No framework selected` badge/text repeated across planning controls.
- **Why it is weak:** Repetitive null marker; little consequence framing.
- **Better product posture:** Tie absence to concrete effects on labels/structure and offer deliberate default choice flow.
- **Severity:** Medium

### Item 8
- **File:** `frontend/src/pages/PlanningHubPage.tsx`
- **Exact string or rendered behavior:** `No planning boards yet`.
- **Why it is weak:** Bare “yet” empty-state trope.
- **Better product posture:** Explain entry paths and what board creation unlocks in Workflow/Writing Studio.
- **Severity:** Medium

### Item 9
- **File:** `frontend/src/pages/PlanningWorkspacePage.tsx`
- **Exact string or rendered behavior:** `No chapters are available yet. Complete planning first.` and `No corkboard cards yet. Planning documents will appear here.`
- **Why it is weak:** Reads as static placeholder copy; does not indicate missing artifacts vs not-loaded vs not-created.
- **Better product posture:** Distinguish between “not planned,” “not generated,” and “filtered out.”
- **Severity:** Medium

### Item 10
- **File:** `frontend/src/components/golden-path/ResultsStep.tsx`
- **Exact string or rendered behavior:** `No concept documents found`, `No blueprint document found`, `No manuscript draft is available yet`, `No editorial review notes are available yet`, `No export files available yet`.
- **Why it is weak:** Results view stacks generic absences, making completion feel hollow.
- **Better product posture:** For each artifact class, show expected provenance + why absent + what to do next.
- **Severity:** High

### Item 11
- **File:** `frontend/src/components/editor/BlueprintGuidedEditor.tsx`
- **Exact string or rendered behavior:** `No cast entries yet.`, `No relationship entries yet.`, `No world rules added yet.`, `No linked blueprint documents are recorded in this revision.`
- **Why it is weak:** Form-section empties read like unconfigured schema widgets.
- **Better product posture:** Section-intent prompts (“Define the minimum cast needed for Chapter 1 handoff”).
- **Severity:** Medium

### Item 12
- **File:** `frontend/src/pages/AnalyticsPage.tsx`
- **Exact string or rendered behavior:** `No progress metrics recorded yet` and card title `No project data yet`.
- **Why it is weak:** Extremely generic and demotivating; no explanation of data prerequisites.
- **Better product posture:** Connect absence to unrun workflow stages and first meaningful metric event.
- **Severity:** Medium

## 3. Confirmed weak error states

### Item 1
- **File:** `frontend/src/pages/EditorPage.tsx`
- **Exact string or rendered behavior:** `Editor contract invalid`; `Guided editing is not available...`; `Editor contract invalid: manuscript field is not specified. Editing is not available.`
- **Why it is weak:** Internal contract language leaks implementation details and sounds brittle/technical.
- **Better product posture:** Writer-facing explanation of why editor mode cannot load and safe recovery choices.
- **Severity:** Critical

### Item 2
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string or rendered behavior:** `Editor contract invalid: manuscript field is not specified. Use the document editor or check the artifact state.`
- **Why it is weak:** Same low-trust internal framing in a core authoring surface.
- **Better product posture:** Human task framing tied to selected artifact/checkpoint.
- **Severity:** Critical

### Item 3
- **File:** `frontend/src/components/golden-path/ProgressStep.tsx`
- **Exact string or rendered behavior:** `Unable to load workflow status. The workflow may still be starting up.`
- **Why it is weak:** Generic availability message with speculative cause and no concrete fallback path.
- **Better product posture:** Project/run-aware failure state with known refresh semantics and where partial outputs live.
- **Severity:** High

### Item 4
- **File:** `frontend/src/components/shared/EmptyState.tsx`
- **Exact string or rendered behavior:** Default error variant message `Something went wrong.`
- **Why it is weak:** Absolute boilerplate; zero product specificity.
- **Better product posture:** Domain-specific failure blocks should be mandatory, not optional.
- **Severity:** High

### Item 5
- **File:** `frontend/src/pages/EditorPage.tsx`, `frontend/src/pages/WorkstationPage.tsx`
- **Exact string or rendered behavior:** Toast patterns `Save failed: ...`, `... failed: Unknown error`.
- **Why it is weak:** Mechanical failure prefix + “Unknown error” fallback undermines confidence and debuggability.
- **Better product posture:** Map known operation class + user-safe recovery + incident hint.
- **Severity:** High

## 4. Confirmed weak helper / subtitle / banner copy

### Item 1
- **File:** `frontend/src/pages/EditorPage.tsx`
- **Exact string:** `Edit this document, check for issues, and save when ready.`
- **Why it sounds generic or low-trust:** Could appear in any JSON editor; no governed-writing signal.
- **Better product posture:** Name the exact artifact role and decision impact.
- **Severity:** High

### Item 2
- **File:** `frontend/src/components/shared/SaveStateIndicator.tsx`
- **Exact string:** `No changes`, `Save failed`.
- **Why it sounds generic or low-trust:** Minimal status words with no domain semantics; “No changes” can read like passive idle shell state.
- **Better product posture:** Artifact-aware status (“Blueprint unchanged since last save”).
- **Severity:** Medium

### Item 3
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **Exact string:** `No blockers — ready for your next action.`
- **Why it sounds generic or low-trust:** Canned affirmation not anchored to actual next action.
- **Better product posture:** Name explicit next governed action for the selected packet/checkpoint.
- **Severity:** Medium

### Item 4
- **File:** `frontend/src/components/shared/GovernancePanel.tsx`
- **Exact string:** `No impact reports.` and `No reconcile actions required.`
- **Why it sounds generic or low-trust:** Compliance-adjacent surfaces collapse to terse null text.
- **Better product posture:** State governance health and what timeline/scope was evaluated.
- **Severity:** Medium

### Item 5
- **File:** `frontend/src/components/shared/RevisionTimeline.tsx`
- **Exact string:** `No revision history available.`
- **Why it sounds generic or low-trust:** Ambiguous between first revision, failed fetch, or retention gap.
- **Better product posture:** Distinguish “first version” from “history unavailable.”
- **Severity:** Medium

### Item 6
- **File:** `frontend/src/components/shared/ProjectContextGate.tsx`
- **Exact string:** `The requested project "..." is not available. Choose a project to continue.`
- **Why it sounds generic or low-trust:** Correct but shell-like; no route-aware explanation of what failed.
- **Better product posture:** Clarify stale link vs deleted project vs access mismatch.
- **Severity:** Medium

## 5. Surfaces likely to still render hollow or underdesigned

### Item 1
- **File:** `frontend/src/pages/WorkstationPage.tsx`
- **What in the live code suggests that:** Many areas render sparse `<p className="text-xs text-muted">No ...</p>` lines across queue, console, review, status history, diff prompts, and binder empty paths.
- **Why it still risks the same old “blank / dead / fake” feeling:** The surface can become a matrix of absence statements without a dominant guided action.

### Item 2
- **File:** `frontend/src/pages/EditorPage.tsx`
- **What in the live code suggests that:** Contract failures route user toward Advanced Source; raw mode remains a prominent recovery path when guided/manuscript are unavailable.
- **Why it still risks the same old “blank / dead / fake” feeling:** Primary writer experience degrades into technical fallback language and source editing posture.

### Item 3
- **File:** `frontend/src/components/layout/AppLayout.tsx`
- **What in the live code suggests that:** Inspector pane fallback `No content to display.`
- **Why it still risks the same old “blank / dead / fake” feeling:** Side surfaces visibly collapse into shell placeholder text instead of contextual guidance.

### Item 4
- **File:** `frontend/src/components/golden-path/ResultsStep.tsx`
- **What in the live code suggests that:** Multiple result sections independently show `No ...` empties.
- **Why it still risks the same old “blank / dead / fake” feeling:** Completion screen can read like a set of missing modules rather than orchestrated outcomes.

### Item 5
- **File:** `frontend/src/pages/PlanningWorkspacePage.tsx`
- **What in the live code suggests that:** Chapter/corkboard empty panels rely on single-line placeholders.
- **Why it still risks the same old “blank / dead / fake” feeling:** Planning board can look like inert template scaffolding when data is thin.

### Item 6
- **File:** `frontend/src/pages/AnalyticsPage.tsx`
- **What in the live code suggests that:** Empty analytics mode uses no-data title/subtitle with generic instructional card.
- **Why it still risks the same old “blank / dead / fake” feeling:** The page appears stateless unless strong first-run framing exists.

### Item 7
- **File:** `frontend/src/pages/SearchPage.tsx`
- **What in the live code suggests that:** Empty search state title `No matches yet`.
- **Why it still risks the same old “blank / dead / fake” feeling:** Weakly framed search miss with no quality signal or query guidance.

## 6. Tests that currently bless weak copy or weak state framing

### Item 1
- **File:** `frontend/src/test/workstation-page.test.tsx`, `frontend/src/test/workstation-truth.test.tsx`
- **Exact stale expectation:** `No open document selected.`
- **What stronger expectation should replace it:** Assert context-rich fallback with stage-aware next action and selected project framing.

### Item 2
- **File:** `frontend/src/test/workstation-page.test.tsx`, `frontend/src/test/workstation-truth.test.tsx`
- **Exact stale expectation:** `No chapter packets have been initialized for this project yet.`
- **What stronger expectation should replace it:** Assert explicit governed workflow consequence + action target, not queue jargon only.

### Item 3
- **File:** `frontend/src/test/workstation-page.test.tsx`
- **Exact stale expectation:** `No framework selected`.
- **What stronger expectation should replace it:** Assert explanatory state linking framework absence to downstream language/structure behavior.

### Item 4
- **File:** `frontend/src/test/editor-contract-guardrails.test.tsx`, `frontend/src/test/editor-page.test.tsx`
- **Exact stale expectation:** `Editor contract invalid` and related “not available” phrasing.
- **What stronger expectation should replace it:** Assert writer-facing degraded-mode messaging with clear recovery path.

### Item 5
- **File:** `frontend/src/test/results-step.test.tsx`
- **Exact stale expectation:** `No export files available yet`.
- **What stronger expectation should replace it:** Assert run-aware export absence framing (scope/provenance/next action).

### Item 6
- **File:** `frontend/src/test/analytics-truth.test.tsx`
- **Exact stale expectation:** `No project data yet`.
- **What stronger expectation should replace it:** Assert analytics-empty copy that ties missing metrics to first-run milestones.

## 7. Top cleanup list
1. **Editor contract failure language in Editor + Workstation** (`Editor contract invalid`, `not available`) — most trust-damaging because it exposes internals in core writing flows.
2. **Workstation null-selection states** (`No open document selected`, `No review gate selected`) — makes primary authoring surface feel unbound.
3. **ResultsStep stacked empties** (`No concept/blueprint/draft/export...`) — completion surface can feel fake/incomplete.
4. **Global shared fallbacks** (`Nothing here yet`, `No data available`, `Something went wrong`) — scaffolding defaults still present in reusable primitives.
5. **Analytics/search/planning no-data framing** (`No project data yet`, `No matches yet`, `No planning boards yet`) — broad product surfaces still read as generic shells.
