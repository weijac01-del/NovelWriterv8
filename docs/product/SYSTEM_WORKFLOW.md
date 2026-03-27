# System Workflow — Canonical Lifecycle

> This is the canonical NovelWriter pipeline lifecycle.

NovelWriter is designed so upstream decisions constrain downstream generation.


## MVP Alignment (Official Canonical Path)

For current MVP expectations, this lifecycle is operationalized by:
- `MVP_GOLDEN_PATH.md` (official stage-by-stage path),
- `MVP_INPUT_OUTPUT_CONTRACT.md` (required inputs/outputs),
- `MVP_ACCEPTANCE_CRITERIA.md` (pass/fail gate),
- `MVP_DEMO_SCRIPT.md` and `EXAMPLE_MVP_RUN.md` (demoable reference behavior).

When evaluating "does NovelWriter work today?", use the MVP documents above as the canonical interpretation layer.

---

**Canonical order:**

1. Market research / inspiration gathering
2. Input collection
3. Research normalization
4. Concept generation
5. Concept evaluation
6. Novel Spec creation
7. Validation and lock
8. Planning
9. Drafting
10. Continuity update
11. Evaluation (QA)
12. Repair / revision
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

**Major inputs:** seed manuscripts, research notes, feedback, prior-series artifacts.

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

**Purpose:** score concepts before committing to spec build.

**Major inputs:** concept packets.

**Major outputs:** greenlight candidates + rejection rationale.

**Why this stage exists:** avoids spending drafting effort on weak or risky concepts.

---

## Stage 6 — Novel Spec Creation

**Purpose:** build the complete variable control surface for the selected concept.

**Major inputs:** chosen concept, style palette, research packets, user constraints.

**Major outputs:** draft Novel Spec covering positioning, story, cast, world, plan, style, continuity.

**Why this stage exists:** converts strategic choices into executable constraints.

---

## Stage 7 — Validation and Lock

**Purpose:** validate completeness/consistency and freeze spec for downstream use.

**Major inputs:** draft Novel Spec + approvals.

**Major outputs:** locked spec + lock record/certificate.

**Why this stage exists:** establishes deterministic drafting boundaries.

**Critical rule:** no drafting without locked spec.

---

## Stage 8 — Planning

**Purpose:** transform locked spec into chapter/scene construction artifacts.

**Major inputs:** locked spec.

**Major outputs:** beat sheet, chapter plan, scene cards.

**Why this stage exists:** operationalizes high-level spec into chapter-level execution steps.

---

## Stage 9 — Drafting

**Purpose:** generate chapter content under locked constraints.

**Major inputs:** locked spec, approved style palette, planning artifacts, continuity state.

**Major outputs:** chapter packets with draft text and trace logs.

**Why this stage exists:** produces prose while preserving spec-governed control.

---

## Stage 10 — Continuity Update

**Purpose:** maintain canonical facts as drafting progresses.

**Major inputs:** new chapter outputs + current ledger.

**Major outputs:** ledger updates, conflict flags/resolutions.

**Why this stage exists:** prevents multi-chapter fact drift.

---

## Stage 11 — Evaluation (QA)

**Purpose:** run objective checks at chapter/manuscript levels.

**Major inputs:** chapter packets, locked spec, continuity ledger.

**Major outputs:** pass/fail QA results with severities and remediation guidance.

**Why this stage exists:** catches violations early and enforces quality gates.

---

## Stage 12 — Repair / Revision

**Purpose:** resolve issues through structured correction passes.

**Major inputs:** draft, QA findings, continuity ledger, locked spec.

**Major outputs:** revised manuscript versions + revision packets/change logs.

**Why this stage exists:** quality is achieved through controlled repair, not single-pass drafting.

---

## Stage 13 — Export

**Purpose:** package final deliverables and audit artifacts.

**Major inputs:** revised manuscript, locked spec snapshot, QA/revision logs, metadata.

**Major outputs:** publish-ready package (formats + metadata + audit bundle).

**Why this stage exists:** creates reproducible release outputs with traceability.

---

## Cross-Stage Invariants

1. Product interpretation is pipeline-first, not app-shell-first.
2. Spec lock is mandatory before drafting.
3. QA gates are blocking controls, not optional hints.
4. Continuity tracking is canonical, not advisory.
5. Vision, MVP, and current-reality statements must remain distinct.
