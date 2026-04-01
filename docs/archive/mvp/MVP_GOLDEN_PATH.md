# MVP Golden Path — Canonical Product Path (Official)

> This document defines the **official guided MVP compatibility path** for NovelWriter.
> If a behavior conflicts with this file, this file wins for MVP evaluation and demo purposes.

> **Architecture note:** This guided path is the current MVP compatibility path within the broader
> Workflow / Writing Studio / Quick Draft architecture defined in `PRODUCT_FOUNDATION.md` and
> `SYSTEM_WORKFLOW.md`. Where the canon describes capabilities not yet implemented, this document
> uses current-reality wording for the guided MVP evaluation path inside the broader product model.

---

## 1) MVP Definition (Exact)

The NovelWriter MVP is the **guided Workflow compatibility path** where a user provides a minimal brief, the system produces and evaluates concepts, builds and governs a Novel Blueprint, drafts from that governed Blueprint, runs continuity + Editorial Review + revision, and exports a traceable package.

**Canonical stage order (MVP):**

**input → normalize → concept → concept evaluation → Blueprint → readiness check/lock → planning → drafting → continuity → Editorial Review → revision → export**

This is the official guided path used for MVP evaluation and demo purposes today.

---

## 2) Canonical MVP User

The primary MVP user is a **working author/editor/product owner** who wants a reproducible, constrained novel-production workflow (not one-shot AI writing).

They need:
- predictable stage outputs,
- explicit control points,
- clear pass/fail gates,
- traceable documents for review.

---

## 3) User Start State (What They Must Have)

User starts with:
1. A seed idea or premise statement (required).
2. Basic target constraints (genre + audience + tone intent) (required).
3. Optional supporting notes (research/outline/feedback packet) (optional).

No user prose draft is required to begin MVP.

---

## 4) MVP Golden Path (Stage-by-Stage)

## Stage A — Begin Project + Input Capture
**User does:** Starts a new Project and submits required brief fields.

**System does automatically:**
- creates Project ID,
- stores input packet(s),
- records provenance metadata.

**Documents created:**
- Project record,
- Input packet bundle.

**User sees:** Project initialized with captured inputs and stage status.

---

## Stage B — Input Normalization
**User does:** no deep manual work (may confirm/adjust obvious parsing issues if prompted).

**System does automatically:**
- normalizes raw inputs into structured fields,
- logs normalization decisions.

**Documents created:**
- Normalized input packet,
- Normalization log.

**User sees:** structured brief ready for concept synthesis.

---

## Stage C — Concept Generation
**User does:** triggers concept generation.

**System does automatically:**
- generates multiple concept candidates,
- includes core fields (logline, promise, risks, style recommendation).

**Documents created:**
- Concept packet set (rankable candidates).

**User sees:** multiple candidate concepts, not a single forced choice.

---

## Stage D — Concept Evaluation + Greenlight
**User does:** reviews scored candidates and selects one greenlight concept.

**System does automatically:**
- scores concepts,
- marks pass/reject rationale,
- records selected concept.

**Documents created:**
- Concept evaluation report,
- Greenlight decision record.

**User sees:** explicit “why this concept” evidence.

---

## Stage E — Blueprint Build
**User does:** optionally adjusts key high-level constraints before final readiness check.

**System does automatically:**
- builds full draft Novel Blueprint from the greenlit concept + constraints,
- includes story, cast, style, pacing, continuity initialization.

**Documents created:**
- Draft Novel Blueprint.

**User sees:** complete control-surface document, not just a short outline.

---

## Stage F — Blueprint Readiness Check + Governing Lock
**User does:** reviews readiness check results and confirms lock.

**System does automatically:**
- runs completeness/consistency checks,
- blocks drafting if lock prerequisites fail,
- issues lock record.

**Documents created:**
- Blueprint readiness report,
- Locked Blueprint snapshot,
- Lock certificate/record.

**User sees:** locked status and explicit “drafting unlocked” state.

---

## Stage G — Planning
**User does:** trigger plan generation from locked Blueprint.

**System does automatically:**
- produces chapter/scene planning documents aligned to locked Blueprint.

**Documents created:**
- Beat sheet,
- Chapter plan,
- Scene cards (minimum viable depth acceptable).

**User sees:** executable plan before prose generation.

---

## Stage H — Drafting
**User does:** starts draft pass.

**System does automatically:**
- generates draft content using locked Blueprint + plan,
- produces chapter packets with traceability.

**Documents created:**
- Chapter draft packets,
- Draft trace logs.

**User sees:** manuscript draft progress tied to chapter documents.

---

## Stage I — Continuity Update
**User does:** reviews flagged conflicts if any.

**System does automatically:**
- updates continuity ledger from generated chapters,
- flags contradictions/unresolved threads.

**Documents created:**
- Updated continuity ledger,
- Conflict/issue flags.

**User sees:** continuity state after drafting.

---

## Stage J — Editorial Review
**User does:** reviews Editorial Review results and confirms revision action.

**System does automatically:**
- runs objective checks against locked Blueprint + continuity,
- outputs pass/fail with severity.

**Documents created:**
- Editorial Review report (with severity + remediation guidance).

**User sees:** clear quality status, not “looks good” ambiguity.

---

## Stage K — Revision
**User does:** triggers revision and accepts resulting revised draft.

**System does automatically:**
- applies structured fixes for Editorial Review/continuity issues,
- tracks revision deltas.

**Documents created:**
- Revised manuscript version,
- Revision packet/change log.

**User sees:** what changed and why.

---

## Stage L — Export
**User does:** runs export.

**System does automatically:**
- packages manuscript + required audit documents.

**Documents created:**
- Export package,
- Manifest of included documents.

**User sees:** final deliverable bundle and where to find it.

---

## 5) MVP Success (Project-Level)

A Project counts as MVP-successful only if all of the following are true:
1. One concept is generated, evaluated, and greenlit with rationale.
2. A full Novel Blueprint is produced, checked for readiness, and locked before drafting.
3. Drafting happens only after lock.
4. Continuity and Editorial Review documents exist for the draft.
5. At least one revision output exists based on Editorial Review findings.
6. Final export contains manuscript + locked Blueprint snapshot + Editorial Review/revision evidence.
7. A reviewer can reconstruct what happened from documents alone.

---

## 6) MVP Failure Conditions

MVP Workflow is a failure if any critical condition occurs:
- drafting begins without locked Blueprint,
- concept stage has no scored evaluation,
- no Editorial Review output exists,
- no continuity update exists,
- export lacks trace documents,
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

MVP requires **core Workflow truth**, not perfect automation/polish.

---

## 8) Relationship to Vision and Perfect

- **Vision:** broader end-state system architecture.
- **MVP (this file):** one proven, auditable, end-to-end Workflow path.
- **Perfect:** richer automation, stronger UX, deeper intelligence.

Do not evaluate MVP against Perfect standards.
