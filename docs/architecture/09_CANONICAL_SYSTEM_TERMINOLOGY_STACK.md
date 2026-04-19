# Canonical System Terminology Stack

**Project:** NovelWriter  
**Status:** Active canonical terminology reference  
**Date:** 2026-04-19
**Depends on:** `13_ADR_0003__STORY_TO_MANUSCRIPT_COMPOSITION_MODEL.md`, `14_DOWNSTREAM_COMPOSITION_AND_FLOW_THROUGH_MODEL.md`, `15_MANUSCRIPT_PROVENANCE_AND_AI_OPERATION_MODEL.md`, `16_SOURCE_MATERIAL_TAXONOMY_AND_AI_USAGE_MODEL.md`

## 1) Purpose

This file defines internal and cross-layer architectural vocabulary.

It complements, but does not replace, `08_CANONICAL_TERMINOLOGY_POLICY.md`:
- `08` controls visible writer-facing labels,
- `09` controls internal conceptual clarity across architecture, schema, runtime, and implementation docs.

## 2) Authority relationship with terminology policy

Use this decision rule:
- “What should users see?” -> follow `08`.
- “What should system layers call this concept internally?” -> follow `09`.

The two files must not conflict; they solve different layers of language discipline.

## 3) Canonical cross-layer stack

| Layering problem | Canonical term | Meaning |
|---|---|---|
| backend processing/orchestration | **Engine Layer** | Internal runtime orchestration, generation, storage, evaluation, export, governance operations |
| user interaction/presentation | **Surface Layer** | UI surfaces such as Workflow, Blueprint, Planning Studio, Writing Studio, and compatibility views |
| authoritative abstract structure | **Definition** | Structural contract defining fields and semantics |
| fillable starter derived from a definition | **Template** | Startable form used to create populated documents |
| durable populated governed record | **Document** | Stored working/governed item used in product flow |
| reusable support/config content | **Library Asset** | Reusable non-primary-writer content informing behavior, quality, or generation |

Stack additions:
- Composition Run, Composition Snapshot, Operation Receipt, and Provenance Block are canonical cross-layer terms with stable internal semantics.


## 4) Core distinction rules

1. Definition != Template != Document.
2. Library Asset is not automatically a writer-facing document.
3. Surface Layer terminology can differ from Engine Layer identifiers.
4. Internal route/object names do not define writer-facing ontology.

## 5) Surface ownership in stack terms

Within Surface Layer semantics:
- Blueprint is owner surface for Blueprint section authoring.
- Planning Studio is owner surface for planning-document authoring.
- Writing Studio is owner surface for chapter-prose authoring.
- Compatibility surfaces are support/discovery surfaces; they do not supersede owner surfaces.

## 6) Internal-vs-visible mapping examples

Examples of valid mapping:
- internal `novel_spec` -> visible Blueprint
- internal `/workstation` route -> visible Writing Studio
- internal artifact envelope -> visible Document detail/metadata context

These mappings are valid only if ownership boundaries stay intact.

## 7) Where Definition/Template/Document distinction matters most

Contributors should preserve the distinction in:
- schema and model discussions,
- generation pipeline documentation,
- import/export and fixture design,
- compatibility migration notes,
- architecture canon updates.

Confusing these layers leads directly to taxonomy drift and UI/contract mismatch.

## 8) Anti-confusion cross-layer constraints

Internal terminology must not imply:
- Blueprint/Planning/prose are one editable mixed class,
- Planning Board is active canonical surface naming,
- compatibility-detail routes are ownership authority,
- technical persistence nouns should replace writer-facing product nouns.

## 9) Practical usage guidance

When drafting docs or implementation notes:
1. pick the right layer (visible policy vs internal stack),
2. use stack terms consistently,
3. include mapping notes where internal and visible language diverge,
4. avoid letting legacy terms re-enter active canon language.

## 10) Source material stack terminology

rich-direct, semi-structured, abstraction-control, diagnostic-rule, runtime-wrapper, provenance-only, staged-corpus, hidden-extraction-depth.

## 11) Two-layer source-material model (reference)

Layer A is repo-native taxonomy authority. Layer B is conceptual overlay and secondary annotation. See doc 16.

## Rewrite Note

Date: 2026-04-19. Added depends metadata, composition infrastructure terms, and source-material terminology sections integrating docs 13 through 16. Source: CANON_RESET_MEMO.
