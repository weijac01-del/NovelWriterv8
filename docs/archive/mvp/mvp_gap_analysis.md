# NovelWriter v2 — MVP Gap Analysis

> Concrete gaps between current state and MVP completion.
> Each gap includes priority, effort estimate, and dependency chain.

---

## Priority Legend

| Priority | Meaning |
|----------|---------|
| P0 | Must-have for MVP demo — blocks the golden path |
| P1 | Should-have — significantly degrades MVP experience without it |
| P2 | Nice-to-have — improves polish but not required for demo |

## Effort Scale

| Effort | Meaning |
|--------|---------|
| XS | < 2 hours |
| S | 2–4 hours |
| M | 4–8 hours (1 day) |
| L | 1–3 days |
| XL | 3+ days |

---

## Gap 1: No Live Progress Updates (SSE Consumption)

**Priority:** P0 · **Effort:** S · **Risk:** Low

**Current state:** Backend exposes `GET /api/runs/{run_id}/events` as a `StreamingResponse` with SSE. Frontend `ProgressStep` component has no `EventSource`, no `refetchInterval`, and no WebSocket. Progress page shows "Checking for updates…" but never actually polls.

**Impact:** After launching a Golden Path run, the user sees a frozen progress screen. They must manually refresh to see stage completions. This breaks the core demo flow.

**Fix:**
- Add `EventSource` client in `frontend/src/api/client.ts`
- Wire SSE into `ProgressStep` to update stage statuses in real-time
- Fall back to polling with `refetchInterval: 2000` if SSE fails
- Estimated: ~80 lines frontend code

**Dependencies:** None — backend SSE endpoint already works.

---

## Gap 2: No Export Download in UI

**Priority:** P0 · **Effort:** S · **Risk:** Low

**Current state:** `ExportBundler` creates EPUB + JSON bundle files on disk. `GET /api/export-center` returns file metadata. `ResultsStep` groups artifacts by type but has no download button. The user cannot retrieve the final product from the web UI.

**Impact:** The Golden Path terminates at "Export complete" with no way to download the novel. The 13-stage pipeline has no visible payoff.

**Fix:**
- Add `GET /api/export/{export_id}/download` endpoint returning file as `FileResponse`
- Add download button in `ResultsStep` component
- Estimated: ~40 lines backend + ~30 lines frontend

**Dependencies:** None.

---

## Gap 3: No Planning Visibility in UI

**Priority:** P1 · **Effort:** M · **Risk:** Low

**Current state:** `PlanningEngine` generates `PlanningArtifact` with chapter outlines (title, summary, key_events, target_words per chapter), character arcs, and total word targets. This data is stored in `GoldenPathResult.planning` but the frontend `ProgressStep` only shows stage names and completion status — no way to view or inspect planning output.

**Impact:** Users cannot see or approve chapter plans before drafting begins. This weakens the spec-lock → plan → draft contract that is central to the product model.

**Fix:**
- Add planning artifact rendering in `ProgressStep` or `ResultsStep`
- Show chapter outline table: chapter number, title, summary, target words
- Optionally allow plan editing before drafting (requires new API endpoint)
- Estimated: ~150 lines frontend

**Dependencies:** None — planning data already in API response.

---

## Gap 4: AI-Powered Drafting Not in Golden Path

**Priority:** P1 · **Effort:** L · **Risk:** Medium

**Current state:** `DraftingEngine` in `golden_path.py` uses template-based generation — it produces formulaic chapter prose from planning outlines. The `SceneEngine` (1,111 lines) and `drafting.prompt.yml` exist for AI-powered prose generation but are not wired into the Golden Path. `MVPKnownLimitations.md` correctly documents this.

**Impact:** Generated novels read as templates, not as compelling prose. This is the single largest quality gap. However, it requires a working AI provider (GitHub Models API key) and significantly increases pipeline execution time.

**Fix:**
- Wire `SceneEngine` or `AIExecutor` with `drafting.prompt.yml` into `DraftingEngine`
- Add `use_ai_drafting` flag to `GoldenPathInput` (like `use_ai_spec_builder`)
- Maintain template fallback for offline/mock mode
- Estimated: 1–2 days, primarily integration + testing

**Dependencies:** Working AI provider credentials. Mock mode must remain functional.

---

## Gap 5: Style Wizard UI

**Priority:** P2 · **Effort:** M · **Risk:** Low

**Current state:** Backend has `StylePreset` enum (literary, thriller, romance, fantasy, scifi) mapping to 5 numeric parameters (tone, diction, rhythm, narration_distance, content_intensity). `StyleControls` Pydantic model has full parameter schema. `GoldenPathInput` accepts `style_preset` but the frontend `LaunchStep` only exposes a genre dropdown — not the style parameter sliders.

**Impact:** Users cannot fine-tune writing style. They get genre-default parameters with no visibility or control. Not blocking for MVP demo, but weakens the "parameterized style, not author imitation" product message.

**Fix:**
- Add collapsible "Advanced Style" panel in `LaunchStep`
- Five slider inputs (0.0–1.0) for each style parameter
- Pre-populate from genre preset selection
- Estimated: ~200 lines frontend

**Dependencies:** None — backend fully supports this.

---

## Gap 6: Documentation-to-Reality Drift

**Priority:** P1 · **Effort:** S · **Risk:** Low

**Current state:** Several documentation files describe capabilities at the north-star level without clearly marking what is currently implemented vs. planned:

- `SYSTEM_WORKFLOW.md` describes stages that go beyond current MVP (e.g., multi-round human feedback loops)
- `Development_Tracker_MVP.md` has some items checked that have caveats (e.g., "drafting" is checked but is template-based)
- `EXAMPLE_MVP_RUN.md` may show output that doesn't match current schema versions

**Impact:** New contributors and AI agents misunderstand project state. Time is wasted implementing features that already exist or trying to use features that don't.

**Fix:**
- Add "Current Reality" callout boxes in `SYSTEM_WORKFLOW.md`
- Add caveats to checked items in `Development_Tracker_MVP.md`
- Regenerate `EXAMPLE_MVP_RUN.md` from actual pipeline output
- Estimated: 2–3 hours of careful doc editing

**Dependencies:** None.

---

## Gap 7: Concept Greenlight UX Completeness

**Priority:** P2 · **Effort:** S · **Risk:** Low

**Current state:** `ConceptSelectionStep` shows concept candidates with scores and has a greenlight button. However, the concept cards show limited information — they don't render the full `ConceptPacket` fields (tropes, commercial positioning, story architecture). Users greenlight based on a summary string, not the rich concept data.

**Impact:** The greenlight decision — the key human-in-the-loop control point — is under-informed.

**Fix:**
- Expand concept cards to show trope bundle, themes, story architecture summary
- Add concept comparison view (side-by-side)
- Estimated: ~100 lines frontend

**Dependencies:** None — data is in the API response.

---

## Gap 8: Error Recovery in Golden Path UI

**Priority:** P2 · **Effort:** S · **Risk:** Low

**Current state:** If a Golden Path stage fails, the backend records the error in `StageResult.error` and halts. The frontend `ProgressStep` shows a stage as failed but provides no retry mechanism, no skip option, and no detailed error message display.

**Impact:** On failure, users must start a completely new run. For long-running AI-powered runs, this is frustrating.

**Fix:**
- Display `StageResult.error` in an error callout on the progress page
- Add "Retry from failed stage" button (requires new backend endpoint)
- Estimated: S for error display, M for retry logic

**Dependencies:** Retry requires new `POST /api/golden-path/runs/{id}/retry` endpoint.

---

## Priority Matrix

```
                    Low Effort ──────────────── High Effort
                    │                                     │
     P0 (Blocking)  │  Gap 1 (SSE)    Gap 2 (Export DL)  │
                    │                                     │
     P1 (Important) │  Gap 6 (Docs)   Gap 3 (Planning)   │
                    │                  Gap 4 (AI Draft)   │
                    │                                     │
     P2 (Polish)    │  Gap 7 (Concept) Gap 5 (Style)     │
                    │  Gap 8 (Errors)                     │
```

---

## Total Estimated Effort

| Priority | Gaps | Combined Effort |
|----------|------|----------------|
| P0 | 2 gaps | ~1 day |
| P1 | 3 gaps | ~3–4 days |
| P2 | 3 gaps | ~2–3 days |
| **Total** | **8 gaps** | **~6–8 days** |
