# Canonical System Terminology Stack

**Project:** NovelWriter  
**Status:** Active canonical terminology reference  
**Date:** 2026-04-13

## 1) Purpose

Defines cross-layer internal terminology and how it relates to writer-facing terminology policy.

`08_CANONICAL_TERMINOLOGY_POLICY.md` governs visible labels.
This file governs internal architecture vocabulary.

## 2) Canonical cross-layer stack

| Problem | Canonical term | Meaning |
|---|---|---|
| Backend processing/runtime | Engine Layer | Internal orchestration, generation, evaluation, storage, export |
| Product interaction/UI | Surface Layer | Workflow, Blueprint, Planning Studio, Writing Studio, detail/search surfaces |
| Authoritative abstract structure | Definition | Structural contract for fields and semantics |
| Fillable starter structure | Template | User/operator starter form from a definition |
| Durable populated item | Document | Stored governed record |
| Reusable support material | Library Asset | Reusable content/configuration not treated as ordinary writer document |

## 3) Surface ownership model in stack terms

- Blueprint is a Surface Layer owner for Blueprint Section documents.
- Planning Studio is a Surface Layer owner for Planning Documents.
- Writing Studio is a Surface Layer owner for chapter prose documents.
- Compatibility/document-detail surfaces are Surface Layer support routes, not ownership authorities.

## 4) Internal vs visible naming discipline

Internal names may differ:
- internal: `novel_spec`, `artifact`, `/workstation`
- visible: Blueprint, Document, Writing Studio

No cross-layer terminology should imply that internal names redefine writer-facing ownership semantics.

## 5) Anti-confusion constraints

System terminology must not model or imply:
- Blueprint/Planning conflation
- Planning/prose conflation
- Blueprint as a peer editable Writing Studio document
- Planning Board as canonical active surface term
