# Definitions

**Project:** PMJAK/NovelWriterv3  
**Status:** Active working definition layer  
**Date:** 2026-03-29

This folder contains the **field-definition layer** for NovelWriter.

These files are the working source for:
- pack-level document definitions
- field-level document design
- required / recommended / optional / advanced / excluded field rules
- shared field-governance notes
- pack-by-pack build sequencing

## What this folder is for

This folder exists to define the **target document-definition layer** for the NovelWriter system.

Use these files to:
- decide what each document type is
- define what fields belong in each document
- distinguish writer-facing documents from internal support assets
- support later promotion into templates, runtime definitions, and library-asset mappings

## What this folder is not

These files are **not**:
- architecture canon
- final runtime schemas
- final implementation models
- finished writer-facing templates
- completed populated documents
- temporary scratch notes

The controlling architecture still lives in `docs/architecture/`.

## Authority relationship

Use this authority order:

1. `docs/architecture/`  
2. this `docs/definitions/` folder  
3. lower-level support, tracker, audit, and prompt materials

That means:
- architecture canon defines the product model and terminology
- this folder defines the working document-definition layer beneath that canon
- implementation and support materials should align to both

## How to read this folder

Start with:
1. the package index
2. the shared field-governance file
3. the individual pack files

Use the individual pack files to determine:
- which document types belong to each pack
- which fields are required vs optional
- which items are exclusions
- what should later become a Definition, Template, Document, or Library Asset

## Practical next use

This folder is the source for the next build steps:
- classification matrix work
- first-wave Definition creation
- template creation for selected writer-facing documents
- library-asset mapping from existing repo source materials

## Bottom line

This folder is the **working field-definition package** for NovelWriter.

It sits **below architecture canon** and **above implementation**, and it should be treated as the source package for the next build phase.
