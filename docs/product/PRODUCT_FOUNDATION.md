# Product Foundation — NovelWriter

> Canonical product-thesis document.

NovelWriter exists to solve a specific problem: AI prose generation without upstream structure is inconsistent, commercially weak, and continuity-fragile.

The solution is a **governed, document-first writing system** where drafting is downstream of research, concept evaluation, and governing design decisions.

---

## Why NovelWriter Exists

Without a structured governing layer, long-form generation tends to fail in predictable ways:
- weak market fit,
- unstable voice and pacing,
- continuity drift,
- expensive revision cycles.

NovelWriter addresses this with a governed system:

**research → concept → Blueprint → governing baseline → plan → draft → continuity → Editorial Review → revision → export**

The accepted product direction provides three ways to work within this governed model:
- **Workflow** — guided progression through the stages above
- **Writing Studio** — full document-graph control over the entire project
- **Quick Draft** — a constrained auxiliary mode with strongest lock-first behavior

> **Migration note:** The current repo still operates primarily through the MVP guided workflow. The Workflow / Writing Studio / Quick Draft model is the accepted direction; implementation is in progress.

---

## Product Thesis (Non-Negotiable)

1. **Research injection is foundational.** Market and inspiration signals inform what should be written.
2. **Concept generation/evaluation is explicit.** Multiple candidates are scored before committing.
3. **Style capture is parameterized.** Tone/diction/rhythm/POV are controlled by Story Controls, not author imitation.
4. **The Novel Blueprint is the governing design document.** It governs downstream generation behavior.
5. **Governance controls drafting.** In default (Hybrid) mode, the Blueprint serves as a document-level governing baseline. In Quick Draft, hard lock is strongest. In Writing Studio, full document-graph control is available with governance preserved. The current MVP guided workflow enforces lock-before-draft as a governed compatibility path.
6. **Continuity, Editorial Review, and revision are first-class systems.** They are core stages, not cleanup tasks.

---

## Research Injection and Concepting

NovelWriter consumes both static corpora and project-specific inputs.

- **Static corpora:** craft rules, style parameter models, commercial variables.
- **Project-specific packets:** seed ideas, research notes, feedback, constraints.

Upstream stages produce:
- ranked topic signals,
- structured concept packets,
- greenlight decisions based on commercial/craft/risk scoring.

The writer does not originate product direction; it executes greenlit Blueprint decisions.

---

## Style Capture (Originality-Safe by Design)

Style is captured as measurable settings (examples):
- tone range,
- diction/register,
- sentence rhythm,
- narration distance,
- content-intensity constraints.

This enables repeatable style control and Editorial Review while avoiding author-imitation behavior.

---

## The Novel Blueprint: Governing Design Document

The Novel Blueprint is the governing design document that constrains drafting. It includes:
- positioning and audience targets,
- story structure and pacing plans,
- character and relationship constraints,
- setting/world rules,
- chapter/scene construction plan,
- style guidance,
- continuity initialization.

The Blueprint is:
- **built** from research + concept + constraints,
- **checked** for completeness/consistency via Readiness Check,
- **made governing** as the baseline for downstream work,
- **change-controlled** after governing baseline is established.

The internal technical object `novel_spec` remains as the orchestration shell; the writer-facing name is **Novel Blueprint**.

---

## Governing Baseline Before Drafting

Governance before drafting is an architectural invariant, not a preference.

If governing controls are bypassed:
- determinism drops,
- Editorial Review interpretation becomes ambiguous,
- revision cost increases,
- auditability degrades.

How governance is enforced depends on the operating mode:
- **Default (Hybrid) mode:** the Blueprint becomes a document-level governing baseline. Drafting should prefer governed documents. Changes to governing documents trigger impact analysis and reconcile flows.
- **Quick Draft mode:** hard lock is strongest. Drafting requires a locked governing Blueprint. Unlocks produce strong warnings and stale/conflicting propagation.
- **Writing Studio:** full document-graph control is available. Governance is preserved through document state, review gates, and impact-aware change behavior — not through universal stage closure.

The current MVP guided workflow enforces lock-before-draft as the strongest governed path available today.

---

## Continuity, Editorial Review, Revision as First-Class

- **Continuity:** canonical fact tracking with explicit update rules.
- **Editorial Review:** pass/fail checks at stage boundaries, functioning as blocking gates.
- **Revision:** structured revision passes guided by a Revision Plan, with logged deltas.

NovelWriter quality depends on this triad, not on first-pass draft fluency alone.

---

## Vision, MVP, and Current Reality

Keep these separate in all planning and messaging:
- **Vision:** full product architecture and destination.
- **Current reality:** what is implemented now.
- **MVP:** minimum end-to-end proof of architecture.
- **Perfect:** full automation north-star.

This separation prevents overclaiming and preserves roadmap clarity.
