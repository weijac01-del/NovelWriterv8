# Document Dependency and Propagation Model

**Project:** NovelWriter  
**Status:** Active canonical reference  
**Date:** 2026-04-13  
**Depends on:** Architecture Decision, Governance State Model, Canonical Document Taxonomy

## 1) Purpose

Defines canonical dependency and propagation behavior across Blueprint, Planning Studio, and Writing Studio without ownership drift.

## 2) Core dependency law

1. Blueprint governs planning and prose intent upstream.
2. Planning governs chapter execution posture downstream of Blueprint.
3. Chapter prose derives from planning + Blueprint constraints.
4. Dependencies are explicit and traceable.
5. Propagation is visible and stateful; never silent large-scale rewrite.

## 3) Canonical edge types

- **governs**
- **derives_from**
- **references**
- **informs**
- **depends_on**
- **snapshots**
- **supersedes**
- **conflicts_with**

## 4) Core ownership-aware chains

### Blueprint -> Planning chain
Blueprint Sections govern Planning Documents.

### Planning -> Prose chain
Planning Documents govern/inform chapter draft intent.

### Blueprint -> Prose reference chain
Writing Studio may reference Blueprint in read-only form while drafting.

## 5) Impact classes

When upstream governing content changes, impact is classified as:
- none
- advisory
- material
- blocking
- export-critical

Typical freshness outcomes:
- advisory -> impacted
- material -> stale
- contradiction -> conflicting
- export-critical contradiction -> conflicting + blocked export state

## 6) Propagation rules by mode

### Default (Hybrid)
- detect and classify impact
- mark affected documents
- show recommended reconcile actions
- require explicit accept/defer/reject posture

### Quick Draft
- stronger lock and stronger stale/conflict surfacing
- stricter unblock/reconcile expectations
- still no silent untraceable major rewrites

## 7) Surface behavior expectations

- Workflow: simplified impact summaries and next required actions.
- Planning Studio: planning-impact context relevant to planning edits.
- Writing Studio: reference + impact visibility for prose drafting; upstream edits remain in owning surfaces.

## 8) Reconcile record requirements

Any reconcile action should retain traceable records of:
- source version,
- affected version,
- impact class,
- action taken,
- resulting freshness/governance state.

## 9) Anti-confusion enforcement

Dependency and propagation behavior must never be documented as permission to:
- edit Blueprint from Writing Studio,
- edit Planning Documents from Writing Studio,
- treat compatibility detail/browser pages as ownership surfaces.
