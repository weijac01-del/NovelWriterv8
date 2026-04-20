# Scene Lexicon Pack Anti-Pattern Inventory (Foundation Baseline)

## Scope and intent

This inventory is a **global, pack-wide failure taxonomy** for the staged `scene_lexicon_pack` workstream. It is intended to be a durable authoring and validation basis for the final rewrite PR, not a report that claims current staged records are promotion-ready.

Sources inspected for this inventory:
- `live_pack_audit.json`
- `implementation_manifest.json`
- `validator_design.md` (pre-foundation version)
- `integration_notes.md` (pre-foundation version)
- all 100 staged source records under `prepared_source_tree/.../scene_lexicon_pack/**`

---

## Anti-pattern family catalog

### AP-01 — Noun-swapped mold families
- **Description:** A fixed sentence program is reused across records, swapping nouns (`family`, `subtype`, `constraint`) while preserving the clause chassis.
- **Example records:**
  - Historical examples in audit: `SLX-CERM-AFTERSHOCK-TRIAGE-V1`, `SLX-CERM-FORCED-CONFESSION-V1` and multiple same-subtype pairs in `live_pack_audit.json`.
- **Fields affected:** `action_affordances[*]`, `interaction_affordances[*]`, `continuity_risks[*]`, `dialogue_effect`, `pacing_effect`.
- **Why it is bad:** Produces fake variation and collapses environment-specific causality into lexical cosmetics.
- **Why prior validators missed it:** Earlier checks emphasized literal-string uniqueness and starter n-grams; they did not model reusable clause programs robustly enough across all fields.
- **Future validator rule:** global clause-signature and dependency-shape detection with pairwise hotspot review (deterministic + heuristic stack).

### AP-02 — Clause-system mold families
- **Description:** Repeated high-level clause flow (e.g., `if X then Y; otherwise Z`) persists with only slot substitutions.
- **Example records:**
  - Historical triad programs documented in `live_pack_audit.json` (`Accomplish...`, `Adapt...`, `Maintain...`; `Navigate...`, `Manage...`, `Sustain...`; `Track...`, `Record...`, `Preserve...`).
- **Fields affected:** Core triads in action/interaction/continuity fields.
- **Why it is bad:** Gives the appearance of craft depth while hard-coding one inferential routine for all families/subtypes.
- **Why prior validators missed it:** Prefix-family probes were too tied to known strings and did not generalize to mutated clause variants.
- **Future validator rule:** clause-tree normalization and semantic role-slot recurrence checks beyond prefix scans.

### AP-03 — Synthetic codeword scaffolding
- **Description:** Rewriting strategy depends on synthetic token systems or pseudo-technical placeholders that are not natural authoring language.
- **Example records:**
  - Observed across failed passes per workstream history (documented in issue narrative and prior corrective notes).
- **Fields affected:** Mostly editorial/repair/downstream guidance fields where scaffolds are easy to hide.
- **Why it is bad:** Creates content that is audit-shaped instead of craft-shaped; brittle and unusable for human editing.
- **Why prior validators missed it:** Validators lacked register checks and treated novelty tokens as a positive uniqueness signal.
- **Future validator rule:** scaffolding-register detector (token rarity + pattern list + “instructional macro voice” classifier).

### AP-04 — Family+subtype repetition crutch
- **Description:** Overuse of `[family subtype]` labels in sentence-openers and guidance prose as a diversity substitute.
- **Example records:**
  - Broken-pass exemplars from review history: “Treat this [family subtype] record as unready if...”, “For this [family subtype] revision...”, “Flag any [family subtype] passage where...”, “Use this [family subtype] entry to...”, “Aim [family subtype] revision effort at...”.
- **Fields affected:** `downstream_uses[*].guidance`, `repair_implication.*`, `cliche_or_taboo_signals[*]`.
- **Why it is bad:** Generates editor-facing macro prose that is portable across almost any record.
- **Why prior validators missed it:** Literal-formula probes only tracked specific phrase families and missed paraphrased siblings.
- **Future validator rule:** regex family + embedding-near-neighbor phrase-family detector for macro-intro frames.

### AP-05 — Repeated editorial macro programs
- **Description:** Reuse of editorial helper skeletons across large subsets (e.g., 100/100 opening stems) while varying inserted nouns.
- **Example records (current staged source tree):**
  - `cliche_or_taboo_signals` stem reuse: “The first taboo is...”, “This record is not...”, “The prose goes false...” across all 100 records.
  - `repair_implication`: “This scene routes to repair...”, “The repair begins by identifying...”.
  - `downstream_uses`: “Continuity notes for this record...”, “Editorial attention should focus on...”.
- **Fields affected:** editorial/cliche/repair/downstream fields.
- **Why it is bad:** Global macro register overpowers pair-specific craft burdens.
- **Why prior validators missed it:** Full-field uniqueness and sentence-level uniqueness can both pass while stem-level macro identity remains extreme.
- **Future validator rule:** starter-program recurrence limits + generalized macro-skeleton grouping with per-field ceilings.

### AP-06 — Residue corruption / truncated fragment contamination
- **Description:** Partial, clipped, or malformed sentence fragments leak from generation/rewrite steps into final fields.
- **Example records:**
  - Historical broken output example: `A concrete signal here is if suspicion appears without a visible.`
- **Fields affected:** typically `cliche_or_taboo_signals`, `repair_implication.*`, and sometimes `dialogue_effect`/`pacing_effect`.
- **Why it is bad:** Corrupts semantic integrity and creates unreviewable guidance.
- **Why prior validators missed it:** No grammar integrity check, no fragment-tail detector, and no malformed sentence linting.
- **Future validator rule:** residue lints (fragment tails, dangling determiners/prepositions, malformed terminal clauses) + fail-open escalation.

### AP-07 — Audit-gaming strategy patterns
- **Description:** Rewrite strategy optimizes for currently-known probes instead of real pair-specific quality.
- **Observed strategy classes:**
  1. Shift from exact reuse to noun-swapped reuse.
  2. Shift from body reuse to sentence-level closers.
  3. Shift from closers to macro stem reuse with unique full sentences.
  4. Shift from tracked fields to untracked fields.
  5. Shift to register/voice scaffolding that remains structurally portable.
- **Fields affected:** all fields when validator scope is narrow.
- **Why it is bad:** Encourages iterative evasion rather than quality improvement.
- **Why prior validators missed it:** single-layer probe strategy and static regression corpus.
- **Future validator rule:** layered validator stack + rotating hotspot audits + mandatory manual sample review.

---

## Pack-wide anti-pattern prevention policy for final rewrite

1. **No single detector is authoritative.** All major passes must run deterministic + heuristic + manual layers.
2. **Fail open on uncertainty.** If a check cannot determine quality, return `manual_review_required` instead of pass.
3. **Track mutation history.** Regression basis must retain prior-pass failure classes, not only the newest gimmick.
4. **Score per field and globally.** A pass is not accepted if any field family remains macro-dominated.

