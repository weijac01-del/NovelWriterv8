# Manuscript Provenance and AI Operation Model

**Project:** NovelWriter
**Status:** Active canonical reference
**Date:** 2026-04-19
**Depends on:** `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `02_GOVERNANCE_STATE_MODEL.md`, `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`

## 1. Purpose

This document defines the canonical manuscript provenance model and the canonical taxonomy of AI operations that may produce or transform manuscript text in NovelWriter.

It specifies:

- what authorship types exist
- what a provenance block records
- at what granularity provenance is recorded
- what an operation receipt is
- how operation receipts relate to provenance blocks
- the seven AI operation families and the specific rules for each
- how freeform AI generation (without pack-backed substrate) is handled and labeled
- how provenance survives manual editing
- how provenance enables Flow Through, compare, and revert

It exists because ADR 0003 Section 7 establishes provenance as foundational infrastructure. Without a precise provenance model, no AI feature in NovelWriter can safely commit to the manuscript.

### Convention on candidate labels

Per ADR 0003 Section 1, terms such as "Chapter Composition", "Chapter Refresh", "Align-and-Rewrite", "Insert-and-Adapt", "Audit-and-Diagnose", and "Generate-Next-Options" are canonical architectural names for the seven operation families. These names are stable for schema, contracts, and internal reference. Writer-facing copy in the product surfaces is not bound to these exact strings and may substitute equivalent labels without canon amendment, provided the underlying behavior, pack-backed requirements, and provenance requirements remain intact.

## 2. Governing Principles

1. **No AI commit without provenance.** Any AI operation that writes to or modifies manuscript text must produce a provenance record.
2. **Provenance is per-span, not per-chapter only.** Chapter-level provenance is insufficient for most downstream needs. The provenance model supports span-level authorship records.
3. **Timestamps are necessary but not sufficient.** A timestamp alone does not tell the system what produced a span, what it was based on, or what model or prompt made it.
4. **Provenance is immutable.** Once recorded, a provenance record is not modified. Subsequent operations produce new records.
5. **Provenance survives editing.** Manual editing of AI-generated text converts the edited spans to human-authored provenance. The original AI provenance is retained in version history via the chapter draft version containing it.
6. **Operation receipts are canonical audit records.** Every AI operation produces an operation receipt capturing what happened, why, and with what inputs. Provenance blocks reference the operation receipts that produced them.
7. **Operation family taxonomy is closed.** The seven families in ADR 0003 are the full set. New families require canon amendment.

## 3. Authorship Types

Every span of manuscript text belongs to exactly one authorship type at any given time.

### 3.1 Canonical authorship types

1. **human_authored.** The span was typed, pasted (from non-AI source), or manually composed by the writer.
2. **ai_generated.** The span was produced by AI composition from an upstream planning stack (operation family 2 or 3).
3. **ai_inserted.** The span was produced by AI retrieval-and-adaptation from governed packs at a cursor position or insertion zone (operation family 5).
4. **ai_rewritten.** The span is the transformed output of AI align-and-rewrite on a previously existing span (operation family 4). This carries the identity of the prior span in its provenance.
5. **ai_repair_suggestion.** The span was produced by AI as a repair proposal during revision (a subtype of operation family 6 when it leads to a repair action).
6. **ai_option.** The span was produced by AI as one option among several in Generate-Next-Options (operation family 7). This type is used when the span has been selected into the manuscript; unselected options do not enter the manuscript.

These six types are exhaustive for the current canon.

### 3.2 Authorship type transitions

Authorship type may change via the following explicit transitions:

- `ai_generated` to `human_authored`: the writer edits an AI-generated span.
- `ai_inserted` to `human_authored`: the writer edits an AI-inserted span.
- `ai_rewritten` to `human_authored`: the writer edits an AI-rewritten span.
- `ai_repair_suggestion` to `human_authored`: the writer edits or accepts-as-edited an AI repair suggestion.
- `ai_option` to `human_authored`: the writer edits an AI option after selection.

There is no transition from `human_authored` to an AI authorship type. If AI operates on a human-authored span (for example, an align-and-rewrite run), the result is `ai_rewritten`, and the prior span remains `human_authored` in its version history.

### 3.3 Transition granularity

When the writer edits part of an AI-generated span, the edited portion becomes `human_authored` and a new provenance block is created for that portion. The unedited portion retains its original authorship type.

This requires span tracking at fine granularity. The first-pass implementation may use block-level granularity (paragraph or similar) with span-level refinement as a later enhancement. The data model supports fine granularity; the tracking precision is an implementation decision within the canon's constraints.

## 4. Provenance Blocks

### 4.1 Definition

A **provenance block** is an immutable record that associates a range of manuscript text with its authorship type and its origin metadata.

### 4.2 Required fields

Every provenance block records:

- a stable block identifier
- the chapter draft version identifier it belongs to
- the span range (start and end positions, or a block reference that maps to the chapter text)
- the authorship type (one of the six in Section 3.1)
- the operation receipt identifier (for any AI authorship type)
- the composition run identifier (for `ai_generated` and the ai_refresh case)
- the composition snapshot identifier (for `ai_generated` and ai_refresh)
- the pack reference set (for AI operations with pack-backed substrate)
- the source span identifier (for `ai_rewritten`, referencing the prior span that was rewritten)
- creation timestamp
- the writer identity at creation time

### 4.3 Optional fields

A provenance block may also record:

- a prompt version identifier
- a model identifier and configuration fingerprint
- a Blueprint section reference set used for context
- a Planning Studio document reference set used for context
- an operation-specific payload (for example, the selected option identifier in Generate-Next-Options)

### 4.4 Immutability

Provenance blocks are immutable. Any change to the underlying text (manual edit, AI rewrite, etc.) produces a new provenance block covering the affected range and, as necessary, splits or replaces existing blocks covering the same range.

Version history at the chapter draft version level preserves the full provenance block history indirectly: each chapter draft version has its own set of provenance blocks, and prior versions retain their prior blocks.

### 4.5 Granularity levels

The provenance model supports three granularity levels:

- **chapter:** one provenance record for the entire chapter draft version. Used when a full-chapter AI composition run produces a new draft.
- **block:** provenance per paragraph or structural block. Used for insertions, rewrites, and post-composition manual edits at paragraph granularity.
- **span:** provenance per fine-grained text span. Used for span-level operations such as AI align-and-rewrite on a selected sentence.

A chapter draft version may contain a mix of granularity levels. For example, an AI-composed chapter that has been partially manually edited will have one chapter-level block covering the original composition and multiple block-level or span-level blocks covering subsequent manual edits.

## 5. Operation Receipts

### 5.1 Definition

An **operation receipt** is an immutable record of one AI operation that produced or modified manuscript text.

Every provenance block with an AI authorship type references exactly one operation receipt.

### 5.2 Required fields

An operation receipt records:

- a stable receipt identifier
- the operation family (one of the seven in Section 6)
- the operation type (a sub-specifier within a family, for example "align-with-diction-pack" within align-and-rewrite)
- the initiating writer identity
- the initiation timestamp
- the completion timestamp
- the target chapter identifier and target chapter draft version identifier
- the span range affected (where applicable)
- the input context identifiers (Blueprint sections, Planning documents, packs, source text, user-provided parameters)
- the model provider
- the model name
- the model configuration fingerprint
- the prompt version identifier
- the full prompt text or a prompt text hash (for traceability, subject to storage policy)
- the raw model output or a reference to it (subject to storage policy)
- the validated structured output (where structured output applies)
- the status (succeeded, failed, cancelled, rejected-by-writer)
- any error details

### 5.3 Relationship to composition runs

For operation families 2 (Chapter Composition) and 3 (Chapter Refresh), every composition run produces one operation receipt per target chapter. The receipt's run reference points to the composition run, and the run record aggregates receipts.

For the other operation families (4 through 7), each invocation produces one operation receipt and is not part of a multi-chapter composition run.

### 5.4 Storage policy

Operation receipts must be retained at minimum for the duration that any chapter draft version referencing them exists. Full prompt text and full raw model output may be subject to a retention policy that balances traceability against storage cost. A receipt must at minimum retain a prompt version identifier and a raw-output hash or reference, even if the full text is pruned.

This policy is subject to ADR 0002 (Schema Authority and Document Boundaries) schema requirements and is elaborated in implementation-level documentation.

## 6. AI Operation Families

The seven AI operation families established by ADR 0003 Section 5 are specified here in full.

### 6.1 Family 1: Planning Acceleration

**Purpose.** AI assists the writer in constructing Planning Studio documents (Chapter Packets, Scene Cards, Sequence Notes, Planning Notes) from source material, Blueprint context, or structured input.

**Does not produce manuscript text.** Provenance for this family applies to the resulting planning documents, not to chapter drafts. Planning document provenance is out of scope for this doc and specified in the Planning Studio Refinement Spec (post-rewrite).

**Typical entry surfaces.** Planning Studio, specifically the creation or editing surfaces for each planning document type.

**Pack-backed requirement.** Pack-backed by default (Blueprint sections, planning templates, craft ontology, genre bundles, style presets, as appropriate).

**Writer gate.** The writer reviews and approves the resulting planning document before it is committed to the planning stack.

### 6.2 Family 2: Chapter Composition

**Purpose.** AI composes a new chapter draft from Blueprint, the planning stack, and pack-backed substrate.

**Produces manuscript text.** Yes. Produces a new chapter draft version with source `ai_composition`. Provenance is typically chapter-level for the initial composition, with block-level or span-level provenance for any AI insertions within the chapter.

**Entry surface.** Planning Studio only. Initiated via Compose Chapter action.

**Pack-backed requirement.** Mandatory. Chapter composition without pack-backed substrate is not permitted.

**Writer gate.** The writer reviews the resulting chapter draft. In the first-pass implementation, review is explicit: the writer opens the new chapter draft in Writing Studio, reviews it, and may accept, edit, or discard.

**Required provenance fields.** Chapter-level provenance block with full operation receipt reference. Composition run identifier, composition snapshot identifier, model identifier, prompt version identifier, pack reference set.

**Validation requirements.** Output must satisfy the chapter draft structured contract (metadata shape, prose format, Blueprint and Planning alignment fields). Failed validation produces a failed operation receipt and no chapter draft version.

### 6.3 Family 3: Chapter Refresh (Flow-Through Regeneration)

**Purpose.** AI regenerates an existing chapter draft whose snapshot is no longer consistent with current downstream-driving upstream versions.

**Produces manuscript text.** Yes. Produces a new chapter draft version with source `ai_refresh`. Provenance is typically chapter-level for the refreshed composition.

**Entry surface.** Planning Studio only. Initiated via Flow Through action.

**Pack-backed requirement.** Mandatory, same as Chapter Composition.

**Writer gate.** The writer reviews the refreshed chapter draft against the prior version. Compare and accept/revert, per the Downstream Composition and Flow-Through Model Section 9.

**Required provenance fields.** Same as Chapter Composition, plus an explicit reference to the prior chapter draft version that this refresh was produced to replace.

**Validation requirements.** Same as Chapter Composition.

### 6.4 Family 4: Align-and-Rewrite

**Purpose.** AI transforms a selected passage in an existing chapter draft toward a chosen target. Targets include diction pack, voice profile, tonal direction, or genre posture.

**Produces manuscript text.** Yes. Produces a new chapter draft version where the selected span is replaced; the prior span is retained in version history. Authorship type for the new span is `ai_rewritten`.

**Entry surface.** Writing Studio, operating on a selected span. The writer selects text and invokes a rewrite operation (for example, "Align with Diction Pack").

**Pack-backed requirement.** Mandatory. The rewrite target must reference a governed pack or profile. Freeform rewrite is not a supported operation under this family.

**Writer gate.** The writer reviews the proposed rewrite as a diff or inline comparison and explicitly accepts or rejects. A rejected rewrite does not modify the chapter draft.

**Required provenance fields.** Span-level provenance block with source span identifier (referencing the prior span), pack reference set, model identifier, prompt version identifier.

**Validation requirements.** Preserve names, continuity facts, POV, tense, and scene meaning. The operation must not introduce new continuity facts or character identities not present in the prior span or in referenced governed context.

### 6.5 Family 5: Insert-and-Adapt

**Purpose.** AI retrieves pack material (environmental description, character voice snippets, scene pressure language) and adapts it to local chapter context at a cursor position or selected insertion zone.

**Produces manuscript text.** Yes. Produces a new chapter draft version where inserted text appears at the target position. Authorship type for the inserted span is `ai_inserted`.

**Entry surface.** Writing Studio, operating at a cursor or on a selected insertion zone. The writer invokes an insertion operation (for example, "Insert Environment Detail").

**Pack-backed requirement.** Mandatory. The insertion substrate must reference a governed pack.

**Writer gate.** The writer reviews the proposed insertion as a preview and explicitly accepts or rejects.

**Required provenance fields.** Span-level provenance block at the insertion position. Pack reference set (specifying which pack entries contributed). Operation receipt with prompt version and model identifier.

**Validation requirements.** The inserted text must be local-context-adapted (names, POV, tense, scene tone) and must not contradict governed upstream constraints (Blueprint rules, planning facts).

### 6.6 Family 6: Audit-and-Diagnose

**Purpose.** AI reads a chapter, scene, span, or manuscript region against editorial rubrics and produces a diagnostic artifact identifying weaknesses, drift, or contradictions.

**Produces manuscript text.** No, not directly. Produces a diagnostic artifact (editorial assessment, scene QC report, Blueprint alignment report, beat sheet alignment report, continuity check report).

**Entry surface.** Writing Studio for per-chapter diagnostics; Planning Studio for cross-chapter or project-wide audits.

**Pack-backed requirement.** Mandatory. Diagnostics reference governed rubrics (scene QC rules, fiction bundle diagnostics, editorial rule pack, genre bundle constraints, Blueprint alignment rules).

**Writer gate.** Diagnostics are advisory. They do not modify the manuscript. The writer reviews and may act on diagnostics manually or via Family 4 (Align-and-Rewrite) or via a related repair operation.

**Required provenance fields.** For the diagnostic artifact: operation receipt with model identifier, prompt version identifier, pack reference set, target region reference, rubric reference set.

**Output shape.** Diagnostics are structured artifacts (list of findings, each with a type, severity, location reference, rubric reference, and optional repair suggestion). They are first-class documents under the Editorial/revision/release family in the Canonical Document Taxonomy.

### 6.7 Family 7: Generate-Next-Options

**Purpose.** AI produces constrained next-step options (next scene, sequel decision, chapter bridge, stall-recovery move) grounded in current chapter state, Blueprint, planning, and mode posture.

**Produces manuscript text.** Only if a generated option is selected and committed by the writer. Unselected options do not enter the manuscript.

**Entry surface.** Writing Studio (in-chapter assistance) or Planning Studio (for planning-level options).

**Pack-backed requirement.** Mandatory.

**Writer gate.** The writer reviews options and selects zero or one for commit. Selection produces a span with authorship type `ai_option`.

**Required provenance fields.** Operation receipt with the full set of options generated, the selected option identifier, pack reference set, Blueprint and Planning context references, mode context.

**Validation requirements.** Options must be consistent with current chapter state, current Blueprint, and current planning. Options that contradict governed constraints must be filtered or flagged before the writer sees them.

## 7. Freeform Generation (Rescue Case)

In rare circumstances, an AI operation may produce text without governed pack-backed substrate. This is the freeform rescue case.

### 7.1 When freeform is permitted

Freeform generation is permitted only when:

- the operation has no suitable pack (for example, an experimental insertion for a genre not yet covered by governed content), AND
- the writer explicitly invokes a freeform mode (not the default), AND
- the operation is limited to Family 5 (Insert-and-Adapt) or Family 7 (Generate-Next-Options).

Freeform is not permitted for Family 2 (Chapter Composition) or Family 3 (Chapter Refresh).

### 7.2 Provenance labeling

Freeform generation produces provenance blocks with an explicit `freeform: true` field in the operation receipt. This field is visible to the writer and to any audit surface.

### 7.3 Substrate coverage implication

Recurring use of freeform generation for a given context is a signal that a pack is missing. Such cases feed the content coverage ledger (see `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`) as gap indicators.

## 8. Surfacing Provenance to the Writer

Provenance is writer-visible through multiple surface affordances. Full specification is in the post-rewrite UI Behavior and Information Architecture doc; this section establishes the canon requirements.

### 8.1 Default posture: unobtrusive

In normal chapter editing, provenance is not intrusively displayed. The writer sees ordinary prose. Provenance is accessible through:

- a per-chapter provenance summary (for example, "This chapter is 80% AI-generated, 20% human-edited")
- a selectable provenance view that color-codes or annotates spans by authorship type
- an operation-receipt detail panel accessible from any span

### 8.2 Critical posture: on stale and Flow Through

When a chapter is stale, impacted, or conflicting, or when the writer has initiated Flow Through, provenance is foregrounded:

- affected spans are annotated with their upstream references
- Flow Through comparison view shows provenance differences between versions
- refresh results clearly label which spans are newly `ai_refresh` and which were preserved from the prior version

### 8.3 Audit posture: full detail

In Editorial Review, audit, and export readiness surfaces, full provenance detail is available for inspection.

## 9. Interactions with Manual Editing

### 9.1 Typing into AI-generated text

When the writer edits a span whose authorship type is AI-produced:

1. The edited range has its authorship type converted to `human_authored`.
2. A new provenance block is created for the edited range.
3. If the edited range is a subset of an existing provenance block, that block is split: the unedited portions retain their authorship type; the edited portion becomes a new `human_authored` block.
4. The original operation receipt reference is retained in the provenance history of the chapter draft version for traceability.

### 9.2 Typing into human-authored text

Ordinary editing. A new provenance block may be created or an existing block may be extended. Authorship type remains `human_authored`.

### 9.3 Deleting AI-generated text

The text is removed. The provenance block for the removed range is marked removed in the chapter draft version's provenance history but does not persist to subsequent versions except as a historical record.

### 9.4 Copy-paste from external source

Pasted text is `human_authored` by default. The writer is not asked to declare whether pasted text came from another source. NovelWriter does not attempt to detect external AI-generated text.

## 10. Interactions with Flow Through

### 10.1 Provenance use in Flow Through

The Flow Through action uses provenance to:

1. Identify which chapter drafts are AI-composed or AI-refreshed (and therefore candidates for Flow Through after upstream change).
2. Identify spans within a chapter draft that are `human_authored` versus AI-produced, so that the writer can be warned if Flow Through regeneration will produce a replacement that loses those manual edits.
3. Record in the new chapter draft version's provenance that it is an ai_refresh of a specific prior version.

### 10.2 Manual edit warning

When the writer initiates Flow Through on a chapter that contains significant `human_authored` spans within otherwise AI-generated text, the system warns that those manual edits will not be automatically preserved in the refresh. The writer may:

- proceed with Flow Through and manually re-apply edits to the refreshed version
- cancel Flow Through
- export a diff of the manual edits for reference before Flow Through

### 10.3 Preserving manual edits across Flow Through is deferred

Automatic migration of manual edits across Flow Through regenerations is a deferred capability (see Downstream Composition and Flow-Through Model Section 10.2).

## 11. Interactions with Compare and Revert

### 11.1 Compare

Compare between two chapter draft versions surfaces:

- text differences
- provenance differences (spans whose authorship type changed)
- operation receipts referenced by each version

### 11.2 Revert

Revert produces a new chapter draft version whose content is copied from the prior version. Provenance blocks are re-created referencing the original operation receipts. The new chapter draft version's source is set to match the reverted-from version's source for traceability.

## 12. Interactions with Export and Editorial Review

### 12.1 Export readiness

Export readiness may consult provenance and refuse to export a chapter containing unresolved conflicting staleness (per the Downstream Composition and Flow-Through Model Section 11) or containing AI-produced spans that have failed validation.

### 12.2 Editorial Review

Editorial Review artifacts may reference provenance to assess the mix of human-authored and AI-produced content, to flag spans produced by freeform generation, and to drive revision recommendations.

## 13. Schema and Authority

Per ADR 0002 (Schema Authority and Document Boundaries), provenance blocks and operation receipts are first-class schema entities. The executable schema layer is authoritative.

Derived layers (exported schemas, examples, registry files, descriptive docs) must align with the executable schema.

Provenance and operation receipt schema versions must be stable enough to support multi-version chapter drafts within the same project.

## 14. What This Model Does Not Do

This model does not:

1. Track every keystroke. Provenance is at the span or block granularity, not keystroke-level.
2. Infer authorship from content. Provenance is recorded at the time of the operation, not inferred retroactively.
3. Prevent the writer from asserting human authorship on pasted text. No external-origin detection is performed.
4. Enforce "too much AI" warnings. That is a policy question outside the scope of this model.
5. Guarantee that the prompt text is retained unchanged according to storage policy.
6. Replace version history. Provenance operates within and across chapter draft versions, not instead of them.

## 15. Explicitly Rejected

This model rejects:

1. AI manuscript operations without provenance.
2. Timestamp-only authorship tracking.
3. Silent conversion of `human_authored` to AI authorship on AI operation.
4. Provenance mutation.
5. Operation commit without operation receipt.
6. Chapter-level-only provenance as the universal granularity.
7. Automatic external-content authorship inference.
8. New AI operation families outside the canonical seven without canon amendment.
9. Freeform generation as a default pattern.
10. Operation receipts that omit model identifier or prompt version identifier.

## 16. Open Questions

1. What storage retention policy applies to full prompt text and raw model output?
2. What is the minimum granularity required in first-pass implementation (block only, or span)?
3. How are external AI tools (outside NovelWriter) that produce content pasted into Writing Studio handled? (Current posture: treated as `human_authored`; may be revisited.)
4. Should the writer be able to manually assert a different authorship type for a span (for example, labeling a pasted span as external-AI)?
5. How do operation receipts integrate with the existing governance state freshness transitions for Editorial Review artifacts?

## 17. Bottom Line

Every span of manuscript text has an authorship type. Every AI-produced span has a provenance block. Every provenance block references an operation receipt. Every operation receipt records what AI operation happened, with what inputs, by what writer, against what model, from what prompt version, with what packs, producing what output.

Provenance is not optional. It is how the manuscript is kept honest, how Flow Through works, how compare-and-revert works, and how the writer knows what they are actually looking at.
