# Canonical Terminology Policy

**Project:** NovelWriter  
**Status:** Active canonical policy  
**Date:** 2026-04-14  
**Depends on:** `06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md`, `07_ADR_0002__SCHEMA_AUTHORITY_AND_DOCUMENT_BOUNDARIES.md`

## 1) Purpose

This document defines the binding writer-facing terminology policy for NovelWriter.

It is not a bulk rename checklist. It is an operating policy used to keep product language stable across UI, docs, and contributor communication.

## 2) Writer-facing authority rule

When a term is visible to writers:
1. use the approved writer-facing term,
2. avoid internal/schema/debug vocabulary unless explicitly advanced/internal context,
3. do not mix canonical and stale terms on the same surface.

If internal and visible names differ, internal names may remain technical; visible naming must still follow this policy.

## 3) Core approved writer-facing anchors

Use these as default anchors in writer-visible copy:
- Project
- Workflow
- Document
- Blueprint / Blueprint Section
- Planning Studio / Planning Document
- Chapter Packet, Scene Card, Sequence Note, Planning Note
- Writing Studio / chapter prose / chapter draft
- Editorial Review / Editorial Assessment
- Revision Plan
- Version / Version History
- Readiness Check
- Progress & Quality
- Advanced Source

## 4) Explicit stale-term prohibitions

Do not present these as active writer-facing truth:
- Foundation Documents
- Planning Board
- Planning Workspace / Planning Hub
- Workstation / Workspace hub
- Spec/Artifact-first framing as default writer language

## 5) Ownership-language rules

Writer-facing language must reinforce ownership:
- Blueprint sections are edited in Blueprint.
- Planning documents are edited in Planning Studio.
- Chapter prose is edited in Writing Studio.
- Blueprint and Planning content appears in Writing Studio as read-only reference.

Terminology that obscures these boundaries is policy-violating even if technically familiar.

## 6) Internal-vs-visible language discipline

Allowed internal technical vocabulary (non-writer-facing contexts):
- `novel_spec`
- `/workstation`
- `artifact`
- schema keys and internal API identifiers

Not allowed: using internal technical terms to drive primary writer-facing labels.

## 7) Application guidance by content type

Apply policy to:
- page titles,
- navigation labels,
- tabs and button labels,
- form field labels and helper copy,
- toast/empty/error messages,
- contributor docs intended to describe writer-facing product behavior.

When in doubt: if users can read it in normal flow, canonical term policy applies.

## 8) Compatibility and historical context rule

Historical docs, route internals, and compatibility layers may retain old technical naming for traceability.
They must be clearly marked non-authoritative for active writer-facing terminology.

## 9) Enforcement posture

Terminology drift should be treated as a product-semantics issue, not a cosmetic copy nit.

A term change is complete only when it is:
- canon-compliant,
- context-appropriate (visible vs internal), and
- ownership-consistent.
