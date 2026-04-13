# Writing Studio Spec

**Project:** NovelWriter  
**Status:** Active canonical refinement spec  
**Date:** 2026-04-13  
**Depends on:** `03_CANONICAL_DOCUMENT_TAXONOMY.md`, `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, `10_BLUEPRINT_REFINEMENT_SPEC.md`, `11_PLANNING_STUDIO_REFINEMENT_SPEC.md`

## 1) Purpose

Defines Writing Studio as the chapter-prose-only writing surface.

## 2) Ownership

Writing Studio edits only chapter prose/chapter drafts.

It must not edit Blueprint Sections or Planning Documents.

## 3) Layout model

Writing Studio uses a two-panel workspace:
- **Left panel:** chapter list + active chapter prose editor.
- **Right panel:** optional, resizable, read-only Blueprint + Planning reference pane.

## 4) Editing and reference boundaries

- Blueprint and Planning material in Writing Studio is read-only reference.
- Cross-surface edit actions route to owning surfaces (Blueprint or Planning Studio).
- Writing Studio must not present Blueprint as a peer editable document.
- Writing Studio must not present chapter packets as editable in-place.

## 5) Local navigation expectations

Writing Studio should support:
- quick chapter switching,
- stable active chapter context,
- optional reference selection,
- explicit links to owning surfaces for upstream edits.

## 6) Reference-pane behavior

Reference pane behavior should include:
- clear selected-item identity,
- read-only rendering,
- owner-aware helper text,
- bounded empty states,
- retry-capable failure states.

## 7) Empty/error-state expectations

- If Blueprint or planning context is required but unavailable, fail closed with explicit guidance.
- If reference data fails, show recoverable retry messaging.
- Do not silently degrade into editable fallback states.

## 8) Anti-clutter rule

Normal writer flow in Writing Studio must avoid governance/admin/source clutter. Deep technical or compatibility details may exist but cannot dominate the chapter-writing experience.
