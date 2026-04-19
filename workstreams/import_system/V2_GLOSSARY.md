# V2 Planning-Document Prompt-Pack — Glossary

## Core terms

### ERC — External Return Contract
The strict JSON shape the external AI must return for a given planning document type.
Each document family (Chapter Packet, Scene Card, Planning Notes, Sequence Notes) has its own ERC.
The ERC captures the full governed planning semantics and is reusable later in V3.

### IAC — Import Acceptance Contract
The importer-owned contract that validates the ERC and maps it into the live writable product surface.
The IAC defines what is actually importable now, what must be synthesized into longform note bodies,
what is read-only or system-owned, and prevents fake completion.

### Envelope (V2Envelope)
The shared top-level JSON wrapper around all V2 return files.
Contract version: `v2.planning_import.v1`.

Required fields:
- `contract_version`
- `target_document` (kind, label, template_asset_id, document_id)
- `result_status` (ok | insufficient_source | conflicted_source)
- `fields`
- `open_questions`
- `warnings`
- `unmapped_source_material`

### Classification states
Every parsed returned file classifies into one of four states:

| State | Meaning |
|-------|---------|
| **Acceptable** | Parseable, correct kind, consistent with target, enough semantic content |
| **Incomplete** | Parseable and target-consistent but too shallow or generic |
| **Ambiguous** | Plausibly maps to multiple targets or conflicts with target identity |
| **Malformed** | JSON errors, wrong shape, missing required keys, wrong types, unsafe content |

### Context profile
Per-document-type Blueprint section selection and compression rules.
Each profile defines primary and secondary Blueprint sections to include in prompt context.

### Planning document families
- **Chapter Packet** — operational chapter-level drafting brief (richest target)
- **Scene Card** — bounded scene-level planning unit
- **Sequence Notes** — sequence-level ordering, causality, reveal timing
- **Planning Notes** — bounded execution-oriented planning support note

### Prompt skeleton
Shared Markdown template structure used by all prompt templates, with slots for:
role/task, ownership law, target identity, source-material instructions, Blueprint context,
current-document context, output contract, anti-fabrication rules, uncertainty rules, return-format rule.

### Prompt-law blocks
Fixed Markdown text blocks embedded in every prompt:
anti-fabrication, uncertainty, ownership, and return-format rules.
