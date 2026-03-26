# Product Foundation — NovelWriter

> **Status:** Canonical product-definition document.
> **Authority:** Synthesized from the original planning materials in `Project Instructions/`, the M0 Schema Blueprint, workflow definitions, governance policies, and source material references.

---

## What NovelWriter Is

NovelWriter is a **variable-first, artifact-first novel generation system**. It produces commercially viable, human-feeling novels by running structured research, concept evaluation, specification locking, controlled drafting, and evidence-based revision — in that order.

The system is **not** "an AI that writes books." It is a **multi-phase pipeline** where the AI writer is a downstream executor of a locked, validated specification built from research, market signals, style parameters, and human judgment.

---

## Original Product Thesis

The founding thesis, as stated in the original Project Overview:

> Create a repeatable, source-doc-driven system that can generate commercially viable, human-feeling novels by:
> 1. ingesting curated knowledge corpora (craft + style + market variables + examples),
> 2. running a trend + premise discovery script to propose "hot" topics/themes aligned to defined commercial criteria, and
> 3. producing a massive, structured variable set (the "Novel Spec") that the user reviews/edits/locks before drafting begins.

This means:
- **Research and specification come before drafting.** The writer never runs without a locked spec.
- **The Novel Spec is the control surface.** It is not a suggestion — it is a versioned, locked variable set that governs every downstream generation decision.
- **Style is parameterized, not imitated.** The system encodes tone, diction, rhythm, and prose controls as slider variables, never as author imitation.
- **Every output is traceable.** Decisions, inputs, versions, and overrides are logged and auditable.

---

## Why the System Exists

The novel-generation problem is not a writing problem — it is a **specification and control problem**.

Without structured specification:
- AI writers produce generic, directionless prose.
- Style drifts across chapters.
- Continuity errors multiply.
- Market fit is accidental.
- Revision becomes rewriting from scratch.

NovelWriter exists to solve this by making the novel a **deterministic function of a locked variable set**, where:
- The variables are populated from real research, market signals, and human input.
- The variable set is validated and locked before any prose is generated.
- The writer operates within the constraints of the spec, not outside them.
- QA and revision are structured passes with objective checks, not subjective rework.

---

## The Intended Architecture (Product Terms)

### Corpora Layer

The system maintains two categories of source material:

1. **Static corpora** (always present, versioned): writing craft rules, author style parameter models, tone/voice ranges, commercial market variables, curated literary examples. These are the permanent knowledge base.

2. **Run-specific corpus inputs**: seed manuscripts, topical short stories, research packets, feedback packets, editorial notes, market research, and brand constraints. These are ingested per-project and structured into typed packets.

All corpus material has provenance, rights flags, and version metadata. Nothing enters the system without traceability.

### Pipeline Phases

The system processes material through defined phases:

| Phase | Purpose |
|-------|---------|
| **Phase 0: Ingest → Normalize → Index** | Parse source docs into a queryable Knowledge Vault with traceability. |
| **Phase 1: Commercial Trend Research** | Discover and score "hot" topics using market signals, genre fit, and risk flags. |
| **Phase 2: Style Capture** | Build parameterized style palettes from corpus analysis — sliders, not imitation. |
| **Phase 3: Idea Capture** | Optionally expand a user seed (story, outline, concept note) into a structured Seed Packet. |
| **Phase 4: Topic Synthesis** | Combine trend signals + seed + market model into ranked Concept Packets. |
| **Phase 5: Topic Assessment** | Score concept packets for commercial fit, freshness, craft feasibility, and risk. |
| **Phase 6: Spec Building** | Populate the full Novel Spec variable set from the selected concept. |
| **Phase 7: Drafting + Review** | Lock spec → generate chapter packets → QA gate → user review loop. |
| **Phase 8: Revision** | Developmental, continuity, and line passes with structured change logs. |

**The critical insight:** Phases 0–6 are research, evaluation, and specification. Phase 7 (drafting) does not begin until the specification is locked. Phase 8 (revision) is a first-class system, not an afterthought.

---

## The Role of Research and Inspiration

Research is not optional context — it is the foundation of the pipeline.

- **Market/trend sourcing** (Phase 1) identifies topics with commercial potential. Signals are scored with a Viral/Commercial Potential rubric that evaluates novelty, emotional charge, hook clarity, trope compatibility, series potential, and differentiation.
- **Style capture** (Phase 2) converts corpus analysis into parameterized palettes. Style is described by measurable variables (sentence length bands, dialogue ratio, POV distance, content intensity), not by author names.
- **Idea capture** (Phase 3) structures user seeds into typed packets with extracted signals — premise, genre, tone, characters, hooks — that feed the synthesis pipeline.
- **Research packets** carry external knowledge (worldbuilding, historical data, technical references) with provenance and rights.

The system is designed so that the AI writer is never the origin of ideas. Ideas come from research, market signals, user input, and structured evaluation. The writer executes a spec built from those inputs.

---

## The Role of Market/Trend Sourcing

The Trend Harvester workflow:
1. Collects candidate topics from approved sources.
2. Scores candidates using the VCP (Viral/Commercial Potential) rubric: novelty, emotional charge, memetic clarity, trope compatibility, series engine potential, differentiation, risk flags.
3. Produces ranked Topic Signals with rationales and evidence links.
4. Feeds signals into the Concept Pipeline for synthesis.

This ensures that novel concepts are grounded in real market demand, not AI hallucination about what readers want.

---

## The Role of Style Capture

Style in NovelWriter is parameterized, not imitative:

- **Sliders:** tone (comedic ↔ dark), diction (plain ↔ elevated), rhythm (tight ↔ lush), narration distance (cinematic ↔ deep POV), content intensity (violence/profanity/sexual).
- **Constraints:** banned moves (e.g., purple prose threshold, exposition limits), POV stability rules.
- **QA checks:** objective style compliance tests run against drafted prose.
- **Originality safety:** no living-author imitation; no direct phrasing reuse; risk review required for any palette derived from external sources.

The Style Wizard flow lets users select style variables through a structured interface without referencing specific authors.

---

## The Role of Concept Evaluation

Concept Packets are scored before any spec is built:

- **Commercial fit:** audience match, trope fit, clarity of hook.
- **Freshness/differentiation:** overlap vs saturated comps.
- **Craft feasibility:** structure alignment, escalation headroom.
- **Production feasibility:** word count and series engine realism.
- **Risk flags:** defamation, sensitive topics, age-band mismatches, platform/retailer risk.

Only "Greenlight Candidates" that pass assessment proceed to spec building. This prevents wasted effort on concepts that are commercially unviable or structurally unsound.

---

## The Role of the Novel Spec

The Novel Spec is the central artifact of the system. It is a comprehensive variable set that includes:

- **Commercial positioning:** genre, subgenre, audience, tropes, content ratings, series strategy.
- **Story architecture:** beat model, act summaries, midpoint turn, climax design, theme, motif plan, twist budget.
- **Characters:** profiles with wounds/needs/wants/lies/arcs, relationship webs, voice rules per character.
- **Setting & world rules:** constraints, timeline, location list with sensory palettes.
- **Chapter & scene plan:** chapter count, target lengths, scene cards, cliffhanger cadence, POV plan.
- **Style & prose controls:** selected style palette, slider overrides, banned moves, style QA checks.
- **Continuity ledger:** canonical facts, setup/payoff tracker, unresolved threads.

The spec is:
- **Built** from concept packets, style palettes, research, and user input.
- **Validated** for completeness, consistency, and compliance before locking.
- **Locked** with a recorded lock certificate and timestamp. Locking is required before any drafting begins.
- **Change-controlled** post-lock: changes require formal change requests with rationale.

---

## The Role of the Writer (Draft Engine)

The Draft Engine is downstream of everything above. It:

1. Loads the locked Novel Spec and approved Style Palette.
2. Generates chapter packets one at a time.
3. Runs QA Gatekeeper checks after each chapter.
4. Updates the Continuity Ledger with new facts.
5. Logs all traceability data (spec reference, style palette, generation parameters).

The writer does not invent. It executes the spec. If QA fails, bounded regeneration occurs within the locked spec constraints — the spec is not changed.

---

## The Role of QA, Continuity, and Revision

These are first-class systems, not afterthoughts:

- **QA Gatekeeper:** runs objective pass/fail checks per chapter (POV consistency, continuity alignment, repetition, content ratings, structure fidelity). Issues are tagged with severity and remediation suggestions.
- **Continuity Ledger:** a canonical fact store updated after each chapter. Tracks characters, locations, objects, timelines, setup/payoff pairs, and unresolved threads. Uses propose → validate → commit model.
- **Revision Pipeline:** three structured passes:
  1. **Developmental pass:** structure, arcs, pacing.
  2. **Continuity pass:** ledger reconciliation.
  3. **Line pass:** voice, rhythm, clarity, repetition.
  Each pass produces change logs, flagged issues, and updated manuscript versions. Entry and exit criteria are enforced with QA gates.

---

## Vision vs. Current Implementation Reality

### What exists now (current product reality)

- Canonical folder structure (00–99) with metadata governance.
- M0 schema foundation (Pydantic models, JSON Schema exports, golden examples).
- CLI entrypoint (`novelwriter`) with pipeline execution, editorial inspection, and web UI.
- Narrative runtime core: context engine, graph orchestrator, scene engine, eval engine, repair engine, continuity ledger v2, editorial control plane.
- React + TypeScript + Vite frontend with full app architecture.
- Comprehensive workflow, governance, QA, and schema documentation.
- Style preset library (31 presets) and genre bundle library (28 bundles).

### What the system aspires to become (long-term vision)

- Full trend harvester with live market signal collection and scoring.
- Complete style capture and wizard workflow with originality-safe automation.
- End-to-end concept pipeline: synthesis → assessment → greenlight selection.
- Full spec builder with automated variable population from concept packets.
- Spec validation and locking workflow with change control.
- Chapter-level drafting loop with live QA gating and continuity updates.
- Multi-pass revision pipeline with structured change logs.
- Export packaging with publish-ready manuscript assembly.
- Knowledge Vault with indexed, searchable, traceable corpora.

### The gap

The current implementation has strong runtime and schema foundations. The research → concept → spec → draft → revise pipeline is architecturally defined but not yet fully automated end-to-end. The system's value is in its specification-first architecture — preserving this architecture during implementation is critical.

---

## Key Source Documents

These are the original planning documents that define the product. They remain authoritative:

| Document | Location | Role |
|----------|----------|------|
| START HERE README | `Project Instructions/START HERE README.md` | Master read-order and operating rules |
| Project Overview | `Project Instructions/Project Overview.md` | Complete product vision: phases, modules, milestones |
| File Management System | `Project Instructions/File Management System (AI-Optimized).md` | Folder structure, metadata, governance |
| Checklist and Status | `Project Instructions/Checklist and Status.md` | What exists, what's done, what's next |
| M0 Schema Blueprint | `M0_SCHEMA_BLUEPRINT.md` | Canonical data model specifications |
| Safety & Originality | `SAFETY_ORIGINALITY.md` | Originality guardrails and style constraints |

---

## Non-Negotiable Principles

These principles are derived from the original planning documents and must be preserved in all implementation work:

1. **Variable-first:** The Novel Spec is locked before drafts. The spec is the control surface.
2. **Research-before-writing:** Trend signals, style capture, concept evaluation, and spec building all precede the draft engine.
3. **Traceability:** Every artifact includes provenance, version metadata, and input references.
4. **Immutable outputs:** Drafts, specs, and exports are write-once. Revisions create new versions.
5. **Originality-safe:** Style is parameterized. No author imitation. No phrasing reuse.
6. **QA is first-class:** Objective checks gate every pipeline transition. Failures block, not warn.
7. **Continuity is first-class:** The ledger is a canonical fact store, not a side effect.
8. **Revision is first-class:** Structured multi-pass revision with change logs, not ad-hoc editing.
9. **Lock-before-draft:** No prose generation without a validated, locked spec.
10. **Determinism:** Outputs are explainable as "Spec → Draft," not vibes.
