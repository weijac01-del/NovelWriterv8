# Blueprint Refinement Spec

**Project:** NovelWriter  
**Status:** Canon-ready refinement spec (architecture-alignment)  
**Date:** 2026-04-13  
**Depends on:** `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`, `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, `08_CANONICAL_TERMINOLOGY_POLICY.md`

## 1. Purpose

This document codifies the settled Blueprint product model as a repo-ready refinement spec aligned to the architecture canon and current implementation lane.

It exists to:
- formalize Blueprint’s governing role and surface boundaries,
- lock the canonical Blueprint Section model and section semantics,
- define landing-page/editor/completion behavior in canonical product language,
- prevent regressions into document-library/admin-source framing in normal writer flow,
- provide a canon-ready bridge artifact that can be folded into broader architecture docs without re-debating product direction.

## 2. Governing law

This refinement is governed by the architecture authority stack:
1. `docs/architecture/` canon files,
2. `docs/CURRENT_STATE.md` for live implementation truth,
3. `docs/ACTIVE_ISSUES.md` for open issues.

Within that stack, this spec follows and reinforces the settled rule:
- **Blueprint is the governing upstream surface.**
- **Blueprint defines the book.**
- **Planning Studio operationalizes the book.**
- **Writing Studio writes the book.**

This document refines Blueprint semantics and behavior. It does not create a parallel status tracker and does not supersede architecture canon authority rules.

## 3. Boundary rules

1. Blueprint Sections are edited only in Blueprint.
2. Blueprint is not a Planning Studio surface.
3. Blueprint is not a Writing Studio document surface.
4. Blueprint must not be framed in normal writer flow as an ordinary document library, artifact inventory, admin panel, or source-object list.
5. Internal persistence details (`novel_spec`, child-document envelopes, IDs, schema keys, source payloads) remain implementation-layer concerns, not primary writer-facing navigation semantics.
6. No regression to “Foundation Documents” framing as the user-facing meaning of Blueprint.
7. Writing Studio may consume Blueprint as read-only reference while drafting chapter prose; it must not become the editable home of Blueprint Sections.
8. Planning Studio may consume Blueprint authority downstream; it must not be presented as the editing home of Blueprint Sections.

## 4. Blueprint Section inventory

The canonical writer-facing Blueprint Section inventory is exactly:

1. **Premise & Positioning**
2. **Story Structure**
3. **Cast**
4. **World & Continuity**
5. **Chapter Spine**
6. **Style & Editorial Intent**
7. **Revision Guardrails**

No additional section should be introduced into the default Blueprint section browser unless canon is explicitly updated.

## 5. Section-by-section refinement

### 5.1 Premise & Positioning

**Purpose:** Define the project’s governing narrative promise and market-facing shape.

**Belongs here:** premise, logline, hook, audience framing, positioning, comp framing, thematic promise, core concept/synopsis.

**Does not belong here:** chapter-by-chapter operational sequencing, scene logistics, prose draft text, revision task queues.

**Recommended structured fields:** `premise`, `logline`, `hook`, `genre`, `subgenre`, `audience`, `thematic_promise`, positioning/comps fields.

**Recommended richer section-owned content:** narrative-positioning rationale, market-fit nuance, promise-risk notes, alternative hooks under evaluation.

**Section-specific completion meaning:** complete when premise anchor, positioning anchor, and deeper promise clarity are all materially present.

**Downstream impact:** governs planning assumptions, chapter targeting, and prose intent framing across Planning Studio and Writing Studio.

### 5.2 Story Structure

**Purpose:** Define governing narrative architecture and progression logic.

**Belongs here:** structure framework, act/beat progression, turning-point posture, central conflict/themes, resolution direction.

**Does not belong here:** scene-level task board operations, chapter drafting prose, implementation-only runtime/debug metadata.

**Recommended structured fields:** structure model/framework IDs, act summaries, midpoint/climax anchors, central conflict/theme fields.

**Recommended richer section-owned content:** rationale for framework choice, alternate structure options, risk/contingency notes, escalation map commentary.

**Section-specific completion meaning:** complete when structural frame, multi-act progression, key turning points, and narrative argument are coherently specified.

**Downstream impact:** constrains planning decomposition and drafting trajectory; informs readiness and revision triage when structural drift appears.

### 5.3 Cast

**Purpose:** Define character governance for roles, arcs, conflicts, and relationship dynamics.

**Belongs here:** protagonist anchor, major character set, role clarity, want/need/arc/wound posture, key relationship dynamics.

**Does not belong here:** scene execution minutiae, chapter prose passages, decorative trivia that has no story function.

**Recommended structured fields:** character arrays, role labels, arc fields, relationship links, protagonist marker fields.

**Recommended richer section-owned content:** cast-balance notes, relationship-voltage commentary, contradiction watchlist, character voice/intent notes.

**Section-specific completion meaning:** complete when protagonist anchor is clear, at least core major characters are substantively defined, and relationship dynamics are represented.

**Downstream impact:** governs planning choices for scene/chapter focus and supports drafting continuity across POV, motivation, and interpersonal conflict.

### 5.4 World & Continuity

**Purpose:** Define world baseline and continuity rules that must survive downstream writing.

**Belongs here:** setting baseline, locations, world rules, timeline anchors, continuity facts, contradiction risks.

**Does not belong here:** drafting prose text, chapter-level task queues, implementation-level diagnostics.

**Recommended structured fields:** setting overview, locations, world/continuity rule arrays, timeline anchors, continuity constraints.

**Recommended richer section-owned content:** exception handling notes, world-pressure scenarios, continuity-risk commentary, unresolved canon questions.

**Section-specific completion meaning:** complete when setting anchor, location coverage, and continuity-rule coverage are materially present.

**Downstream impact:** governs continuity compliance in planning and drafting, and anchors revision non-regression expectations.

### 5.5 Chapter Spine

**Purpose:** Define intended chapter sequence and macro narrative movement.

**Belongs here:** chapter progression intent, chapter purpose targets, chapter/word targeting posture, POV/cadence strategy as governing design.

**Does not belong here:** full prose draft content, per-session writing telemetry, admin/source object handling.

**Recommended structured fields:** target chapter count, target word count, chapter target arrays, POV plan and cadence fields.

**Recommended richer section-owned content:** chapter-arc rationale, sequence stress tests, pacing tradeoff notes, contingency sequencing options.

**Section-specific completion meaning:** complete when core chapter targeting and execution logic are sufficiently specified to guide downstream planning and drafting.

**Downstream impact:** drives planning decomposition into operational documents and informs drafting throughput expectations.

### 5.6 Style & Editorial Intent

**Purpose:** Define governing stylistic intent and editorial posture for manuscript execution.

**Belongs here:** tone, voice, POV posture, narrative style, pacing feel, reader-experience goals, stylistic non-negotiables.

**Does not belong here:** chapter prose body text, planning-board operations, generic implementation metadata.

**Recommended structured fields:** tone, point-of-view, narrative-style fields, pacing/readability intent fields, style controls.

**Recommended richer section-owned content:** style rationale, exemplar constraints, do/don’t stylistic heuristics, editorial intent commentary.

**Section-specific completion meaning:** complete when governing style baseline and editorial intent are explicit enough to constrain prose and evaluation.

**Downstream impact:** governs drafting voice consistency and informs editorial/revision assessment criteria.

### 5.7 Revision Guardrails

**Purpose:** Define explicit non-regression and revision-priority boundaries for downstream iteration.

**Belongs here:** preservation constraints, known weak points, revision risks, top revision priorities, guardrail goals.

**Does not belong here:** generic bug/task backlog unrelated to manuscript governance, full editorial report payloads, implementation-only telemetry.

**Recommended structured fields:** priority arrays, goal/guardrail pairs, non-regression constraint lists.

**Recommended richer section-owned content:** revision philosophy notes, acceptable-change boundaries, triage rationale, risk tradeoff commentary.

**Section-specific completion meaning:** complete when concrete revision priorities and non-regression constraints are explicitly defined.

**Downstream impact:** governs revision sequencing, readiness posture, and editorial expectation management.

## 6. Structured field model

Blueprint’s writer-facing section model and structured field model are related but not identical.

Required model rules:

1. Section semantics govern user-facing comprehension and editing flow.
2. Structured capture preserves meaningful design truth needed for governance, readiness, planning, drafting, and revision.
3. Structured data must not be destructively narrowed merely to make the section model appear simpler.
4. Richer section-owned content is allowed and expected where needed for serious governance.
5. Internal persistence mechanisms (`novel_spec` shell plus section-linked child-document structures) may evolve for compatibility/migration, but writer-facing section meaning remains stable.
6. The section browser is not a license to flatten nuanced design signals into shallow checklist fields.

## 7. Blueprint landing-page behavior

The Blueprint landing page is a **section browser**, not a dumping ground.

Each section card should show only meaningful high-level information, including:
- section title,
- short description,
- section state,
- one clear primary action (for example: Open Section).

The primary experience must not include:
- raw IDs,
- internal file/admin/source framing,
- multi-button clutter as the default card posture,
- Writing Studio routing as the card-level destination,
- artifact-detail detours as the primary section-editing path.

Secondary technical/source access may exist only as clearly subordinate controls and must not redefine the section-browser meaning.

## 8. Blueprint Section editor behavior

Opening a Blueprint Section must launch a **full-screen modal editor** that:
- feels like a dedicated Blueprint workspace,
- keeps the writer in Blueprint context,
- blocks background interaction,
- supports clean save/cancel/close behavior,
- does not route the writer to Writing Studio,
- does not degrade into a tiny modal or inline card editor.

Editor behavior requirements:
1. Clear section identity in title/subtitle (“Blueprint Section” framing).
2. Local section editing focus with governed context.
3. Robust close affordances (explicit close, cancel, and save flows).
4. Escape close support and background-scroll suppression are expected for modal takeover behavior.
5. Validation and completion cues should be section-semantic, not schema-jargon-forward.

## 9. Completion model

Blueprint completion is section-specific governing completeness, not field-count theater.

Rules:
1. Completion criteria must be section-specific and tied to governing content sufficiency.
2. “Complete” must imply practical downstream usability for planning/drafting/revision, not superficial non-empty values.
3. “In progress” should represent substantive but incomplete governing content.
4. “Not started” should represent meaningful absence of section-owned governing content.
5. Fake completeness (for example, shallow presence checks detached from section purpose) is forbidden.

Completion state exists to communicate governance readiness, not to maximize completion percentages.

## 10. Downstream authority

Blueprint is upstream governance for both Planning Studio and Writing Studio.

### Planning Studio
- Consumes Blueprint authority as operational input.
- Must not redefine Blueprint section meaning.
- Should convert Blueprint governance into executable planning posture while preserving upstream intent.

### Writing Studio
- Writes chapter prose downstream of Blueprint and planning.
- May expose Blueprint/Planning references read-only during drafting.
- Must not become the editing home for Blueprint Sections.

### Readiness and revision posture
- Readiness should route writers to governing Blueprint sections when upstream issues are Blueprint-owned.
- Revision expectations must honor Revision Guardrails and non-regression constraints.
- Downstream surfaces must treat Blueprint as governing context, not optional decoration.

## 11. Anti-confusion rules

The following are explicitly forbidden in product framing and writer-facing flow:

1. Blueprint/Planning conflation.
2. Blueprint/Writing conflation.
3. Raw internal terminology leakage in normal writer-facing Blueprint flow.
4. Fake completeness signaling.
5. Normal-flow admin/source detours presented as primary Blueprint work.
6. Treating Blueprint as an ordinary document library.
7. Reframing Blueprint Sections as ordinary Writing Studio documents.
8. Reintroducing “Foundation Documents” as the governing writer-facing Blueprint concept.

## 12. Implementation and documentation implications

### Implementation alignment implications

1. The Blueprint section registry should remain aligned to the seven canonical sections and labels.
2. Section completion logic should remain section-specific and governance-meaningful.
3. Blueprint section entry must preserve full-screen modal editing semantics.
4. Blueprint card UX should preserve section-browser discipline and avoid internal framing leakage.
5. Internal persistence and migration mechanics (`novel_spec`, child-document envelopes, compatibility handlers) remain implementation details behind the writer-facing Blueprint model.

### Documentation-stack implications

1. Keep this refinement in `docs/architecture/` as a canon-ready architecture-alignment spec.
2. Maintain cross-references from architecture index/docs that describe Blueprint behavior.
3. Do not duplicate this as a parallel current-state tracker.
4. If implementation deviates, update `docs/CURRENT_STATE.md` (implementation truth) or `docs/ACTIVE_ISSUES.md` (open issue), rather than forking the model narrative.
