# NovelWriter — Golden Path Specification

> Canonical reference for the 13-stage MVP Workflow.
> Source of truth: `src/novelwriter/golden_path.py`
>
> **Terminology note:** This document describes internal stage mechanics.
> Internal class names, model names, and API routes are preserved as-is.
> Writer-facing labels follow the canonical terminology policy
> (`docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`):
> Blueprint (not Spec), Document (not Artifact), Editorial Review (not QA),
> Readiness Check (not Validation), Version (not Revision for history),
> Workflow (not Pipeline/Run), Writing Studio (not Workstation).

---

## Workflow Flow

```
seed_idea
    │
    ▼
┌─────────────────────┐
│ 1. Input Normalize   │ → SeedPacket + ResearchPacket
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 2. Concept Generate  │ → 3× ConceptPacket candidates
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 3. Concept Evaluate  │ → Ranked & scored candidates
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 4. Concept Greenlight│ → ★ HUMAN REVIEW GATE
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 5. Blueprint Generate│ → NovelSpec
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 6. Readiness Check   │ → Readiness pass/fail (BLOCKING)
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 7. Blueprint Lock    │ → NovelSpec status=locked
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 8. Planning          │ → PlanningDocument (chapter outlines)
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 9. Drafting          │ → DraftBundle (chapter prose)
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│ 10. Continuity Update│ → ContinuityLedger
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│ 11. Editorial Review  │ → QaResults (pass/fail)
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│ 12. Revision (opt.)  │ → RevisionLog (if review failed + enabled)
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│ 13. Export           │ → ExportBundle (EPUB + JSON)
└─────────────────────┘
```

---

## Two-Phase Execution Model

The Golden Path runs in two phases with a human decision point between them:

**Phase A — `prepare_concepts()`**
Executes stages 1–3. Returns `PreparedConceptRun` containing scored concept candidates. Pipeline pauses.

**Human Gate — Concept Greenlight**
User reviews concept candidates and selects one. In the web UI, this is the `ConceptSelectionStep`. In the CLI or direct API, the user provides a `selected_concept_id`.

**Phase B — `complete_from_greenlight()`**
Receives the user's choice. Executes stages 4–13 sequentially. Returns `GoldenPathResult`.

**One-shot — `run()`**
Calls both phases with auto-selection of the highest-scoring concept. Used for CLI `run-golden-path` and smoke tests.

---

## Stage Details

### Stage 1: Input Normalization

| Property | Value |
|----------|-------|
| Engine | `InputNormalizer` |
| Input | `GoldenPathInput` (seed_idea, title, genre, chapter_count, target_word_count, style_preset) |
| Output | `SeedPacket` + `ResearchPacket` |
| State | `StageResult(stage="input_normalization")` |
| Gate | None |

Transforms raw user input into structured documents. `SeedPacket` captures the premise, themes, genre, and style controls. `ResearchPacket` captures genre conventions, tropes, and structural research. Style parameters are resolved from `StylePreset` enum (literary, thriller, romance, fantasy, scifi, default).

### Stage 2: Concept Generation

| Property | Value |
|----------|-------|
| Engine | `ConceptGenerator` |
| Input | `SeedPacket` + `ResearchPacket` + genre |
| Output | 3× `ConceptPacket` candidates |
| State | `StageResult(stage="concept_generation")` |
| Gate | None |

Generates multiple distinct concept candidates. Each `ConceptPacket` includes: premise, themes, trope_bundle, commercial_positioning, story_architecture, character_profiles, and setting_plan. Currently procedural; can be wired to AI via `concept_generation.prompt.yml`.

### Stage 3: Concept Evaluation

| Property | Value |
|----------|-------|
| Engine | `ConceptEvaluator` |
| Input | List of `ConceptPacket` candidates |
| Output | Ranked `ConceptCandidate` list with scores |
| State | `StageResult(stage="concept_evaluation")` |
| Gate | None (auto-pick recorded; human override next) |

Scores concepts on originality, commercial viability, narrative potential, and genre fit. Returns ranked list with `total_score` per candidate. Identifies `auto_selected_concept_id` (highest score) but does not commit — waits for human greenlight.

### Stage 4: Concept Greenlight ★

| Property | Value |
|----------|-------|
| Engine | `GoldenPathRunner` (orchestrator) |
| Input | User's `selected_concept_id` |
| Output | Confirmed concept selection |
| State | `StageResult(stage="concept_greenlight")` |
| Gate | **HUMAN REVIEW GATE** — pipeline pauses until user selects |

**This is the primary human-in-the-loop control point.** The pipeline halts after Stage 3 and presents concept candidates to the user. The user reviews scores, themes, and architecture, then greenlights one concept. This gate ensures the entire downstream pipeline operates on a concept the human approved.

### Stage 5: Blueprint Generation

| Property | Value |
|----------|-------|
| Engine | `SpecGenerator` (procedural) or `SpecBuilder` (AI-assisted) |
| Input | Selected `ConceptPacket` + `SeedPacket` + `GoldenPathInput` |
| Output | `NovelSpec` |
| State | `StageResult(stage="spec_generation")` |
| Gate | None |

Produces the complete Novel Blueprint. `NovelSpec` contains:
- `commercial_positioning` — genre, audience, comps
- `story_architecture` — act structure, turning points
- `character_profiles` — protagonist + supporting cast
- `chapter_plan` — chapter_count + per-chapter outline
- `style_controls` — tone, diction, rhythm, narration_distance, content_intensity
- `continuity_plan` — entities, timeline, setup/payoff tracking

When `use_ai_spec_builder=True`, uses `SpecBuilder` with AI calls. Otherwise, procedural generation from concept data.

### Stage 6: Readiness Check (Blocking Gate)

| Property | Value |
|----------|-------|
| Engine | `SpecValidator` |
| Input | `NovelSpec` |
| Output | `(is_valid: bool, issues: list[str])` |
| State | `StageResult(stage="spec_validation")` |
| Gate | **BLOCKING** — Workflow halts on failure |

Checks the Blueprint for structural integrity: required fields, chapter count consistency, word count targets, character arc completeness. **If the readiness check fails, the Workflow stops and returns a partial result with the error.** No drafting can occur without a valid Blueprint.

### Stage 7: Blueprint Lock

| Property | Value |
|----------|-------|
| Engine | `SpecLocker` |
| Input | Validated `NovelSpec` |
| Output | `NovelSpec` with `status=locked` |
| State | `StageResult(stage="spec_lock")` |
| Gate | **LOCK GATE** — Blueprint becomes the governing baseline |

Sets the Blueprint's metadata status to `ArtifactStatus.locked`. After this point, the Blueprint is the governing contract for all downstream stages. Planning, drafting, continuity, and Editorial Review all reference the locked Blueprint. This enforces the product invariant: **no drafting without a locked governing Blueprint**.

### Stage 8: Planning

| Property | Value |
|----------|-------|
| Engine | `PlanningEngine` |
| Input | Locked `NovelSpec` |
| Output | `PlanningArtifact` (chapter outlines + word targets) |
| State | `StageResult(stage="planning")` |
| Gate | None |

Generates detailed chapter outlines from the locked Blueprint. `PlanningArtifact` contains:
- `chapter_outlines` — list of `ChapterOutline` (chapter_number, title, summary, key_events, target_words)
- `total_planned_words` — sum of all chapter targets
- `spec_id` — reference to the locked Blueprint

### Stage 9: Drafting

| Property | Value |
|----------|-------|
| Engine | `DraftingEngine` |
| Input | Locked `NovelSpec` + `PlanningArtifact` |
| Output | `DraftBundle` (list of `ChapterDraft`) |
| State | `StageResult(stage="drafting")` |
| Gate | None |

Generates chapter prose. Each `ChapterDraft` contains: chapter_number, title, content (prose text), word_count. `DraftBundle` aggregates all chapters with `total_word_count`.

**Current limitation:** Uses template-based generation (deterministic prose from planning outlines). AI-powered drafting via `SceneEngine` exists but is not yet wired in. See `mvp_gap_analysis.md` Gap 4.

### Stage 10: Continuity Update

| Property | Value |
|----------|-------|
| Engine | `ContinuityUpdater` |
| Input | `NovelSpec` + `DraftBundle` |
| Output | `ContinuityLedger` |
| State | `StageResult(stage="continuity_update")` |
| Gate | None |

Scans the draft and builds the continuity ledger:
- `entities` — characters, locations, objects with first/last appearance tracking
- `timeline` — chronological event sequence
- `setup_payoff` — Chekhov's gun tracking (setup planted → payoff delivered)
- `unresolved_threads` — open plot threads without resolution
- `chapter_summaries` — per-chapter synopsis

### Stage 11: Editorial Review

| Property | Value |
|----------|-------|
| Engine | `QAEvaluator` (standard) or `EnhancedQAGate` (full harness) |
| Input | `NovelSpec` + `DraftBundle` + `ContinuityLedger` |
| Output | `QaResults` |
| State | `StageResult(stage="qa_evaluation")` |
| Gate | **EDITORIAL REVIEW GATE** — determines pass/fail, triggers optional revision |

Standard Editorial Review runs structural checks (chapter count, word count, continuity, pacing). Enhanced review (`enable_enhanced_qa=True`) runs all 17 evaluators via `EvalHarness`:

POV Consistency · Repetition · Contradiction · Continuity Integrity · Pacing · Style Drift · Obligation Fulfillment · Plan Following · Timeline Consistency · Character Knowledge · Object Custody · World Rules · Setup/Payoff · Reveal Timing · Chapter Endings · Plan Adherence · Cliché Smoothing

`QaResults` contains `overall_status` ("pass" or "fail") and individual `QaCheckResult` entries.

### Stage 12: Revision (Optional)

| Property | Value |
|----------|-------|
| Engine | `RevisionPipeline` |
| Input | `NovelSpec` + `DraftBundle` + `PlanningArtifact` + `ContinuityLedger` + `QaResults` |
| Output | Updated `DraftBundle` + `ContinuityLedger` + `QaResults` + `RevisionLog` |
| State | `StageResult(stage="revision")` |
| Gate | Only runs if `enable_revision=True` AND Editorial Review failed |

Multi-cycle revision: developmental → continuity → line editing. Each cycle re-evaluates after revisions. Stops when Editorial Review passes or `max_revision_cycles` (default 3, max 10) is reached. `RevisionLog` records all changes, cycles completed, and whether revision achieved a passing score.

### Stage 13: Export

| Property | Value |
|----------|-------|
| Engine | `ExportBundler` |
| Input | All upstream artifacts |
| Output | `ExportBundle` |
| State | `StageResult(stage="export")` |
| Gate | None — always runs (even if QA failed) |

Produces the final deliverables:
- EPUB file with metadata, cover page, and chapters
- JSON bundle with full document graph
- Export manifest with file paths, word counts, Editorial Review status

`ExportBundle` contains: `export_id`, `chapter_count`, `total_word_count`, `qa_passed`, `files` (list of output paths).

---

## Key Data Models

### Input

```python
class GoldenPathInput(BaseModel):
    seed_idea: str          # Required (min 10 chars)
    title: str = "Untitled Novel"
    genre: str = "Literary Fiction"
    style_preset: StylePreset = "default"
    target_word_count: int = 60000     # 10k–200k
    chapter_count: int = 12            # 3–60
    use_ai_spec_builder: bool = False
    enable_revision: bool = False
    max_revision_cycles: int = 3       # 1–10
    enable_enhanced_qa: bool = False
    narrative_pass_threshold: float = 0.6  # 0.0–1.0
```

### Output

```python
class GoldenPathResult(BaseModel):
    run_id: str
    input: GoldenPathInput
    stages: list[StageResult]       # Ordered stage results
    seed_packet_id: str | None
    research_packet_id: str | None
    concept_candidates: list[ConceptCandidate]
    selected_concept_id: str | None
    spec_id: str | None
    spec_locked: bool
    planning: PlanningArtifact | None
    draft: DraftBundle | None
    continuity_ledger_id: str | None
    qa_results_id: str | None
    qa_passed: bool | None
    revision_log: RevisionLog | None
    revision_applied: bool
    export: ExportBundle | None
    success: bool
    error: str | None
```

---

## Review Gates Summary

| Gate | Stage | Type | Behavior on Failure |
|------|-------|------|-------------------|
| Concept Greenlight | 4 | Human | Workflow pauses until user selects |
| Readiness Check | 6 | Automated | Workflow halts, returns partial result |
| Blueprint Lock | 7 | Automated | Blueprint becomes governing baseline |
| Editorial Review | 11 | Automated | Triggers revision (if enabled) or records failure |

---

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `POST` | `/api/golden-path/runs` | Start Phase A (input → concept candidates) |
| `GET` | `/api/golden-path/runs/{run_id}` | Get Workflow status and all stage results |
| `POST` | `/api/golden-path/runs/{run_id}/greenlight` | Greenlight a concept → triggers Phase B |
| `GET` | `/api/runs/{run_id}/events` | SSE stream of stage completion events |
| `POST` | `/api/golden-path` | One-shot: full Workflow with auto-greenlight |

---

## Invariants

1. **No drafting without a locked Blueprint.** `SpecLocker` must run before `PlanningEngine`.
2. **No Blueprint lock without readiness check.** `SpecValidator` must pass before `SpecLocker`.
3. **Human greenlight is mandatory in web flow.** `prepare_concepts()` pauses; `complete_from_greenlight()` requires explicit concept selection.
4. **Editorial Review is a blocking gate.** Even if revision is disabled, review results are recorded and exported.
5. **Export always runs.** Even if Editorial Review failed, the export stage produces the bundle (with `qa_passed=False`).
6. **Workflow analytics are best-effort.** Analytics recording never blocks or fails the Workflow.
