# MVP Golden Path — Canonical Product Path (Official)

> This document defines the **one official end-to-end way** NovelWriter is expected to work in MVP.
> If a behavior conflicts with this file, this file wins for MVP evaluation and demo purposes.

---

## 1) MVP Definition (Exact)

The NovelWriter MVP is a **single guided run** where a user provides a minimal brief, the system produces and evaluates concepts, builds and locks a spec, drafts from that locked spec, runs continuity + QA + revision, and exports a traceable package.

**Canonical stage order (MVP):**

**input → normalize → concept → concept evaluation → spec → validate/lock → planning → drafting → continuity → QA → revision → export**

This is the official “how NovelWriter works today” path.

---

## 2) Canonical MVP User

The primary MVP user is a **working author/editor/product owner** who wants a reproducible, constrained novel-production workflow (not one-shot AI writing).

They need:
- predictable stage outputs,
- explicit control points,
- clear pass/fail gates,
- traceable artifacts for review.

---

## 3) User Start State (What They Must Have)

User starts with:
1. A seed idea or premise statement (required).
2. Basic target constraints (genre + audience + tone intent) (required).
3. Optional supporting notes (research/outline/feedback packet) (optional).

No user prose draft is required to begin MVP.

---

## 4) MVP Golden Path (Stage-by-Stage)

## Stage A — Begin Run + Input Capture
**User does:** Starts a new run and submits required brief fields.

**System does automatically:**
- creates run ID,
- stores input packet(s),
- records provenance metadata.

**Artifacts created:**
- Run record,
- Input packet bundle.

**User sees:** run initialized with captured inputs and stage status.

---

## Stage B — Input Normalization
**User does:** no deep manual work (may confirm/adjust obvious parsing issues if prompted).

**System does automatically:**
- normalizes raw inputs into structured fields,
- logs normalization decisions.

**Artifacts created:**
- Normalized input packet,
- Normalization log.

**User sees:** structured brief ready for concept synthesis.

---

## Stage C — Concept Generation
**User does:** triggers concept generation.

**System does automatically:**
- generates multiple concept candidates,
- includes core fields (logline, promise, risks, style recommendation).

**Artifacts created:**
- Concept packet set (rankable candidates).

**User sees:** multiple candidate concepts, not a single forced choice.

---

## Stage D — Concept Evaluation + Greenlight
**User does:** reviews scored candidates and selects one greenlight concept.

**System does automatically:**
- scores concepts,
- marks pass/reject rationale,
- records selected concept.

**Artifacts created:**
- Concept evaluation report,
- Greenlight decision record.

**User sees:** explicit “why this concept” evidence.

---

## Stage E — Spec Build
**User does:** optionally adjusts key high-level constraints before final validation.

**System does automatically:**
- builds full draft Novel Spec from the greenlit concept + constraints,
- includes story, cast, style, pacing, continuity initialization.

**Artifacts created:**
- Draft Novel Spec.

**User sees:** complete control-surface document, not just a short outline.

---

## Stage F — Spec Validation + Lock
**User does:** reviews validation results and confirms lock.

**System does automatically:**
- runs completeness/consistency checks,
- blocks drafting if lock prerequisites fail,
- issues lock record.

**Artifacts created:**
- Spec validation report,
- Locked spec snapshot,
- Lock certificate/record.

**User sees:** locked status and explicit “drafting unlocked” state.

---

## Stage G — Planning
**User does:** trigger plan generation from locked spec.

**System does automatically:**
- produces chapter/scene planning artifacts aligned to locked spec.

**Artifacts created:**
- Beat sheet,
- Chapter plan,
- Scene cards (minimum viable depth acceptable).

**User sees:** executable plan before prose generation.

---

## Stage H — Drafting
**User does:** starts draft pass.

**System does automatically:**
- generates draft content using locked spec + plan,
- produces chapter packets with traceability.

**Artifacts created:**
- Chapter draft packets,
- Draft trace logs.

**User sees:** manuscript draft progress tied to chapter artifacts.

---

## Stage I — Continuity Update
**User does:** reviews flagged conflicts if any.

**System does automatically:**
- updates continuity ledger from generated chapters,
- flags contradictions/unresolved threads.

**Artifacts created:**
- Updated continuity ledger,
- Conflict/issue flags.

**User sees:** continuity state after drafting.

---

## Stage J — QA Evaluation
**User does:** reviews QA results and confirms revision action.

**System does automatically:**
- runs objective checks against locked spec + continuity,
- outputs pass/fail with severity.

**Artifacts created:**
- QA report (with severity + remediation guidance).

**User sees:** clear quality status, not “looks good” ambiguity.

---

## Stage K — Revision Pass
**User does:** triggers revision pass and accepts resulting revised draft.

**System does automatically:**
- applies structured fixes for QA/continuity issues,
- tracks revision deltas.

**Artifacts created:**
- Revised manuscript version,
- Revision packet/change log.

**User sees:** what changed and why.

---

## Stage L — Export
**User does:** runs export.

**System does automatically:**
- packages manuscript + required audit artifacts.

**Artifacts created:**
- Export package,
- Manifest of included artifacts.

**User sees:** final deliverable bundle and where to find it.

---

## 5) MVP Success (Run-Level)

A run counts as MVP-successful only if all of the following are true:
1. One concept is generated, evaluated, and greenlit with rationale.
2. A full spec is produced, validated, and locked before drafting.
3. Drafting happens only after lock.
4. Continuity and QA artifacts exist for the draft.
5. At least one revision output exists based on QA findings.
6. Final export contains manuscript + spec snapshot + QA/revision evidence.
7. A reviewer can reconstruct what happened from artifacts alone.

---

## 6) MVP Failure Conditions

MVP run is a failure if any critical condition occurs:
- drafting begins without locked spec,
- concept stage has no scored evaluation,
- no QA output exists,
- no continuity update exists,
- export lacks trace artifacts,
- user cannot tell current stage/state and decisions taken.

---

## 7) Explicitly Deferred (Not Required for MVP)

The MVP does **not** require:
- fully automated external trend harvesting,
- rich style wizard UX,
- fully autonomous multi-pass revision,
- advanced visual runtime graphs,
- zero-manual-click operation,
- polished consumer-grade UX everywhere.

MVP requires **core pipeline truth**, not perfect automation/polish.

---

## 8) Relationship to Vision and Perfect

- **Vision:** broader end-state system architecture.
- **MVP (this file):** one proven, auditable, end-to-end path.
- **Perfect:** richer automation, stronger UX, deeper intelligence.

Do not evaluate MVP against Perfect standards.
