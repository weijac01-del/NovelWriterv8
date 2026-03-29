# System Workflow — Governed Lifecycle

> This document describes the canonical NovelWriter governed workflow lifecycle.

NovelWriter is designed so upstream decisions constrain downstream generation. The stages below represent a governed progression — strongest in the current MVP guided path and in Quick Draft mode, and available as guided structure in the default Workflow surface.

> **Mode-aware note:** In the accepted canon, **Workflow** provides this guided stage-by-stage progression. **Writing Studio** provides full document-graph control where writers can work across all project documents without rigid stage ordering. **Quick Draft** enforces the strongest governed, lock-first version of this progression. The stages documented below remain the canonical reference for the governed path.

## MVP Alignment (Official Canonical Path)

For current MVP expectations, this lifecycle is operationalized by:
- `MVP_GOLDEN_PATH.md` (official stage-by-stage path),
- `MVP_INPUT_OUTPUT_CONTRACT.md` (required inputs/outputs),
- `MVP_ACCEPTANCE_CRITERIA.md` (pass/fail gate),
- `MVP_DEMO_SCRIPT.md` and `EXAMPLE_MVP_RUN.md` (demoable reference behavior).

When evaluating "does NovelWriter work today?", use the MVP documents above as the canonical interpretation layer.

---

**Canonical governed order:**

1. Market research / inspiration gathering
2. Input collection
3. Research normalization
4. Concept generation
5. Concept evaluation
6. Novel Blueprint creation
7. Readiness Check and governing baseline
8. Planning
9. Drafting
10. Continuity update
11. Editorial Review
12. Revision
13. Export

---

## Stage 1 — Market Research / Inspiration Gathering

**Purpose:** Find commercially meaningful signals before any drafting.

**Major inputs:** approved sources, genre constraints, brand/taboo rules.

**Major outputs:** ranked topic signals with rationale and risk flags.

**Why this stage exists:** prevents random or stale premise selection.

---

## Stage 2 — Input Collection

**Purpose:** ingest user and system materials into typed packets.

**Major inputs:** seed manuscripts, research notes, feedback, prior-series documents.

**Major outputs:** seed packets, research packets, feedback packets with provenance.

**Why this stage exists:** makes unstructured inputs actionable and traceable.

---

## Stage 3 — Research Normalization

**Purpose:** standardize ingested content into consistent, processable forms.

**Major inputs:** raw multi-format content.

**Major outputs:** normalized text/structures + normalization logs.

**Why this stage exists:** avoids hidden parsing drift and data-shape inconsistency.

---

## Stage 4 — Concept Generation

**Purpose:** synthesize candidate novel concepts from signals + seeds + market/craft priors.

**Major inputs:** topic signals, seed packets, market model, craft constraints.

**Major outputs:** concept packets (logline, pitch, audience, trope bundle, style recommendation, risks).

**Why this stage exists:** creates structured, comparable creative options instead of locking early.

---

## Stage 5 — Concept Evaluation

**Purpose:** score concepts before committing to Blueprint build.

**Major inputs:** concept packets.

**Major outputs:** greenlight candidates + rejection rationale.

**Why this stage exists:** avoids spending drafting effort on weak or risky concepts.

---

## Stage 6 — Novel Blueprint Creation

**Purpose:** build the governing design document for the selected concept.

**Major inputs:** chosen concept, style guidance, research packets, user constraints.

**Major outputs:** draft Novel Blueprint covering positioning, story structure, cast, world, plan, style, continuity.

**Why this stage exists:** converts strategic choices into governed constraints for downstream work.

---

## Stage 7 — Readiness Check and Governing Baseline

**Purpose:** check completeness/consistency and establish the Blueprint as the governing baseline for downstream work.

**Major inputs:** draft Novel Blueprint + approvals.

**Major outputs:** governing Blueprint + governing-baseline record.

**Why this stage exists:** establishes governed drafting boundaries.

**Governance rule:** In the current MVP guided workflow and in Quick Draft mode, this stage enforces lock-before-draft as a hard gate. In default (Hybrid) mode, the Blueprint becomes a document-level governing baseline; changes trigger impact analysis and reconcile behavior rather than universal stage closure.

---

## Stage 8 — Planning

**Purpose:** transform the governing Blueprint into chapter/scene construction documents.

**Major inputs:** governing Blueprint.

**Major outputs:** beat sheet, chapter outline, scene cards.

**Why this stage exists:** operationalizes high-level Blueprint into chapter-level execution steps.

---

## Stage 9 — Drafting

**Purpose:** generate chapter content under governed constraints.

**Major inputs:** governing Blueprint, approved style guidance, planning documents, continuity state.

**Major outputs:** chapter packets with draft text and trace logs.

**Why this stage exists:** produces prose while preserving Blueprint-governed control.

---

## Stage 10 — Continuity Update

**Purpose:** maintain canonical facts as drafting progresses.

**Major inputs:** new chapter outputs + current ledger.

**Major outputs:** ledger updates, conflict flags/resolutions.

**Why this stage exists:** prevents multi-chapter fact drift.

---

## Stage 11 — Editorial Review

**Purpose:** run objective checks at chapter/manuscript levels.

**Major inputs:** chapter packets, governing Blueprint, continuity ledger.

**Major outputs:** pass/fail Editorial Assessment results with severities and remediation guidance.

**Why this stage exists:** catches violations early and enforces quality gates.

---

## Stage 12 — Revision

**Purpose:** resolve issues through structured revision passes guided by a Revision Plan.

**Major inputs:** draft, Editorial Review findings, continuity ledger, governing Blueprint.

**Major outputs:** revised manuscript versions + revision documents/change logs.

**Why this stage exists:** quality is achieved through controlled revision, not single-pass drafting.

---

## Stage 13 — Export

**Purpose:** package final deliverables and audit documents.

**Major inputs:** revised manuscript, governing Blueprint snapshot, Editorial Review/revision logs, metadata.

**Major outputs:** publish-ready package (formats + metadata + audit bundle).

**Why this stage exists:** creates reproducible release outputs with traceability.

---

## Cross-Stage Invariants

1. **Governance-first, not app-shell-first.** Product interpretation follows the governing document model. The stages above describe the governed progression; Writing Studio provides full document-graph control as an equally valid working surface.
2. **Governance controls drafting.** In Workflow and Quick Draft, the governing Blueprint baseline constrains downstream generation. In Writing Studio, document-level governance and review gates serve the same purpose without universal stage closure.
3. **Editorial Review gates are blocking controls, not optional hints.**
4. **Continuity tracking is canonical, not advisory.**
5. **Vision, MVP, and current-reality statements must remain distinct.**
