# System Workflow — NovelWriter Canonical Lifecycle

> **Status:** Canonical workflow reference document.
> **Authority:** Synthesized from the Project Overview (Phase 0–8), all workflow definitions in `workflows/`, QA suites, and governance policies.

---

## Overview

NovelWriter operates as a **staged pipeline** where each phase produces typed, versioned artifacts that feed the next phase. The pipeline is designed so that **research, evaluation, and specification precede drafting**, and **QA, continuity, and revision are built into every transition**.

The canonical order of operations:

```
Market Research / Inspiration Gathering
        ↓
    Input Collection
        ↓
  Research Normalization
        ↓
   Concept Generation
        ↓
  Concept Evaluation
        ↓
  Novel Spec Creation
        ↓
  Validation and Lock
        ↓
      Planning
        ↓
      Drafting
        ↓
  Continuity Update
        ↓
     Evaluation
        ↓
   Repair / Revision
        ↓
       Export
```

---

## Stage 1: Market Research / Inspiration Gathering

**Milestone:** M2 (Commercial Trend Research)
**Workflow:** `workflows/trend_harvester_workflow.md`
**QA:** `qa/trend_harvester_qa_checklist.md`

### Purpose
Discover and score candidate topics with real commercial potential before any writing begins.

### Major Inputs
- Approved external sources (news, social platforms, retailer trend lists, forums).
- Research Packets with `usage:analysis_only` or better provenance.
- Genre bands, audience bands, taboo lists, brand constraints from static corpora.

### Major Outputs
- **Topic Signals:** ranked list of candidate topics with VCP (Viral/Commercial Potential) scores, rationales, evidence links, and risk flags.
- QA Results for the trend harvesting pass.

### What Happens Here
1. **Source Collection** — ingest only from approved sources with recorded provenance.
2. **Signal Extraction** — identify candidate topics and normalize metadata.
3. **Scoring** — apply VCP rubric: novelty/freshness, emotional charge, memetic clarity, trope compatibility, series potential, differentiation, risk flags.
4. **Risk Review** — compliance and originality checks.
5. **Shortlist** — output ranked topic signals for the concept pipeline.

### Rules
- Only approved sources are used. No unvetted web input.
- Risk flags must be resolved before shortlist approval.
- Diversity across primary genres is enforced in shortlists.

---

## Stage 2: Input Collection (Idea Capture + Corpus Ingestion)

**Milestone:** M1 (Knowledge Vault) / M3–M4 (Idea Capture)
**Workflow:** `workflows/ingestion_playbook.md`, `workflows/normalization_rules.md`
**QA:** `qa/ingestion_qa_checklist.md`

### Purpose
Collect and structure all user-provided and system-sourced inputs into typed, traceable packets.

### Major Inputs
- User seed manuscripts (short stories, outlines, concept notes, partial drafts).
- Research materials (worldbuilding, historical, technical references).
- Editorial feedback, beta reader notes, prior series materials.
- Market research dumps, brand constraints.

### Major Outputs
- **Seed Packets:** structured extraction of premise, genre signals, tone, characters, hooks, expansion suggestions.
- **Research Packets:** topics, notes, sources, constraints with provenance.
- **Feedback Packets:** editorial/user feedback with severity and remediation suggestions.

### What Happens Here
1. **Intake** — collect inputs, assign preliminary IDs, record raw source metadata.
2. **Normalize** — convert to canonical format per normalization rules (UTF-8, preserve structure, strip boilerplate).
3. **Deduplicate** — content hashes for exact duplicates, similarity threshold for near duplicates.
4. **Tag** — apply controlled taxonomy tags and rights flags.
5. **Index** — write manifests and update vault indexes.

### Rules
- Every ingested asset must have provenance, rights flags, and a manifest entry before it enters retrieval.
- Materials without rights clearance are metadata-only and analysis-only.
- Original files are never modified; normalization creates derived artifacts.

---

## Stage 3: Research Normalization

**Milestone:** M1 (Knowledge Vault)
**Workflow:** `workflows/normalization_rules.md`

### Purpose
Ensure all ingested material is in a consistent, AI-processable format with preserved structure and full traceability.

### Major Inputs
- Raw files in PDF, DOCX, MD, TXT, HTML formats.

### Major Outputs
- Normalized text with section maps.
- Normalization notes documenting any content removed or transformed.

### What Happens Here
1. Convert to UTF-8 text.
2. Preserve headings and section breaks.
3. Strip watermarks and non-content boilerplate.
4. Standardize whitespace and line breaks.
5. Log any removed content in normalization notes.

### Rules
- Section ordering must be preserved.
- Encoding issues must be caught and logged, not silently dropped.

---

## Stage 4: Concept Generation (Topic Synthesis)

**Milestone:** M4 (Concept Pipeline)
**Workflow:** `workflows/concept_pipeline.md`
**QA:** `qa/spec_pipeline_qa_checklist.md`

### Purpose
Synthesize candidate novel concepts by combining trend signals, seed packets, market model, and craft rules.

### Major Inputs
- Topic Signals from trend harvesting (Stage 1).
- Seed Packets from idea capture (Stage 2), if provided.
- Commercial variable corpus (reader promise, trope norms, series viability).
- Craft corpus (structure suitability).

### Major Outputs
- **Concept Packets:** each containing logline, pitch, target audience, reader promise, trope bundle (must/prefer/avoid), differentiation angle, recommended style palette, risk flags, and source signal rationale.

### What Happens Here
1. **Input Selection** — choose Topic Signals and/or Seed Packets as synthesis inputs.
2. **Concept Drafting** — populate Concept Packet fields by combining inputs with market and craft knowledge.
3. **Risk Review** — apply originality and compliance checks.
4. **Approval** — mark Concept Packet as active with provenance and rights flags.

### Rules
- Concept Packets must include provenance and rights flags.
- If derived from Topic Signals, must include VCP score reference.
- No spec locking occurs at this stage.

---

## Stage 5: Concept Evaluation (Topic Assessment)

**Milestone:** M4 (Concept Pipeline)
**Rubric:** `rubrics/vcp_scoring_rubric.md`

### Purpose
Score and filter concept packets to identify Greenlight Candidates worthy of full spec building.

### Major Inputs
- Concept Packets from Stage 4.

### Major Outputs
- **Greenlight Candidates:** short list of concepts with scored rationale.
- Scored rejection reasons for non-selected concepts.

### What Happens Here
For each Concept Packet:
1. Score **commercial fit** (audience match, trope fit, clarity of hook).
2. Score **freshness/differentiation** (overlap vs saturated comps).
3. Score **craft feasibility** (structure alignment, escalation headroom).
4. Score **production feasibility** (word count, series engine realism).
5. Flag **legal/platform risks** (defamation, sensitive topics, age-band mismatches).

### Rules
- Only concepts that pass assessment thresholds become Greenlight Candidates.
- Risk flags must be resolved or explicitly accepted before proceeding.

---

## Stage 6: Novel Spec Creation (Variable Population)

**Milestone:** M4 (Spec System)
**Workflow:** `workflows/spec_builder_rules.md`
**QA:** `qa/spec_pipeline_qa_checklist.md`

### Purpose
Populate the comprehensive Novel Spec variable set from the selected Greenlight Candidate.

### Major Inputs
- Selected Concept Packet.
- Style Palette (from style capture workflow).
- Research Packets, Seed Packets, user constraints.
- Craft corpus (beat models, scene design patterns).

### Major Outputs
- **Novel Spec (draft):** the full variable set covering commercial positioning, story architecture, characters, setting, chapter/scene plan, style/prose controls, and continuity ledger initialization.

### What Happens Here
The Spec Builder maps inputs to spec fields:
- `concept.logline` → `spec.plot_outline.logline`
- `concept.genre_primary` → `spec.genre_primary`
- `topic_signal.vcp_score` → `spec.market_positioning.vcp_score`
- `style_palette_id` → `spec.style_palette_id`
- User constraints override derived defaults with explicit provenance notes.

### Spec Sections Populated
- **Commercial positioning:** genre, subgenre, audience, tropes, content ratings, comps shape, series strategy.
- **Story architecture:** beat model, act summaries, midpoint turn, climax design, theme, motif plan, twist budget.
- **Characters:** protagonist/antagonist profiles, supporting cast, relationship webs, voice rules.
- **Setting & world rules:** constraints, timeline, locations with sensory palettes.
- **Chapter & scene plan:** chapter count, target lengths, scene cards, cliffhanger cadence, POV plan.
- **Style & prose controls:** style palette, slider overrides, banned moves, style QA checks.
- **Continuity ledger:** canonical facts, setup/payoff tracker, unresolved threads.

### Rules
- All required Novel Spec fields must be populated.
- Conflicting inputs must be resolved with recorded rationale.
- Spec builder produces a draft — it does not lock.

---

## Stage 7: Validation and Lock

**Milestone:** M4 (Spec System)
**Workflow:** `workflows/spec_validation_rules.md`, `workflows/spec_lock_and_change_control.md`

### Purpose
Validate the Novel Spec for completeness and consistency, present it for user review, and lock it before drafting begins.

### Major Inputs
- Novel Spec (draft) from Stage 6.
- Style Palette approval status.

### Major Outputs
- **Locked Novel Spec** with `lock_status=locked`, lock timestamp, and spec lock certificate.

### What Happens Here
1. **Validation checks:**
   - Required fields complete.
   - Consistency between genre, pacing, and word count.
   - Content rating vs compliance flags.
   - Style palette approval status.
2. **User review:** present spec summary for approval. Warnings require user confirmation with documented rationale.
3. **Lock:** record `lock_status=locked` and `lock_timestamp`. Issue spec lock certificate.

### Post-Lock Change Control
- Changes require a formal change request with rationale.
- Major changes create a new spec revision.
- All changes must update the change log.

### Rules
- Any failed validation check blocks locking.
- **Drafting is blocked unless the spec is locked.**

---

## Stage 8: Planning

**Milestone:** M5 (Draft Engine)

### Purpose
Generate the construction artifacts that guide chapter-by-chapter drafting.

### Major Inputs
- Locked Novel Spec.

### Major Outputs
- Beat sheet.
- Chapter plan.
- Scene cards per chapter.

### What Happens Here
The locked spec's story architecture, chapter/scene plan, and beat model are expanded into granular planning artifacts that the draft engine consumes chapter by chapter.

---

## Stage 9: Drafting

**Milestone:** M5 (Draft Engine)
**Workflow:** `workflows/draft_engine_chapter_loop.md`
**QA:** `qa/draft_engine_qa_suite.md`

### Purpose
Generate chapter packets one at a time, adhering strictly to the locked Novel Spec.

### Major Inputs
- Locked Novel Spec.
- Approved Style Palette.
- Planning artifacts (beat sheet, scene cards).
- Current Continuity Ledger state.

### Major Outputs
- **Chapter Packets:** chapter text, continuity ledger updates, QA results, traceability logs.

### What Happens Here
1. Load locked Novel Spec and approved Style Palette.
2. Create Chapter Packet for the next chapter.
3. Generate draft chapter content.
4. Run QA Gatekeeper checks.
5. Update Continuity Ledger.
6. Log traceability data (spec reference, style palette, generation parameters, regeneration count).

### Rules
- Drafting is blocked unless `lock_status=locked`.
- QA failures trigger bounded regeneration only — the spec is not changed.
- Spec fields are immutable during drafting.
- Every chapter must have a log entry before export.

---

## Stage 10: Continuity Update

**Milestone:** M5 (Draft Engine)
**Workflow:** `workflows/continuity_update_rules.md`

### Purpose
Keep the Continuity Ledger current after each chapter, ensuring canonical facts are tracked and conflicts are flagged.

### Major Inputs
- Chapter output (text + extracted facts).
- Current Continuity Ledger.

### Major Outputs
- Updated Continuity Ledger entries.
- Conflict flags (if any).

### What Happens Here
1. Extract new facts from chapter output.
2. Update `fact_id` entries with chapter reference and evidence excerpt.
3. If a fact changes, mark previous entry as `retconned` and create a new version.
4. Flag and resolve conflicts within the same revision cycle.

### Rules
- Ledger updates cannot modify locked spec values.
- Every update must include `chapter_ref` and `evidence_excerpt`.
- Conflicts must be flagged and resolved — not silently overwritten.

---

## Stage 11: Evaluation (QA Gatekeeper)

**Milestone:** M5 (Draft Engine)
**QA:** `qa/draft_engine_qa_suite.md`

### Purpose
Run objective pass/fail checks on each chapter and on the manuscript as a whole.

### Major Inputs
- Chapter packets.
- Locked Novel Spec.
- Continuity Ledger.

### Major Outputs
- **QA Results:** pass/fail per check, severity levels, remediation suggestions, rule IDs.

### What Happens Here
- POV consistency checks.
- Continuity alignment against the ledger.
- Repetition detection.
- Content rating compliance.
- Structure fidelity (beat placement, scene card adherence).
- Style compliance (slider range checks, banned move detection).

### Rules
- QA failures with high severity block progression.
- Issues are tagged with severity (low/medium/high) and remediation suggestions.
- QA results are recorded in run manifests.

---

## Stage 12: Repair / Revision

**Milestone:** M6 (Revision Pipeline)
**Workflow:** `workflows/revision_pipeline.md`, `workflows/revision_packet_workflow.md`
**QA:** `qa/revision_qa_suite.md`, `qa/revision_pass_qa_checklist.md`

### Purpose
Perform structured, multi-pass revision with traceable change logs and QA gates.

### Major Inputs
- Draft manuscript.
- QA Results.
- Locked Novel Spec.
- Continuity Ledger.

### Major Outputs
- **Revision Packets:** per-pass change logs, issue lists, remediated text.
- Updated manuscript versions.

### What Happens Here
Three structured passes:
1. **Developmental Pass** — structure, arcs, pacing alignment with spec.
2. **Continuity Pass** — ledger reconciliation, fact consistency.
3. **Line Pass** — prose clarity, style compliance, voice, rhythm, repetition.

Each pass:
- Collects inputs (target drafts, locked spec, QA results).
- Captures issues with severity and proposed fixes.
- Applies edits within scope.
- Assembles a Revision Packet with change log.
- Runs QA gate for pass completion.

### Rules
- Entry requires QA results and locked spec.
- Exit requires passing the revision QA suite.
- Changes that alter spec variables require change-control approval.
- Locked spec remains authoritative across all revision passes.

---

## Stage 13: Export

**Milestone:** M7 (Output & Export)
**Workflow:** `workflows/export_packaging.md`
**QA:** `qa/revision_qa_suite.md`

### Purpose
Assemble the publish-ready package with full traceability.

### Major Inputs
- Revised manuscript.
- Locked Novel Spec snapshot.
- QA reports and revision logs.
- Metadata (blurb, keywords, categories).

### Major Outputs
- **Export Package:** manuscript files (DOCX, EPUB, PDF), metadata, locked spec snapshot, QA reports, revision logs, rights/provenance manifest.

### What Happens Here
1. Verify all QA suites pass.
2. Assemble manuscript files in target formats.
3. Package metadata, spec snapshot, and audit trail.
4. Apply naming conventions: `title_slug_release_v<MAJOR>.<MINOR>.<PATCH>`.

### Rules
- All QA suites must pass before packaging.
- Package must include spec snapshot and change log.
- Exported packages are immutable after release.

---

## Cross-Cutting Concerns

### Style System
**Workflows:** `workflows/style_capture_workflow.md`, `workflows/style_wizard_flow.md`
**QA:** `qa/style_qa_suite.md`
**Governance:** `governance/originality_safe_style_policy.md`

Style palettes are built and approved in parallel with the main pipeline. A palette must have `risk_review=approved` before it can be used in drafting. Style is parameterized (sliders + constraints), never imitative.

### Governance and Traceability
**Governance:** `governance/` directory (8 policy documents)

All artifacts carry provenance, rights flags, and version metadata. The Policy Matrix maps risks to QA gates with explicit block/allow rules. The Risk Register defines triggers, detectors, mitigations, and escalation paths.

### QA Suites
**QA:** `qa/` directory (7 QA suites + test cases)

Every pipeline transition has a QA gate. QA results follow a standard schema with severity levels and remediation suggestions.

---

## Workflow Reference Map

| Workflow Document | Pipeline Stage |
|-------------------|---------------|
| `workflows/trend_harvester_workflow.md` | Stage 1: Market Research |
| `workflows/ingestion_playbook.md` | Stage 2: Input Collection |
| `workflows/normalization_rules.md` | Stage 3: Research Normalization |
| `workflows/concept_pipeline.md` | Stage 4: Concept Generation |
| `rubrics/vcp_scoring_rubric.md` | Stage 5: Concept Evaluation |
| `workflows/spec_builder_rules.md` | Stage 6: Novel Spec Creation |
| `workflows/spec_validation_rules.md` | Stage 7: Validation |
| `workflows/spec_lock_and_change_control.md` | Stage 7: Lock |
| `workflows/style_capture_workflow.md` | Cross-cutting: Style |
| `workflows/style_wizard_flow.md` | Cross-cutting: Style |
| `workflows/draft_engine_chapter_loop.md` | Stage 9: Drafting |
| `workflows/continuity_update_rules.md` | Stage 10: Continuity |
| `workflows/revision_pipeline.md` | Stage 12: Revision |
| `workflows/revision_packet_workflow.md` | Stage 12: Revision |
| `workflows/export_packaging.md` | Stage 13: Export |
