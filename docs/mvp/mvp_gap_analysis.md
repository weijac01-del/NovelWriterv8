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

**Priority:** P0 · **Effort:** S · **Risk:** Low · **Status: ✅ RESOLVED**

**Current state:** ProgressStep now includes SSE streaming consumption via `EventSource` with automatic polling fallback. A live activity ticker displays the currently active stage with label, description, and elapsed time. The real-time progress bar shows completed stage count.

**Resolution:** SSE consumption and polling fallback implemented. Live activity ticker with stage descriptions added.

---

## Gap 2: No Export Download in UI

**Priority:** P0 · **Effort:** S · **Risk:** Low · **Status: ✅ RESOLVED**

**Current state:** ResultsStep now includes a prominent ZIP download CTA (via `/api/export-center/zip`), individual file downloads for primary and supporting exports, file size and format metadata, and clear categorization of export files.

**Resolution:** Full export download UX implemented in ResultsStep with ZIP package download and individual file downloads.

---

## Gap 3: No Planning Visibility in UI

**Priority:** P1 · **Effort:** M · **Risk:** Low · **Status: ✅ RESOLVED**

**Current state:** ProgressStep now renders a planning output section showing chapter count, total word targets, arc summary, and the first three chapter outlines when planning data is available. A link to the Planning Board in Writing Studio is included for detailed planning management.

**Resolution:** Planning visibility implemented in ProgressStep with chapter outlines, word targets, and Writing Studio integration.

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

**Priority:** P1 · **Effort:** S · **Risk:** Low · **Status: ✅ RESOLVED**

**Current state:** Documentation files have been updated to reflect current implementation reality:
- `Development_Tracker_MVP.md` now correctly marks Blueprint review, planning visibility, live progress, and export download as Done.
- `mvp_gap_analysis.md` now correctly marks Gaps 1–3 and 6 as resolved.
- `AI_AGENT_START_HERE.md` updated to reflect current repo reality accurately.

**Resolution:** Current-reality docs updated to match implemented behavior.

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
     P0 (Blocking)  │  Gap 1 (SSE) ✅  Gap 2 (Export) ✅ │
                    │                                     │
     P1 (Important) │  Gap 6 (Docs) ✅  Gap 3 (Planning)✅│
                    │                  Gap 4 (AI Draft)   │
                    │                                     │
     P2 (Polish)    │  Gap 7 (Concept) Gap 5 (Style)     │
                    │  Gap 8 (Errors)                     │
```

---

## Total Estimated Remaining Effort

| Priority | Gaps | Combined Effort |
|----------|------|----------------|
| P0 | 0 remaining (2 resolved) | ✅ Done |
| P1 | 1 gap remaining (Gap 4 — AI Draft) | ~1–2 days |
| P2 | 3 gaps | ~2–3 days |
| **Total remaining** | **4 gaps** | **~3–5 days** |
