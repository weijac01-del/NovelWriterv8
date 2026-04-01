# System Workflow — Governed Lifecycle

> Canonical lifecycle reference for NovelWriter.

NovelWriter is designed so upstream decisions constrain downstream generation. The stages below define the governed lifecycle that the product preserves across Workflow, Writing Studio, and Quick Draft.

- **Workflow** is the guided surface for moving through this lifecycle.
- **Writing Studio** is the full-control surface for working across the same governed project documents.
- **Quick Draft** is the constrained auxiliary mode with stronger lock-first behavior.

## MVP compatibility path

The current MVP evaluation layer operationalizes this lifecycle through:
- `MVP_GOLDEN_PATH.md`
- `MVP_INPUT_OUTPUT_CONTRACT.md`
- `MVP_ACCEPTANCE_CRITERIA.md`
- `MVP_DEMO_SCRIPT.md`
- `EXAMPLE_MVP_RUN.md`

Those files define the official **guided MVP compatibility path** and its pass/fail bar.
They do **not** replace the broader product model described here.

---

## Canonical governed order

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

**Governance rule:** In the guided MVP compatibility path and in Quick Draft mode, this stage enforces lock-before-draft as a hard gate. In default Hybrid mode, the Blueprint becomes a document-level governing baseline; later changes trigger impact analysis and reconcile behavior rather than pretending the whole project has become immutable forever.

---

## Stage 8 — Planning

**Purpose:** transform the governing Blueprint into chapter/scene construction documents.

**Major inputs:** governing Blueprint.

**Major outputs:** beat sheet, chapter outline, scene cards.

**Why this stage exists:** operationalizes the high-level Blueprint into chapter-level execution steps.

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

## Cross-stage invariants

1. **Governance-first, not app-shell-first.**
2. **The lifecycle is continuous across surfaces.** Workflow, Planning Board, Documents, Writing Studio, quality review, and export/readiness all belong to the same governed project.
3. **Governance controls drafting.**
4. **Editorial Review gates are blocking controls, not optional hints.**
5. **Continuity tracking is canonical, not advisory.**
6. **Canon, current reality, MVP compatibility, historical context, and future ambition must remain distinct.**
