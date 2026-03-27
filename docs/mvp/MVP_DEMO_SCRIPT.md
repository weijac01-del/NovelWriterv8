# MVP Demo Script (Official)

> Goal: demonstrate the canonical MVP Golden Path end-to-end without overclaiming.

## Demo Duration
- Target: 12–20 minutes.

## Demo Storyline (One Sentence)
"We start from a minimal novel brief, run the full structured pipeline, and finish with a revised export package with full trace artifacts."

---

## 1) Demo Input (Use This Example)

Use this baseline input:
- **Premise:** A small-town archivist discovers the town’s history is being rewritten in real time by a private memory-market startup.
- **Genre:** Speculative thriller
- **Audience:** Adult commercial fiction readers
- **Tone/style intent:** Tense, intelligent, emotionally grounded; moderate prose density
- **Optional packet:** short worldbuilding note (1 page)

---

## 2) Presenter Steps + Expected System Response

## Step A — Start Run
**Presenter action:** create new run and enter required fields.

**Expected system shows:** run created, inputs captured, Stage A complete.

**Narration line:** "NovelWriter starts by structuring inputs instead of jumping directly to prose."

## Step B — Show Normalized Inputs
**Presenter action:** open normalized packet/log.

**Expected system shows:** normalized premise/genre/audience/style fields.

**Narration line:** "Inputs are normalized for deterministic downstream use."

## Step C — Generate Concepts
**Presenter action:** trigger concept generation.

**Expected system shows:** multiple candidate concept packets.

**Narration line:** "We produce alternatives before committing to one concept."

## Step D — Evaluate + Greenlight Concept
**Presenter action:** open scoring/evaluation and select one concept.

**Expected system shows:** scored concepts, selected candidate, rationale.

**Narration line:** "Greenlight is evidence-based, not gut-only."

## Step E — Build Spec
**Presenter action:** generate/open draft spec.

**Expected system shows:** full Novel Spec sections (story, cast, style, continuity, plan constraints).

**Narration line:** "This spec is the control surface for generation."

## Step F — Validate + Lock Spec
**Presenter action:** run validation then lock.

**Expected system shows:** validation result and explicit locked status.

**Narration line:** "Drafting is blocked until lock succeeds."

## Step G — Generate Plan
**Presenter action:** run planning.

**Expected system shows:** beat/chapter/scene plan artifacts.

**Narration line:** "Planning operationalizes the locked spec."

## Step H — Draft
**Presenter action:** run drafting for initial chapter set.

**Expected system shows:** chapter packets + trace logs.

**Narration line:** "Draft output is generated under locked constraints."

## Step I — Continuity + QA + Revision
**Presenter action:** show continuity updates, run QA, trigger revision.

**Expected system shows:** ledger updates, QA report, revised manuscript with change log.

**Narration line:** "Quality comes from continuity and repair passes, not first-pass luck."

## Step J — Export
**Presenter action:** run export and inspect manifest.

**Expected system shows:** final package with manuscript + audit artifacts.

**Narration line:** "The output is publish-oriented and auditable."

---

## 3) Artifacts to Highlight During Demo
1. Concept evaluation report (proof of decision discipline).
2. Locked spec record (proof of gating discipline).
3. QA report + revision log pair (proof of quality loop).
4. Export manifest (proof of traceable deliverable completeness).

---

## 4) What Not To Claim Yet
- Do **not** claim full automation of trend ingestion from live external sources.
- Do **not** claim fully autonomous multi-pass revision.
- Do **not** claim perfect UI polish or complete observability UX.
- Do **not** claim Perfect-state capability parity.

---

## 5) Demo Pass/Fail Rule

Demo passes only if audience can clearly answer:
1. What inputs were required.
2. Why the chosen concept was selected.
3. That drafting started only after spec lock.
4. What QA/revision changed.
5. What final export includes.
