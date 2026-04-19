# ADR_0003 — Story-to-Manuscript Composition Model

**Project:** NovelWriter
**Status:** Active canonical decision
**Date:** 2026-04-19
**Decision Type:** Product operating model / architecture decision
**Primary follow-on docs:** Downstream Composition and Flow-Through Model; Manuscript Provenance and AI Operation Model; Source Material Taxonomy and AI Usage Model

## 1. Purpose

This ADR defines the controlling product doctrine for NovelWriter across Blueprint, Planning Studio, and Writing Studio, and across both manual drafting and AI-assisted chapter composition.

It exists because the previous canon locked surface ownership, governance state, document taxonomy, and dependency semantics, but did not define what happens when the system itself composes chapter prose from the planning stack. That gap has produced drift in implementation and documentation, including proposals for separate chapter-generator surfaces, proposals for a "guided workflow" prose-generation mode, and proposals for AI import subsystems that operate outside the document governance framework.

This ADR closes that gap. It is a controlling source-of-truth document for architecture, schema, UI, implementation, and terminology work.

### Convention on candidate labels

Throughout this canon, terms that look like user-facing button copy (for example, "Compose Chapter", "Refresh Chapter", "Flow Through") appear as **candidate labels** for the locked behaviors they name. The architecture locks the behavior, the surface ownership, the operation family, and the provenance requirements. It does not lock the final writer-facing label, which remains a product-copy decision subject to later refinement. Where this canon uses a candidate label, contributors may substitute an equivalent label in user-facing surfaces without canon amendment, provided the underlying behavior and ownership rules are preserved.

## 2. Product Philosophy

The governing doctrine rests on three premises.

### Premise 1: The expressive building blocks of fiction already exist in abundance.

Descriptions, turns of phrase, tonal moves, dialogue patterns, scene pressures, relational signals, beat transitions, revision heuristics, and editorial rubrics have been written, refined, and published across every genre, tradition, and register. The raw material from which competent fiction prose is assembled is not scarce.

### Premise 2: The technical bottleneck is no longer access; it is ingestion, normalization, classification, and governance.

Modern retrieval, structured data, and language models have collapsed the gap between "material exists" and "material is usable in software." What remains is the work of turning that material into governed, classified, and operationally usable resources.

### Premise 3: The writer's highest-value creative act is story authorship, not sentence fabrication.

If premises 1 and 2 hold, then the prose layer becomes increasingly a supervised act of retrieval, selection, adaptation, constraint satisfaction, and editorial approval. The irreducible human creative act is authoring the story: deciding what the book is, who the people are, what happens, what the scene is doing, what emotional and structural effect is needed, and whether each proposed passage actually serves those decisions.

### Doctrinal statement

NovelWriter is designed on the basis that writing a novel should be reimagined as the act of creating the story, and that the prose layer is largely a constrained, governed, and supervised assembly of existing expressive material aligned to the specifics of the story being created.

This statement is product doctrine. It is not a technical claim about what AI can do on any given day. It is a claim about what NovelWriter is for.

## 3. Decision Summary

On the basis of the doctrine in Section 2 and the existing canon (ADR 0001, Governance State Model, Canonical Document Taxonomy, Document Dependency and Propagation Model, Workflow Modes Spec, UI Behavior and Information Architecture, ADR 0002, Canonical Terminology Policy, Canonical System Terminology Stack, Blueprint Refinement Spec, Planning Studio Refinement Spec, Writing Studio Spec), this ADR establishes the following canonical positions.

### Core decision statements

1. **NovelWriter is one unified story-to-manuscript system, not two separate authoring products.**
2. **Blueprint, Planning Studio, and Writing Studio retain their existing surface ownership under ADR 0001. No new writer-facing surface is introduced for chapter generation.**
3. **Chapter composition and chapter refresh are actions initiated from Planning Studio. The resulting manuscript prose lives in Writing Studio as normal chapter drafts.**
4. **Workflow remains a guided progression surface. It is not a prose-generation surface and does not own chapter composition.**
5. **The writer has two valid entry actions into chapter prose: compose from the upstream planning stack, or write manually in Writing Studio. Both produce chapter drafts in Writing Studio that share the same editing, revision, audit, and transformation tools downstream.**
6. **Upstream document versions may be promoted to "downstream-driving" status. Approved planning changes may be explicitly flowed through into affected manuscript chapters via a controlled Flow Through action initiated from Planning Studio.**
7. **First-pass downstream flow-through is replace-or-regenerate, not silent surgical rewrite. Surgical propagation is a future capability that requires provenance-aware infrastructure and is explicitly not part of the first implementation.**
8. **All manuscript text, whether manually authored or AI-generated or AI-transformed or AI-inserted, must carry authorship provenance sufficient to distinguish those categories and to trace AI-produced text back to its source documents, prompts, models, and composition runs.**
9. **AI functionality in NovelWriter is classified into a finite set of operation families. AI is not a general chatbot attached to the side of the app. It is the retrieval, assembly, transformation, audit, and flow-through engine layered on top of the governed document system.**
10. **Resource packs, editorial bundles, craft ontologies, and other governed content families are the expressive substrate. AI is the finisher. Pack-backed operations are the default pattern; freeform generation without pack grounding is disfavored.**

### Core rejections

This ADR explicitly rejects the following as valid future directions:

1. A separate chapter-generator surface distinct from Blueprint, Planning Studio, and Writing Studio.
2. A "guided workflow" mode whose purpose is to generate chapter prose.
3. Any proposal that treats generated chapters and manually written chapters as different ownership classes downstream.
4. Silent downstream rewrite after upstream changes.
5. AI manuscript operations that do not produce provenance records.
6. AI features framed as generic chat, generic assistant, or generic prose generation without pack-backed grounding and governed operation families.
7. Promotion of pack content to "substrate" status without the classification required by the Source Material Taxonomy and AI Usage Model.

## 4. The Unified Story-to-Manuscript System

### 4.1 The single downstream manuscript

NovelWriter has one manuscript per project. It lives in Writing Studio. It is composed of chapter drafts. Each chapter draft is a single governed document regardless of how its prose came into being.

Chapter drafts produced by AI composition are not a separate class of document from chapter drafts produced by manual typing. They differ in provenance metadata, not in ownership, not in surface, and not in the tools that apply to them afterward.

This is a strict unification claim. It has the following consequences.

**Consequence A.** Writing Studio remains the sole editable home for chapter prose, as established by ADR 0001 Section 5 and the Writing Studio Spec. Compose actions initiated from Planning Studio produce chapter drafts that land in Writing Studio and are thereafter editable through the standard Writing Studio flow.

**Consequence B.** All downstream tools that operate on chapter prose, including diction alignment, voice tuning, environmental insertion, scene audit, Blueprint alignment audit, beat sheet alignment, continuity checks, and next-move generation, operate uniformly on all chapter drafts regardless of how the underlying prose was first produced.

**Consequence C.** Revision, comparison, version history, export readiness, and Editorial Review mechanics defined in the Governance State Model apply uniformly to all chapter drafts.

**Consequence D.** The manuscript does not fork into a "composed branch" and a "manual branch." Authorship provenance is recorded at the span or block level within the same chapter draft.

### 4.2 The two entry actions

The writer has exactly two canonical entry actions for producing chapter prose.

**Action A: Compose from planning.** The writer, while in Planning Studio with a sufficiently developed planning stack, initiates composition for one or more chapters. The system assembles context from Blueprint, Planning Studio documents, and relevant content packs; runs the composition; and produces chapter drafts in Writing Studio. Provenance is captured automatically.

**Action B: Write manually.** The writer, in Writing Studio, creates or edits a chapter draft through manual typing and ordinary editing operations. Authorship provenance is recorded as human-authored at the relevant spans.

Both actions converge on the same manuscript object: a chapter draft in Writing Studio.

The choice between Action A and Action B is not a mode. It is not a toggle. It is simply an action the writer takes. The writer may compose some chapters and write others. The writer may compose a chapter, then manually edit parts of it. The writer may write a chapter manually, then flow through a Planning Studio change that regenerates it. The system treats all of these as normal use of one system.

### 4.3 Workflow clarification

Workflow retains its existing role under ADR 0001 Section 5 and the Workflow Modes Spec: it is a guided progression surface that helps the writer traverse the project, surface blockers, and indicate next recommended actions.

Workflow is explicitly not:

- the home of chapter composition
- the home of AI prose generation
- a "chapter generator" surface
- a second manuscript surface parallel to Writing Studio

Where Workflow surfaces composition or refresh actions, it does so as navigation affordances that route the writer into Planning Studio (to initiate composition or refresh) or Writing Studio (to edit, review, or approve), not by hosting those actions itself.

### 4.4 Planning Studio as initiator

Planning Studio's role is expanded beyond its previous specification. It is now the explicit initiator of:

- chapter composition actions (Compose Chapter)
- chapter refresh actions (Flow Through)
- approval of downstream-driving document versions
- review of stale manuscript chapters

These roles are consistent with, and extensions of, the Planning Studio Refinement Spec. Planning Studio continues to own planning document authoring exclusively and does not edit chapter prose. Its new initiator roles route outcomes into Writing Studio; they do not give Planning Studio editing authority over manuscript prose.

The precise mechanics of these actions are defined in the Downstream Composition and Flow-Through Model.

## 5. AI as Retrieval-Assembly-Audit Engine

### 5.1 Operation families

AI functionality in NovelWriter is classified into seven canonical operation families. Every AI-assisted feature must declare which family or families it belongs to.

1. **Planning Acceleration.** AI assists the writer in constructing planning documents (Chapter Packets, Scene Cards, Sequence Notes, Planning Notes) from source material, Blueprint context, or structured input.
2. **Chapter Composition.** AI composes a chapter draft from Blueprint, the planning stack, and pack-backed substrate at the writer's explicit request, initiated from Planning Studio.
3. **Chapter Refresh (Flow-Through Regeneration).** AI regenerates an affected chapter draft after upstream planning changes, at the writer's explicit request via the Flow Through action.
4. **Align-and-Rewrite.** AI transforms a selected passage in an existing chapter draft toward a chosen target (diction pack, voice profile, tonal direction), preserving scene meaning, names, POV, tense, and continuity.
5. **Insert-and-Adapt.** AI retrieves pack material (environmental description, character voice snippets, scene pressure language) and adapts it to the local chapter context at a cursor position or into a selected insertion zone.
6. **Audit-and-Diagnose.** AI reads a chapter, scene, or span against editorial rubrics (scene QC rules, Blueprint alignment, beat sheet alignment, continuity, pack-backed editorial diagnostics) and produces a diagnostic artifact identifying weaknesses, drift, or contradictions.
7. **Generate-Next-Options.** AI produces constrained next-step options (next scene, sequel decision, chapter bridge, stall-recovery move) grounded in current chapter state, Blueprint, planning, and mode posture.

This list is exhaustive for the current canon. Adding a new operation family requires a canon amendment. Implementation features that do not cleanly map to one or more of these families are not permitted without amendment.

### 5.2 Pack-backed default pattern

Operation families 2, 3, 4, 5, 6, and 7 must be pack-backed by default. That means:

- The retrieval or reference substrate for the operation is a governed content family as classified in the Source Material Taxonomy and AI Usage Model.
- The operation's prompt construction must cite which pack or packs contribute.
- The operation's provenance record must include source pack references.

Freeform generation, meaning AI output produced with no governed substrate citation, is disfavored. Where it occurs, it must be explicitly labeled as freeform in the provenance record. Freeform generation is not prohibited for narrow rescue cases (for example, when no relevant pack exists yet), but it is not the default pattern.

### 5.3 Writer retains authority

In every operation family, the writer retains editorial authority. AI proposes, transforms, diagnoses, or assembles. The writer approves, edits, rejects, or commits.

No AI operation family may silently commit changes to the manuscript. Every operation produces a reviewable artifact or an explicit edit proposal, and every commit to the manuscript is gated on writer action.

### 5.4 The risk of remix flattening

If a retrieval-and-assembly system is naive, the result is flattening: sameness, dead prose, overfit voice patterns, generic description. To avoid this, NovelWriter's composition and transformation operations must do two things well simultaneously:

1. **Story-specific adaptation.** Generated or transformed prose must be shaped by the specifics of the project: characters, setting, tone, POV, tense, names, planning intent, scene pressure, Blueprint style governance.
2. **Editorial discrimination.** The audit-and-diagnose family must be strong enough to catch shallowness, drift, and generic remix, and to drive rewrites that improve real craft quality.

These two requirements are why the Source Material Taxonomy and AI Usage Model classifies some content families as direct substrate and others as diagnostic substrate. Pack quality and pack classification directly determine the quality ceiling of generated prose.

## 6. Packs and Substrate

### 6.1 Packs are the expressive substrate

Governed content families (editorial bundles, pack libraries, templates, structure models, heuristics, craft ontologies) are the expressive substrate on which AI composition and transformation operates. They are not decorative reference material. They are the ingredients AI uses to produce prose.

The Source Material Taxonomy and AI Usage Model provides the full classification of substrate families. That doc establishes a two-layer model: **Layer A**, the repo-native source taxonomy (actual repository files, directories, and promoted content layers, organized as the primary inventory axis), and **Layer B**, a conceptual and functional overlay that groups repo-native sources into craft categories such as scene craft, dialogue craft, and editorial diagnostics. The repo-native layer is authoritative; the overlay is interpretive. This ADR locks four principles:

1. **Not all families are equally rich substrate.** Some are direct expressive content. Some are abstraction or control content (parameter scaffolds, profile shells). Some are diagnostic or rule content (QC rubrics, editorial rules). Some are runtime delivery wrappers, registries, or indexes that reduce or summarize deeper content rather than carrying depth themselves. Some are provenance-only metadata. Some are staged corpus material not yet promoted to runtime. Some genuine source depth lives in extraction lanes and is not visible through surface bundles or simplified library names.
2. **Naming does not establish substrate status.** A file called "pack" is not automatically rich substrate. Substrate classification is based on directness audits of actual content, not filenames.
3. **Substrate coverage must be tracked.** The Source Material Taxonomy and AI Usage Model defines architecture ledgers, maintained under `docs/architecture/ledgers/`, that record repo-native inventory counts, directness scores, runtime readiness, governance confidence, and AI usage mapping, with conceptual overlay tags applied as secondary annotations.
4. **Wrappers are not depth.** Runtime bundles, registries, and search indexes deliver content to surfaces; they are not themselves the substrate.

### 6.2 Quality ceiling

The quality of AI-assisted composition in NovelWriter is bounded by:

1. The quality and depth of the governed substrate.
2. The classification accuracy of which substrate may be used for which operation family.
3. The strength of the audit-and-diagnose layer.
4. The discipline of the prompt construction and context assembly layers.

Adding new AI features without investing in substrate quality is a category error. The system improves at the substrate layer before it improves at the surface layer.

## 7. Provenance as Foundational Infrastructure

Every manuscript span produced or modified by an AI operation family must carry authorship provenance.

Provenance is not a nice-to-have. It is foundational infrastructure for:

- distinguishing human-authored prose from AI-generated prose within the same chapter draft
- enabling Flow-Through regeneration to identify which chapters are affected by an upstream change
- enabling compare and revert operations after regeneration
- auditing AI behavior
- supporting future surgical downstream propagation
- giving the writer honest information about what in their manuscript came from where

The Manuscript Provenance and AI Operation Model defines the required provenance fields, authorship types, operation receipts, and stale-lineage semantics in full.

This ADR locks two provenance principles:

1. **No AI operation produces manuscript text without provenance.** Features that cannot produce provenance records are not permitted to commit to the manuscript.
2. **Timestamps alone are insufficient.** Provenance requires authorship type, operation family, source document and version references, run identifier, pack references, model reference, and prompt version, as specified in the Manuscript Provenance and AI Operation Model.

## 8. Relationship to the Existing Canon

This ADR extends the existing canon rather than replacing it. The following relationships hold.

**ADR 0001 (Workflow / Writing Studio / Quick Draft).** Unchanged in its surface ownership claims. This ADR clarifies that chapter composition does not introduce a new surface, and that Workflow is not a composition surface. Explicit cross-references are added in the canon reset memo.

**Governance State Model.** Extended with new state concepts for composition snapshots, composition runs, downstream-driving versions, and manuscript staleness tied to upstream version references. Defined in the Downstream Composition and Flow-Through Model.

**Canonical Document Taxonomy.** Extended with new internal technical classes for composition snapshots, composition runs, AI operation receipts, manuscript provenance blocks, and refreshed chapter draft versions. Owner surfaces and writer-facing taxonomy are unchanged.

**Document Dependency and Propagation Model.** Extended with the Flow Through action, stale manuscript classification, and replace-or-regenerate propagation semantics. The rejection of silent rewrite is preserved and strengthened.

**Workflow Modes Spec.** Unchanged in mode definitions. Clarified to state that chapter composition versus manual drafting is not a mode. Hybrid and Quick Draft may apply different constraints to composition and flow-through behavior, but both remain valid entry actions in both operational modes.

**UI Behavior and Information Architecture.** Extended to cover where the Flow Through action, stale chapter markers, refresh/replace choices, provenance visibility, and compare-and-revert affordances appear.

**ADR 0002 (Schema Authority and Document Boundaries).** Composition snapshots, composition runs, operation receipts, and provenance blocks are new promoted classes under the ADR 0002 authority model. They require executable schema reality, not just narrative documentation.

**Canonical Terminology Policy and Canonical System Terminology Stack.** Extended to add: Compose Chapter, Refresh Chapter, Flow Through, downstream-driving version, composition snapshot, composition run, operation receipt, provenance block, stale chapter, refreshed draft, regenerated draft.

**Blueprint Refinement Spec.** Extended to declare Blueprint's role as a composition input source in addition to its existing roles.

**Planning Studio Refinement Spec.** Significantly extended to define Planning Studio as the initiator of composition and flow-through actions.

**Writing Studio Spec.** Significantly extended to define how composed chapters land, how provenance surfaces, how stale markers appear, how compare-and-revert works, and how local pack-backed AI operations behave on existing prose.

The precise rewrite instructions for each doc are specified in the Canon Reset Memo.

## 9. What This Decision Does Not Change

This ADR does not weaken, replace, or override:

1. Surface ownership boundaries established by ADR 0001.
2. The five state families in the Governance State Model.
3. The canonical Blueprint section inventory.
4. The canonical planning document type inventory.
5. The read-only-reference rule for Blueprint and Planning material in Writing Studio.
6. The fail-closed posture on unknown governance state.
7. The compatibility route deference rule.
8. The executable schema authority rule from ADR 0002.
9. The writer-facing terminology discipline.
10. The prohibition on silent large-scale downstream rewrite.

The writer remains the editorial authority. The surfaces remain owned. The documents remain governed. This ADR adds composition, provenance, and AI operation discipline on top of those foundations.

## 10. What Is Explicitly Rejected

This ADR rejects, as universal future directions, the following proposals:

1. A standalone chapter-generator surface.
2. A guided-workflow prose-generation mode.
3. AI features framed as general chat without pack-backed grounding.
4. Generated chapters as a separate document class from manually written chapters.
5. Silent surgical downstream propagation as the first implementation of Flow Through.
6. AI commit operations that do not produce provenance records.
7. Claims that pack content is rich substrate without directness classification.
8. Any architecture that treats AI as a sidecar feature rather than the assembly and audit engine of the document system.

## 11. Acceptance Criteria

This ADR is accepted when the canon answers the following unambiguously:

- Is chapter composition a surface? **No.**
- Is Workflow a prose-generation surface? **No.**
- Where does a composed chapter live? **Writing Studio.**
- Who initiates composition? **The writer, from Planning Studio.**
- Who initiates Flow Through? **The writer, from Planning Studio, after approving an upstream change.**
- What is the first-pass Flow-Through behavior? **Replace-or-regenerate.**
- Does silent surgical propagation exist? **No, not in the first implementation.**
- Are generated chapters a separate document class? **No.**
- Must AI-produced text carry provenance? **Yes, always.**
- Are packs the substrate for AI composition? **Yes, by default.**
- How many AI operation families are there? **Seven.**
- Can new operation families be added without canon amendment? **No.**

## 12. Companion Canon Documents

This ADR is elaborated by:

1. `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`
2. `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`
3. `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`

And updated elaborations of:

- `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
- `02_GOVERNANCE_STATE_MODEL.md`
- `03_CANONICAL_DOCUMENT_TAXONOMY.md`
- `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`
- `05_WORKFLOW_MODES_SPEC.md`
- `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`
- `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`
- `08_CANONICAL_TERMINOLOGY_POLICY.md`
- `09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`
- `10_BLUEPRINT_REFINEMENT_SPEC.md`
- `11_PLANNING_STUDIO_REFINEMENT_SPEC.md`
- `12_WRITING_STUDIO_SPEC.md`

## 13. Bottom Line

NovelWriter is one story-to-manuscript system.

The writer defines the book in Blueprint, operationalizes it in Planning Studio, and either composes chapters from that planning stack or writes them manually in Writing Studio. Either path produces normal chapter drafts in Writing Studio, with full provenance.

AI is the pack-backed retrieval, assembly, transformation, audit, and flow-through engine that makes this system fast enough and governed enough to be useful. Packs are the substrate. Provenance is the spine. Writer authority is the final word.
