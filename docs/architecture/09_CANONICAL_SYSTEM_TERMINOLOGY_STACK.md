# 09_CANONICAL_SYSTEM_TERMINOLOGY_STACK_v1

**Project:** PMJAK/NovelWriterv3  
**Status:** Active canonical terminology addendum  
**Date:** 2026-03-29

This file defines the **canonical cross-layer terminology stack** for NovelWriter.

It exists to solve a problem that `08_CANONICAL_TERMINOLOGY_POLICY_v1.md` does not fully solve on its own:

- `08` governs **writer-facing visible product language**
- `09` governs **internal system language and cross-layer classification language**

This file is about what things **are** in the system.  
It is not primarily about what labels the UI should show to writers.

## Relationship to `08_CANONICAL_TERMINOLOGY_POLICY_v1.md`

Use these two files together:

- **`08_CANONICAL_TERMINOLOGY_POLICY_v1.md`** controls **visible writer-facing language**
- **`09_CANONICAL_SYSTEM_TERMINOLOGY_STACK_v1.md`** controls **internal architectural and cross-layer terminology**

### Authority rule between `08` and `09`

If the question is:

- what should the writer **see** in the product?
- what should a visible field, tab, button, or page be called?
- what should user-facing docs say?

then **`08` wins**.

If the question is:

- what should the repo call a thing internally?
- how should we distinguish abstract structure from a fillable form?
- what should we call reusable source/support content?
- what terminology should architecture docs, schema notes, and implementation planning use?

then **`09` wins**.

These files are complementary, not competing.

## Why this file exists

NovelWriter is not just a frontend app or just a backend system.  
It is a document-governed novel-development system with:

- a processing layer
- a presentation layer
- definition layers
- template layers
- populated document layers
- reusable support/source libraries
- mode/configuration assets
- framework overlays

Without a stable terminology stack, the repo drifts into confusion such as:

- calling a definition a document
- calling a template a schema
- calling a populated document a template
- calling reusable support content a document
- using writer-facing labels as if they were internal model terms
- using internal model names as if they should control user-facing copy

This file prevents that drift.

## Canonical terminology stack

Use the following terms as the default system-wide stack.

| Problem to solve | Canonical term | Meaning |
|---|---|---|
| Backend / processing / orchestration layer | **Engine Layer** | The internal processing layer that runs generation, evaluation, orchestration, storage, propagation, export, and support logic. |
| Frontend / UI / interaction layer | **Surface Layer** | The presentation layer that exposes Workflow, Writing Studio, Planning Board, document views, review surfaces, and other visible product surfaces. |
| Authoritative abstract structure | **Definition** | The authoritative structural description of a thing: what fields exist, what they mean, and what shape they take. |
| Fillable starter form derived from a definition | **Template** | A writer-usable or operator-usable starting form built from a definition. |
| Populated durable stored item | **Document** | A populated durable record in the system, whether created by a writer, the system, or an assisted workflow. |
| Reusable non-user-facing source/support content | **Library Asset** | Reusable support material that informs generation, evaluation, overlays, or guidance but is not itself an ordinary user document. |

These six terms are the default stack.

## The short version

Use this mental model:

- the **Engine Layer** processes system logic
- the **Surface Layer** presents product surfaces
- a **Definition** defines structure
- a **Template** provides a fillable starting form
- a **Document** is a populated durable item
- a **Library Asset** is reusable support content

## Core rules

### Rule 1 — Do not collapse definition, template, and document into one word

These are different things.

- A **Definition** is not a **Template**
- A **Template** is not a **Document**
- A **Document** is not a **Definition**

If the repo uses one term for all three, the model becomes unstable.

### Rule 2 — Use `Document` as the populated durable noun

The default noun for a populated stored item is **Document**.

This aligns with the binding writer-facing direction established elsewhere in the canon, and it works equally well for:

- Blueprint
- Premise
- Character Document
- Chapter Outline
- Scene Card
- Editorial Assessment
- Revision Plan
- Continuity Ledger
- Export Checklist

Do not default back to:

- artifact
- payload
- packet
- spec
- record

unless there is a narrow technical reason to do so in a limited internal context.

### Rule 3 — Use `Definition` for the authoritative abstract structure

Use **Definition** when referring to:

- field-definition packages
- canonical shape descriptions
- schema-adjacent structure docs
- abstract structural expectations

Use **Definition** rather than:

- schema, when the discussion is broader than a literal machine schema
- template, when the discussion is not about a fillable form
- document, when the thing has not been populated

### Rule 4 — Use `Template` only for fillable starter forms

A **Template** is a practical fillable starting form built from a definition.

Use **Template** for:

- writer-facing forms
- operator-facing starter docs
- guided blank forms
- example-ready shells

Do not use **Template** for:

- the authoritative structural definition itself
- a populated example
- a durable writer document already in use
- a reusable support pack that is not meant to be filled out directly

### Rule 5 — Use `Library Asset` for reusable support/source content

A **Library Asset** is reusable support material that informs the system but is not itself an ordinary writer document.

This includes things such as:

- genre bundles
- style presets
- editorial packs
- repair precedents
- reusable reference corpora
- extracted source material intended for support or enrichment
- mode/configuration support content
- framework overlay mappings

This term is important because not everything in `libraries/`, `docs/schema-skeletons/`, `docs/schemas/`, or `done/production_extraction_layer_v2/` should become a user-facing document or a first-class runtime document.

### Rule 6 — The Surface Layer uses writer-facing nouns; the Engine Layer does not control visible copy

The **Surface Layer** should present the writer-facing terminology governed by `08`.

That means internal names may remain internal, but the visible product should still say things like:

- Workflow
- Writing Studio
- Planning Board
- Blueprint
- Document
- Version
- Editorial Review
- Revision Plan
- Readiness Check

The **Engine Layer** may keep technical names where needed, but those names do not control visible UI copy.

## Secondary supporting terms

The following supporting terms are also approved when needed.

| Term | Use |
|---|---|
| **Configuration Asset** | A subtype of Library Asset used to control mode, surface behavior, or system settings rather than provide writer content directly. |
| **Overlay Asset** | A subtype of Library Asset that adds framework-specific or genre-specific behavior on top of a base document or workflow model. |
| **Example** | A populated sample document or populated sample template used for illustration, testing, guidance, or QA. |
| **Manifest** | An inventory, mapping, or index file describing package contents, relationships, or file membership. |
| **Source Corpus** | The broader body of upstream source material from which definitions, templates, examples, or library assets may be derived. |

These supporting terms should be used carefully and only where they are genuinely needed.

## How these terms map to current NovelWriter work

### 1. Field-definition packages
A field-definition package is a **Definition** layer artifact.  
It is not yet a template pack and not yet a populated document set.

### 2. Writer-facing pack files
When a definition is converted into a fillable blank form, that output is a **Template**.

### 3. Filled examples
When a template is populated with example content, that output is an **Example**.  
If it is then stored as a durable project item, it becomes a **Document**.

### 4. `libraries/`
Most material in `libraries/` should be discussed as **Library Assets**, not documents.

### 5. `docs/schema-skeletons/`
These are usually **Definition-support** materials, not final documents.

### 6. `docs/schemas/`
These are usually the closest current repo layer to **Definitions**, though some may reflect implementation-era hybrids or partial migration states.

### 7. `done/production_extraction_layer_v2/`
This should generally be treated as **Source Corpus** and **candidate Library Asset / candidate Definition-support material**, not automatically as user-facing document content.

## Workflow mode and framework terms

### Workflow modes
Workflow modes are not ordinary document families.

Treat them as:

- **Configuration Assets** in the Engine Layer
- exposed selectively through the Surface Layer

Examples:
- Hybrid
- Quick Draft
- Heavy Outliner
- Discovery
- Series

### Framework overlays
Framework overlays are not ordinary documents and not standalone modes.

Treat them as:

- **Overlay Assets**
- usually attached to structural planning definitions or templates

Examples:
- Save the Cat
- Snowflake
- Story Grid
- Hero's Journey
- Three-Act

## Anti-drift rules

### Do not use `schema` as the universal catch-all
Use `schema` only when you mean an actual machine-oriented schema artifact.

For broader architectural discussion, prefer **Definition**.

### Do not use `template` as the noun for every structured thing
A template is specifically a fillable starting form.

### Do not use `document` for source/support libraries
If the thing is reusable support content, it is usually a **Library Asset**, not a Document.

### Do not use writer-facing nouns as if they control internal architecture
The UI may say **Blueprint**, but the repo may still reference `novel_spec` internally.
That is acceptable.
Visible language and internal architecture language serve different purposes.

### Do not let internal identifiers leak into visible copy
This rule remains governed by `08`, but it is reaffirmed here because the terminology stack fails if internal names begin controlling the Surface Layer.

## Examples

### Correct usage
- "The **Definition** for the Character Document lives in the pack docs."
- "The **Template** turns that definition into a fillable working form."
- "A completed Character Document is a **Document**."
- "The genre bundles are **Library Assets**."
- "Workflow Modes are **Configuration Assets**."
- "Save the Cat mappings are **Overlay Assets**."
- "The **Engine Layer** processes them; the **Surface Layer** presents them."

### Incorrect usage
- "The schema is the same thing as the template."
- "The document is the same thing as the definition."
- "The style preset is a document."
- "The internal model name should appear in the UI because the backend uses it."
- "The overlay is a workflow mode."
- "The blueprint lock means the plan can no longer change."  
  (This is included here because terminology drift often encodes product-model drift.)

## Practical naming rules for contributors

When naming a new thing, ask in this order:

1. Is this a processing/presentation concern?
   - If yes: **Engine Layer** or **Surface Layer**
2. Is this an authoritative abstract structure?
   - If yes: **Definition**
3. Is this a fillable starter form?
   - If yes: **Template**
4. Is this a populated durable thing?
   - If yes: **Document**
5. Is this reusable support/source content?
   - If yes: **Library Asset**
6. Is it a specific support subtype?
   - If yes: **Configuration Asset**, **Overlay Asset**, **Example**, **Manifest**, or **Source Corpus**

## Bottom line

NovelWriter needs a stable terminology stack because it is simultaneously:

- a writing product
- a document-governed system
- a schema/definition environment
- a template environment
- a support-library environment

The canonical stack is:

- **Engine Layer**
- **Surface Layer**
- **Definition**
- **Template**
- **Document**
- **Library Asset**

Use these as the default internal and cross-layer terminology anchors.

Use `08_CANONICAL_TERMINOLOGY_POLICY_v1.md` to govern what the writer sees.  
Use this file to govern what the system calls things internally and across layers.
