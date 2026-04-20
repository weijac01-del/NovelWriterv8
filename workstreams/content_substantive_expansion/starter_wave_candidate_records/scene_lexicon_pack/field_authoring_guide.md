# Scene Lexicon Field Authoring Guide (Foundation)

This guide defines field purpose and anti-fake authoring expectations for the final rewrite PR.

## Core authoring law

- Every field must carry **pair-specific operational burden** (`scene_family` × `subtype`).
- If a sentence could be pasted into 20+ other records with minor noun edits, it is probably invalid.
- Distinctness must be causal, not cosmetic.

---

## Field-by-field guidance

### `record_id`
- **For:** stable identity and diffability.
- **Must do:** encode family/subtype/version reliably.
- **Fake pattern:** arbitrary IDs that sever traceability.
- **Do not:** renumber records to hide rewrite lineage.
- **Distinctness signal:** one ID maps to one durable pair identity.

### `scene_family`
- **For:** environment class.
- **Must do:** anchor setting-level constraints.
- **Fake pattern:** family label that does no operational work.
- **Do not:** treat as taxonomy metadata only.
- **Distinctness signal:** family choice changes action/interaction mechanics.

### `subtype`
- **For:** interaction/scene problem type.
- **Must do:** define the local narrative pressure mode.
- **Fake pattern:** subtype only appears in labels, not logic.
- **Do not:** write subtype as decorative tag.
- **Distinctness signal:** subtype dictates continuity debt and repair burden.

### `environment_type`
- **For:** concrete setting profile.
- **Must do:** specify practical constraints (access, noise, visibility, protocol, hazard, etc.).
- **Fake pattern:** mood adjectives without operational consequences.
- **Do not:** list cinematic visuals as if they are mechanics.
- **Distinctness signal:** removing environment details breaks plausibility of scene moves.

### `narrative_function`
- **For:** what this pair contributes narratively.
- **Must do:** state use condition and why pair is irreducible.
- **Fake pattern:** generic “use for tension” prose.
- **Do not:** write universal advice.
- **Distinctness signal:** includes pair-specific fail condition.

### `emotional_pressure_profile.*`
- **For:** pressure baseline, escalation, and release logic.
- **Must do:** tie emotional dynamics to setting mechanics.
- **Fake pattern:** free-floating feeling ladders detached from action constraints.
- **Do not:** repeat one escalation template across records.
- **Distinctness signal:** trigger chain references concrete setting events.

### `sensory_channels`
- **For:** sensory signals that influence choices.
- **Must do:** include channels that alter interpretation/timing.
- **Fake pattern:** postcard description inventory.
- **Do not:** list details that never affect action.
- **Distinctness signal:** each channel could plausibly change a decision.

### `action_affordances`
- **For:** what actions become possible/costly/blocked.
- **Must do:** show tactical adaptation under pair constraints.
- **Fake pattern:** broad “be specific” coaching lines.
- **Do not:** recycle triad programs with noun swaps.
- **Distinctness signal:** at least one affordance impossible in a different family.

### `interaction_affordances`
- **For:** social leverage and trust behavior in-setting.
- **Must do:** explain how setting redistributes who can pressure whom.
- **Fake pattern:** generic conflict phrasing with no setting lever.
- **Do not:** treat dialogue dynamics as personality-only.
- **Distinctness signal:** interaction shifts trace back to environment/protocol.

### `continuity_risks`
- **For:** what downstream chapters must inherit.
- **Must do:** specify durable state changes and obligations.
- **Fake pattern:** “remember consequences” macro sentences.
- **Do not:** store mood-only continuity.
- **Distinctness signal:** includes concrete ledger items (knowledge, access, debt, witness exposure).

### `cliche_or_taboo_signals` (special)
- **For:** anti-cliche guardrails that catch false integration.
- **Must do:** define concrete failure signatures for this pair.
- **Fake pattern:** repeated editorial scaffolds (“The first taboo is...”).
- **Do not:** issue generic writing commandments.
- **Distinctness signal:** each taboo references a pair-specific portability failure test.

### `linked_constructs`
- **For:** connect this record to phrase-pattern and repair lanes.
- **Must do:** provide meaningful rationale for each link.
- **Fake pattern:** placeholder links with no relationship explanation.
- **Do not:** add links only for contract compliance.
- **Distinctness signal:** rationale explains exactly what defect/interaction shape is shared.

### `repair_implication.downstream_use` (special)
- **For:** trigger condition for routing into repair workflow.
- **Must do:** define objective failure signature.
- **Fake pattern:** one global sentence starter for all records.
- **Do not:** rely on rhetorical phrasing that can be copy-pasted pack-wide.
- **Distinctness signal:** includes explicit pair-specific “if X absent/present then repair” condition.

### `repair_implication.failure_if_ignored`
- **For:** consequence of leaving defect unresolved.
- **Must do:** state concrete downstream damage.
- **Fake pattern:** abstract warning language.
- **Do not:** use moralized prose without mechanics.
- **Distinctness signal:** names continuity break class likely to emerge.

### `repair_implication.repair_guidance` (special)
- **For:** minimum rewrite operation to correct defect.
- **Must do:** specify where and how to rewrite.
- **Fake pattern:** generalized “rewrite for clarity” instructions.
- **Do not:** hide behind universal revision slogans.
- **Distinctness signal:** includes a falsifiable post-repair check.

### `downstream_uses[*].guidance` (special)
- **For:** machine/human consumers (`scene_engine_prompt_shaping`, `continuity_diagnostics`, `editorial_revision_targeting`).
- **Must do:** tell each consumer what to enforce for this pair.
- **Fake pattern:** repeated “Continuity notes for this record...” macros.
- **Do not:** duplicate the same sentence frame in all records.
- **Distinctness signal:** use-case guidance differs materially by pair and consumer.

### `dialogue_effect` (special)
- **For:** conversation behavior under pair pressure.
- **Must do:** describe how setting + subtype alter speech acts.
- **Fake pattern:** formula-family programs or generic “subtext exists” phrasing.
- **Do not:** use one two-sentence formula with noun swaps.
- **Distinctness signal:** identifies a speech behavior impossible if setting is swapped.

### `pacing_effect` (special)
- **For:** tempo logic shaped by pair constraints.
- **Must do:** map where tempo compresses/expands and why.
- **Fake pattern:** stock tempo slogans detached from risk windows.
- **Do not:** recycle generic “slow decision / fast action” boilerplate.
- **Distinctness signal:** pacing hinges on pair-specific trigger clocks.

### `support_strength`
- **For:** confidence signal for downstream use.
- **Must do:** honestly reflect evidence depth.
- **Fake pattern:** inflated `high` without robust record substance.
- **Do not:** treat as cosmetic badge.
- **Distinctness signal:** rating aligns with field completeness and specificity.

### `provenance`
- **For:** auditability and rights/method traceability.
- **Must do:** document method and source references truthfully.
- **Fake pattern:** stale notes claiming checks not actually run.
- **Do not:** claim promotion/runtime validation in staging artifacts.
- **Distinctness signal:** provenance note explains what changed in this pass and what remains unverified.


---

## Gold exemplar compliance checks (added after PR #6 review)

Gold exemplar records are invalid if any of the following are true:

1. `definition`, `narrative_function`, and `emotional_pressure_profile.baseline` repeat the same sentence or near-identical sentence program.
2. `linked_constructs` contains placeholders, stubs, or synthetic IDs.
3. `sensory_channels`, `action_affordances`, or `interaction_affordances` are generic enough to transplant across most pairs.
4. `repair_implication` and `downstream_uses[*].guidance` can be reused with only noun substitution.

Use this checklist before treating any exemplar as an anchor for the final 100-record rewrite.


## Pair-brief matrix authoring guard (foundation source-of-truth)

When authoring `pair_brief_matrix.json` entries:

- Do not express all rows through one reusable sentence chassis.
- Prefer structured fields (`swap_operation`, `expected_breakages`, `failure_condition`, `subtype_failure_signal`) over prose shells.
- `must_not_sound_like` must identify the concrete fake-portable drift for that exact pair, not a slot-swapped universal warning.
- If two rows differ only by family/subtype tokens while preserving the same sentence program, treat as regression.


### Matrix layer-separation rule

`pair_brief_matrix.json` must keep explicit separation:
- `family_only`: information allowed to repeat within a family.
- `subtype_only`: information allowed to repeat within a subtype.
- `interaction_only`: information that must be pair-specific.

If a field under `interaction_only` is reused across all families for a subtype, that is a regression and must be rewritten.

