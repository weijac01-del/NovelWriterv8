# Product Foundation — NovelWriter

> Canonical product-thesis document.

NovelWriter exists to solve a specific problem: AI prose generation without upstream structure is inconsistent, commercially weak, and continuity-fragile.

The solution is a **variable-first production architecture** where drafting is downstream of research, concept evaluation, and specification lock.

---

## Why NovelWriter Exists

Without a structured control surface, long-form generation tends to fail in predictable ways:
- weak market fit,
- unstable voice and pacing,
- continuity drift,
- expensive revision cycles.

NovelWriter addresses this with a staged system:

**research → concept → spec → lock → draft → continuity → QA → revision → export**

---

## Product Thesis (Non-Negotiable)

1. **Research injection is foundational.** Market and inspiration signals inform what should be written.
2. **Concept generation/evaluation is explicit.** Multiple candidates are scored before committing.
3. **Style capture is parameterized.** Tone/diction/rhythm/POV are controlled by variables, not author imitation.
4. **Novel Spec is the control surface.** It governs all downstream generation behavior.
5. **Spec lock precedes drafting.** No locked spec, no drafting.
6. **Continuity/QA/revision are first-class systems.** They are core pipeline stages, not cleanup tasks.

---

## Research Injection and Concepting

NovelWriter consumes both static corpora and run-specific inputs.

- **Static corpora:** craft rules, style parameter models, commercial variables.
- **Run-specific packets:** seed ideas, research notes, feedback, constraints.

Upstream stages produce:
- ranked topic signals,
- structured concept packets,
- greenlight decisions based on commercial/craft/risk scoring.

The writer does not originate product direction; it executes greenlit spec decisions.

---

## Style Capture (Originality-Safe by Design)

Style is captured as measurable settings (examples):
- tone range,
- diction/register,
- sentence rhythm,
- narration distance,
- content-intensity constraints.

This enables repeatable style control and QA validation while avoiding author-imitation behavior.

---

## The Novel Spec: Central Control Surface

The Novel Spec is the primary artifact that controls drafting. It includes:
- positioning and audience targets,
- story architecture and pacing plans,
- character and relationship constraints,
- setting/world rules,
- chapter/scene construction plan,
- style controls,
- continuity initialization.

The spec is:
- **built** from research + concept + constraints,
- **validated** for completeness/consistency,
- **locked** before drafting,
- **change-controlled** after lock.

---

## Locked Spec Before Drafting

This is an architectural invariant, not a preference.

If spec lock is bypassed:
- determinism drops,
- QA interpretation becomes ambiguous,
- revision cost increases,
- auditability degrades.

Therefore: drafting must verify locked spec state before generation.

---

## Continuity, QA, Revision as First-Class

- **Continuity:** canonical fact tracking with explicit update rules.
- **QA:** pass/fail checks at stage boundaries.
- **Revision:** structured repair passes with logged deltas.

NovelWriter quality depends on this triad, not on first-pass draft fluency alone.

---

## Vision, MVP, and Current Reality

Keep these separate in all planning and messaging:
- **Vision:** full product architecture and destination.
- **Current reality:** what is implemented now.
- **MVP:** minimum end-to-end proof of architecture.
- **Perfect:** full automation north-star.

This separation prevents overclaiming and preserves roadmap clarity.
