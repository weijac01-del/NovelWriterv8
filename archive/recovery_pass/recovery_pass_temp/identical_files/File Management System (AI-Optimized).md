## File Management System (AI-Optimized)

This project will accumulate large volumes of corpora, packets, specs, drafts, QA logs, and exports. The file management system must be **AI-readable, deterministic, and version-safe**.

### Goals

- **AI-friendly retrieval:** an AI (or human) can locate the authoritative artifact quickly.
- **Traceability:** every output can be traced to corpus inputs + overrides + versions.
- **Separation of concerns:** keep static corpora, run packets, specs, and outputs cleanly separated.
- **Version safety:** avoid “silent edits” to artifacts that should be immutable.

### Core rules (non-negotiable)

1) **Everything important has an index entry.** No “orphan” files.
2) **Every document has metadata** (front matter) including ID, type, status, provenance/rights, and version.
3) **Immutable outputs:** drafts/exports/logs are write-once; revisions create new versions.
4) **Canonical pointers:** for any artifact type, there is a “current” pointer file (or manifest field) that identifies the canonical version.
5) **Stable IDs:** packets/specs/runs have stable IDs that appear in filenames and inside metadata.

### Recommended top-level folder structure (tech-agnostic)

- `00_ADMIN/`
  - decision logs, change logs, policies, meeting notes
- `01_CORPUS_STATIC/`
  - curated, versioned corpora (craft, style, tone sliders, commercial variables, examples)
- `02_CORPUS_RUNS/`
  - run-specific additional corpus inputs (seed uploads, topical short stories, research packets, feedback packets)
- `03_PIPELINE/`
  - pipeline definitions, phase specs, scoring rubrics, validators, QA rule sets
- `04_SPECS/`
  - Novel Specs (variables) + spec templates + locked spec versions
- `05_DRAFTS/`
  - manuscript drafts (chapter packets, full drafts, revision passes)
- `06_EXPORTS/`
  - publishable artifacts (ebook manuscript, print manuscript, marketing pack, metadata)
- `07_PROMPTS/`
  - prompt library (system prompts, module prompts, evaluation prompts)
- `08_AUTOMATIONS/`
  - scripts/workflows to build indexes, generate manifests, run validators
- `09_TESTS/`
  - acceptance tests, goldens, regression suites
- `99_ARCHIVE/`
  - deprecated or superseded materials (never deleted; moved)

### Standard indexes (indexes + sub-indexes)

**Root indexes (required)**

- `INDEX.md` — one-page navigation for humans + AIs
- `MASTER_MANIFEST.json` — machine-readable catalog of key artifacts
- `DECISIONS.md` — decision log (what changed, why, when)
- `CHANGELOG.md` — version history at project level

**Folder indexes (required)**

Each top-level folder has:

- `README.md` — what belongs here; invariants; do/don’t rules
- `INDEX.md` — table of contents (files + IDs + 1–2 line summaries)
- `MANIFEST.json` — machine-readable manifest for that folder

**Sub-indexes (recommended)**

- `01_CORPUS_STATIC/INDEX_CRAFT.md`
- `01_CORPUS_STATIC/INDEX_STYLE.md`
- `01_CORPUS_STATIC/INDEX_COMMERCIAL.md`
- `02_CORPUS_RUNS/INDEX_RUNS.md` (run registry)
- `04_SPECS/INDEX_SPECS.md` (spec registry)
- `05_DRAFTS/INDEX_DRAFTS.md` (draft registry)

### Metadata template (front matter for all markdown docs)

Every `.md` artifact starts with:

```yaml
---
id: <STABLE_ID>
type: <corpus|packet|concept_packet|spec|draft|qa|export|prompt|policy|log>
status: <draft|active|locked|superseded|archived>
version: <vX.Y>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
run_id: <optional RUN-...>
depends_on:
  - <IDs of inputs>
tags: [ ... ]
provenance:
  source: <user|generated|imported|web|vendor|other>
  rights: <public_domain|owned|licensed|unknown|do_not_use_for_generation>
summary: <1–3 sentences>
---
```

### Naming conventions (AI-parseable)

- Use **stable IDs** + human-readable slugs in filenames.
- Use ISO dates for time-based artifacts.

Examples:

- Runs: `RUN-2026-01-27T1430Z__topic-harvest-v1/`
- Packets: `PKT-000123__seed-packet__my-uploaded-short-story__v1.0.md`
- Concept packets: `CPT-000045__concept-packet__sleep-tourism-thriller__v1.0.md`
- Specs: `SPEC-000012__novel-spec__greenlight-A__v1.0.locked.json`
- Drafts: `DRAFT-000012__manuscript__v0.3.md`
- Chapter packets: `CH-0007__chapter-packet__DRAFT-000012__v0.3.md`
- QA results: `QA-000012__chapter-0007__v0.3.json`

### Canonical pointers (avoid “what’s the latest?” confusion)

For each major artifact stream, maintain a pointer file:

- `04_SPECS/CURRENT_SPEC.pointer.json`
- `05_DRAFTS/CURRENT_DRAFT.pointer.json`
- `02_CORPUS_RUNS/CURRENT_RUN.pointer.json`

Pointer files contain:

- `current_id`
- `current_version`
- `path`
- `updated`

### AI Context Packs (recommended)

Create curated “context bundles” that an AI can ingest reliably:

- `CTX_PROJECT_OVERVIEW.md` (this document)
- `CTX_CORPUS_OVERVIEW.md` (what corpora exist; how to use them)
- `CTX_PIPELINE_OVERVIEW.md` (phases + rules)
- `CTX_CURRENT_RUN.md` (active run summary + links)
- `CTX_CURRENT_SPEC.md` (locked spec summary + links)

Each context pack is short, heavily linked to canonical artifacts, and updated intentionally.

### Automation expectations

- A script/workflow should:
  - regenerate all `INDEX.md` tables and `MANIFEST.json` files
  - validate metadata presence and ID uniqueness
  - verify pointer files are consistent
  - flag orphan files and missing dependencies

