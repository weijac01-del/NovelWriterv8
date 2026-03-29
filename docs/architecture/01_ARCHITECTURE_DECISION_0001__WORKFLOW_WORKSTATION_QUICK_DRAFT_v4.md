# ARCHITECTURE_DECISION_0001 — Workflow, Workstation, Quick Draft

**Project:** PMJAK/NovelWriterv3  
**Status:** Draft for canonization  
**Date:** 2026-03-29  
**Decision Type:** Product operating model / architecture decision  
**Primary follow-on docs:** Governance State Model, Canonical Artifact Taxonomy, Dependency and Propagation Model, Workflow Modes Spec, UI Behavior and Information Architecture, ADR_0002 Schema Authority and Artifact Boundaries

## 1. Purpose

This document defines the canonical relationship among:

- **Workflow**
- **Workstation**
- **Quick Draft**

It resolves the current mismatch between:
1. the repo’s top-level canonical docs, which still describe NovelWriter as a universal lock-first pipeline, and  
2. the current implementation, which already exposes a meaningful guided-run surface and a richer artifact-governed workstation surface.

This document is the first source-of-truth file that all later architecture, schema, UI, and migration work must follow.

## 2. Decision Summary

NovelWriter is a **governed, artifact-first writing system** with:
- **Workflow** as the guided focus surface,
- **Workstation** as the full artifact-graph and full-control surface,
- **Quick Draft** as a constrained auxiliary mode with stronger hard-lock behavior.

The system does **not** abandon governance, artifacts, continuity, QA, revision, or downstream control.

The system **does** abandon the idea that one universal stage-gated, lock-first pipeline is the only valid operating model for the whole product.

### Core decision statements

1. **Workflow is a guided focus system, not the ontology of the book.**
2. **Workstation is the canonical full-control environment for project artifacts and their relationships.**
3. **Documents, not stages, carry state.**
4. **Default NovelWriter does not use universal hard stage-locking.**
5. **Hard lock remains valid as document-level governing behavior and is strongest in Quick Draft.**
6. **Hybrid becomes the default operating mode.**
7. **The current MVP Golden Path remains a valid governed path, but it is no longer treated as the universal truth of the entire product.**

## 3. Why This Decision Exists

The repo currently contains two different product stories:

- The top-level canon still presents a single official lock-before-draft pipeline.
- The implemented surfaces already expose a guided run, a workstation, chapter-level governance, artifact history/lineage/diff, planning views, spec change requests, runtime controls, and revision lanes.

Without one explicit decision memo, later work will continue to split between:
- “pipeline-first universal workflow” thinking, and
- “document-state, artifact-graph, multi-surface” thinking.

This memo ends that ambiguity.

## 4. Current Reality, Accepted Direction, Migration Target

### 4.1 Current repo reality
- The repo still contains a protected MVP guided path.
- Top-level canon still describes a universal lock-before-draft lifecycle.
- Some engines and flows still rely on locked-spec assumptions.
- Current code contains a mix of older and newer product-model layers.
- The guided run still functions as the public default entry and resumption story.
- The workstation already exposes richer governance behavior than the top-level canon admits.

### 4.2 Accepted direction
- Workflow = guided focus surface.
- Workstation = full artifact graph / override surface.
- Quick Draft = constrained hard-lock mode.
- Documents carry state.
- Default product is not universal hard stage-lock.
- Hard lock survives at document level and in constrained modes.

### 4.3 Migration target
- The default product becomes document-governed and mode-aware.
- The MVP guided path remains preserved.
- The old universal lock-first canon is narrowed rather than globally denied.
- Existing engine assumptions are bridged rather than broken abruptly.
- Surface semantics, routing, naming, and reentry are reconciled before large UI expansion.

## 5. Definitions

### 5.1 Workflow
A guided product surface that narrows the user’s attention to the most relevant artifact set in the most sensible order for the current project state and operating mode.

Workflow is:
- guided
- stage-shaped
- reduced-clutter
- task-progressive
- context-aware

Workflow is **not**:
- the total truth of the project
- the only valid way to work
- the only place where artifacts may be edited
- a claim that the real writing process is universally linear

### 5.2 Workstation
The full artifact-governed project environment. It exposes the project graph, artifact states, version history, lineage, diff, review gates, planning structures, runtime controls, chapter packets, revision surfaces, release readiness, and export behavior.

Workstation is:
- full-control
- graph-aware
- state-aware
- override-capable
- review/governance-heavy

### 5.3 Quick Draft
A constrained auxiliary operating mode optimized for speed, downstream consistency, and strong control over generation. Quick Draft deliberately keeps stronger hard-lock behavior and reduced branching freedom.

Quick Draft is:
- fast
- constrained
- governance-heavy
- suitable for users who want a strongly guided, lock-first experience

Quick Draft is **not** the universal default model of all serious writing.

### 5.4 Operating Mode
A project-level configuration that changes:
- default artifact expectations,
- lock posture,
- gating behavior,
- warning behavior,
- reconciliation posture,
- and emphasis within Workflow.

### 5.5 Document State
The combination of lifecycle, governance, review, dependency freshness, and release-readiness values that describe where a given artifact stands.

### 5.6 Governing Baseline
The current approved source that downstream work should prefer.

A governing baseline may be:
- project-level,
- artifact-scope-specific,
- or compiled into a downstream execution snapshot for current engines.

### 5.7 Lock
A governance state meaning:
- this document is approved for downstream use,
- direct editing is restricted unless explicitly reopened,
- and downstream change may require impact analysis and reconciliation.

Lock is not permanent closure.

## 6. Product Surface Model

NovelWriter has **two primary surfaces**:
1. **Workflow**
2. **Workstation**

And **one constrained auxiliary mode**:
3. **Quick Draft**

Quick Draft is not a third equal top-level surface. It is a **mode** that changes the behavior of guided/governed work.

### 6.1 Workflow
- Best for guided progression
- Best for users who want structure and reduced clutter
- Best for moving through the likely next artifact set
- May call out blockers, stale documents, and required follow-ups
- May route into specialized workspaces where necessary

### 6.2 Workstation
- Best for full project control
- Best for users working across many artifacts
- Best for review, comparison, change-control, dependency inspection, and chapter-level governance
- Must remain fully capable even when workflow views exist

### 6.3 Quick Draft
- May begin from Workflow
- Uses stronger constraints
- Uses stronger hard-lock semantics
- Uses more aggressive downstream use of locked governing documents
- Surfaces impact and reconcile steps when locked documents change

## 7. What Is Default

### 7.1 Default operating mode
**Hybrid** is the default operating mode.

That means the default product should assume:
- meaningful guidance is useful,
- some planning is normal,
- drafting may begin without full maximal pre-structuring,
- and upstream documents remain revisable through governed change behavior.

### 7.2 Default entry surface
The default entry surface remains **Workflow** for:
- new users,
- new projects,
- and MVP-guided runs.

### 7.3 Default resumption surface
Resumption should eventually prefer:
1. **last-used surface**, if meaningful, or
2. the surface most appropriate to current project state.

This means:
- brand-new guided projects may resume into Workflow,
- artifact-rich active projects may resume into Workstation,
- planning-heavy sessions may resume into Planning Workspace once that surface hierarchy is stabilized.

The current repo still over-privileges Workflow for resumption; that is a migration target, not current truth.

## 8. Relationship to Current MVP Golden Path

The current MVP Golden Path remains valid as a governed path.

It should be treated as:
- the current MVP demonstration path,
- one strongly governed operating path,
- a useful basis for Quick Draft and other constrained flows,
- but **not** as the eternal universal product ontology.

### 8.1 Compatibility Preservation Rule
The current MVP Golden Path remains the protected compatibility baseline during migration.

That means:
- preserve current MVP demo viability,
- preserve the governed proof path,
- reframe its role in the product hierarchy,
- and do not remove or destabilize it before replacement behavior is fully defined and verified.

## 9. Transitional Bridge Pattern — Compiled Governing Snapshot

NovelWriter needs a bridge between:
- flexible upstream, document-governed authoring,
- and current engines that expect locked downstream control surfaces.

The bridge pattern is:

1. the user works in multiple upstream artifacts,
2. the user reviews and approves a governing baseline,
3. the system compiles that baseline into a locked downstream snapshot for current engines,
4. planning and drafting engines use that locked compiled snapshot,
5. if upstream artifacts change, the compiled snapshot becomes stale and requires reconcile or refresh behavior.

### 9.1 Mode relationship
- **Hybrid** may approve a governing baseline, then compile a locked downstream snapshot for current engines.
- **Quick Draft** may hard-lock more directly and with fewer upstream degrees of freedom.
- **Workstation** remains the place where governing upstream documents can be reopened, edited, superseded, and reconciled.

This is a **transitional architectural bridge**, not a claim that the final product must always operate through one monolithic downstream snapshot model forever.

## 10. Where State Lives

### 10.1 Stages
Stages remain useful.

But stages are redefined as:
- focus views,
- recommended operating sequence,
- context and task shaping,
- guidance for likely next work.

Stages do **not** carry final truth.

### 10.2 Documents
Documents carry state.

Documents are the units that can be:
- drafted,
- reviewed,
- approved,
- made governing,
- locked,
- unlocked,
- superseded,
- flagged stale,
- flagged conflicting,
- archived.

This decision is foundational and is formalized in the Governance State Model.

## 11. What Each Surface Shows

### 11.1 Workflow shows
- the most relevant current artifact set,
- current blockers and next actions,
- a thin shared context rail,
- simplified state badges,
- simplified impact information,
- strong transitions into deeper surfaces when needed.

### 11.2 Workstation shows
- the full artifact graph,
- artifact states,
- history, lineage, and diff,
- full dependency and impact detail,
- change requests and reconciliation controls,
- chapter-packet and revision operations,
- release/export readiness.

### 11.3 Quick Draft shows
- a more constrained guided experience,
- fewer visible optional branches,
- stronger lock and stale/blocking messaging,
- faster forward motion into downstream execution,
- but still preserves visible unlock/reopen and reconcile semantics.

## 12. Relationship to Lock

### 12.1 Default product
In the default product:
- lock is **document-level governing baseline**, not universal stage closure,
- review/checkpoint behavior remains important,
- downstream generation should prefer governing documents,
- changes to governing documents should trigger impact analysis, stale/conflict marking, and reconcile flows.

### 12.2 Quick Draft
In Quick Draft:
- lock is stronger,
- fewer override paths are emphasized,
- downstream conformity is stronger,
- unlock is still possible but more disruptive.

## 13. Relationship to Artifact Model

`novel_spec` remains part of the architecture.

It is **not** deleted.

Its future role is:
- project orchestration artifact
- governance/control artifact
- reference-bearing parent object
- home of project-level metadata, bundle/palette references, governance state, active-child-artifact references, and high-level control posture

`novel_spec` should stop functioning as the single giant substantive container for:
- market notes,
- theme,
- structure,
- character stack,
- world notes,
- chapter outline,
- and every other major writing layer.

Those layers are addressed in the Canonical Artifact Taxonomy and ADR_0002.

## 14. Relationship to Dependency and Propagation

This operating model assumes:
- typed dependencies,
- impact analysis as a first-class system output,
- stale/conflict behavior,
- and reconciliation flows for downstream consequences.

Workflow should show simplified dependency consequence.  
Workstation should show full dependency consequence.

## 15. Canonical Vocabulary

Use these terms consistently:
- **Workflow** = guided focus surface
- **Workstation** = full-control artifact-governance surface
- **Quick Draft** = constrained auxiliary mode
- **Governing baseline** = approved source preferred by downstream work
- **Compiled governing snapshot** = locked downstream snapshot built from governing upstream sources
- **Lock** = approved and protected for downstream use, not eternal finality
- **Unlock** = reopen with downstream impact consequences
- **Supersede** = replace the governing version with a newer authoritative one

Avoid:
- treating “blueprint” and “spec” as uncontrolled umbrella synonyms,
- treating lock as “no changes after this point” by default,
- treating stages as the ontology of the project.

## 16. What This Decision Does Not Weaken

This decision does **not** weaken:
- concept greenlight,
- artifact lineage/history,
- downstream drafting reliance on governed control surfaces where appropriate,
- continuity as a first-class system,
- QA/revision as first-class systems,
- the current MVP demo path,
- the validity of Quick Draft as the most constrained path.

This decision changes the **product model**, not the product’s seriousness.

## 17. Architecture-Level Guardrails

Do not:
1. start by rewriting backend behavior before canon is settled,
2. remove lock before a replacement governance model exists,
3. collapse Workflow and Workstation into one muddy surface,
4. destabilize the MVP path to satisfy the broader theory,
5. treat the repo as if it already fully behaves like the migration target everywhere,
6. add more surfaces or steps before semantics, routing, hierarchy, and naming are fixed.

## 18. What Is Explicitly Rejected

This architecture decision rejects the following as universal repo-wide truths:

1. **One universal user-facing pipeline is the product ontology.**
2. **All serious work must follow one hard stage-locked sequence.**
3. **Lock always means permanent closure.**
4. **Workflow is more real than Workstation.**
5. **The current MVP governed path should remain the unqualified default explanation of the full product forever.**
6. **The correct response to flexibility is to discard governance.**

## 19. Immediate Consequences

This decision requires the next docs to define:
1. document state and transitions  
2. artifact boundaries  
3. dependency semantics  
4. mode behavior  
5. UI hierarchy and naming  
6. schema authority and compatibility rules

It also implies later revision of:
- `README.md`
- `docs/product/PRODUCT_FOUNDATION.md`
- `docs/product/SYSTEM_WORKFLOW.md`
- `docs/mvp/MVP_GOLDEN_PATH.md`
- `docs/mvp/MVP_ACCEPTANCE_CRITERIA.md`
- selected tracker/current-reality docs that are now stale

## 20. Follow-On Document Order

After this document, the next canonical docs and ADRs must be created in this order:

1. `02_GOVERNANCE_STATE_MODEL_v4.md`
2. `03_CANONICAL_ARTIFACT_TAXONOMY_v4.md`
3. `04_DEPENDENCY_AND_PROPAGATION_MODEL_v4.md`
4. `05_WORKFLOW_MODES_SPEC_v4.md`
5. `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE_v4.md`
6. `07_ADR_0002__SCHEMA_AUTHORITY_AND_ARTIFACT_BOUNDARIES_v2.md`

## 21. Acceptance Criteria

This decision memo is accepted when it answers all of the following unambiguously:

- What is Workflow?
- What is Workstation?
- What is Quick Draft?
- Which is default?
- Is hard lock universal?
- Does `novel_spec` survive?
- Do stages carry truth or do documents carry state?
- What happens to the MVP Golden Path in the broader canon?
- How is current repo behavior bridged to the migration target?
- What are the default entry and resumption principles?

## 22. Bottom Line

NovelWriter remains governed and artifact-first.

But from this point forward, the product is described as:
- a **guided focus system**,
- a **full artifact-governed workstation**,
- and a **mode-aware writing platform**,

not as one universal lock-first stage pipeline.
