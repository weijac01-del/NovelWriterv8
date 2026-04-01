## Historical Product Conception — Variable-First Novel Generation System (Tech-Agnostic)

> **Status (2026-03-31): Historical concept/vision document.**
> This file preserves an earlier tech-agnostic conception of the product. It is **not** the active source of truth for current routes, current surface hierarchy, mode maturity, governance maturity, or implementation status.
>
> Use these files for active truth instead:
> - `README.md` — top-level product story and current surface model
> - `docs/architecture/README.md` — controlling architecture canon
> - `docs/mvp/Development_Tracker_MVP.md` — current implementation truth hub
>
> The sections below may retain pre-implementation vocabulary such as phase planning, corpus modules, or conceptual system components. Read them as historical product framing and long-range design context, not as current operational documentation.

### Purpose

Create a **repeatable, source-doc-driven system** that can generate **commercially viable, human-feeling novels** by:

1. ingesting curated knowledge corpora (craft + style + market variables + examples),
2. running a **trend + premise discovery script** to propose “hot” topics/themes aligned to defined commercial criteria, and
3. producing a **massive, structured variable set** (the “Novel Blueprint”) that the user reviews/edits/locks before drafting begins.



## Index

- **Project Overview** (this document)
- **File Management System (AI-Optimized)** (separate document)
- **Checklist / Status (What we’ve got, what’s done, what’s next)** (separate document)

---

## Corpus & Source Material

This project relies on two distinct categories of source material:

1. **Static corpora (always present, versioned):** foundational, curated reference libraries that are continuously available to the system.
2. **Additional corpus inputs (optional, run-specific, full-stack material):** user- or script-supplied content bundles (e.g., a topical short story, a research packet, or an uploaded novella) that are ingested and used as *content substrate* for a specific run.

### 1) Static corpora (always present, versioned)

### A) Writing craft corpus

A structured library of:

- narrative theory and structure (beat models, scene design, character arcs)
- writing techniques (dialogue, exposition control, pacing, tension, voice)
- revision methods (continuity, line editing, developmental editing checklists)
- genre-specific conventions and “reader contract” expectations

### B) Author style corpus

A corpus of “style profiles” derived from:

- high-level traits and parameters (tone, diction, rhythm, interiority, metaphor density, dialogue ratio)
- do/don’t constraints and “style Editorial Assessment” checks
- optional “style exemplars” that are used **only as analytical references**, not as copy sources

### C) Tone/diction/voice range corpus

A parameter library defining:

- tone sliders (comedic ↔ dark; cozy ↔ gritty; sincere ↔ cynical)
- diction/register (plain ↔ elevated)
- sentence rhythm (tight ↔ lush)
- narration distance (cinematic ↔ deep POV)
- content intensity sliders (violence/profanity/sexual content)

### D) Structured commercial variables corpus

A “market model” describing:

- audience segments + reading preferences
- genre/subgenre norms (word count, pacing, POV, heat level, tropes)
- retailer metadata primitives (categories, keywords, blurb patterns)
- success heuristics (series potential, hook clarity, trope fit, freshness, differentiation)

### E) Literary examples corpus

A curated set of examples used for:

- illustrating craft patterns (how openings hook, how scenes turn, how tension escalates)
- validating outputs against “good form”
- training/checking consistency (not for copying text)

### 2) Additional corpus inputs (optional, run-specific, full-stack material)

These are not “variables.” They are whole content artifacts that can be ingested and expanded, merged, summarized, or transformed into structured packets.

Common additional corpus inputs include:

- **Seed manuscript uploads (Idea Capture):** short story, novella, partial draft, chapter(s), scene(s), outline, synopsis, concept note.
- **Topic-linked creative substrate:** a newly generated short story based on a hot topic signal; multiple micro-fiction variants exploring different angles.
- **Research packets:** worldbuilding notes, technical references, historical research, interview transcripts, timelines, character journals.
- **Prior-series materials:** existing books, series bible, character bible, continuity ledger, prior outlines, back matter templates.
- **Editorial inputs:** critique letters, developmental edit notes, style notes, sensitivity notes, beta-reader feedback, test audience reactions.
- **Market research dumps:** compiled reviews, trope lists, blurb swipes (for analysis only), positioning notes, category/keyword drafts.
- **Brand constraints:** banned topics, taboo list, target rating bands, house style rules, publishing imprint rules.

Each additional corpus input should be ingested into a structured “Packet” format (e.g., Seed Packet, Research Packet, Feedback Packet) with:

- provenance metadata (source, date, rights/permission status)
- automatic extraction (entities, themes, tone signals, plot signals)
- linkage to downstream phases (Topic Synthesis, Blueprint Builder, Draft Engine)

### Corpus governance (required)

- **Provenance and rights:** track origin/permissions; prevent ingestion of copyrighted text that cannot be legally used.
- **Versioning:** corpora and packets are versioned; every run references exact versions.
- **Traceability:** every output can point back to the corpus items and/or user overrides that influenced it.
- **Separation of concerns:** keep *static corpora* separate from *run-specific packets* and separate from the *Novel Blueprint variable set*.

---

## Core Workflow (End-to-End)

### Phase 0: Ingest → Normalize → Index (Knowledge Vault)

- Parse all source docs into a canonical internal format.
- Extract:
  - craft rules (e.g., beat templates, scene card schema)
  - style palettes (parameter sets + constraints)
  - commercial variables (audience, norms, trope taxonomies)
  - example annotations (what the example demonstrates)
- Build an index for retrieval (tags, embeddings, keyword search, citations-to-source).

**Output:** a “Knowledge Vault” that is queryable and traceable back to source docs.

---

### Phase 1: Commercial Viral Research (Hot Topic Finder)

A scheduled or on-demand script that:

- pulls candidate topics/themes/premises from selected sources (news, social platforms, retailer trend lists, forums, etc.)
- filters them using commercial criteria (genre bands, audience bands, taboo list, brand constraints)
- scores candidates with a **“Viral/Commercial Potential” heuristic model** (not a guarantee), such as:
  - novelty/freshness
  - emotional charge (fear/hope/outrage/awe)
  - memetic clarity (simple, pitchable hook)
  - trope compatibility and “reader contract” fit
  - series engine potential
  - differentiation vs obvious comps
  - risk flags (defamation, sensitive content, policy/retailer risk)

**Output:** a ranked list of topic signals + rationales + risk flags.

---

### Phase 2: Style / Tone / Voice Capture (Author Style Modeling)

Using the author style corpus and the tone/diction parameter corpus:

- build **parameterized style palettes** (sliders + constraints + Editorial Assessment checks)
- map palettes to: genre bands, age bands, and tonal goals
- optionally build “topic-linked style packs” (what voice/tone tends to win for a given topic cluster)

**Output:** a style system the user can select/tune, with objective Editorial Assessment checks.

---

### Phase 3: Idea Capture (Optional Seed Expansion)

A user-provided seed (short story, novella, partial draft, outline, or concept note) can be uploaded and expanded outward:

- extract: premise, genre signals, character roster, setting rules, tone/voice signals, themes, standout hooks
- generate: missing pieces (stakes, opposition, escalation ladder, twist budget)
- produce a “Seed Packet” that can be merged into the topic pipeline

**Output:** a Seed Packet (structured) + suggested expansion paths.

---

### Phase 4: Topic Synthesis (Combine Trends + Seed + Market Model)

Synthesize candidate concepts by combining:

- top outputs from Phase 1 (commercial/viral signals)
- Phase 3 seed packet (if provided)
- commercial variable corpus (reader promise, trope norms, series viability)
- craft corpus (structure suitability)

Generate multiple “Concept Packets,” each including:

- logline + 1-paragraph pitch
- target audience + reader promise
- trope bundle (must/prefer/avoid)
- differentiation angle
- recommended style palette preset
- risk flags + mitigation notes

**Output:** a ranked set of Concept Packets.

---

### Phase 5: Topic Assessment (Scoring + Risk + Feasibility)

For each Concept Packet:

- score commercial fit (audience match, trope fit, clarity of hook)
- score freshness/differentiation (overlap vs saturated comps)
- score craft feasibility (structure alignment, escalation headroom)
- score production feasibility (word count/series engine realism)
- flag legal/platform risks (defamation, sensitive topics, age-band mismatches)

**Output:** a short list of “Greenlight Candidates” + a scored rationale.

---

### Phase 6: Variable Population (Novel Blueprint Builder)

For each Greenlight Candidate (and then for the final selected concept):

- populate a comprehensive variable set (“Novel Blueprint”), including:

**Commercial / Positioning**

- genre/subgenre, audience segment, promise statement
- trope set (must/prefer/avoid)
- content ratings + triggers/taboos
- comps “shape” (not copying—just market positioning)
- series vs standalone strategy

**Story Architecture**

- beat model selection + beat placement targets (%)
- act summaries, midpoint turn, climax design
- theme statement + motif plan
- twist budget and reveal schedule

**Characters**

- protagonist/antagonist profiles (wounds, needs, wants, lies, arc)
- supporting cast roles, relationship webs
- voice rules per character (idiolect, cadence, taboo phrases)

**Setting & World Rules**

- setting constraints, rules of the world, timeline
- location list with sensory palettes and logistical rules

**Chapter & Scene Plan**

- chapter count + target lengths
- scene card plan per chapter (goal/conflict/turn/outcome/new question)
- cliffhanger cadence and recap frequency
- POV plan and enforcement rules (head-hopping on/off)

**Style & Prose Controls**

- selected style palette + slider overrides
- banned moves (e.g., purple prose threshold, exposition limits)
- style Editorial Assessment checks

**Continuity Ledger**

- canonical facts: names, ages, dates, geography, objects
- setup/payoff tracker
- unresolved threads list

**Output:** a Novel Blueprint + a human-readable Blueprint Review UI.

---

### Phase 7: Selection, Novel Construction, Output, and Review

- user selects a Greenlight Candidate
- user reviews/edits/overrides variables in the Novel Blueprint
- lock the Blueprint (versioned)
- generate construction artifacts:
  - beat sheet
  - chapter plan
  - scene cards
- draft in controlled “chapter packets”:
  - chapter text
  - continuity ledger updates
  - Editorial Review results + issues
- user review loop (approve / request changes / regenerate within constraints)

**Output:** full manuscript draft + audit trail.

---

### Phase 8: Revision Pipeline

At minimum:

1. developmental pass (structure/pacing/motivation)
2. continuity pass (ledger reconciliation)
3. line pass (voice, rhythm, clarity, repetition)

Each pass produces:

- change log
- flagged issues list
- updated manuscript version

---

## System Components (Conceptual Modules)

- **Knowledge Vault**: indexed corpora + traceability
- **Commercial Trend Harvester**: data collection + filtering + scoring for topic signals
- **Style Profiler**: author-style → parameter palettes + Editorial Assessment checks
- **Idea Capture Ingestor**: seed upload → extraction + expansion packet
- **Topic Synthesizer**: merges trend signals + seed packet + market model → concept packets
- **Topic Assessor**: scoring, feasibility checks, and risk flagging
- **Blueprint Builder**: turns a selected concept → full variable set (Novel Blueprint)
- **Blueprint Validator**: consistency + completeness tests
- **Draft Engine**: chapter generation + ledger updates
- **Editorial Review Gatekeeper**: pass/fail checks + issue tagging
- **Revision Engine**: structured rewrites + versioning
- **User Review UI**: approve/edit/lock Blueprint variables + view rationales

---

## Implementation Options (Tech-Agnostic)

> **Note:** The canonical architecture now defines three modes of operation: **Workflow** (guided progression through governed stages), **Writing Studio** (full-control workspace for document editing and Blueprint governance), and **Quick Draft** (constrained auxiliary mode). See `docs/architecture/` for the controlling specification.

- **AI-only workflow**: a scripted prompt chain with files as the “vault” and a trend step via browsing tools.
- **Web app + AI API**: UI for Blueprint review + backend for trend harvesting + generation.
- **Hybrid**: local/offline writing vault + optional online trend module + generation via API.
- **Custom GPT**: feasible for Blueprint-building + drafting, but trend harvesting and heavy variable UI are better in a dedicated app.

---

## Key Design Requirements

- **Traceability:** every decision (trope, beat, style constraint) should point back to a source-doc rule or explicit user override.
- **Determinism:** output should be explainable as “Blueprint → Draft,” not vibes.
- **Versioning:** Blueprint v1.0, Manuscript v1.0, v1.1, etc. with change logs.
- **Safety & originality:** no copying; style is parameterized; content guardrails enforced.
- **User control:** user approves the Blueprint before any long draft is generated.

---

## Development Roadmap (Master Development Plan)

This section describes the development plan for building the AI Story Generator as a product (independent of any specific implementation choice).

### Workstreams

- **Corpus & Knowledge Vault:** ingestion, normalization, indexing, governance, provenance/versioning.
- **Commercial Trend Research:** data collection connectors, scoring heuristics, risk flagging.
- **Style System:** author-style profiling → parameter palettes → Editorial Assessment checks.
- **Idea Capture:** seed upload ingestion → extraction → expansion → seed packet merge.
- **Concept Pipeline:** synthesis + assessment + greenlight candidate selection.
- **Blueprint System:** variable schema, Blueprint UI, Blueprint validator, Blueprint locking/versioning.
- **Drafting System:** chapter packets, continuity ledger updates, Editorial Review gatekeeper.
- **Revision System:** structured rewrite passes + change logs.
- **Packaging System:** blurbs/keywords/metadata + export formats.

### Milestones (high-level)

- **M0 — Foundations:** define canonical data models (Packets, Novel Blueprint, Continuity Ledger) and corpus governance rules.
- **M1 — Knowledge Vault MVP:** ingest static corpora + search/retrieval + traceability scaffolding.
- **M2 — Trend Research MVP:** run Phase 1 end-to-end and produce ranked topic signals with rationales and risk flags.
- **M3 — Style System MVP:** produce parameter palettes + style Editorial Assessment checks; integrate into downstream generation controls.
- **M4 — Blueprint Builder MVP:** generate full Novel Blueprint from a concept packet; provide review/edit/lock workflow.
- **M5 — Draft Engine MVP:** generate chapter packets with ledger updates + Editorial Review results; support iterative user review.
- **M6 — Revision Pipeline MVP:** implement developmental/continuity/line passes with change logs.
- **M7 — Output & Export MVP:** compile publishable manuscript artifacts + marketing package + exports.

---
