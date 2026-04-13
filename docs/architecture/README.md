# Architecture Canon

**Project:** NovelWriter  
**Status:** Active canonical index  
**Date:** 2026-04-02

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

- current-reality trackers
- MVP status notes
- audit snapshots
- temporary planning notes

Those lower-level documents may still be useful, but they must align upward to this folder.

## Canon files in order

Read these in order:

1. `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`  
2. `02_GOVERNANCE_STATE_MODEL.md`  
3. `03_CANONICAL_DOCUMENT_TAXONOMY.md`  
4. `04_DOCUMENT_DEPENDENCY_AND_PROPAGATION_MODEL.md`  
5. `05_WORKFLOW_MODES_SPEC.md`  
6. `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`  
7. `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`  
8. `08_CANONICAL_TERMINOLOGY_POLICY.md`  
9. `09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`
10. `10_BLUEPRINT_REFINEMENT_SPEC.md`

## Authority rule

Use this authority order when interpreting the repo:

1. **Architecture canon in this folder**
2. **Current implementation truth** in `docs/CURRENT_STATE.md`
3. **Active issue tracking** in `docs/ACTIVE_ISSUES.md`
4. **Contributor entry docs** such as `README.md`, `CONTRIBUTING.md`, and surface READMEs, which must align upward to canon and current-state docs
5. **Historical audits and demoted planning docs** for background only

More specifically:

- if a lower-level doc conflicts with canon on product model, governance model, workflow meaning, or UI meaning, canon wins
- if a lower-level doc conflicts with the terminology policy on writer-facing naming, the terminology policy wins
- if a lower-level doc describes historical or migration context, that layer must be explicit rather than presented as current truth
- if a lower-level doc conflicts with `docs/CURRENT_STATE.md` on what is live now, `docs/CURRENT_STATE.md` wins unless canon explicitly says otherwise
- if a lower-level doc conflicts with `docs/ACTIVE_ISSUES.md` on whether an issue is still open, `docs/ACTIVE_ISSUES.md` wins

## Terminology rules

`08_CANONICAL_TERMINOLOGY_POLICY.md` is part of the canon, not a side reference.

That means:

- architecture decisions define the model
- the terminology policy defines the binding visible language for that model
- lower-level docs must follow both

For user-facing naming, the governing anchors are:

- **Workflow**
- **Document**
- **Blueprint / Novel Blueprint**
- **Writing Studio**
- **Planning Studio**
- **Editorial Review / Editorial Assessment**
- **Revision Plan**
- **Version**
- **Readiness Check**
- **Progress & Quality**
- **Story Controls**

Technical names such as `novel_spec`, route names, schema keys, or internal API names may remain internal where needed, but they do not control writer-facing copy.

## Canon docs vs. current-reality docs

This folder defines the **enduring architecture truth**.

Other parts of the repo answer different questions:

### Canon docs

Answer:
- What is the product model?
- What do the core terms mean?
- What governs lower-level docs?

### Current-reality / status docs

Answer:
- What is implemented now?
- What remains partial or deferred?
- Which active contributor docs should be trusted for current status?

Authoritative files:
- `docs/CURRENT_STATE.md`
- `docs/ACTIVE_ISSUES.md`

### Historical docs

Answer:
- What was previously audited, proposed, or migrated?
- What context might explain older wording or decisions?

Do not confuse those layers.

## How lower-level docs should use this folder

When present, the following repo doc groups should align to this folder:

- `README.md`
- `docs/CURRENT_STATE.md`
- `docs/ACTIVE_ISSUES.md`
- `docs/status/*`
- `docs/audits/*`
- schema/reference/workflow/support docs outside this folder
- prompt and agent-control materials used for rewrite or migration work

When rewriting those files:

- preserve current implementation truth where needed
- do not reintroduce obsolete universal lock-first framing
- do not drift away from the writer-facing terminology policy
- do not let historical migration language masquerade as current truth

## Practical reading order for contributors and agents

If you are new to the repo and need the correct mental model quickly, read in this order:

1. `README.md`
2. `docs/CURRENT_STATE.md`
3. `docs/ACTIVE_ISSUES.md`
4. this file
5. `01_ARCHITECTURE_DECISION_0001__WORKFLOW_WRITING_STUDIO_QUICK_DRAFT.md`
6. `08_CANONICAL_TERMINOLOGY_POLICY.md`
7. `09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`
8. the remaining canon files in numeric order

## Bottom line

This folder is the controlling architecture layer for NovelWriter.

If there is a conflict between stale wording elsewhere and the files in this folder, the files in this folder control.
