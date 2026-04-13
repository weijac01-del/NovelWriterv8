# UI Behavior and Information Architecture

**Project:** NovelWriter  
**Status:** Active canonical reference  
**Date:** 2026-04-13

## 1) Purpose

Defines canonical user-facing surface model and ownership boundaries.

## 2) Primary surface model

NovelWriter has three governing work surfaces:
1. **Blueprint** (governing upstream design)
2. **Planning Studio** (downstream planning execution)
3. **Writing Studio** (chapter prose drafting)

Workflow remains guided progression that routes into owning surfaces. It does not collapse ownership boundaries.

## 3) Governing IA law

- **Blueprint defines the book**
- **Planning Studio operationalizes the book**
- **Writing Studio writes the book**

## 4) Surface boundaries

### Blueprint
- owns Blueprint Section editing
- uses section browser + full-screen section editor behavior
- is not a generic document browser/admin source surface in normal flow

### Planning Studio
- owns editable Planning Documents:
  - Chapter Packets
  - Scene Cards
  - Sequence Notes
  - Planning Notes
- is not Blueprint
- is not Writing Studio

### Writing Studio
- edits chapter prose only
- must use two-panel layout:
  - left: chapter list + active chapter prose editor
  - right: optional resizable read-only Blueprint/Planning reference
- must not expose editable Blueprint/Planning controls

## 5) Compatibility routing rule

Compatibility routes (document browser/detail/editor) may remain for search, deep links, and diagnostics.

When ownership is clear, compatibility surfaces defer users back to the owning surface:
- Blueprint-owned -> Blueprint
- planning-owned -> Planning Studio
- chapter-prose-owned -> Writing Studio

## 6) Navigation expectations

Writer-facing navigation should foreground owning surfaces and avoid stale mixed-workspace framing.

The normal drafting path should not require writer traversal through raw artifact/admin/source interfaces.

## 7) Reference-pane behavior expectations (Writing Studio)

- read-only Blueprint/Planning context
- explicit “edit in owning surface” affordances
- clear empty state when no reference selection
- clear fail-closed state with retry guidance when reference data fails to load
- no hidden cross-surface mutation paths

## 8) Anti-confusion rules

UI/IA canon forbids active framing that implies:
- Blueprint and Planning are the same surface
- Blueprint is a peer editable document inside Writing Studio
- Planning Documents are editable in Writing Studio
- “Planning Board” as active product term
- governance/admin/source clutter as normal writer flow for Blueprint and Planning work
