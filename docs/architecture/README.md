# Architecture Canon

**Project:** PMJAK/NovelWriterv3  
**Status:** Active canonical index  
**Date:** 2026-03-29

This folder contains the **controlling architecture canon** for NovelWriter.

These files define:

- the product operating model
- the governance/state model
- the document model
- dependency and propagation rules
- workflow modes
- UI / information-architecture canon
- schema authority and document-boundary rules
- binding writer-facing terminology
- binding internal and cross-layer terminology

If a lower-level repo document conflicts with this folder, **this folder wins**.

## What this folder is for

This folder is the source-of-truth layer for:

- architecture decisions
- product-model interpretation
- governance interpretation
- document taxonomy
- dependency / reconcile logic
- writer-facing naming policy
- internal and cross-layer terminology discipline

These files are **not**:

- implementation trackers
- current-reality reports
- MVP status notes
- exploratory agent reports
- temporary planning notes

Those lower-level documents may still be useful, but they must align upward to this folder.

## Canon files in order

Read these in order:

1. `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`  
   Defines the top-level product operating model: Workflow, Writing Studio, Quick Draft, document-state logic, migration framing, and the protected role of the current MVP guided workflow.

2. `02_GOVERNANCE_STATE_MODEL.md`  
   Defines the canonical state model for documents, including lifecycle, governance, freshness, review/readiness, export state, lock semantics, unlock behavior, and reconcile expectations.

3. `03_CANONICAL_DOCUMENT_TAXONOMY.md`  
   Defines the canonical document model, including the role of the Novel Blueprint, the aggregate-shell role of `novel_spec`, first-class document types, and migration-aware document boundaries.

4. `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`  
   Defines document relationships, impact logic, stale/conflicting behavior, and reconcile expectations when governing documents change.

5. `05_WORKFLOW_MODES_SPEC.md`  
   Defines the mode model, including Hybrid as default, Quick Draft as constrained auxiliary mode, and the role of other future modes.

6. `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`  
   Defines canonical surface meaning, route/surface hierarchy, reentry logic, Planning Board hierarchy, writing-studio behavior, and mode-aware UI expectations.

7. `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`  
   Defines which schema/model layer is authoritative, how document-boundary evolution is governed, and how compatibility is preserved during migration.

8. `08_CANONICAL_TERMINOLOGY_POLICY.md`  
   Defines the **binding writer-facing terminology policy** for visible product language, including labels, field names, navigation terms, workflow copy, status language, and other writer-facing text.

9. `09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`  
   Defines the **binding internal and cross-layer terminology stack** for the repo, including the canonical use of Engine Layer, Surface Layer, Definition, Template, Document, and Library Asset.

## Authority rule

Use this authority order when interpreting the repo:

1. **Architecture canon in this folder**
2. **Current repo implementation reality**, where the canon describes accepted direction but the repo is still mid-migration
3. **Repo-facing product, MVP, guide, tracker, and audit docs**
4. **Prompts, agent briefs, and other execution instructions**

More specifically:

- if a lower-level doc conflicts with the canon on product model, governance model, workflow meaning, or UI meaning, the canon wins
- if a lower-level doc conflicts with the terminology policy on writer-facing naming, the terminology policy wins
- if a lower-level doc conflicts with the system terminology stack on internal and cross-layer naming, the system terminology stack wins
- if the canon describes accepted direction but the code has not fully caught up yet, docs below this folder must use migration-safe wording rather than pretending the migration is complete

## Terminology rules

`08_CANONICAL_TERMINOLOGY_POLICY.md` is part of the canon, not a side reference.

That means:

- architecture decisions define the model
- the terminology policy defines the binding visible language for that model
- lower-level docs must follow both

For user-facing naming:

- **Workflow**
- **Document**
- **Blueprint / Novel Blueprint**
- **Writing Studio**
- **Planning Board**
- **Editorial Review / Editorial Assessment**
- **Revision Plan**
- **Version**
- **Readiness Check**
- **Progress & Quality**
- **Story Controls**

should be treated as the governing visible-language anchors unless the terminology policy states otherwise.

Technical names such as `novel_spec`, schema/model identifiers, or internal API names may remain internal where needed, but they do not control writer-facing copy.

`09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md` is also part of the canon.

That means:

- `08` governs what the writer sees
- `09` governs what the repo calls things internally and across layers

For internal and cross-layer terminology, the governing anchors are:

- **Engine Layer**
- **Surface Layer**
- **Definition**
- **Template**
- **Document**
- **Library Asset**

Use those terms to distinguish:

- processing vs presentation
- abstract structural definition vs fillable starter form
- populated durable item vs reusable support/source content

## Canon docs vs. current-reality docs

This folder defines the **accepted architecture truth**.

Other parts of the repo may describe:

- what is currently implemented
- what is partially implemented
- what is stale
- what is missing
- where docs and code are in tension
- what the current MVP path still does

Those are important, but they are different from canon.

Use this distinction:

### Canon docs

Answer:

- What is the product model?
- What do core terms mean?
- What is the accepted architecture direction?
- What governs lower-level docs?

### Current-reality / status / tracker / audit docs

Answer:

- What is true in the repo right now?
- What is implemented versus partial?
- Where are docs and code out of sync?
- What still reflects the older model?

Both matter. They should not be confused.

## How lower-level docs should use this folder

The following repo doc groups should align to this folder:

- `README.md`
- `docs/product/*`
- `docs/mvp/*`
- `docs/guides/*`
- `docs/project-instructions/*`
- `docs/audits/*`
- schema/reference/workflow/support docs outside this folder
- prompt and agent-control materials used for rewrite or migration work

When rewriting those files:

- preserve current repo reality where needed
- do not reintroduce the old universal lock-first product theory
- do not drift away from the writer-facing terminology policy
- do not drift away from the internal terminology stack
- do not describe target-state behavior as already implemented unless the repo actually supports it

## Practical reading order for contributors and agents

If you are new to the repo and need to understand the current intended model, read in this order:

1. this `README.md`
2. `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
3. `08_CANONICAL_TERMINOLOGY_POLICY.md`
4. `09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`
5. the remaining canon files in numeric order
6. only then move to product docs, MVP docs, trackers, audits, and implementation files

## Bottom line

This folder is the controlling architecture layer for NovelWriter.

If there is a conflict between:

- older repo wording
- stale MVP/status/tracker language
- implementation-era naming drift
- or lower-level docs

and the files in this folder, **the files in this folder control**.
