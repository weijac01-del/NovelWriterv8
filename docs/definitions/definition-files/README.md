# Definition Files

**Project:** PMJAK/NovelWriterv3  
**Status:** Active definition layer  
**Date:** 2026-03-30

## What this folder is

This folder contains the **definition files** for the full NovelWriter 10-pack system.

A definition file is the **authoritative abstract structure** for an item type. It describes what the item is, what fields it contains, how it relates to other items, and where it sits in the system.

## What definition files are not

Definition files are **not**:

- writer-facing templates (fillable starter forms)
- populated example documents
- runtime schemas (JSON Schema, Pydantic models)
- implementation specs
- source-library extraction files

## Authority relationship

Definition files sit in the middle of the authority stack:

1. **Architecture canon** (`docs/architecture/`) — controls product model and terminology
2. **Field-definition packages** (`docs/definitions/`) — controls pack structure and field inventories
3. **Definition files** (this folder) — authoritative abstract structure per item type
4. **Templates** (not yet created) — fillable starter forms derived from definitions
5. **Implementation** (runtime code, schemas) — built from definitions and templates

Definition files are **below canon** and **above templates/implementation**.

## How to use this folder

- Use `00_INDEX.md` for a navigable listing of all packs and definition files
- Use `00_MANIFEST.md` for a flat inventory table with classifications and priorities
- Open any pack folder to find one definition file per major item type
- Use the definition files to inform template creation, source-library mapping, and runtime-promotion decisions

## Canonical terminology

These files follow the canonical terminology stack from `docs/architecture/09_CANONICAL_SYSTEM_TERMINOLOGY_STACK.md`:

| Term | Meaning |
|---|---|
| **Engine Layer** | Internal processing layer |
| **Surface Layer** | Presentation layer |
| **Definition** | Authoritative abstract structure |
| **Template** | Fillable starter form derived from a definition |
| **Document** | Populated durable thing |
| **Library Asset** | Reusable internal support / overlay / preset content |

Writer-facing language follows `docs/architecture/08_CANONICAL_TERMINOLOGY_POLICY.md`.

## Folder structure

```
definition-files/
├── README.md
├── 00_INDEX.md
├── 00_MANIFEST.md
├── 01_project_foundation/
├── 02_structure_planning/
├── 03_character/
├── 04_world_setting_research/
├── 05_continuity_ledger/
├── 06_editorial_assessment_revision_plan/
├── 07_series_bible/
├── 08_workflow_mode_bundles/
├── 09_framework_overlays/
└── 10_publishing_submission/
```

Each pack folder contains one markdown definition file per major item type.
