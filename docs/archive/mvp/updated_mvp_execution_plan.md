# NovelWriter v2 — Updated MVP Execution Plan

> Reality-based plan to close remaining MVP gaps.
> Derived from `repo_truth_audit.md` and `mvp_gap_analysis.md`.

---

## Current State Summary

| Metric | Value |
|--------|-------|
| Backend source files | 44 Python files, ~18,000 lines |
| Backend tests | 298 passing (pytest) |
| Frontend pages | 11 routes, ~2,500 lines page code |
| Frontend tests | 26 passing (Vitest) |
| Golden Path stages | 13/13 implemented |
| AI prompts | 12 YAML definitions |
| Evaluators | 17 rule-based |
| CLI commands | 17 |
| CI | 2-job GitHub Actions (Python 3.11/3.12 + Node 22) |

**What works end-to-end:** A user can launch a Golden Path workflow from the web UI, greenlight a concept, and the backend executes all 13 stages through export. All documents are inspectable in the document browser and editor.

**What's broken or missing:** richer style controls and some remaining documentation truth-alignment. Live progress, export download, planning visibility, and AI drafting have now been implemented in the guided Workflow.

---

## Phase 1: Demo-Ready Fixes (P0) — ~1 day

These two gaps block a convincing end-to-end demo.

### 1.1 SSE Progress Consumption

**Goal:** Golden Path progress page updates automatically as stages complete.

| Task | Location | Estimate |
|------|----------|----------|
| Create `useSSE` hook with `EventSource` | `frontend/src/hooks/useSSE.ts` | 1h |
| Wire hook into `ProgressStep` component | `frontend/src/components/golden-path/ProgressStep.tsx` | 1h |
| Add `refetchInterval: 2000` fallback | `GoldenPathPage.tsx` query config | 15m |
| Test: launch run, verify live stage updates | Manual + add Vitest test | 30m |

**Acceptance:** After clicking "Launch", the progress page shows each stage transitioning from pending → running → complete without manual refresh.

### 1.2 Export Download Button

**Goal:** User can download the final EPUB from the results page.

| Task | Location | Estimate |
|------|----------|----------|
| Add `GET /api/export/{export_id}/download` endpoint | `src/novelwriter/web/app.py` | 1h |
| Add download button to `ResultsStep` | `frontend/src/components/golden-path/ResultsStep.tsx` | 30m |
| Add `downloadExport()` to API client | `frontend/src/api/client.ts` | 15m |
| Test: complete run, click download, verify EPUB opens | Manual | 15m |

**Acceptance:** Results page has a "Download EPUB" button that triggers a browser file download of the generated novel.

---

## Phase 2: Core Experience (P1) — ~3 days

### 2.1 Planning Visibility

**Goal:** Users can see chapter plans before drafting begins.

| Task | Location | Estimate |
|------|----------|----------|
| Add planning document view component | `frontend/src/components/golden-path/PlanningView.tsx` | 3h |
| Render in `ProgressStep` after planning stage completes | `ProgressStep.tsx` | 1h |
| Show chapter table: #, title, summary, word target | New component | — |
| Also show in `ResultsStep` under "Planning" group | `ResultsStep.tsx` | 1h |
| Add test for planning rendering | `frontend/src/test/` | 30m |

**Acceptance:** After the planning stage, users see a chapter-by-chapter table with titles, summaries, and word count targets.

### 2.2 AI-Powered Drafting Integration

**Goal:** Optionally use AI for chapter prose instead of templates.

| Task | Location | Estimate |
|------|----------|----------|
| Add `use_ai_drafting` flag to `GoldenPathInput` | `golden_path.py` | 15m |
| Wire `AIExecutor` + `drafting.prompt.yml` into `DraftingEngine` | `golden_path.py` | 4h |
| Maintain template fallback when `use_ai_drafting=False` | `golden_path.py` | — |
| Add `use_ai_drafting` checkbox to `LaunchStep` | `LaunchStep.tsx` | 30m |
| Add integration tests with mock provider | `tests/` | 2h |
| Update `MVP_KNOWN_LIMITATIONS.md` | Docs | 15m |

**Acceptance:** With `use_ai_drafting=True` and a configured AI provider, chapters contain AI-generated prose instead of templates. With `use_ai_drafting=False` or no provider, template fallback works as before.

### 2.3 Documentation Accuracy Pass

**Goal:** All docs accurately describe current reality.

| Task | File | Estimate |
|------|------|----------|
| Add "Current Reality" callouts to `SYSTEM_WORKFLOW.md` | Root doc | 1h |
| Add caveats to checked items in `Development_Tracker_MVP.md` | Root doc | 1h |
| Regenerate `EXAMPLE_MVP_RUN.md` from actual `run-golden-path` output | Root doc | 30m |
| Review and update `MVP_INPUT_OUTPUT_CONTRACT.md` | Root doc | 30m |

**Acceptance:** A new contributor reading docs gets an accurate picture of what works, what's template-based, and what's planned.

---

## Phase 3: Polish (P2) — ~2 days

### 3.1 Style Wizard

| Task | Estimate |
|------|----------|
| Add collapsible "Advanced Style" panel to `LaunchStep` | 2h |
| Five range sliders (tone, diction, rhythm, narration_distance, content_intensity) | 1h |
| Pre-populate from genre/preset selection | 30m |
| Wire `style_preset` and custom overrides into API call | 30m |

### 3.2 Enriched Concept Cards

| Task | Estimate |
|------|----------|
| Expand concept cards to show tropes, themes, architecture | 2h |
| Add side-by-side comparison toggle | 1h |

### 3.3 Error Display & Recovery

| Task | Estimate |
|------|----------|
| Show `StageResult.error` in progress view | 1h |
| Add "Start New Project" quick action on failure | 30m |

---

## Sequencing

```
Week 1:
  Day 1:  Phase 1 (SSE + Export download) ← unblocks demo
  Day 2:  Phase 2.1 (Planning visibility)
  Day 3:  Phase 2.2 (AI drafting integration)
  Day 4:  Phase 2.3 (Doc accuracy pass)

Week 2:
  Day 5:  Phase 3.1 (Style wizard)
  Day 6:  Phase 3.2-3.3 (Concept cards + error handling)
  Day 7:  Integration testing, demo rehearsal, cleanup
```

---

## What NOT To Do

These are explicitly out of scope for MVP:

| Item | Why excluded |
|------|-------------|
| Real-time collaboration | Single-user is fine for MVP |
| Custom evaluator rules UI | Server-side evaluators are sufficient |
| Run cancellation | Projects are fast enough in mock mode |
| Undo/redo in editor | JSON editor with discard is sufficient |
| Theme/dark mode | Cosmetic, not functional |
| Document content search | ID/type/project search is sufficient |
| Multi-novel project management | Single-project flow is MVP scope |

---

## Success Criteria

MVP is **demo-ready** when:

1. ✅ A user can launch a Golden Path run from the web UI
2. ✅ Concepts are generated and user can greenlight one
3. ✅ Progress updates appear automatically (SSE/polling)
4. ✅ Planning output is visible before drafting
5. ✅ All 13 stages execute to completion
6. ✅ Final EPUB can be downloaded from the UI
7. ✅ Artifacts are browsable, editable, lockable
8. ✅ QA results are visible with pass/fail status
9. ✅ 298 backend + 26 frontend tests pass
10. 🟨 Documentation is largely aligned, with follow-on truth-alignment still ongoing in some secondary docs
