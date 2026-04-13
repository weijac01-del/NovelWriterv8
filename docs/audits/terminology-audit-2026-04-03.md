> **Historical snapshot (non-authoritative):** This audit may contain superseded terminology. Use `docs/architecture/README.md`, `docs/CURRENT_STATE.md`, and `docs/ACTIVE_ISSUES.md` for active truth.

1. Policy summary
- Writer-facing product language must use canonical terms from `08_CANONICAL_TERMINOLOGY_POLICY.md`: **Workflow** (not run/pipeline), **Document** (not artifact), **Blueprint** (not spec), **Writing Studio** (not workstation), **Readiness / Readiness Check** (not validation), **Advanced Source / Source** (not raw JSON), **Version / Version Tree** (not revision/lineage labels), **Story Controls** (not runtime controls), and **Planning Board** (not planning hub/workspace).
- Section-level preferred writer-facing labels are binding in visible fields: **Story Structure / Story Structure Framework / Beat Sheet / Chapter Outline**, **Market Positioning / Target Audience / Reader Promise / Comp Titles / Series Plan**, and **World & Setting / Continuity Notes / Story Facts / Setups & Payoffs / Open Threads**.
- Mixed visible terminology on one surface is disallowed (e.g., Workflow + Run, Blueprint + Spec, Document + Artifact).
- Implementation boundary for terminology sweeps: normalize writer-facing copy only; do not rewrite internal IDs or heuristically transform backend key/path values as display policy.

2. Confirmed direct terminology violations
- File: `frontend/src/pages/RunDetailPage.tsx`
  - Exact visible string: `Run Health Summary`
  - Why it violates the policy: Uses “Run” in a writer-facing card title on a Workflow detail surface.
  - Required replacement: `Workflow Health Summary`
  - Severity: High

- File: `frontend/src/pages/RunDetailPage.tsx`
  - Exact visible string: `Run ID: ...`
  - Why it violates the policy: Uses “Run” as a primary visible noun; policy requires Workflow language.
  - Required replacement: `Workflow ID: ...`
  - Severity: High

- File: `frontend/src/pages/SearchPage.tsx`
  - Exact visible string: `Workflow Runs`
  - Why it violates the policy: “Runs” remains visible on the scope button.
  - Required replacement: `Workflows`
  - Severity: High

- File: `frontend/src/pages/SearchPage.tsx`
  - Exact visible string: `Tip: search by project title, run ID, or document type...`
  - Why it violates the policy: “run ID” is forbidden writer-facing wording.
  - Required replacement: `workflow ID`
  - Severity: Medium

- File: `frontend/src/pages/DashboardPage.tsx`
  - Exact visible string: `Workflow Runs`
  - Why it violates the policy: Writer-facing stat label still uses “Runs”.
  - Required replacement: `Workflows`
  - Severity: High

- File: `frontend/src/pages/ArtifactBrowserPage.tsx`
  - Exact visible string: `...project document library for governed writing artifacts`
  - Why it violates the policy: Visible copy uses forbidden `artifacts` instead of `documents`.
  - Required replacement: `...project document library for governed writing documents` (or equivalent writer-facing sentence without “artifacts”).
  - Severity: High

- File: `frontend/src/pages/ArtifactDetailPage.tsx`
  - Exact visible string: `Validating…`
  - Why it violates the policy: Visible action-state label uses forbidden validation language.
  - Required replacement: `Running readiness check…`
  - Severity: Medium

- File: `frontend/src/components/editor/BlueprintGuidedEditor.tsx`
  - Exact visible string: `Beat Model`
  - Why it violates the policy: Section 6.1 forbids this label in writer-facing copy.
  - Required replacement: `Story Structure Framework` or `Beat Sheet` (based on intended meaning).
  - Severity: High

- File: `frontend/src/components/editor/BlueprintGuidedEditor.tsx`
  - Exact visible string: `Series Strategy`
  - Why it violates the policy: Section 6.3 forbids this label.
  - Required replacement: `Series Plan`
  - Severity: High

- File: `frontend/src/components/editor/BlueprintGuidedEditor.tsx`
  - Exact visible string: `Canonical Facts`
  - Why it violates the policy: Section 6.4 forbids this label.
  - Required replacement: `Story Facts`
  - Severity: High

- File: `frontend/src/components/editor/BlueprintGuidedEditor.tsx`
  - Exact visible string: `Setup / Payoff Pairs`
  - Why it violates the policy: Section 6.4 forbids this phrasing.
  - Required replacement: `Setups & Payoffs`
  - Severity: High

- File: `frontend/src/components/editor/BlueprintGuidedEditor.tsx`
  - Exact visible string: `Unresolved Threads`
  - Why it violates the policy: Section 6.4 forbids this label.
  - Required replacement: `Open Threads`
  - Severity: High

3. Confirmed mixed-terminology surfaces
- File: `frontend/src/pages/RunDetailPage.tsx`
  - Surface/component: Workflow detail header + run summary card
  - Competing terms found: `Workflow Detail`, `Workflow Timeline`, `Workflow Map` vs `Run Health Summary`, `Run ID`
  - Why the mix is bad: It forces writers to parse two nouns for the same concept and undermines policy consistency.
  - Recommended canonical set: Use `Workflow` consistently (`Workflow ID`, `Workflow Health Summary`).

- File: `frontend/src/pages/SearchPage.tsx`
  - Surface/component: Search scope + helper copy
  - Competing terms found: `Workflow Runs`, `workflow run records`, `run ID` alongside `Workflow` and `documents`
  - Why the mix is bad: Mixed nouns in one search surface degrade findability and language coherence.
  - Recommended canonical set: `Workflows`, `workflow records`, `workflow ID`.

- File: `frontend/src/pages/DashboardPage.tsx`
  - Surface/component: Key outputs and recent list
  - Competing terms found: `Workflow Runs` and `Recent Workflows`
  - Why the mix is bad: Same page uses both noun forms for identical entity.
  - Recommended canonical set: `Workflows` everywhere.

- File: `frontend/src/components/editor/BlueprintGuidedEditor.tsx`
  - Surface/component: Blueprint guided fields
  - Competing terms found: canonical preferred terms (`Story Structure`, `Chapter Outline`) mixed with forbidden field labels (`Beat Model`, `Series Strategy`, `Canonical Facts`, `Setup / Payoff Pairs`, `Unresolved Threads`)
  - Why the mix is bad: The guided editor is the primary writer-facing Blueprint surface; mixed lexicon weakens canonical term migration.
  - Recommended canonical set: section 6 preferred set only.

4. Machine-facing visible language that is not strong enough
- File: `frontend/src/pages/EditorPage.tsx`
  - Exact visible string: `Editor contract invalid`
  - Why it still reads like admin/dev/backend language: “contract” is implementation vocabulary, not writer language.
  - Better writer-facing replacement: `This document can’t be opened in guided editing right now.`
  - Severity: Medium

- File: `frontend/src/pages/EditorPage.tsx`
  - Exact visible string: `The structured editor requires both a JSON schema and a UI schema...`
  - Why it still reads like admin/dev/backend language: Exposes schema jargon to writers outside a clearly technical developer context.
  - Better writer-facing replacement: `Guided editing is temporarily unavailable for this document. Use Advanced Source if you need direct access.`
  - Severity: Medium

- File: `frontend/src/pages/WorkstationPage.tsx`
  - Exact visible string: `Blueprint version: SPEC-000001`
  - Why it still reads like admin/dev/backend language: Exposes technical ID prefix (`SPEC-`) on a primary workspace panel.
  - Better writer-facing replacement: `Blueprint Version: <version label>` (hide technical prefix unless in explicitly advanced context).
  - Severity: Low

- File: `frontend/src/pages/WorkstationPage.tsx`
  - Exact visible string: `Missing story control: runtime_controls...`
  - Why it still reads like admin/dev/backend language: Shows raw control paths/keys instead of human labels.
  - Better writer-facing replacement: `Missing Story Control: <friendly control name>`.
  - Severity: Medium

- File: `frontend/src/pages/ArtifactDetailPage.tsx`
  - Exact visible string: `Scorecard`, `Evidence:`, `Revision approach`, `Scope of change`, `Confidence`
  - Why it still reads like admin/dev/backend language: Feels QA/reporting-console heavy for writer-facing detail pages.
  - Better writer-facing replacement: `Editorial Summary`, `Examples`, `Suggested revision approach`, `Estimated impact`, `Confidence level`.
  - Severity: Low

5. Tests/docs that still encode stale visible terminology
- File: `frontend/src/test/workstation-editor-contract.test.tsx`
  - Exact stale string/assertion/doc statement: repeated assertions for visible text `Novel Spec`
  - What it should say instead: `Novel Blueprint` (or `Blueprint` depending on target label).

- File: `frontend/src/test/app-layout-toast-motion.test.tsx`
  - Exact stale string/assertion/doc statement: assertion for visible label `Runs`
  - What it should say instead: `Workflow History` or `Workflows` depending on surface.

- File: `frontend/src/test/project-routing-truth.test.tsx`
  - Exact stale string/assertion/doc statement: route/assertion comments and expectations around `Runs` and `Artifacts Route` copy in user-visible test doubles.
  - What it should say instead: `Workflow` / `Documents` in visible copy assertions.

- File: `frontend/src/test/compare-page.test.tsx`
  - Exact stale string/assertion/doc statement: `Raw Diff`
  - What it should say instead: `Source Diff` or `Document Diff` (consistent with Advanced Source terminology posture).

- File: `docs/CURRENT_STATE.md`
  - Exact stale string/assertion/doc statement: claims that Blueprint detail framing and main Blueprint surfaces now prefer canonical writer-facing terminology.
  - What it should say instead: should be qualified to reflect outstanding visible drift (Run/Runs labels and forbidden Blueprint field labels still present).

6. Priority cleanup list
- 1) Replace all visible `Run/Runs` remnants on Workflow surfaces (Run Detail, Search, Dashboard).
- 2) Remove visible `artifacts` from writer-facing copy in Document Library subtitle text.
- 3) Normalize Blueprint guided field labels to section 6 preferred terms (`Beat Model`, `Series Strategy`, `Canonical Facts`, `Setup / Payoff Pairs`, `Unresolved Threads` first).
- 4) Replace visible validation verb forms (`Validating…`) with readiness language.
- 5) Rewrite machine-facing error/help strings in Editor/Workstation that expose schema/path internals on default writer surfaces.
- 6) Update stale frontend visible-copy tests to canonical language so regressions fail correctly.
- 7) Reconcile CURRENT_STATE terminology claims with live UI reality after label cleanup lands.
