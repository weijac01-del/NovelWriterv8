# Canonical Terminology Policy

**Project:** NovelWriter  
**Status:** Active canonical policy  
**Date:** 2026-04-13  
**Depends on:** `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`

## 1) Purpose

Defines binding writer-facing terminology. Internal technical names may remain internal.

## 2) Binding writer-facing anchors

Use these terms in user-facing copy:
- Project
- Workflow
- Blueprint
- Blueprint Section
- Planning Studio
- Planning Document
- Chapter Packet
- Scene Card
- Sequence Note
- Planning Note
- Writing Studio
- Chapter Draft / Chapter Prose
- Editorial Review / Editorial Assessment
- Revision Plan
- Version
- Readiness Check
- Progress & Quality
- Advanced Source

## 3) Core substitutions and prohibitions

### Required
- Use **Planning Studio** (not Planning Board)
- Use **Blueprint** (not Foundation Documents, not Spec in visible copy)
- Use **Writing Studio** (not Workstation in visible copy)
- Use **Document** (not Artifact in visible copy)

### Forbidden as active writer-facing truth
- Foundation Documents
- Planning Board
- Planning Workspace / Planning Hub
- Workstation / Workspace hub
- Blueprint review/admin/source framing as the default Blueprint experience

## 4) Ownership language rule

Visible language must reinforce ownership:
- Blueprint edits happen in Blueprint.
- Planning document edits happen in Planning Studio.
- Chapter prose edits happen in Writing Studio.
- Blueprint/Planning appear in Writing Studio only as read-only reference.

## 5) Compatibility/internal terminology allowance

Technical labels may still exist in internal code, routes, API contracts, or compatibility tools:
- `/workstation`
- `novel_spec`
- `artifact`

These terms are not allowed to control primary writer-facing naming.

## 6) Anti-confusion rule

Do not mix stale and canonical terms on the same writer-facing surface. If a string is writer-visible, canonical term policy applies.
